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
    p.on('response',lambda r:print('media',r.status,r.url[:100]) if 'commons.wikimedia.org' in r.url or 'thumb.wikimedia.org' in r.url else None)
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
    outer.locator(':scope>summary').click()
    expect(guide).to_have_count(1,timeout=120000)
    groups=outer.locator('.nearby-culture-body > .nearby-culture-section')
    assert groups.evaluate_all('ss=>ss.length===3 && ss.every(s=>s.open)')
    assert not guide.evaluate('g=>g.open')
    cards=groups.locator('article')
    def capture(stage):
        rows=cards.evaluate_all("""cs=>cs.map(c=>({title:c.dataset.creditName,text:c.innerText,
         link:c.querySelector('.nearby-culture-source a')?.href,photo:c.querySelector('img')?.src}))""")
        print(city,stage,len(rows),[x.get('title') for x in rows])
        return rows
    outer.evaluate("o=>o.scrollIntoView({block:'start'})")
    p.wait_for_timeout(15000)
    report=dict(initial=capture('initial'),requests=req)
    p.screenshot(path=out/(city+'.png'))
    first=cards.first
    info=p.locator('#panel .nearby-shared-credits > button')
    expect(info).to_have_count(1)
    assert info.bounding_box()['y']<first.bounding_box()['y']
    assert cards.evaluate_all("cs=>cs.every(c=>[...c.querySelectorAll('p[lang]')].every(p=>['is','en'].includes(p.lang)))")
    titles=[r['title'] for r in report['initial']]
    assert len(titles)==len(set(titles))>0
    assert 'Championships' not in ' '.join(groups.all_inner_texts())
    assert not groups.nth(0).get_by_text('Cheltenham Gold Cup',exact=True).count()
    expand=groups.first.locator('article').filter(has=p.locator('details')).last
    expand.locator('summary').first.click()
    expand.evaluate("e=>e.scrollIntoView({block:'center'})")
    p.screenshot(path=out/(city+'-open.png'))
    report['layout']=expand.evaluate('''c=>{
      const i=c.querySelector("img"),d=c.querySelector(":scope > .nearby-food-more > details[open] p[lang]");
      return {card:c.getBoundingClientRect(),detail:d.getBoundingClientRect(),img:i?.getBoundingClientRect(),
        radius:i&&getComputedStyle(i).borderRadius,loaded:i?.naturalWidth}
    }''')
    layout=report['layout']
    assert layout['detail']['width']>=layout['card']['width']-4,layout
    if layout.get('img'):
        assert layout['loaded']>0 and layout['radius']=='12px' and layout['detail']['top']>=layout['img']['bottom']-1,layout
    first.locator(':scope > .nearby-star').click()
    expect(first.locator(':scope > .nearby-star')).to_have_text('★')
    more=outer.get_by_text('Sækja meira',exact=True)
    if more.is_enabled():
        more.click()
        report['more']=capture('more')
        names=[r['title'] for r in report['more']]
        assert set(titles)<=set(names) and len(set(names))==len(names)
    info.click()
    dialog=outer.locator('dialog[open]')
    expect(dialog).to_contain_text('CC BY-SA')
    report['credits']=dialog.inner_text()
    assert 'Mynd: profile ·' not in report['credits']
    p.keyboard.press('Escape')
    groups.last.locator(':scope > summary').click()
    outer.get_by_text('Endurnýja fróðleik',exact=True).click()
    expect(guide).to_have_count(1,timeout=120000)
    assert not groups.last.evaluate('s=>s.open')
    expect(first.locator(':scope > .nearby-star')).to_have_text('★',timeout=30000)
    report['refresh']=capture('refresh')
    assert titles==[r['title'] for r in report['refresh']]
    p.locator('#open + button').click()
    saved=p.locator('.nearby-saved')
    expect(saved.locator('.nearby-shared-credits > button')).to_have_count(1)
    expect(saved.locator('.nearby-reading-card').first).to_contain_text(titles[0])
    (out/(city+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('PASS',city)
    p.close()

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',proxy={'server':os.environ['HTTPS_PROXY']} if os.getenv('HTTPS_PROXY') else None)
    for args in [('Adeje','ES',28.12,-16.73),('Kilkenny','IE',52.6541,-7.2448),('Cheltenham','GB',51.8994,-2.0783)]:
        if len(sys.argv)==1 or args[0] in sys.argv:read(b,*args,'events')
    b.close()
