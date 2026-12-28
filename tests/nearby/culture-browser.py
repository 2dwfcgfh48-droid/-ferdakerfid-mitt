"""Run the isolated culture panel scenarios at phone width with no external network."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
allowed = {'tests/nearby/culture.html', 'nearby-food-data.js', 'nearby-favorites.js', 'nearby-unesco.json', 'nearby-culture.js', 'nearby-discovery.js'}

def fixture(route):
    url = urlsplit(route.request.url)
    path = url.path.lstrip('/')
    if url.hostname == 'fixture.invalid' and path in allowed:
        return route.fulfill(path=root / path)
    return route.abort()

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':393, 'height':852})
    page.route('**/*', fixture)
    clock = page.context.new_cdp_session(page)
    page.goto('https://fixture.invalid/tests/nearby/culture.html')
    # Responses are local; advance browser time through the normal request pacing.
    clock.send('Emulation.setVirtualTimePolicy', {'policy':'pauseIfNetworkFetchesPending','budget':470000})
    page.wait_for_function("document.querySelector('#report').textContent !== 'RUNNING'", timeout=480000)
    result = page.locator('#report').inner_text()
    print(result)
    assert result.startswith('PASS '), result
    browser.close()
