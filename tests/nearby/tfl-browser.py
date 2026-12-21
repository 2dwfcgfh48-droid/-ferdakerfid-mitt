"""Test camera dialogs, attribution and external links; all requests are intercepted locally."""
import json
import os
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect

here = Path(__file__).resolve().parent
root = here.parents[1]
station = '00001.07550'
image = 'https://s3-eu-west-1.amazonaws.com/jamcams.tfl.gov.uk/' + station + '.jpg'
name = 'Charing Cross Rd/Cranbourne St'
today = date.today().isoformat()
row = dict(name=name, country='GB', id='demo-tfl', kind='webcam', provider='tfl',
           latitude=51.5113, longitude=-0.1283, validUntil=today, still=image,
           source='https://api.tfl.gov.uk/Place/JamCams_' + station)
data = dict(version=1, reviewedOn=today, feeds={'tfl':'ok'}, items=[row])
script = (here/'device.js').read_text().replace("'Napólí',40.8518,14.2681,'IT'", "'London',51.51,-0.13,'GB'").replace(
    "'Róm',41.9028,12.4964,'IT'", "'Kīlauea',19.421,-155.287,'US'").replace(
    'showPoints:updateMap,', 'store:{list:async()=>window.saved?[window.saved]:[],set:async(t,row)=>{window.saved=row}},'
    'requestSupplement:async()=>Response.json('+json.dumps(data)+'),showPoints:updateMap,')
# Let this one fixture click exercise the native external link. Context routing
# still intercepts the popup before any network access.
script = script.replace('event.preventDefault();', 'if(link.href==='+json.dumps(image)+')return;event.preventDefault();')
external = []
gif = 'https://volcanoes.usgs.gov/cams/V2cam/images/V2cam.gif'
fail_image = False


def route(r):
    url = urlsplit(r.request.url)
    if url.hostname != 'fixture.invalid':
        external.append(r.request.url)
        if r.request.url == image and r.request.is_navigation_request():
            return r.fulfill(content_type='text/html',body='Local stand-in for external navigation')
        if r.request.url in (image, gif) and not fail_image:
            return r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="352" height="288"/>')
        return r.abort()
    filename = url.path.split('/')[-1]
    if not filename:
        html = (here/'device.html').read_text().replace('<script src="./device.js">','<script src="./nearby-favorites.js"></script><script src="./device.js">')
        return r.fulfill(content_type='text/html', body=html)
    if filename == 'device.js':
        return r.fulfill(content_type='application/javascript', body=script)
    if (root/filename).is_file() and filename.endswith(('.css','.js','.json')):
        return r.fulfill(path=root/filename)
    return r.abort()

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE','/usr/bin/chromium'))
    context = browser.new_context(viewport={'width':393,'height':852},service_workers='block')
    context.route('**/*',route)
    page = context.new_page()
    page.goto('https://fixture.invalid/fresh/')
    page.locator('#open').click()
    tile = page.locator('[data-nearby-category=webcams]')
    tile.click()
    card = page.locator('[data-nearby-result]').filter(has_text=name)
    card.locator('summary').first.click()
    def check_external(scope):
        button=scope.get_by_role('button',name='Skoða kyrrmynd')
        button.click()
        dialog=page.locator('.nearby-camera-dialog')
        img=dialog.get_by_role('img')
        expect(img).to_have_attribute('src',image)
        expect(img).to_have_js_property('naturalWidth',352)
        expect(page.get_by_role('link',name='Powered by TfL Open Data')).to_have_count(1)
        dialog.get_by_role('button',name='Stækka').click()
        page.set_viewport_size({'width':852,'height':393})
        expect(img).to_have_css('object-fit','contain')
        expect(dialog.get_by_role('link',name='Kyrrmynd hjá TfL ↗')).to_be_visible()
        dialog.get_by_role('button',name='Minnka').click()
        dialog.get_by_role('button',name='Loka spilara').click()
        expect(button).to_be_focused()
        expect(page.locator('.nearby-camera-dialog,iframe')).to_have_count(0)
        expect(page.get_by_role('link',name='Powered by TfL Open Data')).to_have_count(1)
        link=scope.get_by_role('link',name='Kyrrmynd hjá TfL ↗')
        expect(link).to_have_attribute('href',image)
        with context.expect_page() as opened:
            link.click()
        popup=opened.value
        popup.wait_for_url(image)
        popup.close()

    assert image not in external
    check_external(card)
    card.locator('.nearby-star').click()
    page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
    saved=page.locator('.nearby-saved')
    saved.locator('article summary').first.click()
    page.set_viewport_size({'width':852,'height':393})
    check_external(saved)
    assert image in external
    saved.get_by_role('button',name='Loka',exact=True).click()
    page.locator('.nearby-toolbar button').first.click()
    page.locator('.nearby-context select').first.select_option(value='rome')
    tile.click()
    for title in ['V1cam · opna hjá YouTube','V2cam · opna hjá YouTube','V2cam · myndir hjá USGS']:
        expect(page.get_by_role('link',name='Myndavélar á svæðinu · '+title+' ↗')).to_be_visible()
    expect(page.locator('iframe,.nearby-camera-dialog')).to_have_count(0)
    assert not any('usgs.gov' in u or 'youtu' in u for u in external)
    play=page.get_by_role('button',name='24 klst. tímaruna · V2cam')
    fail_image=True
    play.click()
    dialog=page.locator('.nearby-camera-dialog')
    expect(dialog.get_by_text('Myndin er ótiltæk.',exact=False)).to_be_visible()
    expect(dialog.get_by_role('link',name='Opna hjá USGS ↗')).to_have_attribute('href','https://www.usgs.gov/volcanoes/kilauea/v2cam-kilauea-volcano-hawaii-east-halemaumau-crater')
    page.keyboard.press('Escape')
    expect(play).to_be_focused()
    expect(page.locator('iframe,.nearby-camera-dialog')).to_have_count(0)
    fail_image=False
    play.click()
    dialog=page.locator('.nearby-camera-dialog')
    expect(dialog.get_by_role('img')).to_have_attribute('src',gif)
    expect(dialog.get_by_role('img')).to_have_js_property('naturalWidth',352)
    dialog.get_by_role('button',name='Um heimild · USGS').click()
    expect(page.get_by_text('Myndir frá Hawaiian Volcano Observatory (USGS). Public Domain.')).to_be_visible()
    page.get_by_role('dialog',name='Um heimild · USGS').get_by_role('button',name='Loka').click()
    dialog.get_by_role('button',name='Loka spilara').click()
    browser.close()
