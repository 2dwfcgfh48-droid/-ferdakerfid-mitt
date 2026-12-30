"""Replay the two supplied public Edge records through the app with an in-memory trip."""
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect
from discovery_fixture import discovery_app

here=Path(__file__).resolve().parent
captures=[json.loads(line) for line in (here/'saved-trail-edge.jsonl').read_text().splitlines()]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for (city,lat,lon),data in zip([('Brest',48.39,-4.49),('Luzern',47.05,8.31)],captures,strict=True):
        row=data['items'][0]
        place={'category':'sights','item_key':'fixture-place','snapshot':{'name':'Prufustaður','latitude':lat,'longitude':lon}}
        rows=[place]
        app=discovery_app(city,lat,lon,row['country']).replace("from:()=>({select()", "from:table=>({upsert:row=>saveRow(table,row),select()").replace('range:async()=>({data:[]})','range:async()=>({data:await loadRows()})')
        def save(table,record):
            assert table=='nearby_favorites' and record['snapshot']['referenceOnly'] is True
            rows.append(record)
            return {'error':None}
        page=browser.new_page(viewport={'width':393,'height':852},service_workers='block')
        page.clock.set_fixed_time(datetime(2026,12,13,12,tzinfo=timezone.utc))
        page.expose_function('saveRow',save)
        page.expose_function('loadRows',lambda:rows)
        def route(req):
            url=urlsplit(req.request.url)
            if url.hostname!='fixture.invalid':return req.abort()
            if url.path=='/':return req.fulfill(content_type='text/html',body=app)
            if url.path=='/functions/v1/nearby-supplement':
                assert req.request.post_data_json['category']=='outdoors'
                return req.fulfill(json=data)
            if url.path.endswith('.json'):return req.fulfill(json={'version':1,'reviewedOn':data['reviewedOn'],'items':[]})
            path=here.parents[1]/url.path.lstrip('/')
            if path.parent==here.parents[1] and path.suffix in ('.js','.css') and path.is_file():return req.fulfill(path=path)
            return req.abort()
        page.route('**/*',route)
        page.goto('https://fixture.invalid/')
        page.locator('#nearbyOpenBtn').click()
        page.locator('[data-nearby-category=outdoors]').click()
        card=page.locator('[data-nearby-result]')
        expect(card).to_have_count(1)
        card.locator('summary').click()
        expect(card).to_contain_text('Kortapunktur er tilvísun')
        panel=page.locator('.nearby-result-bar .nearby-shared-credits')
        panel.locator(':scope > button').click()
        expect(panel.locator('a[href="'+row['source']+'"]').first).to_be_visible()
        panel.locator('dialog button').click()
        point=[row['longitude'],row['latitude']]
        def check_map():
            marker=page.locator('#map .nearby-pin')
            expect(marker).to_have_count(1)
            assert page.evaluate('focusPoint')==json.loads(marker.get_attribute('data-position'))==point
        card.get_by_role('button',name='Sýna á korti').click()
        check_map()
        card.locator('.nearby-star').click()
        expect(page.locator('#nearbyOpenBtn + button')).to_contain_text('(2)')
        page.reload()
        page.locator('#nearbyOpenBtn + button').click()
        dialog=page.locator('dialog.nearby-saved')
        ordinary=dialog.locator('article').filter(has_text='Prufustaður')
        ordinary.locator('summary').click()
        expect(ordinary.get_by_role('button',name='Sýna á korti',exact=True)).to_be_visible()
        expect(ordinary.get_by_role('link',name='Leiðsögn í Google Maps ↗')).to_be_visible()
        trail=dialog.locator('article').filter(has_text=row['name'])
        trail.locator('summary').click()
        panel=dialog.locator('.nearby-shared-credits')
        panel.locator(':scope > button').click()
        expect(panel.locator('a[href="'+row['source']+'"]').first).to_be_visible()
        panel.locator('dialog button').click()
        expect(trail).to_contain_text('Punkturinn er hvorki staðfestur upphafsstaður né leiðarlína.')
        expect(trail.get_by_role('link',name='Leiðsögn',exact=False)).to_have_count(0)
        trail.get_by_role('button',name='Sýna tilvísunarpunkt á korti',exact=True).click()
        expect(dialog).not_to_be_visible()
        check_map()
        print('PASS',row['name'],point)
        page.close()
    browser.close()
