"""Offline by default. --live-image permits exactly one request for Dot's station JPEG."""
import argparse
import json
import os
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--live-image', action='store_true')
live = parser.parse_args().live_image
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
requests = []
external = []
fail_image = False

def route(r):
    url = urlsplit(r.request.url)
    if r.request.url == image:
        requests.append(image)
        if live:
            assert len(requests) == 1
            return r.continue_()
        if fail_image:
            return r.fulfill(status=503, body='')
        return r.fulfill(content_type='image/svg+xml', body='<svg xmlns="http://www.w3.org/2000/svg" width="352" height="288"/>')
    if url.hostname != 'fixture.invalid':
        external.append(r.request.url)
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
    proxy = os.environ.get('HTTPS_PROXY') if live else None
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE','/usr/bin/chromium'),
                                 proxy={'server':proxy} if proxy else None)
    page = browser.new_page(viewport={'width':393,'height':852})
    page.route('**/*', route)
    page.on('response', lambda r: print('Image HTTP',r.status,r.headers.get('content-type')) if r.url==image else None)
    page.on('requestfailed', lambda r: print('JPEG request:',r.failure) if r.url==image else None)
    page.goto('https://fixture.invalid/fresh/')
    page.locator('#open').click()
    tile = page.locator('[data-nearby-category=webcams]')
    tile.click()
    card = page.locator('[data-nearby-result]').filter(has_text=name)
    card.locator('summary').first.click()
    assert not requests
    play = card.get_by_role('button',name='Skoða kyrrmynd')
    play.click()
    dialog = page.locator('.nearby-camera-dialog')
    img = dialog.get_by_role('img')
    expect(img).to_have_js_property('naturalWidth',352,timeout=15000)
    expect(img).to_have_js_property('naturalHeight',288)
    print('Decoded 352 × 288:', 'provider JPEG' if live else 'isolated fixture')
    for width,height in [(393,852),(852,393)]:
        page.set_viewport_size({'width':width,'height':height})
        dialog.get_by_role('button',name='Stækka').click()
        expect(page.get_by_role('link',name='Powered by TfL Open Data')).to_have_count(1)
        assert img.evaluate("el=>getComputedStyle(el).objectFit==='contain'")
        page.set_viewport_size({'width':height,'height':width})
        dialog.get_by_role('button',name='Loka spilara').click(trial=True)
        dialog.get_by_role('button',name='Minnka').click()
    dialog.get_by_role('button',name='Loka spilara').click()
    expect(play).to_be_focused()
    assert len(requests)==1
    if not live:
        card.locator('.nearby-star').click()
        page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
        saved=page.locator('.nearby-saved')
        saved.locator('article summary').first.click()
        saved.get_by_role('button',name='Skoða kyrrmynd').click()
        expect(img).to_have_js_property('naturalWidth',352)
        dialog.get_by_role('button',name='Loka spilara').click()
        saved.get_by_role('button',name='Loka',exact=True).click()
        fail_image=True
        page.reload()
        page.locator('#open').click()
        tile.click()
        card.locator('summary').first.click()
        play.click()
        dialog.get_by_role('button',name='Stækka').click()
        fallback=dialog.get_by_role('link',name='Opna kyrrmynd hjá veitu ↗')
        expect(fallback).to_be_visible()
        expect(fallback).to_have_attribute('href',image)
        dialog.get_by_role('button',name='Loka spilara').click()
        page.locator('.nearby-toolbar button').first.click()
        page.locator('.nearby-context select').first.select_option(value='rome')
        tile.click()
        for title in ['V1cam · opna hjá YouTube','V2cam · opna hjá YouTube','V2cam · myndir hjá USGS']:
            expect(page.get_by_role('link',name='Myndavélar á svæðinu · '+title+' ↗')).to_be_visible()
        expect(page.locator('iframe,.nearby-camera-dialog')).to_have_count(0)
        assert not any('usgs.gov' in u or 'youtu' in u for u in external)
    browser.close()
