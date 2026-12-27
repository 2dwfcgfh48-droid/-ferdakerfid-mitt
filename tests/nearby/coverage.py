"""Opt-in public Wikimedia sample. Stored coordinates are test inputs, not current listings."""
import json, sys
live="--live" in sys.argv
reviewed="--pages" in sys.argv
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[2]
data=json.loads((root/'nearby-generated.json').read_text())
records={r['name']:r for batch in data['batches'].values() for r in batch if r['kind']=='market' and r.get('wikidata')}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    rows=[records[n] for n in ['Torvehallerne','Vanha Kauppahalli','Marché couvert des Enfants Rouges','Hakaniemen kauppahalli']]
    if reviewed:rows.pop(2)
    if not live and not reviewed:
        rows=[dict(id=case,name='Same name',wikidata='Q123',latitude=48.85,longitude=2.35,
                   country='FR',kind='event',dates=['2026-12-10'],tickets='https://example.org/tickets')
              for case in ['match','other','empty','quota']]
    for row in rows:
        page=browser.new_page(viewport=dict(width=393,height=852))
        page.route('https://fixture.invalid/',lambda r:r.fulfill(content_type='text/html',body='<button id="open">Open</button><section id="panel"></section>'))
        page.on('response',lambda r:print('HTTP',r.status,r.url[:75]) if r.status>=400 else None)
        page.on('pageerror',lambda e:print('ERROR',e))
        page.goto('https://fixture.invalid/')
        page.add_style_tag(path=root/'nearby-discovery.css')
        for s in ['culture','photos','favorites','discovery']:
            page.add_script_tag(path=root/f'nearby-{s}.js')
        if reviewed:page.route("https://**/*",lambda route:route.abort())
        elif not live:
            page.context.route('https://**/*',lambda route:route.abort())
            page.evaluate('''scenario=>{
              const claim=value=>[{mainsnak:{snaktype:'value',datavalue:{value}}}];
              window.fetch=async url=>{
                if(scenario==='quota')return new Response('',{status:429});
                if(!String(url).includes('Q123.json'))return Response.json({});
                return Response.json({entities:{Q123:{type:'item',id:'Q123',labels:{en:{value:'Same name'}},
                  descriptions:scenario==='empty'?{}:{en:{value:'Festival featuring local choirs'}},
                  claims:{P31:claim({id:'Q132241'}),P625:claim({latitude:scenario==='other'?44:48.85,
                   longitude:2.35,globe:'http://www.wikidata.org/entity/Q2'})}}}});
              };
            }''',row['id'])
        page.evaluate("""rows=>{
          window.NearbyReviewed={isDay:Boolean,today:()=>'2026-12-10',search:async()=>({results:rows})};
          const saved=new Map(),stop={...rows[0],id:'sample',country_code:rows[0].country};
          NearbyDiscovery.mount({button:document.querySelector('#open'),host:document.querySelector('#panel'),
            context:()=>({owner:'test',tripId:'test',stopId:'sample',stops:[stop]}),showPoints(){},clearPoints(){},
            store:{list:async()=>[...saved.values()],set:async(t,r)=>saved.set(r.item_key,r)}});
        }""",[row])
        page.locator('#open').click()
        page.locator('[data-nearby-category=events]').click()
        for view in ['#panel','.nearby-saved']:
            cards=page.locator(view+' .nearby-event-card')
            cards.first.wait_for()
            assert cards.count()==1
            for card in cards.all():
                card.locator('.nearby-result-overview').click()
            page.wait_for_timeout(10000 if live else 1200)
            for card in cards.all():
                if reviewed:
                    card.locator('.nearby-event-more summary').click()
                    link=card.locator('a').filter(has_text='Nánar um markaðinn')
                    expected={'Torvehallerne':('torvehallerne-gdk545401','ensku','grænmeti'),
                              'Vanha Kauppahalli':('vanha-kauppahalli/','finnsku','skelfiski'),
                              'Hakaniemen kauppahalli':('hakaniemi-market-hall/?lng=en-GB','ensku','blóm')}
                    path,lang,goods=expected[row['name']]
                    assert link.get_attribute('href').endswith(path) and lang in link.inner_text() and goods in card.inner_text()
                elif not live:
                    assert ('Festival featuring' in card.inner_text())==(row['id']=='match')
                    if row['id']=='match':assert 'Á ensku' in card.inner_text()
                    assert ('10.12.2026' if view=='#panel' else '2026-12-10') in card.inner_text()
                    assert card.locator('a[href="https://example.org/tickets"]').count()==1
                photo=card.locator('img.nearby-place-photo').count()
                if photo: assert card.locator('.nearby-photo-credit').count()
                print('RESULT',view,photo,card.inner_text().replace('\n',' ')[:220],flush=True)
                if view=='#panel':card.locator('.nearby-star').click()
            if view=='#panel':page.locator('#open + button').click()
        page.close()
