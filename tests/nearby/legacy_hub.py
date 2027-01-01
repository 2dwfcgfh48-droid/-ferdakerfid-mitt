"""Reopen the previous edition's actual museum star after deduplication."""
import json, subprocess
from playwright.sync_api import sync_playwright,expect
from live_food import local,root
old=json.loads(subprocess.check_output(['git','show','d99c3e6:nearby-hub.json'],cwd=root))
current=json.loads((root/'nearby-hub.json').read_text())
pairs=[(a,b) for a in old['rows'] for b in current['rows'] if a['id'] in b.get('aliases',[])]
assert pairs
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    recent=json.loads(subprocess.check_output(['git','show','0549ca5:nearby-hub.json'],cwd=root))
    cases=[(old,a,b,'sights') for a,b in pairs]
    for prior in recent['rows']:
        if prior['name'] in ('Waltherpark','Talvera Promenade','Hocheppan Castle'):
            new=next(r for r in current['rows'] if prior['id'] in [r['id'],*r.get('aliases',[])])
            cases.append((recent,prior,new,next(iter(prior['labels']))))
    for old,prior,new,key in cases:
        p=browser.new_page(viewport=dict(width=393,height=852))
        p.route('**/*',local)
        p.goto('http://localhost/')
        for lib in ['open','reviewed']:p.add_script_tag(url='http://localhost/nearby-'+lib+'.js')
        p.route('**/nearby-hub.json*',lambda r:r.fulfill(json=old))
        p.evaluate("""r=>{
          const saved=window.savedRows=new Map();
          NearbyDiscovery.mount({host:document.querySelector('#panel'),button:document.querySelector('#open'),
            context:()=>({owner:'test',tripId:'test',stopId:'test',stops:[{id:'test',name:'Bolzano',country_code:'IT',longitude:r.x,latitude:r.y}]}),
            store:{list:async()=>[...saved.values()],set:async(t,row,remove)=>remove?saved.delete(row.item_key):saved.set(row.item_key,row)},
            request:async()=>{throw Error('isolated')},showArea(){},showPoints(){},clearPoints(){}});
        }""",prior)
        p.locator('#open').click()
        p.locator(f'[data-nearby-category={key}]').click()
        def star(row):return p.locator('[data-nearby-result="'+row['id']+'"] .nearby-star')
        star(prior).click()
        expect(star(prior)).to_have_text('★')
        stored=p.evaluate('()=>[...savedRows.values()]')
        p.unroute('**/nearby-hub.json*')
        p.get_by_text('Endurnýja leit',exact=True).click()
        expect(star(new)).to_have_text('★')
        p.locator('#open + button').click()
        expect(p.locator('.nearby-saved')).to_contain_text(prior['name'])
        expect(p.locator('.nearby-saved')).to_contain_text(new['labels'][key])
        if new.get('text'):expect(p.locator('.nearby-saved')).to_contain_text(new['text'])
        assert stored==p.evaluate('()=>[...savedRows.values()]')
        print('PASS',prior['name'],new['name'])
        p.close()
    browser.close()
