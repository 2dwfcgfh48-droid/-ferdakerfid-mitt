import os
"""Open the webcam tile with the real Edge fixture response, offline."""
import json
import subprocess
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

here = Path(__file__).resolve().parent
root = here.parents[1]
data = json.loads(subprocess.check_output(['node',str(here/'windy-fixture.mjs')]))
script = (here/'device.js').read_text().replace("'Napólí',40.8518,14.2681,'IT'", "'Sapporo',43.06,141.35,'JP'").replace(
    'showPoints:updateMap,', 'store:{list:async()=>window.saved?[window.saved]:[],set:async(t,row,remove)=>{window.saved=remove?null:row}},requestSupplement:async body=>{window.sent=body;return Response.json('+json.dumps(data)+')},showPoints:updateMap,')
def route(req):
    url=urlsplit(req.request.url)
    if url.hostname != 'fixture.invalid':
        return req.abort()
    name=url.path.split('/')[-1]
    if not name:
        return req.fulfill(content_type='text/html',body=(here/'device.html').read_text().replace('<script src="./device.js">','<script src="./nearby-favorites.js"></script><script src="./device.js">'))
    if name=='device.js':
        return req.fulfill(content_type='application/javascript',body=script)
    if name.endswith(('.css','.js','.json')) and (root/name).is_file():
        return req.fulfill(path=root/name)
    return req.abort()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':393,'height':852})
    page.route('**/*',route)
    page.goto('https://fixture.invalid/fresh/')
    page.locator('#open').click()
    page.locator('[data-nearby-category=webcams]').click()
    cards=page.locator('[data-nearby-result]')
    expect(cards).to_have_count(2)
    expect(cards.first.locator('summary').first).to_contain_text('City panorama')
    cards.first.locator('summary').first.click()
    cards.first.get_by_text('Fleiri valkostir').click()
    day=cards.first.get_by_role('link',name='24 klst. tímaruna á síðu Windy ↗')
    expect(day).to_be_visible()
    expect(day).to_have_attribute('href','https://www.windy.com/webcams/510051')
    expect(cards.first.get_by_text('Kyrrmynd hjá Windy ↗')).to_be_visible()
    assert not cards.first.get_by_text('LIVE-spilari hjá Windy ↗').count()
    cards.last.locator('summary').first.click()
    cards.last.get_by_text('Fleiri valkostir').click()
    expect(cards.last.get_by_text('LIVE-spilari hjá Windy ↗')).to_be_visible()
    assert not cards.last.get_by_text('24 klst. tímaruna ↗').count()
    expect(page.locator('#panel .nearby-windy-credit')).to_be_visible()
    assert page.evaluate('sent.center')==[141.35,43.06]
    cards.first.locator('.nearby-star').click()
    expect(cards.first.locator('.nearby-star')).to_have_attribute('aria-pressed','true')
    saved=page.evaluate('saved')
    assert saved['snapshot']['source']=='https://www.windy.com/webcams/510051'
    assert saved['item_key']==cards.first.get_attribute('data-nearby-result')
    assert all(k not in saved['snapshot'] for k in ('dayPlayer','livePlayer','images'))
    page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
    expect(page.locator('dialog article summary')).to_have_text('City panorama')
    expect(page.locator('dialog .nearby-windy-credit')).to_be_visible()
    page.locator('dialog .nearby-star').click()
    expect(page.locator('dialog article')).to_have_count(0)
    # Test the documented unsigned iframe variant without contacting Windy.
    embed='https://webcams.windy.com/webcams/public/embed/player/510051/day'
    script=script.replace('"dayPlayer": "https://www.windy.com/webcams/510051"', '"dayPlayer": "'+embed+'"')
    page.reload()
    page.locator('#open').click()
    page.locator('[data-nearby-category=webcams]').click()
    cards.first.locator('summary').first.click()
    cards.first.get_by_role('button',name='24 klst. tímaruna').click()
    expect(page.locator('.nearby-camera-dialog iframe')).to_have_attribute('src',embed)
    page.get_by_role('button',name='Loka spilara').click()
    expect(page.locator('.nearby-camera-dialog iframe')).to_have_count(0)
    # Exercise the historical source in a second isolated destination.
    script = script.replace("'Sapporo',43.06,141.35,'JP'", "'Los Cristianos',28.0504,-16.7168,'ES'")
    page.reload()
    page.locator('#open').click()
    page.locator('[data-nearby-category=webcams]').click()
    historic=page.locator('[data-nearby-result]').filter(has_text='Playa de Los Cristianos')
    historic.locator('summary').first.click()
    expect(historic.get_by_role('link',name='Heimild ↗')).to_have_attribute('href','https://www.skylinewebcams.com/en/webcam/espana/canarias/santa-cruz-de-tenerife/playa-los-cristianos.html')
    historic.locator('.nearby-star').click()
    expect(historic.locator('.nearby-star')).to_have_attribute('aria-pressed','true')
    browser.close()
print('PASS: Windy Edge fixtures and 393px discovery tile')
