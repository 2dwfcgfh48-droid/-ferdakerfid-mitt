"""Test camera dialogs, attribution and external links; all requests are intercepted locally."""
import json
import os
import re
import sys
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
    "'Róm',41.9028,12.4964,'IT'", "'Kīlauea Overlook',19.423602,-155.284341,'US'").replace(
    "'Garda',45.577,10.707,'IT'", "'Kīlauea, Kauaʻi',22.21,-159.41,'US'").replace(
    'showPoints:updateMap,', '''store:{
        list:async()=>JSON.parse(sessionStorage.getItem("rows")||"[]"),
        set:async(t,row,remove)=>{
            const rows=JSON.parse(sessionStorage.getItem("rows")||"[]");
            await new Promise(resolve=>setTimeout(resolve,30));
            const index=rows.findIndex(r=>r.category===row.category && r.item_key===row.item_key);
            if(remove)rows.splice(index,1);else rows.push(row);
            sessionStorage.setItem("rows",JSON.stringify(rows));
        }},'''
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
            w,h=(352,288) if r.request.url==image else (1920,1080)
            return r.fulfill(content_type='image/svg+xml',body=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"/>')
        return r.abort()
    filename = url.path.split('/')[-1]
    if not filename:
        html = (here/'device.html').read_text().replace('<script src="./device.js">','<script src="./nearby-favorites.js"></script><script src="./device.js">')
        app_head=(root/'index.html').read_text().split('</head>',1)[0]
        styles=''.join(re.findall(r'<style>.*?</style>',app_head,re.S))
        return r.fulfill(content_type='text/html', body=html.replace('<link rel=',styles+'<link rel=',1))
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
        original=img.element_handle()
        for expanded in (False,True):
            if expanded:
                dialog.get_by_role('button',name='Stækka').click()
            for width,height in ((393,852),(852,393),(568,320),(320,568)):
                page.set_viewport_size({'width':width,'height':height})
                expect(img).to_have_css('object-fit','contain')
                box=img.bounding_box()
                factor=min(box['width']/352,box['height']/288)
                print(width,height,expanded,'TfL',round(352*factor),round(288*factor))
                if width>height:
                    assert 288*factor>=height-(12 if expanded else 44)
                else:
                    assert 352*factor>=width-(10 if expanded else 54)
                assert original.evaluate('el=>el.isConnected')
                footer=dialog.locator('.nearby-camera-footer')
                assert footer.evaluate('el=>el.scrollHeight<=el.clientHeight+1 && el.scrollWidth<=el.clientWidth+1')
                for control in dialog.locator('button,a').all():
                    control.click(trial=True)
                    rect=control.bounding_box()
                    assert 0<=rect['y'] and rect['y']+rect['height']<=height+1
                assert page.get_by_role('link',name='Powered by TfL Open Data').count()==1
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
    # Run the USGS workflow independently of the TfL image size matrix.
    usgs_only=sys.argv[1:]==['--usgs']
    if not usgs_only:
        check_external(card)
    card.locator('.nearby-star').click()
    page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
    saved=page.locator('.nearby-saved')
    saved.locator('article summary').first.click()
    page.set_viewport_size({'width':852,'height':393})
    if not usgs_only:
        check_external(saved)
        assert image in external
    saved.get_by_role('button',name='Loka',exact=True).click()
    page.locator('.nearby-toolbar button').first.click()
    page.locator('.nearby-context select').first.select_option(value='garda')
    tile.click()
    expect(page.get_by_role('button',name='24 klst. tímaruna')).to_have_count(0)
    page.locator('.nearby-toolbar button').first.click()
    page.locator('.nearby-context select').first.select_option(value='rome')
    tile.click()
    area=page.locator('#panel article').filter(has_text='Kīlauea · V2cam')
    area.locator('summary').first.click()
    expect(area.get_by_role('button',name='24 klst. tímaruna')).to_be_visible()
    expect(area.get_by_role('link')).to_have_count(1)
    expect(page.get_by_text('Myndavélar eru í boði undir svæðistengingum.')).to_be_visible()
    area.get_by_text('Fleiri valkostir').click()
    for title in ['V1cam · opna hjá YouTube','V2cam · opna hjá YouTube','V2cam · myndir hjá USGS']:
        expect(area.get_by_role('link',name=title+' ↗')).to_be_visible()
    expect(page.locator('iframe,.nearby-camera-dialog')).to_have_count(0)
    assert not any('usgs.gov' in u or 'youtu' in u for u in external)
    play=page.get_by_role('button',name='24 klst. tímaruna')
    fail_image=True
    play.click()
    dialog=page.locator('.nearby-camera-dialog')
    expect(dialog.get_by_text('Myndin er ótiltæk.',exact=False)).to_be_visible()
    dialog.get_by_text('Fleiri valkostir',exact=True).click()
    expect(dialog.get_by_role('link',name='V2cam · myndir hjá USGS ↗')).to_have_attribute('href','https://www.usgs.gov/volcanoes/kilauea/v2cam-kilauea-volcano-hawaii-east-halemaumau-crater')
    page.keyboard.press('Escape')
    expect(play).to_be_focused()
    expect(page.locator('iframe,.nearby-camera-dialog')).to_have_count(0)
    fail_image=False
    play.click()
    dialog=page.locator('.nearby-camera-dialog')
    expect(dialog.get_by_role('img')).to_have_attribute('src',gif)
    expect(dialog.get_by_role('img')).to_have_js_property('naturalWidth',1920)
    dialog.get_by_role('button',name='Stækka').click()
    page.set_viewport_size({'width':852,'height':393})
    dialog.get_by_role('button',name='Minnka').click()
    dialog.get_by_role('button',name='Loka spilara').click()
    page.locator('.nearby-result-bar .nearby-shared-credits > button').click()
    expect(page.get_by_text('Myndir frá Hawaiian Volcano Observatory (USGS). Public Domain.')).to_be_visible()
    page.keyboard.press('Escape')
    previous=page.evaluate('JSON.parse(sessionStorage.rows)')
    star=area.locator('.nearby-star')
    expect(star).to_have_text('☆')
    star.evaluate('el=>{el.click();el.click()}')
    expect(star).to_have_text('★')
    expect(star).to_have_css('color','rgb(255, 220, 66)')
    expect(page.get_by_role('button',name='⭐ Geymt til seinna (2)')).to_have_count(2)
    page.wait_for_function('JSON.parse(sessionStorage.rows).length===2')
    row=page.evaluate('JSON.parse(sessionStorage.rows)[1]')
    assert row['item_key']=='area:kilauea-v2cam'
    assert not {'latitude','longitude','still','timelapse'} & row['snapshot'].keys()
    page.reload()
    page.locator('#open').click()
    page.locator('.nearby-context select').first.select_option(value='rome')
    tile.click()
    expect(star).to_have_attribute('aria-pressed','true')
    page.get_by_role('button',name='⭐ Geymt til seinna (2)').first.click()
    saved_area=saved.locator('article').filter(has_text='Kīlauea · V2cam')
    saved_area.locator('summary').first.click()
    expect(saved_area.get_by_text('Sýna á korti')).to_have_count(0)
    expect(saved_area.get_by_role('link',name='Leiðsögn að Hawaiʻi Volcanoes National Park ↗')).to_be_visible()
    saved_area.get_by_text('Fleiri valkostir',exact=True).click()
    expect(saved_area.get_by_role('link',name='V2cam · myndir hjá USGS ↗')).to_be_visible()
    saved.locator('.nearby-shared-credits > button').click()
    expect(saved.locator('.nearby-source-dialog')).to_contain_text('USGS')
    page.keyboard.press('Escape')
    saved_area.get_by_role('button',name='24 klst. tímaruna').click()
    expect(dialog.get_by_role('img')).to_have_attribute('src',gif)
    dialog.get_by_role('button',name='Loka spilara').click()
    saved_area.locator('.nearby-star').click()
    expect(saved_area).to_have_count(0)
    saved.get_by_role('button',name='Loka',exact=True).click()
    expect(star).to_have_text('☆')
    expect(page.get_by_role('button',name='⭐ Geymt til seinna (1)')).to_have_count(2)
    page.wait_for_function('JSON.parse(sessionStorage.rows).length===1')
    assert page.evaluate('JSON.parse(sessionStorage.rows)')==previous
    browser.close()
