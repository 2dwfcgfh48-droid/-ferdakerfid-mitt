"""Offline card replay. Run against a git revision or the worktree."""
import json, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
def read(name):
    if len(sys.argv)>1:
        return subprocess.check_output(['git','show',sys.argv[1]+':'+name],cwd=root).decode()
    return (root/name).read_text()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for key,rows in json.loads(read('nearby-generated.json'))['batches'].items():
        provider,country,lat,lon,*_=json.loads(key)
        if country not in ('dk','fi','fr','si') or provider!='geoapify_markets': continue
        for automatic in (True,False):
            page=browser.new_page(viewport={'width':393,'height':852})
            page.route('**/*',lambda route:route.abort())
            page.route('https://fixture.invalid/',lambda r:r.fulfill(content_type='text/html',
                body='<button id="open">Open</button><section id="panel"></section>'))
            page.goto('https://fixture.invalid/')
            page.add_style_tag(content=read('nearby-discovery.css'))
            for module in ['culture','photos','favorites','discovery']:
                code=read('nearby-'+module+'.js')
                page.add_script_tag(content=code.replace('window.NearbyDiscovery={mount}',
                    'window.NearbyDiscovery={mount,marketPages}'))
            count=page.evaluate("""({rows,automatic,lat,lon})=>{
              const {marketPages,mount}=NearbyDiscovery;
              if(automatic)marketPages.length=0;
              else rows=rows.filter(p=>marketPages.some(m=>m.name===p.name&&m.lat===p.latitude&&m.lon===p.longitude));
              if(!rows.length)return 0;
              window.NearbyReviewed={isDay:Boolean,today:()=>'2026-12-01',search:async()=>({results:rows})};
              const stop={id:'sample',name:'Sample',latitude:lat,longitude:lon,country_code:rows[0].country};
              mount({button:document.querySelector('#open'),host:document.querySelector('#panel'),
                context:()=>({owner:'test',tripId:'test',stopId:'sample',stops:[stop]}),
                showPoints(points){window.pin=points[0]},clearPoints(){},store:{list:async()=>[]}});
              return rows.length;
            }""",dict(rows=rows,automatic=automatic,lat=lat,lon=lon))
            if count:
                page.locator('#open').click()
                page.locator('[data-nearby-category=events]').click()
                cards=page.locator('#panel .nearby-event-card')
                cards.first.wait_for(timeout=5000)
                assert cards.count()==count,(country,count,cards.count())
                cards.evaluate_all("cards=>cards.forEach(c=>c.querySelector('.nearby-result-overview').click())")
                page.wait_for_timeout(600)
                scores=cards.evaluate_all("""cards=>cards.map(c=>{
                  const text=c.querySelector('.nearby-market-description').textContent;
                  const has=s=>[...c.querySelectorAll('a')].some(a=>a.href.startsWith('https:')&&a.textContent.includes(s));
                  const map=[...c.querySelectorAll('button')].find(b=>b.textContent==='Sýna á korti');
                  map.click();
                  if(!has('Leiðsögn')||window.pin.id!==c.dataset.nearbyResult)throw Error('map');
                  return [c.querySelector('.nearby-market-type').textContent!=='Markaður',
                    text.length>35&&!text.includes('fannst ekki'), /grænmeti|ostum|matvörur/.test(text),
                    !!c.querySelector('img.nearby-place-photo'),has('Nánar um markaðinn')];
                })""")
                print(country,'automatic' if automatic else 'reviewed',count,list(map(sum,zip(*scores))),flush=True)
            page.close()
    browser.close()
