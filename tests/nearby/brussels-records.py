"""Check displayed records against a public Brussels catalogue response, with an in-memory trip."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root=Path(__file__).resolve().parents[2]
url='https://opendata.brussels.be/api/explore/v2.1/catalog/datasets/marches-alimentaires-region-bruxelloise/records?limit=100'
catalog=json.loads(Path(sys.argv[1]).read_bytes())
assert len(catalog['results'])==catalog['total_count']
samples=[
    ('Marché Gourmet',50.84126727427724,4.354730595988883,'Place du Grand Sablon 9, 1000 Bruxelles','15:00–21:00'),
    ('Marché du vendredi',50.8640789612817,4.295192082025738,'Parvis Sainte-Agathe, 1082 Berchem-Sainte-Agathe','14:00–18:00'),
    ('Marché du vendredi',50.86446263187711,4.41720061086118,'Parvis du cimetière de Bruxelles, 1140 Evere','14:00–19:00'),
]
pages=[
    ('https://belgianmarkt.be/fr/bruxelles/marche-gourmet-sablon','sjávarfang'),
    ('https://belgianmarkt.be/fr/berchem-sainte-agathe/marche-vendredi-berchem-sainte-agathe','vöruúrvali fannst ekki'),
    ('https://evere.brussels/fr/que-faire/marches/marche-du-vendredi','lífrænum vörum'),
]
rows=[dict(id=str(i),kind='market',provider='brussels_markets',country='BE',name=name,
           latitude=lat,longitude=lon,marketDays=[4 if i==0 else 5])
      for i,(name,lat,lon,_,_) in enumerate(samples)]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for mode in (['live'] if '--live' in sys.argv else ['recorded','ambiguous','quota']):
        page=browser.new_page(viewport={'width':393,'height':852})
        calls=[]
        def route(request):
            target=request.request.url
            if target=='https://fixture.invalid/':
                return request.fulfill(content_type='text/html',body='<button id="open">Open</button><section id="panel"></section>')
            if target!=url:
                return request.abort()
            calls.append(target)
            if mode=='live':
                return request.continue_()
            data=catalog
            if mode=='ambiguous':
                data=dict(total_count=2,results=[next(r for r in catalog['results'] if r['name_fr']==samples[0][0])]*2)
            return request.fulfill(status=429 if mode=='quota' else 200,json=data,headers={'Access-Control-Allow-Origin':'*'})
        page.route('**/*',route)
        page.goto('https://fixture.invalid/')
        page.add_style_tag(path=root/'nearby-discovery.css')
        for script in ('culture','favorites','discovery'):
            page.add_script_tag(path=root/f'nearby-{script}.js')
        page.evaluate("""rows=>{
          window.NearbyReviewed={isDay:Boolean,today:()=>'2026-12-10',search:async()=>({results:rows})};
          const saved=new Map(),stop={id:'be',name:'Brussel',latitude:50.85,longitude:4.356,country_code:'BE'};
          NearbyDiscovery.mount({button:document.querySelector('#open'),host:document.querySelector('#panel'),
            context:()=>({owner:'test',tripId:'test',stopId:'be',stops:[stop]}),showPoints(){},clearPoints(){},
            store:{list:async()=>[...saved.values()],set:async(t,r)=>saved.set(r.item_key,r)}});
        }""",rows)
        page.locator('#open').click()
        page.locator('[data-nearby-category=events]').click()
        def verify(card,i):
            card.locator('.nearby-event-more summary').click()
            expect(card.locator('summary .nearby-market-type')).to_have_text('Sælkeramarkaður' if i==0 else 'Matvælamarkaður')
            record=card.locator('.nearby-market-record')
            expect(record).to_be_visible()
            if mode in ('quota','ambiguous'):
                expect(record).to_contain_text('ekki tiltæk' if mode=='quota' else 'Ekki tókst að staðfesta')
                expect(card.get_by_text('Sýna á korti')).to_be_visible()
                return
            name,_,_,address,hours=samples[i]
            expect(record).to_contain_text(address,timeout=10000)
            expect(record).to_contain_text(hours)
            href,description=pages[i]
            expect(card.get_by_role('link',name='Nánar um markaðinn ↗')).to_have_attribute('href',href)
            if mode=='live' and ('--evere-only' not in sys.argv or i==2):
                with page.expect_popup() as opened:
                    card.get_by_role('link',name='Nánar um markaðinn ↗').click()
                landing=opened.value
                expect(landing.locator('body')).to_contain_text(
                    ['Grand Sablon','parvis Sainte-Agathe','Cimetière de Bruxelles'][i],ignore_case=True)
                print('Verified landing',landing.url,flush=True)
                landing.close()
            card.locator('.nearby-result-overview').click()
            expect(card.locator('.nearby-market-description')).to_contain_text(description)
            expect(record).to_be_visible()
            expect(card.get_by_text('Sýna á korti')).to_be_visible()
            expect(card.locator('a[href*="google.com/maps/dir"]')).to_be_visible()
            for width,height in [(852,393),(393,852)]:
                page.set_viewport_size(dict(width=width,height=height))
                card.evaluate("(e)=>e.style.fontSize='125%'")
                assert card.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
            content=card.inner_text()
            assert content.count(name)==content.count(address)==content.count(hours)==1
            assert content.count('fimmtudaga' if i==0 else 'föstudaga')==1
            print(mode,record.inner_text(),flush=True)
        for i in range(3 if mode in ('recorded','live') else 1):
            item=page.locator(f'[data-nearby-result="{i}"]')
            verify(item,i)
            item.locator('.nearby-star').click()
            expect(item.locator('.nearby-star')).to_have_text('★')
        page.locator('#open + button').click()
        expect(page.locator('.nearby-saved .nearby-event-card')).to_have_count(3 if mode in ('recorded','live') else 1)
        for i,item in enumerate(page.locator('.nearby-saved .nearby-event-card').all()):
            verify(item,i)
        assert len(calls)==1
        print(mode,'PASS')
        page.close()
    browser.close()
