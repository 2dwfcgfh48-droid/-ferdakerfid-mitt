"""Isolated Adeje identity with bundled Cabildo and UNESCO extracts."""
import runpy
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

h = runpy.run_path(str(Path(__file__).with_name('pr48-cities.py')))
h['demo'].__globals__.update(name='Adeje', qid='Q353618', lat=28.12, lon=-16.72, cc='ES', country='Q29')

def check(scope, cat):
    sections = scope.locator('.nearby-culture-section')
    overview = scope.locator('[data-topic="Ferðafróðleikur"]')
    expect(overview).to_have_count(1)
    assert not overview.evaluate('e=>e.open')
    assert sections.evaluate_all('ss=>ss.length>1 && ss.every(s=>s.open===(s.dataset.topic!=="Ferðafróðleikur"))')
    if cat == 'food':
        tradition = scope.locator('[data-topic="Matarhefðir"]')
        expect(tradition).to_contain_text('land (ES) · staðbundin tenging óstaðfest')
        expect(tradition).not_to_contain_text('Wine Horses')
        places = scope.locator('[data-topic*="matarstaðir"]')
        expect(places.locator('.nearby-registry-facts').first).to_be_attached()
        expect(places.locator('details[open]')).to_have_count(0)
        assert 'panaderia' in places.text_content()
        names = ['Panaderia Pasteleria Arca de Noe', 'Horno de Pan']
        expect(places.locator('summary strong')).to_have_text([n+' · Bakarí' for n in names])
        expect(tradition).to_contain_text('Mediterranean diet · skráð 2013')
        expect(tradition.locator('a[href$="/00884"]')).to_have_count(1)
        for name in names:
            expect(tradition).not_to_contain_text(name)
            expect(overview).not_to_contain_text(name)
        expect(overview).not_to_contain_text('Mediterranean diet')
        expect(scope).not_to_contain_text('Enginn viðbótartexti fannst fyrir þennan lið.')
        for block in (places,tradition):
            expect(block.locator('img,.nearby-photo-frame')).to_have_count(0)
        for title in ("Dæmigerðir réttir", "Dæmigerðir drykkir"):
            group = scope.get_by_text(title,exact=True).locator("..")
            expect(group).to_have_attribute("open","")
            expect(group).not_to_contain_text("Bakarí")
        assert 'panaderia' not in overview.text_content()
    for w,hgt,size in h['sizes']:
        scope.page.set_viewport_size(dict(width=w,height=hgt))
        scope.page.evaluate("s=>document.documentElement.style.fontSize=s+'%'",size)
        assert scope.evaluate("e=>e.scrollWidth<=e.clientWidth+1"), (cat,w,size)
    first = sections.first
    first.locator(':scope > summary').click()
    overview.locator('summary').first.click()
    bar = scope.locator('.nearby-reading-actions')
    more = bar.get_by_text('Sækja meira',exact=True)
    if more.is_enabled():
        more.click()
    assert overview.evaluate('e=>e.open') and not first.evaluate('e=>e.open')
    bar.get_by_text('Endurnýja fróðleik',exact=True).click()
    expect(bar.locator('button').first).to_be_enabled(timeout=12000)
    assert overview.evaluate('e=>e.open') and not first.evaluate('e=>e.open')

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    for cat in ['food', *(key for key in h['anchors'] if key!='food')]:
        h['demo'].__globals__['lon'] = -16.73 if cat=='food' else -16.72
        p = browser.new_page(viewport=dict(width=393,height=852))
        p.set_default_timeout(8000)
        p.route('**/*',h['route'])
        p.goto('http://fixture.test/')
        p.locator('#open').click()
        p.locator('[data-nearby-category='+cat+']').click()
        outer = p.locator('.nearby-culture')
        assert not outer.evaluate('e=>e.open')
        outer.locator(':scope > summary').click()
        check(outer,cat)
        outer.locator('[data-credit-name^="Ferðafróðleikur"] > .nearby-star').click()
        p.locator('#open + button').click()
        dialog = p.locator('.nearby-saved')
        dialog.locator('article > details > summary').first.click()
        check(dialog,cat)
        print(cat,'OK',flush=True)
        p.close()
    browser.close()
