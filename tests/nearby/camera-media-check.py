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
media={image,'https://volcanoes.usgs.gov/cams/V2cam/images/M.jpg','https://volcanoes.usgs.gov/cams/V2cam/images/V2cam.gif'}
# Forward only the oEmbed check past the isolated fixture fetch shim.
script=script.replace('const args = url.searchParams;', "if(url.origin==='https://www.youtube.com' && url.pathname==='/oembed')return wikiFetch(url,options);const args=url.searchParams;")
external = []


def route(r):
    url = urlsplit(r.request.url)
    if url.hostname != 'localhost':
        external.append(r.request.url)
        if url.hostname.endswith(('.ytimg.com','.googleapis.com','.youtube.com','.gstatic.com','.youtube-nocookie.com')): return r.continue_()
        if r.request.url in media or url.hostname in ('www.youtube.com','www.youtube-nocookie.com','i.ytimg.com','jnn-pa.googleapis.com') or url.hostname.endswith('.googlevideo.com'):
            return r.continue_()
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
    page.goto('http://localhost/fresh/')
    page.locator('#open').click()
    tile = page.locator('[data-nearby-category=webcams]')
    tile.click()
    card = page.locator('[data-nearby-result]').filter(has_text=name)
    card.locator('summary').first.click()

    failures=[]
    dialog=page.locator('.nearby-camera-dialog')
    def check(label, button, url=None):
        try:
            button.click(timeout=4000)
            if url:
                img=dialog.get_by_role('img')
                expect(img).to_have_attribute('src',url)
                expect(img).to_have_js_property('complete',True,timeout=40000)
                dims=img.evaluate('el=>[el.naturalWidth,el.naturalHeight]')
                assert min(dims)>0, dims
                print(label,'decoded',dims,flush=True)
            else:
                page.wait_for_timeout(2500)
                print('YT stage',dialog.locator('.nearby-camera-stage').inner_text()[:300],flush=True)
                for f in page.frames:
                    if 'youtube-nocookie.com/' in f.url:
                        print('YT player message',f.locator('body').inner_text(timeout=4000)[:300],flush=True)
                player=dialog.frame_locator('iframe')
                video=player.locator('video').first
                player.locator('.ytp-large-play-button').click(timeout=10000)
                video.evaluate('el=>el.muted=true')
                expect(video).to_have_js_property('paused',False,timeout=8000)
                start=video.evaluate('el=>el.currentTime')
                page.wait_for_timeout(1500)
                assert video.evaluate('el=>el.currentTime')>start
            dialog.get_by_role('button',name='Stækka').click()
            page.set_viewport_size({'width':852,'height':393})
            if url:
                assert img.evaluate("el=>getComputedStyle(el).objectFit==='contain' && el.naturalWidth>0")
            dialog.get_by_role('button',name='Minnka').click()
            print('PASS',label,flush=True)
        except Exception as error:
            failures.append(label);print('UNVERIFIED',label,str(error).splitlines()[0],flush=True)
        finally:
            if dialog.count():
                dialog.get_by_role('button',name='Loka spilara').click()
                expect(button).to_be_focused()
            page.set_viewport_size({'width':393,'height':852})
    page.on('response',lambda r: print('MEDIA HTTP',r.status,r.url,flush=True) if r.url in media or '/oembed?' in r.url or '/embed/' in r.url else None)
    if not os.getenv('CHECK_REMAINING'): check('TfL',card.get_by_role('button',name='Skoða kyrrmynd'),image)
    page.locator('.nearby-toolbar button').first.click()
    page.locator('.nearby-context select').first.select_option(value='rome')
    tile.click()
    for label,file in [('Skoða kyrrmynd','M.jpg'),('24 klst. tímaruna','V2cam.gif')]:
        if file.endswith('.gif') and os.getenv('CHECK_REMAINING'): continue
        check(file,page.get_by_role('button',name=label+' · V2cam'), 'https://volcanoes.usgs.gov/cams/V2cam/images/'+file)
    check('YouTube',page.get_by_role('button',name='YouTube-spilari · V1cam'))
    browser.close()
    if failures:
        raise SystemExit('Unverified: '+', '.join(failures))
