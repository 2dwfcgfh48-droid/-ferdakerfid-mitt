"""Open the three reviewed Skyline stills in Discovery and Favorites; offline by default."""
import os
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

live = sys.argv[1:] == ['--public-images']
here = Path(__file__).resolve().parent
root = here.parents[1]
images = {f'https://embed.skylinewebcams.com/img/{n}.jpg' for n in (340,383,422)}
store = 'store:{list:async()=>window.saved?[window.saved]:[],set:async(t,r,remove)=>{window.saved=remove?null:r}},'
styles = ''.join(re.findall(r'<style>.*?</style>',(root/'index.html').read_text().split('</head>')[0],re.S))
script = (here/'device.js').read_text().replace('showPoints:updateMap,',store+'showPoints:updateMap,')
script = script.replace("'Garda',45.577,10.707,'IT'","'Trieste',45.6495,13.7768,'IT'")
requests = []
def route(r):
    url = urlsplit(r.request.url)
    if r.request.url in images:
        requests.append(r.request.url)
        if live:
            return r.continue_()
        return r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360"/>')
    if url.hostname != 'localhost': return r.abort()
    name = url.path.rsplit('/',1)[-1]
    if not name:
        html = (here/'device.html').read_text().replace('<link rel=',styles+'<link rel=',1).replace('<script src="./device.js">','<script src="./nearby-favorites.js"></script><script src="./device.js">')
        return r.fulfill(content_type='text/html',body=html)
    if name == 'device.js': return r.fulfill(content_type='text/javascript',body=script)
    if (root/name).is_file() and name.endswith(('.js','.css','.json')): return r.fulfill(path=root/name)
    return r.abort()

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or shutil.which('chromium') or shutil.which('google-chrome'))
    page = browser.new_page(viewport={'width':393,'height':852})
    page.route('**/*',route)
    page.goto('http://localhost/fresh/')
    page.locator('#open').click()
    for stop,title,number in [('tenerife','Playa de Los Cristianos',340),('tenerife','Playa de Fañabé',383),('garda','Trieste · Piazza Unità',422)]:
        page.locator('.nearby-context select').first.select_option(value=stop)
        page.locator('[data-nearby-category=webcams]').click()
        card = page.locator('#panel article').filter(has_text=title)
        card.locator('summary').first.click()
        button = card.get_by_role('button',name='Skoða forskoðunarmynd')
        url = f'https://embed.skylinewebcams.com/img/{number}.jpg'
        assert url not in requests
        if number == 422: card.get_by_text('Fleiri valkostir',exact=True).click()
        source = card.get_by_role('link',name='Opna hjá SkylineWebcams ↗').get_attribute('href')
        button.click()
        dialog = page.locator('.nearby-camera-dialog')
        img = dialog.locator('a img')
        expect(img).to_have_attribute('src',url)
        expect(img.locator('..')).to_have_attribute('href',source)
        expect(img.locator('..')).to_have_attribute('target','_blank')
        expect(img).to_have_js_property('complete',True,timeout=20000)
        assert img.evaluate('i=>i.naturalWidth>0 && i.naturalHeight>0')
        print(title,img.evaluate('i=>[i.naturalWidth,i.naturalHeight]'),flush=True)
        dialog.get_by_role('button',name='Stækka').click()
        page.set_viewport_size({'width':852,'height':393})
        expect(img).to_have_css('object-fit','contain')
        dialog.get_by_role('button',name='Minnka').click()
        dialog.get_by_role('button',name='Loka spilara').click()
        expect(button).to_be_focused()
        card.locator('.nearby-star').click()
        page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
        saved=page.locator('.nearby-saved article')
        saved.locator('summary').first.click()
        expect(saved.get_by_role('button',name='Skoða forskoðunarmynd')).to_be_visible()
        assert saved.locator('.nearby-actions > *').all_text_contents()==card.locator('.nearby-actions > *').all_text_contents()
        if not live:
            saved.get_by_role('button',name='Skoða forskoðunarmynd').click()
            expect(img).to_have_attribute('src',url)
            dialog.get_by_role('button',name='Loka spilara').click()
        saved.locator('.nearby-star').click()
        page.locator('.nearby-saved').get_by_role('button',name='Loka',exact=True).click()
        page.locator('.nearby-toolbar button').first.click()
        page.set_viewport_size({'width':393,'height':852})
    browser.close()
