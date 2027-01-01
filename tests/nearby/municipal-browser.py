"""Exercise the discovery tile through its regular supplement handler, with an in-memory trip."""
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import subprocess
import sys
from datetime import date, timedelta
from playwright.sync_api import sync_playwright, expect

here = Path(__file__).resolve().parent
trip = '00000000-0000-4000-8000-000000000001'
first, last = '2026-12-13', '2026-12-20'
calendar=sys.argv[1:2]==['--calendar']
replay='--replay' in sys.argv or (calendar and len(sys.argv)==5)
sample='--sample' in sys.argv or replay or calendar
live = sample or sys.argv[1:2] in (['--live'], ['--live-paris'])
cases = [('Paris','saturated'),('Paris','fixture'),('Bruxelles','fixture'),('Paris','empty'),('Paris','error')]
if live:
    first, last = date.today().isoformat(), (date.today()+timedelta(days=7)).isoformat()
    cases = [('Paris','live'),('Bruxelles','live'),('Helsinki','live'),('Toulouse','live')]
    if sample:
        cases=[('Paris','live'),('Helsinki','live')]
        if '--markets' in sys.argv:cases=[('Bruxelles','live')]
    if sys.argv[1]=='--live-paris':
        cases=[('Paris','live')]
        if len(sys.argv)==4:
            first,last=sys.argv[2:4]
outdoors=sys.argv[1:] in (['--outdoors'],['--live-outdoors'])
if outdoors:
    live=sys.argv[1:] == ['--live-outdoors']
    cases=[(city,'live' if live else 'fixture') for city in ('Brest','Luzern')]
