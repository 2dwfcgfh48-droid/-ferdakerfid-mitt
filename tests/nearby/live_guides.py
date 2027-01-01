"""Mobile guide flow with live Wikimedia articles and a temporary, in-memory collection."""
from pathlib import Path
import json, os, sys
from playwright.sync_api import sync_playwright,expect
from live_food import local
out=Path(os.getenv('GUIDE_SHOTS','/tmp/local-guides'))
out.mkdir(parents=True,exist_ok=True)
def run(b,city,lat,lon,cat):
    p=b.new_page(viewport=dict(width=393,height=852),ignore_https_errors=bool(os.getenv('HTTPS_PROXY')))
    p.set_default_timeout(15000)
    errors=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    if os.getenv('TRACE_GUIDES'):p.on('response',lambda r:print(r.status,r.url[:120]))
    p.on('response',lambda r:print('PHOTO',r.status,r.url[:130]) if 'commons.wikimedia.org' in r.url else None)
    p.route('http://localhost/**',local)
    p.goto('http://localhost/')
    p.add_script_tag(url='http://localhost/nearby-reviewed.js')
    p.add_style_tag(content='body{padding-bottom:100vh}')
    p.evaluate("""s=>{
      const saved=window.saved=new Map();
      NearbyDiscovery.mount({host:document.querySelector('#panel'),button:document.querySelector('#open'),
       context:()=>({owner:'local',tripId:'local',stopId:'city',stops:[{id:'city',...s}]}),
       store:{list:async()=>[...saved.values()],set:async(t,row,remove)=>remove?saved.delete(row.item_key):saved.set(row.item_key,row)},
       request:async()=>({results:[]}),showArea(){},showPoints(){},clearPoints(){}});
    }""",dict(name=city,label=city,country_code={'Galway':'IE','Brighton':'GB','Bristol':'GB','Cork':'IE'}.get(city,'ES'),latitude=lat,longitude=lon))
    p.locator('#open').click()
    expect(p.locator('[data-nearby-category]')).to_have_count(6)
    p.locator('[data-nearby-category='+cat+']').click()
    if city=='Adeje' and cat=='outdoors':
        places=p.locator('.nearby-results article').filter(has_text='Las Lajas')
        p.wait_for_selector('#panel:not([aria-busy])')
        expect(places).to_have_count(0)
        p.locator('input[type=range]').evaluate("r=>{r.value=10;r.dispatchEvent(new Event('change'))}")
        p.wait_for_selector('#panel:not([aria-busy])')
        expect(places).to_have_count(0)
        p.locator('input[type=range]').evaluate("r=>{r.value=11;r.dispatchEvent(new Event('change'))}")
        p.wait_for_selector('#panel:not([aria-busy])')
        while not places.count() and p.locator('#panel > .nearby-more').is_visible():
            p.locator('#panel > .nearby-more').click()
        expect(places.first).to_be_attached(timeout=5000)
        print('Las Lajas',places.count())
        places.first.evaluate("el=>el.scrollIntoView({block:'center'})")
        p.screenshot(path=out/'places.png')
    outer=p.locator('.nearby-culture')
    outer.locator(':scope > summary').click()
    body=outer.locator('.nearby-culture-body')
    groups=body.locator(':scope > .nearby-culture-section')
    guide=body.locator('[data-guide]')
    more=outer.get_by_text('Sækja meira',exact=True)
    info=p.locator('#panel .nearby-shared-credits > button')
    name=city+'-'+cat
    report={}
    def check(phase):
        p.wait_for_selector('.nearby-culture-body:not([aria-busy]) > *',state='attached',timeout=120000)
        p.wait_for_function("()=>!document.querySelector('.nearby-culture-body [aria-busy]') && !document.body.innerText.includes('Sæki áhugaverða staði')",timeout=90000)
        print(name,phase,outer.inner_text()[:800])
        expect(groups).to_have_count(4 if cat=='sights' else 3)
        expect(guide).to_have_count(1)
        assert not guide.evaluate('g=>g.open')
        assert not any(t in guide.text_content() for t in ['Las Lajas','Asturian cider culture','Asturias'])
        expect(info).to_have_count(1)
        expect(info).to_be_visible()
        assert info.bounding_box()['x']>280
        assert info.bounding_box()['y']<groups.first.bounding_box()['y']
        cards=groups.locator('article.nearby-reading-card')
        report[phase]=cards.evaluate_all("""cs=>cs.map(c=>({title:c.dataset.creditName,text:c.querySelector('.nearby-food-copy').innerText,
          source:c.querySelector('.nearby-culture-source a')?.href}))""")
        assert not groups.locator('p[lang]:not([lang=en],[lang=is])').count()
        print(phase,len(report[phase]),more.is_enabled())
        paragraphs=cards.evaluate_all("els=>els.map(c=>Array.from(c.querySelectorAll('p[lang]'),p=>p.textContent).join(' '))")
        assert len(set(paragraphs))==len(paragraphs),paragraphs
        expect(body.locator('.nearby-reading-status')).to_have_count(1)
    check('initial')
    assert groups.evaluate_all('els=>els.every(e=>e.open)')
    cards=groups.locator('article.nearby-reading-card:has(.nearby-culture-source)')
    first=cards.filter(has=p.locator('details p[lang]')).first
    expandable=first.count()>0
    if not expandable:first=cards.first
    expect(first).to_be_visible(timeout=65000)
    if cat=='events' and city=='Adeje':
        expect(first).not_to_have_attribute('data-illustration','pending',timeout=65000)
        report['illustration']=first.get_attribute('data-illustration')
        print('PHOTO RESULTS',first.locator('img').count())
    if os.getenv('WAIT_FOR_PHOTO'):
        first=cards.filter(has=p.locator('.nearby-food-picture img')).filter(has=p.locator('details p[lang]')).first
        expect(first).to_be_visible(timeout=45000)
        expandable=True
    outer.evaluate("o=>o.scrollIntoView({block:'start'})")
    if cat=='sights':
        if body.locator('.nearby-culture-hero img').count():
            report['overview']=body.locator('.nearby-culture-hero img').first.get_attribute('src')
        if city=='Santander':
            hero=body.locator('.nearby-culture-hero img')
            expect(hero).to_be_visible(timeout=35000)
            assert hero.evaluate("i=>getComputedStyle(i).borderRadius==='12px'&&Math.abs(i.width/i.height-i.naturalWidth/i.naturalHeight)<0.05")
            report['overview']=hero.get_attribute('src')
        assert not body.locator('img').evaluate_all("imgs=>imgs.some(i=>/(?:stra(?:ss|ß)e|\\bave\\b)/i.test(decodeURIComponent(i.src)))")
    if cat=='sights' and city=='Adeje':expect(body.locator('.nearby-culture-hero img')).to_have_count(0)
    p.screenshot(path=out/(name+'.png'))
    if expandable:
        first.locator('summary').first.click()
        first.evaluate("o=>o.scrollIntoView({block:'start'})")
        p.screenshot(path=out/(name+'-open.png'))
        report['layout']=first.evaluate("""c=>[c,c.querySelector(':scope>.nearby-star'),
          c.querySelector(':scope>.nearby-food-more>details[open] p[lang]'),c.querySelector('img')]
          .map(e=>e&&[e.getBoundingClientRect().toJSON(),getComputedStyle(e).borderRadius])""")
        assert first.evaluate("""c=>{
          const rect=e=>e.getBoundingClientRect(),card=rect(c),star=rect(c.querySelector(':scope>.nearby-star'));
          const text=rect(c.querySelector(':scope>.nearby-food-more>details[open] p[lang]')),img=c.querySelector('img');
          return star.right<=card.right+1&&star.right>card.right-5&&text.width>=card.width-4&&
           (!img||rect(img).bottom<=text.top+1&&getComputedStyle(img).borderRadius==='12px')
        }""")
    report['photos']=groups.locator('.nearby-food-picture').evaluate_all('es=>es.map(a=>a.href)')
    report['missing']=body.locator('.nearby-reading-status').text_content()
    report['sections']=groups.evaluate_all("els=>els.map(el=>[el.firstChild.textContent,el.querySelectorAll('article').length])")
    if expandable:first.locator('summary').first.click()
    first.locator(':scope > .nearby-star').click()
    expect(first.locator(':scope > .nearby-star')).to_have_text('★')
    if more.is_enabled():
        more.click()
        check('more')
        assert all(row in report['more'] for row in report['initial'])
        print('added readings',len(report['more'])-len(report['initial']))
    info.click()
    expect(outer.locator('dialog[open]')).to_contain_text('CC BY-SA')
    if report['photos'] or report.get('overview'):
        expect(outer.locator('dialog[open]')).to_contain_text('Mynd:')
        report['credits']=outer.locator('dialog[open]').inner_text()
    p.keyboard.press('Escape')
    groups.last.locator(':scope > summary').click()
    outer.get_by_text('Endurnýja fróðleik',exact=True).click()
    check('refresh')
    assert not groups.last.evaluate('s=>s.open')
    expect(first.locator(':scope > .nearby-star')).to_have_text('★',timeout=45000)
    outer.locator('.nearby-guide-card > .nearby-star').click()
    p.locator('#open + button').click()
    saved=p.locator('.nearby-saved')
    expect(saved.locator('.nearby-shared-credits > button')).to_be_visible()
    if expandable:
        saved.locator('.nearby-reading-card summary').first.click()
        expect(saved.locator('article details p[lang]').first).to_be_visible()
    else:expect(saved.locator('.nearby-reading-card p[lang]').first).to_be_visible()
    if report['photos'] and first.locator('img').count():
        expect(saved.locator('.nearby-reading-card img')).to_be_visible(timeout=45000)
    p.screenshot(path=out/(name+'-saved.png'))
    overview=saved.locator('.nearby-guide-card > details')
    assert not overview.evaluate('e=>e.open')
    overview.locator(':scope > summary').click()
    expect(overview.get_by_text('Endurnýja fróðleik',exact=True)).to_be_enabled(timeout=45000)
    assert not any(t in overview.text_content() for t in ['Las Lajas','Asturian cider culture','Asturias','The Jota'])
    p.keyboard.press('Escape')
    (out/(name+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    assert not errors,errors
    print('PASS',name)
    p.close()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',proxy={'server':os.environ['HTTPS_PROXY']} if os.getenv('HTTPS_PROXY') else None)
    for city,lat,lon in [('Adeje',28.12,-16.73),('Santander',43.4623,-3.81),('Galway',53.272,-9.05),('Brighton',50.8225,-0.1372),('Bristol',51.4545,-2.5879),('Cork',51.8985,-8.4756)]:
        for cat in ['events','outdoors','sights']:
            if len(sys.argv)==1 or city+'-'+cat in sys.argv:run(b,city,lat,lon,cat)
    b.close()
