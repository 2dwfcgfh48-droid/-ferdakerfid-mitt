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
script = script.replace("'Kaupmannahöfn',55.6761,12.5683,'DK'","'Pfälzerhütte',47.072833,9.602583,'LI'")
requests = []
def route(r):
    url = urlsplit(r.request.url)
    if r.request.url == 'https://www.foto-webcam.eu/webcam/pfaelzerhuette/?frame=1':
        return r.fulfill(content_type='text/html',body='<p>Einangruð prófmynd</p>')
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
        expect(dialog.get_by_role('link',name='Forskoðun — opna lifandi mynd hjá Skyline ↗',exact=True)).to_have_attribute('href',source)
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
        dialog.get_by_role('button',name='Loka forskoðun').click()
        expect(button).to_be_focused()
        def sizes(scope):
            return scope.locator('.nearby-actions .btn:visible,.nearby-camera-info:visible').evaluate_all(
                "els=>els.map(el=>[el.innerText,Math.round(el.getBoundingClientRect().width),Math.round(el.getBoundingClientRect().height)])")
        if number == 422: card.get_by_text('Fleiri valkostir',exact=True).click()
        by_width={}
        for width,height in [(393,852),(852,393)]:
            page.set_viewport_size({'width':width,'height':height})
            by_width[width]=sizes(card)
        card.locator('.nearby-star').click()
        page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
        saved=page.locator('.nearby-saved article')
        saved.locator('summary').first.click()
        expect(saved.get_by_role('button',name='Skoða forskoðunarmynd')).to_be_visible()
        assert saved.locator('.nearby-actions > *').all_text_contents()==card.locator('.nearby-actions > *').all_text_contents()
        for width,height in [(393,852),(852,393)]:
            page.set_viewport_size({'width':width,'height':height})
            actual=sizes(saved)
            assert actual==by_width[width],(width,actual,by_width[width])
            assert all(h>=44 for _,w,h in actual)
        if not live:
            saved.get_by_role('button',name='Skoða forskoðunarmynd').click()
            expect(img).to_have_attribute('src',url)
            img.dispatch_event('error')
            expect(dialog.get_by_role('link',name='Forskoðun — opna lifandi mynd hjá Skyline ↗',exact=True)).to_have_attribute('href',source)
            dialog.get_by_role('button',name='Loka forskoðun').click()
        saved.locator('.nearby-star').click()
        page.locator('.nearby-saved').get_by_role('button',name='Loka',exact=True).click()
        page.locator('.nearby-toolbar button').first.click()
        page.set_viewport_size({'width':393,'height':852})
    page.locator('.nearby-context select').first.select_option(value='copenhagen')
    page.locator('[data-nearby-category=webcams]').click()
    card = page.locator('#panel article').filter(has_text='Pfälzerhütte · Foto-Webcam')
    card.locator('summary').first.click()
    card.locator('.nearby-star').click()
    page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
    saved = page.locator('.nearby-saved article')
    saved.locator('summary').first.click()
    for scope in [saved,card]:
        expect(scope.get_by_role('button',name='Sýna svæði á korti')).to_have_count(1)
        expect(scope.get_by_role('link',name='Leiðsögn að Pfälzerhütte ↗')).to_have_attribute('href',re.compile('destination=Pf'))
        expect(scope.get_by_role('link',name='Staðarskráning')).to_have_attribute('href','https://www.openstreetmap.org/node/9569387984')
        expect(scope.get_by_role('link',name='© OpenStreetMap contributors')).to_have_count(1)
    trigger = saved.get_by_role('button',name='Skoða mynd úr vél')
    trigger.click()
    frame = dialog.locator('iframe')
    expect(frame).to_have_attribute('src','https://www.foto-webcam.eu/webcam/pfaelzerhuette/?frame=1')
    dialog.get_by_role('button',name='Stækka').click()
    for width,height in [(393,852),(852,393)]:
        page.set_viewport_size({'width':width,'height':height})
        box=frame.bounding_box()
        assert box['width']>250 and abs(box['height']-box['width']*9/16-145)<2,box
        expect(dialog.get_by_role('link',name='Opna hjá Foto-Webcam ↗')).to_be_in_viewport()
        expect(dialog.get_by_role('button',name='Loka spilara')).to_be_in_viewport()
    dialog.get_by_role('button',name='Minnka').click()
    dialog.get_by_role('button',name='Loka spilara').click()
    expect(trigger).to_be_focused()
    saved.get_by_text('Fleiri valkostir',exact=True).click()
    expect(saved.get_by_role('link',name='Opna hjá Foto-Webcam ↗')).to_have_attribute('href','https://www.foto-webcam.eu/webcam/pfaelzerhuette/')
    browser.close()