def outdoor_app(city):
    """Use the real index entry point and marker callback with a recording MapLibre adapter."""
    lat,lon,country=(48.39,-4.49,'FR') if city=='Brest' else (47.05,8.31,'CH')
    src=(here.parents[1]/'index.html').read_text()
    src=re.sub(r'^import .*?;\n|^const SUPABASE_.*?;\n','',src,flags=re.M)
    src=src.replace('const supabase=createClient(SUPABASE_URL,SUPABASE_KEY);', """
const SUPABASE_URL=location.origin,SUPABASE_KEY='fixture';
const supabase={auth:{getSession:async()=>({data:{session:{access_token:'fixture'}}})},
 from:()=>({select(){return this},eq(){return this},order(){return this},range:async()=>({data:[]})})};
""")
    stop=dict(id='dest',name=city,latitude=lat,longitude=lon,country_code=country)
    return src.replace('\ninit();', """
window.maplibregl={Marker:class{
 constructor({element}){this.el=element}
 setLngLat(point){this.el.dataset.position=JSON.stringify(point);return this}
 addTo(){document.getElementById('map').append(this.el);return this}
 remove(){this.el.remove()}
}};
state.map={easeTo:opts=>window.focusPoint=opts.center};
state.user={id:'test'};state.trip={id:'"""+trip+"""'};state.stops=["""+json.dumps(stop)+"""];
nearbyDiscovery.contextChanged();
for(let e=$('nearbyOpenBtn');e;e=e.parentElement){e.classList.remove('hidden');e.style.display='block'}
""")

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for city, mode in cases:
        if calendar:
            first=last=date.fromisoformat(sys.argv[2]).isoformat()
            mode='replay' if replay else 'calendar'
        elif replay:
            mode='replay'
            first,last=('2026-12-29','2027-01-05') if city=='Paris' else ('2027-02-01','2027-02-07')
        page = browser.new_page(viewport={'width':393,'height':852})
        if (calendar or replay or not live) and not outdoors:
            page.clock.set_fixed_time(first+'T12:00:00Z')
        loc = {'Paris':"'Paris',48.86,2.35,'FR'",'Bruxelles':"'Bruxelles',50.85,4.35,'BE'",
               "Brest":"'Brest',48.39,-4.49,'FR'","Luzern":"'Luzern',47.05,8.31,'CH'",
               'Helsinki':"'Helsinki',60.17,24.94,'FI'",'Toulouse':"'Toulouse',43.60,1.44,'FR'"}[city]
        if replay and not calendar and city=='Helsinki':loc="'Helsinki',60.20,24.88,'FI'"
        responses=[]
        script = (here/'device.js').read_text().replace("'Napólí',40.8518,14.2681,'IT'",loc).replace(
            "tripId:'device-fixture'",f"tripId:'{trip}',startDay:'{first}',endDay:'{last}'").replace(
            'showPoints:updateMap,', "requestSupplement:async body=>fetch('/test-edge',{method:'POST',body:JSON.stringify(body)}),showPoints:updateMap,")
        script="const saved=new Map();"+script.replace("host:panel,", """host:panel,
          store:{list:async()=>[...saved.values()],set:async(t,row,remove)=>{
            if(remove)saved.delete(row.item_key);else saved.set(row.item_key,row)}}, """)
        if sample:
            script=script.replace('if (!liveSources) window.fetch','if (false) window.fetch')
        catalog_calls=[]
        script=script.replace("if (url.origin !== location.origin)", "if(url.hostname==='opendata.brussels.be')return wikiFetch(target,options); if (url.origin !== location.origin)")
        def route(req):
            u=urlsplit(req.request.url)
            if sample and not replay and not calendar and (u.hostname in ('opendata.brussels.be','www.wikidata.org','commons.wikimedia.org','upload.wikimedia.org') or u.hostname.endswith('.wikipedia.org')):
                return req.continue_()
            if u.hostname=='opendata.brussels.be':
                assert u.path=='/api/explore/v2.1/catalog/datasets/marches-alimentaires-region-bruxelloise/records'
                assert u.query=='limit=100' and 'referer' not in req.request.headers
                catalog_calls.append(u)
                market=dict(type_infrastructure_fr='Marché alimentaire',name_fr='Marché témoin',
                    coordonnees_geographiques={'lat':50.85,'lon':4.35},openingdays_fr='Mardi et jeudi',
                    street_source_fr='Rue Test',number_box_source='4',openinghours_fr='08:00:00 - 13:00:00')
                rows=[dict(market,street_source_fr='Mauvaise rue',coordonnees_geographiques={'lat':50.86,'lon':4.35}),
                      market,dict(market,name_fr='Autre marché',street_source_fr='Autre rue')]
                return req.fulfill(json={'total_count':len(rows),'results':rows},headers={'Access-Control-Allow-Origin':'*'})
            if u.hostname!='fixture.invalid':
                return req.abort()
            name=u.path.split('/')[-1]
            if name in ('test-edge','nearby-supplement'):
                body=req.request.post_data
                if not outdoors:
                    assert (json.loads(body)['start'],json.loads(body)['end'])==(first,last)
                if calendar:
                    assert not responses and json.loads(body)['radius_km']==5
                args=['node',str(here/'municipal-edge.mjs'),mode,body]
                if replay: args.append(sys.argv[-2 if city=='Paris' else -1])
                data=subprocess.check_output(args)
                responses.append(json.loads(data))
                return req.fulfill(content_type='application/json',body=data)
            if not name:
                if outdoors:
                    return req.fulfill(content_type='text/html',body=outdoor_app(city))
                html=(here/'device.html').read_text().replace('<script src="./nearby-discovery.js">',
                    '<script src="./nearby-favorites.js"></script><script src="./nearby-discovery.js">')
                return req.fulfill(content_type='text/html',body=html)
            if name=='device.js':
                return req.fulfill(content_type='application/javascript',body=script)
            if name.endswith('.json'):
                return req.fulfill(json={'version':1,'reviewedOn':first,'items':[]})
            asset=here.parents[1]/name
            if asset.is_file() and name.endswith(('.js','.css')):
                return req.fulfill(path=asset)
            return req.abort()
        page.route('**/*',route)
        page.goto('https://fixture.invalid/fresh/')
        page.locator('#nearbyOpenBtn' if outdoors else '#open').click()
        page.locator('[data-nearby-category=outdoors]' if outdoors else '[data-nearby-category=events]').click()
        if not calendar and (replay or not live) and not outdoors:
            page.locator('.nearby-filters').get_by_role('button',name='Markaðir' if city=='Bruxelles' else 'Viðburðir',exact=True).click()
        cards=page.locator('[data-nearby-result]')
        status=page.locator('.nearby-result-bar [role=status]')
        if outdoors:
            expect(status).not_to_contain_text('Sæki staði',timeout=25000)
            data=responses[-1]
            kind='walking_trail' if city=='Brest' else 'bicycle_trail'
            rows=[row for row in data['items'] if row['kind']==kind]
            print(city,data['feeds'],len(rows),kind)
            if not live or rows:
                row=rows[0]
                card=cards.filter(has=page.get_by_text(row['name'],exact=True)).first
                card.locator('summary').click()
                expect(card).to_contain_text('Kortapunktur er tilvísun')
                panel=page.locator('.nearby-result-bar .nearby-shared-credits')
                panel.locator(':scope > button').click()
                expect(panel.locator('a[href="'+row['source']+'"]').first).to_be_visible()
                panel.locator('dialog button').click()
                assert not card.get_by_role('link',name='Leiðsögn',exact=False).count()
                assert 'geometry' not in row and not row.get('tickets')
                card.get_by_role('button',name='Sýna á korti').click()
                marker=page.locator('#map .nearby-pin')
                expect(marker).to_have_count(1)
                expect(marker).to_have_attribute('aria-label',row['name'])
                point=[row['longitude'],row['latitude']]
                assert json.loads(marker.get_attribute('data-position'))==point==page.evaluate('focusPoint')
                print(row['source'],row['latitude'],row['longitude'],'one reference point')
            page.close()
            continue
        if live:
            expect(status).not_to_contain_text('Sæki staði',timeout=25000)
            data=responses[-1]
            print(city,first,last,data['feeds'],cards.count(),status.inner_text())
            print('Returned dates:',sorted({day for row in data['items'] for day in row.get('dates',[])}))
            if sample:
                if calendar:
                    assert len(responses)==1 and cards.count()>0, data['feeds']
                    assert len({r['source'] for r in data['items']})==len(data['items'])
                    assert all(r['kind']=='event' and r['dates']==[first] for r in data['items'])
                    print('Edge',len(data['items']),'addresses',sum(bool(r.get('address')) for r in data['items']))
                if replay: assert cards.count()>0
                selected=[]
                for i in range(min(3,cards.count())):
                    card=cards.nth(i)
                    key=card.get_attribute('data-nearby-result').removeprefix('reviewed-')
                    row=next(r for r in data['items'] if r['id']==key)
                    assert not row.get('wikidata')
                    card.locator('.nearby-result-overview').click()
                    if row['kind']=='event':
                        assert all(first<=day<=last for day in row['dates'])
                        expect(card).to_contain_text('-'.join(row['dates'][0].split('-')[::-1]))
                    selected.append(row)
                    card.locator('.nearby-star').click()
                    expect(card.locator('.nearby-star')).to_have_text('★')
                if selected:
                    for view in ['search','saved']:
                        if view=='saved':
                            page.locator('#open + button').click()
                            saved=page.locator('.nearby-saved .nearby-event-card')
                            expect(saved).to_have_count(len(selected))
                            for card in saved.all():card.locator('.nearby-result-overview').click()
                        if replay or calendar:
                            for i,row in enumerate(selected):
                                assert row['address']
                                target=page.locator('.nearby-saved') if view=='saved' else cards.nth(i)
                                expect(target).to_contain_text(row['address'])
                        else: page.wait_for_timeout(12000)
                        for card in (cards.all()[:len(selected)] if view=='search' else saved.all()):
                            print('SAMPLE',city,view,card.locator('.nearby-offerings').count(),
                                  card.locator('.nearby-place-photo').count(),card.inner_text().replace('\n',' ')[:240],flush=True)
            for row in data['items'][:3]:
                print(row['name'],row.get('dates',row.get('marketDays')),row['source'])
            page.close()
            continue
        if mode=='saturated':
            expect(cards).to_have_count(25)
            expect(cards.filter(has_text='Concert 0').locator('summary')).to_have_count(0)
            later=cards.filter(has_text='Concert 32').first
            later.locator('.nearby-result-overview').click()
            later.locator('.nearby-event-more summary').click()
            expect(later).to_contain_text('18-12-2026')
            expect(cards.locator('a[href*="www.paris.fr/evenements/"]')).to_have_count(25)
            expect(page.get_by_text('Paris Data',exact=True)).to_be_visible()
            expect(page.get_by_text('ODbL',exact=True)).to_have_count(1)
            toggle=page.locator('.nearby-result-bar .nearby-shared-credits > button')
            expect(toggle).to_be_visible()
            toggle.click()
            expect(page.locator('.nearby-source-dialog[open] a[href*="/evenements/"]')).to_have_count(25)
            page.keyboard.press('Escape')
            expect(later.locator('.nearby-event-more a[href$="/concert-32"]')).to_be_visible()
            assert any('2026-12-13' in row['dates'] for row in responses[-1]['items'])
        elif mode=='fixture':
            expect(cards).to_have_count(1)
            cards.locator('.nearby-result-overview').click()
            cards.locator('.nearby-event-more summary').click()
            expect(cards).to_contain_text('13-12-2026' if city=='Paris' else 'þriðjudaga, fimmtudaga')
            def check_sources(root):
                panel=root.locator('.nearby-photo-sources').filter(has=root.page.locator('.nearby-event-sources'))
                toggle=panel.get_by_label('Heimildir og leyfi',exact=True)
                card=root.locator('.nearby-event-card')
                expect(card.get_by_text('Heimild ↗')).to_have_count(0)
                expect(panel.locator('a[href*="refine="],a[href*="/evenements/"]')).to_have_count(0)
                if city=='Bruxelles':
                    expect(toggle).to_be_visible()
                    box=toggle.bounding_box()
                    assert box['width']>=44 and box['height']>=44
                    assert box['y']+box['height']<=card.bounding_box()['y']+1
                    assert abs(box['x']+box['width']-card.bounding_box()['x']-card.bounding_box()['width'])<3
                    toggle.click()
                    expect(panel.get_by_text('CC BY 4.0',exact=True)).to_be_visible()
                    expect(panel.locator('a[href*="marches.bruxelles.be"]')).to_have_count(1)
                    page.keyboard.press('Escape')
                    expect(toggle).to_be_focused()
                    expect(panel.locator('.nearby-event-sources')).to_be_hidden()
                    expect(card.locator('a[href*="brussels.be"]')).to_have_count(0)
                    expect(panel.locator('a[href*="opendata.brussels.be"]')).to_have_count(1)
                    record=card.locator('.nearby-market-record')
                    expect(record).to_be_visible()
                    expect(record).to_have_text('Venjulega þriðjudaga, fimmtudaga kl. 08:00–13:00. · Rue Test 4')
                    expect(card.locator('.nearby-market-description')).to_contain_text('vöruúrvali fannst ekki')
                    expect(card.get_by_text('Staðfest upplýsingasíða fannst ekki.')).to_be_visible()
                    expect(card).to_contain_text('þriðjudaga, fimmtudaga')
                else:
                    expect(root.get_by_text('ODbL',exact=True)).to_be_visible()
                    toggle.click()
                    expect(panel.locator('a[href$="/concert-temoin"]')).to_be_visible()
                    page.keyboard.press('Escape')
                    expect(card.locator('.nearby-event-more a[href$="/concert-temoin"]')).to_be_visible()
                expect(card.locator('a[href*="google.com/maps/dir/"]')).to_be_visible()
                card.get_by_text('Sýna á korti').click()
                expect(page.locator('#points')).to_contain_text('Valinn kortapunktur')
            check_sources(page.locator('#panel'))
            cards.locator('.nearby-star').click()
            expect(cards.locator('.nearby-star')).to_have_text('★')
            page.locator('#open + button').click()
            dialog=page.locator('.nearby-saved')
            dialog.locator('select').select_option('food')
            expect(dialog.locator('.nearby-photo-sources')).to_be_hidden()
            dialog.locator('select').select_option('events')
            dialog.locator('.nearby-event-more summary').click()
            check_sources(dialog)
            expect(dialog).to_be_hidden()
            if city=='Bruxelles':
                expect(cards).not_to_contain_text('13-12-2026')
                # An old saved URL and other providers in a single collection.
                page.evaluate('''()=>{
                  for(const [provider,source] of [
                    ['brussels_markets','https://markten.brussel.be/markten/test'],
                    ['helsinki_events','https://tapahtumat.hel.fi/fi/tapahtumat/helsinki:test'],
                    ['geoapify_markets','https://www.openstreetmap.org/node/42']
                  ])saved.set(provider,{category:'events',item_key:provider,snapshot:{
                     name:provider,provider,source,kind:provider.endsWith('markets')?'market':'event',
                     latitude:50.85,longitude:4.35,referenceOnly:false}});
                }''')
                page.locator('#open + button').click()
                expect(dialog.locator('.nearby-event-card')).to_have_count(4)
                expect(dialog.get_by_text('Powered by Geoapify')).to_be_visible()
                expect(dialog.get_by_text('© OpenStreetMap contributors')).to_be_visible()
                dialog.get_by_label('Heimildir og leyfi',exact=True).click()
                expect(dialog.get_by_text('CC BY 4.0',exact=True)).to_have_count(1)
                expect(dialog.get_by_text('Brussels Open Data',exact=False)).to_have_count(1)
                expect(dialog.get_by_text('Helsinki · Linked Events')).to_be_visible()
                expect(dialog.locator('a[href*="markten.brussel.be"]')).to_have_count(1)
                expect(dialog.locator('.nearby-event-sources a[href*="refine="]')).to_have_count(0)
                expect(dialog.locator('.nearby-event-card a[href*="brussels.be"]')).to_have_count(0)
                page.keyboard.press('Escape')
                expect(dialog.locator('.nearby-source-dialog')).to_be_hidden()
                legacy=dialog.locator('.nearby-event-card').filter(has_text='brussels_markets')
                legacy.locator('.nearby-event-more summary').click()
                expect(legacy.locator('.nearby-market-record')).to_contain_text('Ekki tókst að staðfesta')
                expect(legacy.get_by_text('Sýna á korti')).to_be_visible()
                assert len(catalog_calls)==1
                dialog.locator('select').select_option('food')
                expect(dialog.locator('.nearby-event-sources a')).to_have_count(0)
                expect(dialog.get_by_text('Powered by Geoapify')).to_have_count(0)
        else:
            expect(status).to_contain_text('Engar yfirfarnar')
            if mode=='error':
                expect(status).to_contain_text('Hluti gagna er óaðgengilegur')
            else:
                expect(status).not_to_contain_text('óaðgengilegur')
            expect(cards).to_have_count(0)
        print(city,mode,'PASS')
        page.close()
    browser.close()
