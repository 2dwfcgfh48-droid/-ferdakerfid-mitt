"""Historical search, first two unlinked results per city. Live Wikimedia only."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[2]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for country,lat,lon in [('FI',60.1699,24.9384),('FR',48.8566,2.3522),('DK',55.6761,12.5683)]:
        page=browser.new_page(viewport={'width':393,'height':852})
        def local(route):
            path=route.request.url.split('?')[0].split('/')[-1]
            if not path:return route.fulfill(content_type='text/html',body='<button id="open">Open</button><section id="panel"></section>')
            if path in ('nearby-reviewed.js','nearby-reviewed.json','nearby-generated.json'):return route.fulfill(path=root/path)
            return route.abort()
        page.route('https://fixture.invalid/**',local)
        page.goto('https://fixture.invalid/')
        page.clock.set_fixed_time('2026-12-02T12:00:00Z')
        page.add_style_tag(path=root/'nearby-discovery.css')
        page.add_script_tag(url='https://fixture.invalid/nearby-reviewed.js')
        for s in ('photos','culture','favorites','discovery'):page.add_script_tag(path=root/f'nearby-{s}.js')
        page.on('response',lambda r:print('HTTP',r.status,r.url[:85]) if r.status>=400 else None)
        page.evaluate("""([country_code,latitude,longitude])=>{
          const stop={country_code,latitude,longitude,name:country_code,id:'test'},saved=new Map();
          const search=NearbyReviewed.search;
          NearbyReviewed.search=async(q,s)=>{
             const data=await search(q,s);
             data.results=data.results.filter(p=>p.provider==='geoapify_markets'&&!p.wikidata).slice(0,2);
             return data;
          };
          NearbyDiscovery.mount({host:document.querySelector('#panel'),button:document.querySelector('#open'),
            context:()=>({owner:'test',tripId:'test',stopId:'test',stops:[stop],startDay:'2026-12-02',endDay:'2026-12-05'}),
            showPoints(){},clearPoints(){},store:{list:async()=>[...saved.values()],set:async(t,r)=>saved.set(r.item_key,r)}});
        }""",[country,lat,lon])
        page.locator('#open').click()
        page.locator('[data-nearby-category=events]').click()
        for view in ('#panel','.nearby-saved'):
            cards=page.locator(view+' .nearby-event-card')
            cards.first.wait_for(timeout=5000)
            for card in cards.all():
                card.locator('.nearby-result-overview').click()
                if view=='#panel':card.locator('.nearby-star').click()
            page.wait_for_timeout(15500)
            for card in cards.all():
                print('SAMPLE',country,view,card.locator('.nearby-place-photo').count(),card.inner_text().replace('\n',' ')[:240],flush=True)
            if view=='#panel':page.locator('#open + button').click()
        page.close()
