"""Offline checks for the changed saved camera actions and dialog footer."""
import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

here = Path(__file__).resolve().parent
root = here.parents[1]
styles = ''.join(re.findall(r'<style>.*?</style>', (root/'index.html').read_text().split('</head>')[0], re.S))
html = (here/'device.html').read_text().replace('<link rel=', styles+'<link rel=', 1)
html = html.replace('<script src="./device.js">','<script src="./nearby-favorites.js"></script><script src="./device.js">')
script = (here/'device.js').read_text().replace('showPoints:updateMap,', '''
    store:{list:async()=>window.saved?[window.saved]:[],
           set:async(t,row,remove)=>{window.saved=remove?null:structuredClone(row)}},
    showPoints:updateMap,''').replace("'Garda',45.577,10.707,'IT'", "'Kīlauea',19.421,-155.287,'US'")

def route(r):
    url = urlsplit(r.request.url)
    if url.hostname == 'webcams.windy.com':
        return r.fulfill(content_type='text/html',body='<p>Hermt svar</p>')
    if url.hostname != 'localhost':
        return r.abort()
    name = url.path.split('/')[-1]
    if not name:
        return r.fulfill(content_type='text/html', body=html)
    if name == 'device.js':
        return r.fulfill(content_type='text/javascript', body=script)
    if name.endswith(('.css','.js','.json')) and (root/name).is_file():
        return r.fulfill(path=root/name)
    return r.abort()

def open_card(card):
    card.locator('summary').first.click()
    for control in card.locator('.nearby-star,.nearby-actions .btn:visible').all():
        box = control.bounding_box()
        assert min(box['width'],box['height']) >= 44, control.inner_text()
    return card.locator('.nearby-actions').inner_text()

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or shutil.which('chromium'))
    page = browser.new_page(viewport={'width':393,'height':852})
    page.set_default_timeout(4000)
    page.route('**/*',route)
    page.goto('http://localhost/windy/')
    page.locator('#open').click()
    page.locator('[data-nearby-category=webcams]').click()
    card = page.locator('#panel article').filter(has_text='Windy-próf')
    actions = open_card(card)
    card.locator('.nearby-star').click()
    expect(card.locator('.nearby-star')).to_have_attribute('aria-pressed','true')
    assert 'dayPlayer' not in page.evaluate('window.saved.snapshot')
    collection = page.get_by_role('button',name='⭐ Geymt til seinna (1)').last
    collection.click()
    saved = page.locator('.nearby-saved article')
    assert actions == open_card(saved)
    play = saved.get_by_role('button', name='24 klst. tímaruna')
    play.click()
    dialog = page.locator('.nearby-camera-dialog')
    expect(dialog.locator('iframe')).to_have_attribute('src',re.compile('/1673269970/day$'))
    dialog.get_by_text('Stækka').click()
    dialog.get_by_text('Fleiri valkostir',exact=True).click()
    for width,height in [(393,852),(852,393),(568,320)]:
        page.set_viewport_size(dict(width=width,height=height))
        expect(dialog.get_by_role('button',name='Loka spilara')).to_be_in_viewport()
        expect(page.locator('.nearby-windy-credit:visible')).to_have_count(1)
        dialog.locator('.nearby-camera-options a').last.scroll_into_view_if_needed()
        expect(dialog.locator('.nearby-windy-credit')).to_be_in_viewport(ratio=1)
        expect(dialog.locator('.nearby-camera-options a').last).to_be_in_viewport()
        expect(dialog.locator('a[href="https://www.windy.com/webcams/1673269970"]')).to_be_visible()
        assert dialog.locator('.nearby-camera-footer').evaluate('e=>e.scrollWidth<=e.clientWidth')
        assert dialog.locator('iframe').bounding_box()['height']>60
    dialog.get_by_role('button',name='Loka spilara').click()
    expect(play).to_be_focused()
    saved.get_by_text('Sýna á korti').click()
    expect(page.locator('#points')).to_contain_text('Windy-próf')
    page.get_by_text('← Til baka',exact=True).click()
    page.locator('.nearby-context select').first.select_option(value='garda')
    collection.click()
    open_card(saved)
    expect(play).to_have_count(0)
    expect(saved.get_by_text('Opna hjá Windy ↗')).to_have_attribute('target','_blank')
    saved.locator('.nearby-star').click()
    expect(saved).to_have_count(0)
    page.locator('.nearby-saved').get_by_text('Loka',exact=True).click()
    page.locator('[data-nearby-category=webcams]').click()
    area = page.locator('#panel article').filter(has_text='Kīlauea')
    open_card(area)
    expect(area.get_by_text('Sýna svæði á korti')).to_be_visible()
    expect(area.locator('a[href*="destination=Hawai"]')).to_have_count(1)
    area.get_by_text('24 klst. tímaruna',exact=True).click()
    expect(dialog.locator('p').first).to_contain_text('ótiltæk')
    dialog.get_by_text('Fleiri valkostir',exact=True).click()
    expect(dialog.locator('iframe')).to_have_count(0)
    links = dialog.locator('a').filter(has_text='YouTube')
    expect(links).to_have_count(2)
    for link in links.all():
        expect(link).to_have_attribute('target','_blank')
        assert link.bounding_box()['height'] >= 44
    dialog.get_by_role('button',name='Loka spilara').click()
    # An obsolete area can keep its source but must never become a camera pin.
    page.evaluate('''window.saved={category:'webcams',item_key:'area:old',
      snapshot:{name:'Eldra svæði',kind:'webcam',cameraAreaId:'old',
        latitude:19.421,longitude:-155.287,source:'https://www.usgs.gov/'}}''')
    page.locator('#panel').get_by_role('button',name=re.compile('Geymt til seinna')).click()
    expect(saved).to_contain_text('Eldra svæði')
    open_card(saved)
    expect(saved.locator('a[href*="google.com/maps"]')).to_have_count(0)
    expect(saved.get_by_text('Sýna á korti')).to_have_count(0)
    expect(saved.locator('a[href="https://www.usgs.gov/"]')).to_have_count(1)
    browser.close()
print('OK: saved Windy, expanded options, map, source fallback, USGS and external YouTube')
