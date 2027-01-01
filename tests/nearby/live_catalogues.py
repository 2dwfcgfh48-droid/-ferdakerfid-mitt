"""Public provider checks. No destination content or generated answers supplied to the app."""
from pathlib import Path
import os,sys,json
from playwright.sync_api import sync_playwright,expect
from live_food import local
out=Path(os.getenv('GUIDE_SHOTS','/tmp/finalshots'))
out.mkdir(exist_ok=True,parents=True)

def read(b,city,country,lat,lon,cat):
    p=b.new_page(viewport=dict(width=393,height=852),ignore_https_errors=bool(os.getenv('HTTPS_PROXY')))
    req=[]
    p.on('response',lambda r:req.append(r.url) if r.status==200 and ('action=parse' in r.url or 'Special:EntityData' in r.url) else None)
    p.route('http://localhost/**',local)
    p.goto('http://localhost/')
    p.add_script_tag(url='http://localhost/nearby-reviewed.js')
    p.evaluate("""s=>{
      const saved=new Map();
      NearbyDiscovery.mount({host:document.querySelector('#panel'),button:document.querySelector('#open'),
       context:()=>({owner:'local',tripId:'local',stopId:'city',stops:[{id:'city',...s}]}),
       store:{list:async()=>[...saved.values()],set:async(t,row,remove)=>remove?saved.delete(row.item_key):saved.set(row.item_key,row)},
       request:async()=>{throw Error('offline')},showArea(){},showPoints(){},clearPoints(){}});
    }""",dict(name=city,label=city,country_code=country,latitude=lat,longitude=lon))
    p.locator('#open').click()
    p.locator('[data-nearby-category='+cat+']').click()
    outer=p.locator('.nearby-culture')
    guide=outer.locator('[data-guide]')
    def show():
        outer.locator(':scope>summary').click()
        expect(guide).to_have_count(1,timeout=120000)
        assert not guide.evaluate('e=>e.open')
        guide.locator(':scope>summary').click()
        expect(outer.locator('.nearby-shared-credits > button:visible')).to_have_count(1)
    show()
    report=dict(guide=guide.inner_text()[:300],sources=guide.evaluate("""g=>[...g.querySelectorAll('template')].flatMap(t=>[...t.content.querySelectorAll('a')].map(a=>a.href)).concat([...g.querySelectorAll('a')].map(a=>a.href))"""))
    print(city,report['guide'],report['sources'][:7])
    print('cache before',len(req))
    initial=[r for r in req if 'action=parse' in r]
    assert initial
    outer.locator(':scope>summary').click()
    expect(guide).to_have_count(0)
    show()
    assert all(req.count(r)==initial.count(r) for r in initial)
    report['cached']=initial
    print('cached',city,len(initial))
    if cat=='food':assert any('eambrosia' in r for r in report['sources'])
    if cat=='events':assert any('unesco.org' in r for r in report['sources'])
    guide.evaluate('e=>e.scrollIntoView()')
    p.screenshot(path=out/(city+'-guide.png'))
    (out/(city+'-guide.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('PASS',city)
    p.close()

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',proxy={'server':os.environ['HTTPS_PROXY']} if os.getenv('HTTPS_PROXY') else None)
    for args in [('Parma','IT',44.8015,10.3279,'food'),('Valencia','ES',39.4699,-0.3763,'events'),('Galway','IE',53.272,-9.05,'outdoors')]:
        if len(sys.argv)==1 or args[0] in sys.argv:read(b,*args)
    b.close()
