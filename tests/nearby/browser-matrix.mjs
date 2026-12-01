import assert from 'node:assert/strict';

const {chromium} = await import(process.env.NEARBY_PLAYWRIGHT || 'playwright');
const base = new URL(process.argv[2] || 'http://127.0.0.1:8765/');
const categories = ['sights', 'events', 'food', 'outdoors', 'webcams', 'practical'];
const destinations = ['naples', 'rome', 'tenerife', 'garda', 'copenhagen', 'paris'];
const browser = await chromium.launch({executablePath: process.env.NEARBY_CHROMIUM || undefined});

try {
  for (const width of [320, 393, 768, 1280]) {
    const page = await browser.newPage({viewport: {width, height: 900}});
    try {
      // The device fixture must work without the newer static Response.json method.
      await page.addInitScript(() => { delete Response.json; });
      await page.goto(new URL('/uppgotva-tengiprof.html', base).href);
      await page.locator('#open').click();
      let checks = 0;
      for (const destination of destinations) {
        await page.locator('.nearby-context select').selectOption(destination);
        for (const category of categories) {
          await page.locator('[data-nearby-category=' + category + ']').click();
          await page.waitForFunction(() => document.querySelector('#panel') &&
            !document.querySelector('#panel').hasAttribute('aria-busy'));
          assert.ok(await page.locator('[data-nearby-result]').count(), destination + ' ' + category);
          if (destination === 'paris' && category === 'events') {
            assert.ok(await page.locator('[data-nearby-result]').getByText('Prufuviðburður').count());
          }
          await page.locator('.nearby-result-overview').first().click();
          await page.locator('.nearby-actions button').first().click();
          assert.match(await page.locator('#points').evaluate(output => output.value), /^Valinn kortapunktur/);
          await page.locator('.nearby-toolbar button').first().click();
          checks++;
        }
      }
      for (const [path, expected] of [
        ['empty', /Engar yfirfarnar/], ['outage', /Hluti gagna/],
        ['stale', /Eldri færslur/], ['limited', /kvóta/],
      ]) {
        await page.goto(new URL('/' + path + '/', base).href);
        await page.locator('#open').click();
        await page.locator('[data-nearby-category=events]').click();
        await page.waitForFunction(() => !document.querySelector('#panel').hasAttribute('aria-busy'));
        assert.match(await page.locator('#panel [role=status]').textContent(), expected);
        checks++;
      }
      console.log(width + 'px: ' + checks + ' checks');
    } finally {
      await page.close();
    }
  }
} finally {
  await browser.close();
}
