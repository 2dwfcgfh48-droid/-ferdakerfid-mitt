"""Live Wikimedia only. Local app files and disposable in-memory stars."""
import base64, json, os, re, sys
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

def inspect_cards(p,scope):
    cards=scope.locator('.nearby-food-item')
    assert cards.count()
    for card in cards.all():
        history=card.locator('[data-food-detail=history]')
        expect(history).to_have_count(1)
        assert not history.evaluate('d=>d.open')
        availability=card.locator('[data-food-detail=availability]')
        expect(availability).to_have_count(1)
        assert not availability.evaluate('d=>d.open')
        if card.get_attribute('data-food-subject'):
            expect(availability).to_contain_text('Enginn sölustaður fannst með staðfesta matseðilsheimild')
        assert card.evaluate("""async card=>{
          const tick=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
          const box=e=>e.getBoundingClientRect();
          const img=card.querySelector('.nearby-food-picture img');
          if(img)await img.decode();
          await tick();
          const copy=card.querySelector('.nearby-food-copy'),star=card.querySelector(':scope > .nearby-star');
          const detail=card.querySelector('[data-food-detail=history]');
          const b=box(card),s=box(star),c=box(copy),before=img&&box(img);
          if(Math.abs(s.right-b.right)>4||s.top>b.top+10||s.width<43||card.scrollWidth>card.clientWidth+1)return false;
          if(img?(before.right>c.left||getComputedStyle(img).borderRadius!=='12px'||getComputedStyle(img).objectFit!=='contain'):c.left>b.left+3)return false;
          detail.open=true;await tick();
          // Scroll anchoring and centered dialogs can move the entire row on expansion.
          const t=box(detail.querySelector('p'));
          const ok=t.width>=b.width-5&&t.top>=box(copy).bottom-1&&t.top>=box(detail.firstChild).bottom-1&&
            (!img||(box(img).bottom<=t.top+1&&Math.abs(box(img).height-before.height)<1));
          if(!ok)throw Error(JSON.stringify({b,s,c,t,before,img:img&&box(img),summary:box(detail.firstChild),style:card.style.cssText}));
          detail.open=false;await tick();
          const where=card.querySelector('[data-food-detail=availability]');
          where.open=true;await tick();
          const content=box(where.querySelector('summary + *'));
          const clear=content.width>=b.width-5&&content.top>=box(where.firstChild).bottom-1&&
            (!img||(box(img).bottom<=content.top+1&&Math.abs(box(img).height-before.height)<1));
          where.open=false;await tick();
          return ok&&clear;
        }"""),card.get_attribute('data-credit-name')

    frames=cards.locator(':scope > .nearby-food-picture')
    if frames.count():
        assert frames.evaluate_all('''frames=>frames.every(f=>{
            const first=frames[0].getBoundingClientRect(),b=f.getBoundingClientRect();
            return Math.abs(b.width-first.width)<2&&Math.abs(b.height-first.height)<2;
        })''')

