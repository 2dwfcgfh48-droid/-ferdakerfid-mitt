import os
"""Open the webcam tile with the real Edge fixture response, offline."""
import json
import subprocess
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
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
    expect(page.get_by_role('button',name='Um heimild · Windy')).to_have_count(0)
    assert page.evaluate('sent.center')==[141.35,43.06]
    cards.first.locator('.nearby-star').click()
    expect(cards.first.locator('.nearby-star')).to_have_attribute('aria-pressed','true')
    saved=page.evaluate('saved')
    assert saved['snapshot']['source']=='https://www.windy.com/webcams/510051'
    assert saved['item_key']==cards.first.get_attribute('data-nearby-result')
    assert all(k not in saved['snapshot'] for k in ('dayPlayer','livePlayer','images'))
    page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
    expect(page.locator('dialog article > details > summary strong')).to_have_text('City panorama')
    expect(page.locator('dialog .nearby-windy-credit')).to_be_visible()
    expect(page.locator('.nearby-windy-credit:visible')).to_have_count(1)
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
    expect(page.locator('.nearby-windy-credit:visible')).to_have_count(1)
    expect(page.locator('.nearby-camera-footer').get_by_role('link',name='add a webcam')).to_be_visible()
    page.get_by_role('button',name='Loka spilara').click()
    expect(page.locator('.nearby-camera-dialog iframe')).to_have_count(0)
    expect(page.locator('#panel .nearby-windy-credit')).to_be_visible()
    # Exercise the historical source in a second isolated destination.
    script = script.replace("'Sapporo',43.06,141.35,'JP'", "'Los Cristianos',28.0504,-16.7168,'ES'")
    page.reload()
    page.locator('#open').click()
    page.locator('[data-nearby-category=webcams]').click()
    historic=page.locator('[data-nearby-result]').filter(has_text='Playa de Los Cristianos')
    historic.locator('summary').first.click()
    expect(historic.get_by_role('link',name='Opna hjá SkylineWebcams ↗')).to_have_attribute('href','https://www.skylinewebcams.com/en/webcam/espana/canarias/santa-cruz-de-tenerife/playa-los-cristianos.html')
    historic.locator('.nearby-star').click()
    expect(historic.locator('.nearby-star')).to_have_attribute('aria-pressed','true')
    osm=page.get_by_role('link',name='Leita að skráðum vélum í OSM ↗')
    assert 'overpass-turbo.eu/?Q=' in osm.get_attribute('href')
    info=page.locator('.nearby-result-bar .nearby-shared-credits > button')
    assert info.bounding_box()['width']==info.bounding_box()['height']==44
    icon=info.locator('span').bounding_box()
    assert icon['width']==icon['height']==22
    info.click()
    expect(page.locator('.nearby-source-dialog:visible')).to_contain_text('SkylineWebcams')
    page.keyboard.press('Escape')
    expect(info).to_be_focused()
    from datetime import date
    today=date.today().isoformat()
    station=dict(id='synthetic-station',kind='webcam',provider='digitraffic',name='Prófstöð',country='FI',
                 latitude=60.17,longitude=24.94,validUntil=today,source='https://tie.digitraffic.fi/api/weathercam/v1/stations/C01674',
                 still='https://weathercam.digitraffic.fi/C0167400.jpg')
    script=(here/'device.js').read_text().replace("'Napólí',40.8518,14.2681,'IT'", "'Helsinki',60.17,24.94,'FI'").replace(
        'showPoints:updateMap,','store:{list:async()=>window.saved?[window.saved]:[],set:async(t,row,remove)=>{window.saved=remove?null:row}},requestSupplement:async()=>Response.json('+json.dumps(dict(version=1,reviewedOn=today,items=[station],feeds={'digitraffic':'ok'}))+'),showPoints:updateMap,')
    page.route(station['still'],lambda route:route.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360"/>'))
    page.reload()
    page.locator('#open').click()
    page.locator('[data-nearby-category=webcams]').click()
    cards.first.locator('summary').first.click()
    cards.first.get_by_role('button',name='Skoða kyrrmynd').click()
    dialog=page.locator('.nearby-camera-dialog')
    img=dialog.get_by_role('img')
    expect(img).to_be_visible()
    dialog.get_by_role('button',name='Stækka').click()
    page.set_viewport_size({'width':852,'height':393})
    assert img.evaluate("el=>el.naturalWidth===640 && getComputedStyle(el).objectFit==='contain'")
    expect(page.locator('.nearby-provider-credit:visible')).to_have_count(1)
    expect(dialog.get_by_role('link',name='CC BY 4.0',exact=True)).to_be_visible()
    expect(dialog.get_by_role('button',name='Um heimild · Fintraffic / Digitraffic')).to_have_count(0)
    expect(img).to_be_visible()
    dialog.get_by_role('button',name='Minnka').click()
    dialog.get_by_role('button',name='Loka spilara').click()
    expect(img).to_have_count(0)
    cards.first.locator('.nearby-star').click()
    page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
    saved_card=page.locator('.nearby-saved article').first
    saved_card.locator('summary').first.click()
    saved_card.get_by_role('button',name='Skoða kyrrmynd').click()
    expect(img).to_be_visible()
    dialog.get_by_role('button',name='Loka spilara').click()
    expect(saved_card.get_by_role('button',name='Skoða kyrrmynd')).to_be_focused()
    for name,lat,lon,country,domain in [
        ('Trieste',45.6495,13.7768,'IT','skylinewebcams.com'),
        ('Búdapest',47.4979,19.0402,'HU','earthcam.com'),
        ('Kīlauea',19.421,-155.287,'US','usgs.gov')]:
        src=(here/'device.js').read_text()
        script=src.replace("'Napólí',40.8518,14.2681,'IT'",repr(name)+','+str(lat)+','+str(lon)+','+repr(country)).replace(
            'showPoints:updateMap,','store:{list:async()=>window.saved?[window.saved]:[],set:async(t,r,remove)=>{window.saved=remove?null:r}},requestSupplement:async()=>Response.json('+json.dumps(dict(version=1,reviewedOn=today,items=[],feeds={'windy':'empty'}))+'),showPoints:updateMap,')
        page.reload()
        page.locator('#open').click()
        page.locator('[data-nearby-category=webcams]').click()
        area=page.locator('#panel .nearby-area-camera').filter(has_text=name)
        expect(area.get_by_role('link')).to_have_count(0)
        area.locator('summary').first.click()
        area.get_by_role('button',name='Sýna svæði á korti').click()
        expect(page.locator('#points')).to_have_text(f'Svæði: {lon},{lat}')
        nav=area.get_by_role('link',name='Leiðsögn að',exact=False)
        target={'Trieste':'Piazza Unità d’Italia, Trieste, Italy','Búdapest':'Budapest, Hungary',
                'Kīlauea':'Hawaiʻi Volcanoes National Park, Island of Hawaiʻi, USA'}[name]
        assert parse_qs(urlsplit(nav.get_attribute('href')).query)['destination']==[target]
        controls=area.locator('.nearby-actions > *').all_text_contents()
        area.get_by_text('Fleiri valkostir').click()
        link=area.locator('.nearby-camera-options a').first
        expect(page.get_by_text('Myndavélar eru í boði undir svæðistengingum.')).to_be_visible()
        expect(link).to_be_visible()
        assert urlsplit(link.get_attribute('href')).hostname=='www.'+domain
        expect(cards).to_have_count(0)
        star=area.locator('.nearby-star')
        expect(star).to_have_text('☆')
        star.click()
        expect(star).to_have_text('★')
        page.get_by_role('button',name='⭐ Geymt til seinna (1)').last.click()
        saved=page.locator('.nearby-saved')
        saved.locator('article summary').first.click()
        assert saved.locator('.nearby-actions > *').all_text_contents()==controls
        saved.get_by_text('Fleiri valkostir',exact=True).click()
        expect(saved.locator('.nearby-camera-options a').first).to_have_attribute('href',link.get_attribute('href'))
        expect(saved.get_by_role('link',name='Leiðsögn að',exact=False)).to_have_attribute('href',nav.get_attribute('href'))
        expect(saved.get_by_role('button',name='Sýna á korti')).to_have_count(0)
        saved.get_by_role('button',name='Sýna svæði á korti').click()
        expect(saved).to_be_hidden()
        star.click()
        expect(star).to_have_text('☆')
        expect(page.get_by_role('button',name='⭐ Geymt til seinna (0)')).to_have_count(2)
    browser.close()
print('PASS: Windy Edge fixtures and 393px discovery tile')
