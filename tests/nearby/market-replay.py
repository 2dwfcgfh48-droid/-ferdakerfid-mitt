"""Offline search and saved view. Only public market data, no user or trip identifiers."""
import json
import sys
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

here=Path(__file__).resolve().parent
root=here.parents[1]

def read(file, old):
    return subprocess.check_output(['git','show','ae18a0f:'+file],cwd=root) if old else (root/file).read_bytes()

trace=sys.argv[1:2]==['--trace']
if trace:
    batches=json.loads(subprocess.check_output(['node','tenerife-trace.mjs',*sys.argv[2:]],cwd=here))

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for mode in (batches if trace else ['before','cache','weekly']):
        rows=batches[mode] if trace else json.loads(subprocess.check_output(['node','market-replay.mjs']+([] if mode=='weekly' else ['--cache']),cwd=here))
        if not trace and mode!='weekly' and len(sys.argv)==2:
            # Optional local copy of the public items only. Rebase cache expiry for replay.
            day=rows[0]['validUntil']
            rows=[dict(row,validUntil=day) for row in json.loads(Path(sys.argv[1]).read_text())]
        for country in (['ES'] if trace else ['ES','IT']):
            page=browser.new_page(viewport={'width':393,'height':852})
            page.set_default_timeout(5000)
            page.route('**/*',lambda r:r.abort())
            page.route('https://fixture.invalid/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body='<button id="open">Open</button><section id="panel"></section><p id="map"></p>'))
            page.goto('https://fixture.invalid/')
            page.add_style_tag(content=read('nearby-discovery.css',mode=='before').decode())
            for key in ['reviewed','culture','photos','favorites','discovery']:
                file='nearby-'+key+'.js'
                page.route('https://fixture.invalid/'+file,lambda r:r.fulfill(content_type='text/javascript; charset=utf-8',body=read(file,mode=='before')))
                page.add_script_tag(url='https://fixture.invalid/'+file)
            page.evaluate("""rows=>{
              const saved=new Map(), country=rows[0].country;
              const stop={id:'test',name:'Test',country_code:country,latitude:country==='ES'?28.09:41.89,longitude:country==='ES'?-16.68:12.5};
              const payload=items=>Response.json({version:1,reviewedOn:new Date().toISOString().slice(0,10),items,feeds:{geoapify_markets:'ok'}});
              window.fetch=async()=>payload([]);
              NearbyDiscovery.mount({button:document.querySelector('#open'),host:document.querySelector('#panel'),
                context:()=>({owner:'test',tripId:'test',stopId:'test',stops:[stop]}),
                showPoints(points){window.pin=points[0]},clearPoints(){},
                requestSupplement:async()=>payload(rows),
                store:{list:async()=>[...saved.values()],set:async(t,r)=>saved.set(r.item_key,r)}});
            }""",[r for r in rows if r['country']==country])
            page.locator('#open').click()
            page.locator('.nearby-radius input').evaluate("e=>e.value='20'")
            page.locator('[data-nearby-category=events]').click()
            def inspect(view):
                cards=page.locator(view+' .nearby-event-card')
                cards.first.wait_for()
                return cards.evaluate_all("""cards=>cards.map(c=>{
                 c.querySelector('.nearby-result-overview').click();
                 const nav=c.querySelector('a[href*="google.com/maps/dir/"]');
                 const description=c.querySelector('.nearby-market-description').textContent;
                 return [new URL(nav.href).searchParams.get('destination'),c.querySelector('.nearby-market-type').textContent,
                  description,c.querySelector('.nearby-market-record').textContent,
                  !!c.querySelector('a[href*="openstreetmap.org/"]'),c.textContent.includes('Starfstímabil óstaðfest'),
                  c.querySelector('a[href*="openstreetmap.org/"]')?.href,c.querySelector('.nearby-market-note')?.textContent||''];
                })""")
            result=inspect('#panel')
            cards=page.locator('#panel .nearby-event-card')
            for card in cards.all():
                card.locator('.nearby-star').evaluate('b=>b.click()')
                card.evaluate("""c=>[...c.querySelectorAll('button')].find(b=>b.textContent.includes('Sýna á korti')).click()""")
                assert card.evaluate("""c=>new URL(c.querySelector('a[href*="maps/dir/"]').href).searchParams.get('destination')===pin.latitude+','+pin.longitude""")
            page.locator('#open + button').click()
            page.locator('.nearby-saved').get_by_text('Loka',exact=True).click()
            page.locator('#open + button').click()
            saved=inspect('.nearby-saved')
            assert sorted(result)==sorted(saved),(country,result[:1],saved[:1])
            assert all(row[5] for row in result)
            if trace:
                assert len(result)==len(rows)
                for r in rows:
                    card,=[c for c in result if c[6]==r['source']]
                    assert card[0]==str(r['latitude'])+','+str(r['longitude'])
                    assert bool(card[7])==bool(r.get('marketNote'))
                    if card[7]:
                        assert r['marketNote']['text'] in card[7]
                    assert bool(card[2] and 'fannst ekki' not in card[2])==bool(r.get('offerings'))
                    shifts=r.get('marketHours',{}).get('shifts',[])
                    assert (':' in card[3])==bool(shifts)
                    for shift in shifts:
                        assert shift['from'] in card[3] and shift['to'] in card[3]
                    print(mode,r['name'],card[1:4],card[7])
                page.close()
                continue
            metrics=[len(result),sum(r[1]!='Markaður' for r in result),sum(bool(r[2]) and 'fannst ekki' not in r[2] for r in result),sum(':' in r[3] for r in result)]
            print(mode,country,metrics,flush=True)
            expected={'before':{'ES':[12,2,0,0],'IT':[16,0,0,0]},
                      'cache':{'ES':[12,9,8,4],'IT':[14,6,4,1]},
                      'weekly':{'ES':[12,9,8,9],'IT':[14,6,4,9]}}
            assert metrics==expected[mode][country]
            saved_card=page.locator('.nearby-saved .nearby-event-card').first
            saved_card.locator('.nearby-event-more > summary').click()
            destination=saved_card.locator('a[href*="maps/dir/"]').evaluate("a=>new URL(a.href).searchParams.get('destination')")
            saved_card.get_by_text('Sýna á korti',exact=True).click()
            assert page.evaluate("pin.latitude+','+pin.longitude")==destination
            if mode!='before':
                assert len(result)==(12 if country=='ES' else 14)
                assert all(row[4] for row in result)
                if country=='IT':
                    for name in ['Mercato di Via Orvieto','Esquilino']:
                        assert cards.filter(has_text=name).count()==1
                else:
                    assert cards.filter(has_text='MagicBelt').count()==2
                    assert cards.filter(has_text='Agromercado Adeje').filter(has_text='08:00–13:30').count()==1
            page.close()
    browser.close()