def compare(p,sections,city):
    section=sections.first
    card=section.locator('.nearby-food-item').first
    card.locator('.nearby-food-picture img').first.evaluate('i=>i.decode()')
    hero=p.locator('.nearby-food-hero')
    for state in ('cover','closed','open','availability'):
        detail=card.locator('[data-food-detail='+('availability' if state=='availability' else 'history')+']')
        if state in ('open','availability'):detail.locator(':scope > summary').click()
        (hero if state=='cover' else section).evaluate("s=>s.scrollIntoView({block:'start',behavior:'instant'})")
        p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        assert p.viewport_size==dict(width=393,height=852)
        p.screenshot(path=out/(city+'-'+state+'.png'))
        if state in ('open','availability'):detail.locator(':scope > summary').click()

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
        pages=response.get('query',{}).get('pages',[])
        report['queries'].append(dict(url=request.url,results=len(pages),titles=[row['title'] for row in pages]))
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
       request:async()=>({results:[]}),showArea(){},showPoints(){},clearPoints(){}});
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
        if not os.getenv('FOOD_OUTAGE') and city in ('Adeje','Napólí'):
            hero=outer.locator('.nearby-food-hero')
            expect(hero.locator('img')).to_be_visible(timeout=75000)
            expect(hero.locator('figcaption')).to_contain_text(city)
            assert hero.evaluate('''h=>{
              const i=h.querySelector('img'),b=i.getBoundingClientRect();
              return b.width>=h.clientWidth-1 && Math.abs(b.width/b.height-i.naturalWidth/i.naturalHeight)<0.01 &&
                getComputedStyle(i).borderRadius==='12px' && b.bottom<=h.parentElement.querySelector('.nearby-food-section').getBoundingClientRect().top+1
            }''')
    def check_credit(entry):
        expect(entry).to_contain_text('Mynd: ')
        expect(entry.locator('a[href^="https://creativecommons.org/"]').first).to_be_visible()
        expect(entry.locator('a[href^="https://commons.wikimedia.org/wiki/File:"]').first).to_be_visible()
    def capture(phase):
        if city=='Adeje':
            guide=outer.locator('[data-guide]')
            expect(guide).not_to_contain_text('Asturian cider culture')
            for label in ['Bakarí og aðrir matarstaðir','Panaderia Pasteleria Arca de Noe','Horno de Pan']:
                expect(guide).not_to_contain_text(label)
        for card in outer.locator('[data-food-subject]').all():
            card.scroll_into_view_if_needed()
            expect(card.locator('[data-food-photo]')).not_to_have_attribute('data-food-photo','pending',timeout=60000)
        expect(outer.locator('[data-food-subject] p.nearby-photo-credit')).to_have_count(0)
        outer.locator('.nearby-shared-credits > button').click()
        dialog=outer.locator('dialog[open]')
        cover=outer.locator('.nearby-food-hero a.nearby-food-picture')
        if cover.count():
            url=cover.get_attribute('href')
            assert dialog.locator('a').evaluate_all('(as,url)=>as.filter(a=>a.href===url).length',url)==1
            report['cover']=dict(url=url,title=cover.locator('img').get_attribute('alt'))
        for card in outer.locator('[data-food-subject]:has(.nearby-photo-frame)').all():
            name=card.get_attribute('data-credit-name')
            entry=dialog.locator('section').filter(has=p.get_by_role('heading',name=name,exact=True)).locator('li.nearby-photo-credit')
            expect(entry).to_have_count(1)
            check_credit(entry)
        p.keyboard.press('Escape')
        report['stages'][phase]={}
        for i,section in enumerate(sections.all()):
            title=section.locator(':scope > summary').inner_text()
            rows=section.locator('[data-food-subject]').evaluate_all("""cs=>cs.map(c=>({
              id:c.dataset.foodSubject,name:c.dataset.creditName,scope:c.querySelector('p').innerText,
              photo:c.querySelector('[data-food-photo]').dataset.foodPhoto,revision:c.querySelector('h5 a').href
            }))""")
            print(phase,title,rows)
            report['stages'][phase][title]=rows
            if phase!='more':
                assert len(rows)<=3
                if len(rows)<3:expect(section).to_contain_text(str(len(rows))+' af 3')
            if phase=='initial':
                section.evaluate("s=>s.scrollIntoView({block:'start'})")
                p.screenshot(path=out/(city+str(i)+'-initial.png'))
            if phase=='more':
                section.evaluate("s=>s.scrollIntoView({block:'start'})")
                p.screenshot(path=out/(city+str(i)+'.png'))
    ready()
    if os.getenv('FOOD_OUTAGE') and city!='Napólí':
        expect(outer.locator('.nearby-topic-empty')).to_have_count(2)
        assert all('Ekki tókst að sækja' in t for t in outer.locator('.nearby-topic-empty').all_text_contents())
        print('OUTAGE PASS',city)
        p.close()
        return
    if city=='Napólí':
        inspect_cards(p,outer)
        compare(p,sections,city)
        print('PASS',city)
        p.close()
        return
    capture('initial')
    inspect_cards(p,outer)
    count=len(searches)
    before=outer.locator('[data-food-subject]').count()
    if more.is_enabled():more.click()
    if city=='Adeje':assert outer.locator('[data-food-subject]').count()>before
    print('MORE',outer.locator('.nearby-reading-actions').inner_text())
    assert len(searches)==count
    capture('more')
    if city=='Adeje':compare(p,sections,city)
    inspect_cards(p,outer)

    assert all(section.locator('[data-food-subject]').count() for section in sections.all())
    assert sections.evaluate_all('ss=>ss.every(s=>s.open)')
    assert not outer.locator('[data-guide]').evaluate('s=>s.open')
    assert outer.locator('[data-food-subject]').evaluate_all('cs=>new Set(cs.map(c=>c.dataset.foodSubject)).size===cs.length')
    assert outer.locator('[data-food-subject]').evaluate_all('cs=>cs.every(c=>c.scrollWidth<=c.clientWidth+1)')
    info=outer.locator('.nearby-shared-credits > button')
    info.click()
    modal=outer.locator('dialog[open]')
    for card in outer.locator('[data-food-subject]').all():
        expect(modal).to_contain_text(card.get_attribute('data-credit-name'))
    report['credits']=modal.locator('section').evaluate_all('''ss=>ss.filter(s=>s.querySelector('.nearby-culture-source')).map(s=>({
       text:s.innerText,links:[...s.querySelectorAll('a')].map(a=>a.href)
    }))''')
    assert len(report['credits'])>=outer.locator('[data-food-subject]').count()
    assert modal.locator('.nearby-credit-preview').count()>=outer.locator('[data-food-subject] > .nearby-photo-frame').count()
    print('SOURCES',modal.inner_text()[:700])
    p.keyboard.press('Escape')
    first=sections.first.locator('[data-food-subject]').first
    first.locator('.nearby-star').click()
    expect(first.locator('.nearby-star')).to_have_text('★')
    sections.first.locator(':scope > summary').click()
    outer.get_by_text('Endurnýja fróðleik',exact=True).click()
    ready()
    assert len(searches)>count
    assert not sections.first.evaluate('s=>s.open')
    sections.first.locator(':scope > summary').click()
    capture('refresh')
    for title,rows in report['stages']['more'].items():
        initial=[r['id'] for r in report['stages']['initial'][title]]
        assert initial==[r['id'] for r in rows[:3]]
    # A new search can yield different articles. Verify its own first page and overflow.
    if more.is_enabled():more.click()
    for section in sections.all():
        title=section.locator(':scope > summary').inner_text()
        ids=section.locator('[data-food-subject]').evaluate_all('cs=>cs.map(c=>c.dataset.foodSubject)')
        assert ids[:3]==[r['id'] for r in report['stages']['refresh'][title]]
        assert len(ids)==len(set(ids))
        report.setdefault('afterRefreshMore',{})[title]=ids
    inspect_cards(p,outer)
    expect(first.locator('.nearby-star')).to_have_text('★')
    p.locator('#open + button').click()
    saved=p.locator('.nearby-saved')
    if first.locator('.nearby-photo-frame').count():
        expect(saved.locator('article .nearby-photo-frame img').first).to_be_visible(timeout=60000)
    inspect_cards(p,saved)
    expect(saved.locator('[data-food-detail=history] > p').first).to_have_text(first.locator('[data-food-detail=history] > p').first.text_content())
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
        inspect_cards(p,outer)
    (out/(city+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('PASS',city)
    p.close()

def paired_screenshots(browser):
    p=browser.new_page(viewport={'width':822,'height':920})
    for state in ('cover','closed','open','availability'):
        html="""<!doctype html><meta charset=utf-8><style>body{padding:0 12px 12px;margin:0;background:#102331;color:white;font:16px Arial;display:flex;gap:12px}header{height:56px;display:flex;align-items:center;justify-content:space-between}strong{font-size:21px}span{color:#b4ced8;font-size:14px}img{display:block}</style>"""
        for city in ['Adeje','Napólí']:
            png=base64.b64encode((out/f'{city}-{state}.png').read_bytes()).decode()
            html+=f'<section><header><strong>{city}</strong><span>393 × 852</span></header><img src="data:image/png;base64,{png}"></section>'
        p.set_content(html)
        assert p.evaluate('Array.from(document.images).every(i=>i.naturalWidth===393 && i.naturalHeight===852 && i.width===393)')
        p.screenshot(path=out/(state+'.png'))
    p.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',proxy={'server':os.environ['HTTPS_PROXY']} if os.getenv('HTTPS_PROXY') else None)
        for city in [('Napólí','IT',40.8518,14.2681),('Adeje','ES',28.12,-16.73),('Palermo','IT',38.1157,13.3615)]:
            if len(sys.argv)==1 or city[0] in sys.argv:run(browser,*city)
        if not os.getenv('FOOD_OUTAGE') and (len(sys.argv)==1 or {'Adeje','Napólí'}<=set(sys.argv[1:])):
            paired_screenshots(browser)
        browser.close()
