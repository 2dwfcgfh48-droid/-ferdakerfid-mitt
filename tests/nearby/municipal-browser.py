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
live = sys.argv[1:2] in (['--live'], ['--live-paris'])
cases = [('Paris','saturated'),('Paris','fixture'),('Bruxelles','fixture'),('Paris','empty'),('Paris','error')]
if live:
    first, last = date.today().isoformat(), (date.today()+timedelta(days=7)).isoformat()
    cases = [('Paris','live'),('Bruxelles','live'),('Helsinki','live'),('Toulouse','live')]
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
        page = browser.new_page(viewport={'width':393,'height':852})
        if not live and not outdoors:
            page.clock.set_fixed_time(first+'T12:00:00Z')
        loc = {'Paris':"'Paris',48.86,2.35,'FR'",'Bruxelles':"'Bruxelles',50.85,4.35,'BE'",
               "Brest":"'Brest',48.39,-4.49,'FR'","Luzern":"'Luzern',47.05,8.31,'CH'",
               'Helsinki':"'Helsinki',60.17,24.94,'FI'",'Toulouse':"'Toulouse',43.60,1.44,'FR'"}[city]
        responses=[]
        script = (here/'device.js').read_text().replace("'Napólí',40.8518,14.2681,'IT'",loc).replace(
            "tripId:'device-fixture'",f"tripId:'{trip}',startDay:'{first}',endDay:'{last}'").replace(
            'showPoints:updateMap,', "requestSupplement:async body=>fetch('/test-edge',{method:'POST',body:JSON.stringify(body)}),showPoints:updateMap,")
        def route(req):
            u=urlsplit(req.request.url)
            if u.hostname!='fixture.invalid':
                return req.abort()
            name=u.path.split('/')[-1]
            if name in ('test-edge','nearby-supplement'):
                body=req.request.post_data
                if not outdoors:
                    assert (json.loads(body)['start'],json.loads(body)['end'])==(first,last)
                data=subprocess.check_output(['node',str(here/'municipal-edge.mjs'),mode,body])
                responses.append(json.loads(data))
                return req.fulfill(content_type='application/json',body=data)
            if not name:
                if outdoors:
                    return req.fulfill(content_type='text/html',body=outdoor_app(city))
                return req.fulfill(path=here/'device.html')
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
        if not live and not outdoors:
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
                expect(card.get_by_role('link',name='Heimild ↗')).to_have_attribute('href',row['source'])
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
            expect(later).to_contain_text('18.12.2026')
            expect(later.get_by_role('link',name='Heimild ↗')).to_have_attribute('href','https://www.paris.fr/evenements/concert-32')
            assert any('2026-12-13' in row['dates'] for row in responses[-1]['items'])
        elif mode=='fixture':
            expect(cards).to_have_count(1)
            cards.locator('.nearby-result-overview').click()
            cards.locator('.nearby-event-more summary').click()
            expect(cards).to_contain_text('13.12.2026' if city=='Paris' else 'þriðjudaga, fimmtudaga')
            source=cards.get_by_role('link',name='Heimild ↗')
            expect(source).to_be_visible()
            assert source.get_attribute('href').startswith('https://www.paris.fr/evenements/concert-temoin' if city=='Paris' else 'https://opendata.brussels.be/explore/dataset/')
            if city=='Bruxelles':
                expect(cards).not_to_contain_text('13.12.2026')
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
