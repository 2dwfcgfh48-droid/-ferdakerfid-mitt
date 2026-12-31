"""Live Wikimedia only. Local app files and disposable in-memory stars."""
import json, os, re, sys
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from playwright.sync_api import sync_playwright,expect

root=Path(__file__).resolve().parents[2]
out=Path(os.getenv('FOOD_SHOTS','/tmp/livefood'))
out.mkdir(exist_ok=True,parents=True)
styles=''.join(re.findall(r'<style>.*?</style>',(root/'index.html').read_text().split('</head>')[0],re.S))
html='<!doctype html><meta charset="utf-8">'+styles+'<link rel="stylesheet" href="/nearby-discovery.css"><button id="open">Uppgötva nágrennið</button><section id="panel"></section>'
for lib in ['food-data','photos','culture','favorites','discovery']:
    html+='<script src="/nearby-'+lib+'.js"></script>'

def local(route):
    path=urlsplit(route.request.url).path
    if path=='/':return route.fulfill(content_type='text/html',body=html)
    if re.fullmatch('/nearby-[a-z-]+\\.(js|css|json)',path) and (root/path[1:]).exists():
        return route.fulfill(path=root/path[1:])
    route.abort()

def run(browser,city,cc,lat,lon):
    p=browser.new_page(viewport=dict(width=393,height=852),ignore_https_errors=bool(os.getenv('HTTPS_PROXY')))
    p.on('pageerror',lambda e:print('ERROR',str(e)[:140]))
    p.on('requestfailed',lambda r:print('FAIL',r.failure,r.url[:90]))
    searches=[]
    report={'destination':city,'queries':[],'stages':{}}
    def log(r):
        u=urlsplit(r.url)
        if u.hostname=='localhost':return
        q=parse_qs(u.query)
        print(r.status,u.hostname,q.get('gsrsearch',q.get('titles',q.get('ids',[u.path.split('/')[-1] or q.get('action')])))[0][:95])
        if 'gsrsearch' in q:searches.append(r.url)
    p.on('response',log)
    def evidence(request):
        u=urlsplit(request.url)
        q=parse_qs(u.query)
        if 'gsrsearch' not in q:return
        response=request.response().json()
        print('SEARCH',q['gsrsearch'][0],len(response.get('query',{}).get('pages',[])))
        report['queries'].append(dict(url=request.url,results=len(response.get('query',{}).get('pages',[]))))
    p.on('requestfinished',evidence)
    p.route('http://localhost/**',local)
    if os.getenv('FOOD_OUTAGE'):
        # A network failure only. No injected provider responses.
        p.route('**/w/api.php?*gsrsearch=*',lambda route:route.abort('failed'))
    p.goto('http://localhost/')
    p.evaluate("""s=>{
      const saved=new Map();
      NearbyDiscovery.mount({host:document.querySelector('#panel'),button:document.querySelector('#open'),
       context:()=>({owner:'local',tripId:'local',stopId:'city',stops:[{id:'city',...s}]}),
       store:{list:async()=>[...saved.values()],set:async(t,row,remove)=>remove?saved.delete(row.item_key):saved.set(row.item_key,row)},
       request:async()=>null,showArea(){},showPoints(){},clearPoints(){}});
    }""",dict(name=city,label=city,country_code=cc,latitude=lat,longitude=lon))
    p.locator('#open').click()
    p.locator('[data-nearby-category=food]').click()
    outer=p.locator('.nearby-culture')
    outer.locator(':scope > summary').click()
    sections=outer.locator('.nearby-culture-body > .nearby-culture-section')
    more=outer.get_by_text('Sækja meira',exact=True)
    def ready():
        p.wait_for_selector('.nearby-culture-body:not([aria-busy]) > *',state='attached',timeout=120000)
        print(city,outer.inner_text()[:500])
        expect(sections).to_have_count(2)
        expect(outer.locator('[data-guide]')).to_have_count(1)
        expect(p.locator('#panel .nearby-shared-credits > button')).to_have_count(1)
    def check_credit(entry):
        expect(entry).to_contain_text('Mynd: ')
        expect(entry.locator('a[href^="https://creativecommons.org/"]').first).to_be_visible()
        expect(entry.locator('a[href^="https://commons.wikimedia.org/wiki/File:"]').first).to_be_visible()
    def capture(phase):
        for card in outer.locator('.nearby-specialty').all():
            card.scroll_into_view_if_needed()
            expect(card.locator('[data-food-photo]')).not_to_have_attribute('data-food-photo','pending',timeout=60000)
        expect(outer.locator('.nearby-specialty p.nearby-photo-credit')).to_have_count(0)
        outer.locator('.nearby-shared-credits > button').click()
        dialog=outer.locator('dialog[open]')
        for card in outer.locator('.nearby-specialty:has(.nearby-photo-frame)').all():
            name=card.get_attribute('data-credit-name')
            entry=dialog.locator('section').filter(has=p.get_by_role('heading',name=name,exact=True)).locator('li.nearby-photo-credit')
            expect(entry).to_have_count(1)
            check_credit(entry)
        p.keyboard.press('Escape')
        report['stages'][phase]={}
        for i,section in enumerate(sections.all()):
            title=section.locator(':scope > summary').inner_text()
            rows=section.locator('.nearby-specialty').evaluate_all("""cs=>cs.map(c=>({
              id:c.dataset.foodSubject,name:c.dataset.creditName,scope:c.querySelector('p').textContent,
              photo:c.querySelector('[data-food-photo]').dataset.foodPhoto,revision:c.querySelector('a').href
            }))""")
            print(phase,title,rows)
            report['stages'][phase][title]=rows
            if phase=='more':
                section.evaluate("s=>s.scrollIntoView({block:'start'})")
                p.screenshot(path=out/(city+str(i)+'.png'))
    ready()
    if os.getenv('FOOD_OUTAGE'):
        expect(outer.locator('.nearby-topic-empty')).to_have_count(2)
        assert all('Ekki tókst að sækja' in t for t in outer.locator('.nearby-topic-empty').all_text_contents())
        print('OUTAGE PASS',city)
        p.close()
        return
    capture('initial')
    count=len(searches)
    before=outer.locator('.nearby-specialty').count()
    more.click()
    assert outer.locator('.nearby-specialty').count()>before
    print('MORE',outer.locator('.nearby-reading-actions').inner_text())
    assert len(searches)==count
    capture('more')
    assert all(section.locator('.nearby-specialty').count() for section in sections.all())
    assert sections.evaluate_all('ss=>ss.every(s=>s.open)')
    assert not outer.locator('[data-guide]').evaluate('s=>s.open')
    assert outer.locator('.nearby-specialty').evaluate_all('cs=>new Set(cs.map(c=>c.dataset.foodSubject)).size===cs.length')
    assert outer.locator('.nearby-specialty').evaluate_all('cs=>cs.every(c=>c.scrollWidth<=c.clientWidth+1)')
    info=outer.locator('.nearby-shared-credits > button')
    info.click()
    modal=outer.locator('dialog[open]')
    for card in outer.locator('.nearby-specialty').all():
        expect(modal).to_contain_text(card.get_attribute('data-credit-name'))
    report['credits']=modal.locator('section').evaluate_all('''ss=>ss.filter(s=>s.querySelector('.nearby-culture-source')).map(s=>({
       text:s.innerText,links:[...s.querySelectorAll('a')].map(a=>a.href)
    }))''')
    assert len(report['credits'])>=outer.locator('.nearby-specialty').count()
    assert modal.locator('.nearby-credit-preview').count()>=outer.locator('.nearby-specialty > .nearby-photo-frame').count()
    print('SOURCES',modal.inner_text()[:700])
    p.keyboard.press('Escape')
    first=sections.first.locator('.nearby-specialty').first
    first.locator('.nearby-star').click()
    expect(first.locator('.nearby-star')).to_have_text('★')
    sections.first.locator(':scope > summary').click()
    outer.get_by_text('Endurnýja fróðleik',exact=True).click()
    ready()
    assert len(searches)>count
    assert not sections.first.evaluate('s=>s.open')
    sections.first.locator(':scope > summary').click()
    capture('refresh')
    expect(first.locator('.nearby-star')).to_have_text('★')
    p.locator('#open + button').click()
    saved=p.locator('.nearby-saved')
    if first.locator('.nearby-photo-frame').count():
        expect(saved.locator('article .nearby-photo-frame img').first).to_be_visible(timeout=60000)
    expect(saved.locator('.nearby-shared-credits > button')).to_have_count(1)
    saved.locator('.nearby-shared-credits > button').click()
    expect(saved.locator('dialog[open]')).to_contain_text('CC BY-SA')
    expect(saved.locator('article p.nearby-photo-credit')).to_have_count(0)
    if saved.locator('article .nearby-photo-frame').count():
        entry=saved.locator('dialog[open] li.nearby-photo-credit')
        expect(entry.locator('strong')).to_have_text(first.get_attribute('data-credit-name'))
        check_credit(entry)
    p.keyboard.press('Escape')
    p.keyboard.press('Escape')
    expect(saved).to_be_hidden()
    for w,h,size in [(852,393,100),(393,852,150)]:
        p.set_viewport_size(dict(width=w,height=h))
        p.evaluate("size=>document.documentElement.style.fontSize=size+'%'",size)
        assert outer.locator('.nearby-specialty').evaluate_all('cs=>cs.every(c=>c.scrollWidth<=c.clientWidth+1)')
    (out/(city+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('PASS',city)
    p.close()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',proxy={'server':os.environ['HTTPS_PROXY']} if os.getenv('HTTPS_PROXY') else None)
    for city in [('Adeje','ES',28.12,-16.73),('Palermo','IT',38.1157,13.3615)]:
        if len(sys.argv)==1 or city[0] in sys.argv:run(browser,*city)
    browser.close()
