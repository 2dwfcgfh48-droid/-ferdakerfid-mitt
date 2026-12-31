"""Offline mobile regression for the four entry points and the saved guide."""
import os, runpy
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

h = runpy.run_path(str(Path(__file__).with_name('pr48-cities.py')))
out = Path(os.environ.get('GUIDE_SHOTS', '/tmp/guide-shots'))
out.mkdir(parents=True,exist_ok=True)

def setup(browser, cat, naples=False, rome=False):
    name,qid,cc,country,lat,lon = (('Napólí','Q2634','IT','Q38',40.8518,14.2681) if naples else
                                  ('Adeje','Q353618','ES','Q29',28.12,-16.73))
    if rome:
        name,qid,cc,country,lat,lon='Róm','Q220','IT','Q38',41.9028,12.4964
    h['demo'].__globals__.update(name=name,qid=qid,cc=cc,country=country,lat=lat,lon=lon)
    p=browser.new_page(viewport=dict(width=393,height=852))
    p.set_default_timeout(10000)
    p.route('**/*',h['route'])
    p.route('**/device.js',lambda r:r.fulfill(content_type='text/javascript',body=h['demo']().replace("name+' · prufustaður'","(country_code==='IT'?'🇮🇹 ':'🇪🇸 ')+name")))
    p.goto('http://fixture.test/')
    p.add_style_tag(content='body{padding:0 14px 120vh}')
    # A delayed fixture, never a live provider call.
    if naples or cat=='sights':
        p.evaluate("""qid=>{
          const original=fetch, reply=v=>new Response(JSON.stringify(v));
          const gate=new Promise(r=>window.release=r);
          window.fetch=async(target,opts)=>{
            const u=new URL(target,location.href);
            if(u.hostname==='en.wikivoyage.org'){
              if(u.searchParams.get('action')==='query')return reply({query:{rightsinfo:{url:'https://creativecommons.org/licenses/by-sa/4.0/'}}});
              await gate;
              const text='<h2>Eat</h2><p>Typical dishes and restaurants in the city are discussed here in this general guide to local food.</p><h2>Get around</h2><p>Transport fixture for this destination includes information about local buses and rail connections.</p>';
              return reply({parse:{properties:{wikibase_item:qid},revid:12,text}});
            }
            const r=await original(target,opts);
            if(!u.pathname.endsWith('/'+qid+'.json'))return r;
            const data=await r.json();
            data.entities[qid].sitelinks={enwikivoyage:{title:'Fixture'}};
            return reply(data);
          };
        }""",qid)
    p.locator('#open').click()
    expect(p.locator('[data-nearby-category]')).to_have_count(6)
    if naples:
        p.locator('#panel').screenshot(path=out/'categories.png')
    p.locator('[data-nearby-category='+cat+']').click()
    p.wait_for_function("Math.abs(document.querySelector('#panel').getBoundingClientRect().top)<16",timeout=1800)
    outer=p.locator('#panel .nearby-culture')
    if cat in ('practical','webcams'):
        expect(outer).to_be_hidden()
        return p
    expect(outer).to_be_visible()
    assert not outer.evaluate('e=>e.open')
    outer.locator(':scope > summary').click()
    p.wait_for_function("Math.abs(document.querySelector('.nearby-culture').getBoundingClientRect().top)<16")
    if naples or cat=='sights':
        p.evaluate('window.scrollBy(0,110)')
        y=p.evaluate('scrollY')
        p.evaluate('release()')
    guide=outer.locator('[data-guide]')
    expect(guide).to_have_count(1)
    if naples or cat=='sights':
        assert abs(p.evaluate('scrollY')-y)<2
    info=p.locator('#panel .nearby-shared-credits > button')
    expect(info).to_have_count(1)
    expect(outer.locator('article .nearby-camera-info,.nearby-culture-section .nearby-camera-info')).to_have_count(0)
    expect(outer.locator('summary').filter(has_text='ⓘ')).to_have_count(0)
    expected='Ferðafróðleikur · '+('🇮🇹 ' if cc=='IT' else '🇪🇸 ')+name
    expect(outer.locator('summary').filter(has_text='Ferðafróðleikur')).to_have_text([expected])
    assert not guide.evaluate('e=>e.open')
    primary=outer.locator('.nearby-culture-body > .nearby-culture-section')
    expect(primary).to_have_count({'food':2,'events':3,'sights':4,'outdoors':4}[cat])
    assert primary.evaluate_all('ss=>ss.every(s=>s.open)')
    if cat=='sights':
        expect(guide).to_contain_text('Transport fixture')
    if cat!='food':
        return p
    for title in ('Dæmigerðir réttir','Dæmigerðir drykkir'):
        expect(outer.get_by_text(title,exact=True).locator('..')).to_have_attribute('open','')
    if rome:
        item=outer.locator('.nearby-naples-food').filter(has_text='Pasta alla carbonara')
        expect(item).to_be_visible()
        expect(item.locator('.nearby-food-picture')).to_have_count(0)
        return p
    if not naples:
        info.click()
        modal=outer.locator('.nearby-source-dialog')
        for name in ['Mediterranean diet','UNESCO']:
            expect(modal).to_contain_text(name)
        p.keyboard.press('Escape')
        for name in ['Panaderia Pasteleria Arca de Noe','Horno de Pan']:
            place=p.locator('#panel .nearby-results article').filter(has_text=name)
            expect(place).to_have_count(1)
            place.locator('.nearby-star').click()
        shot(p,outer,'adeje')
        guide.locator(':scope > summary').click()
        adeje(guide)
        shot(p,guide,'adeje-open')
        more=outer.get_by_text('Sækja meira',exact=True)
        if more.is_enabled():more.click()
        adeje(guide)
        outer.get_by_text('Endurnýja fróðleik',exact=True).click()
        adeje(guide)
        guide.locator(':scope > summary').click()
    else:
        for group in primary.all():expect(group.locator('.nearby-naples-food')).to_have_count(3)
        outer.get_by_text('Sækja meira',exact=True).click()
        expect(primary.first.locator('.nearby-naples-food')).to_have_count(4)
        expect(guide).to_contain_text('Typical dishes')
        expect(outer.locator('.nearby-food-section')).to_have_count(2)
        assert 'Typical dishes' not in ''.join(outer.locator('.nearby-food-section').all_text_contents())
        drinks=outer.locator('.nearby-food-section').last
        expect(drinks.locator('.nearby-food-picture img')).to_have_count(3)
        assert drinks.locator('.nearby-food-picture img').evaluate_all("imgs=>imgs.every(i=>i.loading==='eager')")
        shot(p,drinks,'napoli-guide')
        guide.locator(':scope > summary').click()
        expect(guide.get_by_text('Typical dishes',exact=False)).to_be_visible()
        outer.locator('.nearby-shared-credits > button').click()
        expect(outer.locator('dialog[open] a[href*="oldid=12"]')).to_have_count(1)
        modal=outer.locator('dialog[open]')
        expect(modal.locator('li')).to_have_count(8)
        for title in outer.locator('.nearby-food-copy h5').all_text_contents():
            expect(modal).to_contain_text(title)
        expect(modal).to_contain_text('Matseðill')
        p.screenshot(path=out/'napoli-sources.png')
        p.keyboard.press('Escape')
        guide.locator(':scope > summary').click()
        item=outer.locator('.nearby-naples-food').first
        shot(p,outer,'napoli')
        item.locator(':scope > .nearby-star').click()
        expect(item.locator(':scope > .nearby-star')).to_have_attribute('aria-pressed','true')
        food(p,item,'napoli-card')
    outer.locator('.nearby-guide-card > .nearby-star').click()
    expect(outer.locator('.nearby-guide-card > .nearby-star')).to_have_attribute('aria-pressed','true')
    p.locator('#open + button').click()
    saved=p.locator('.nearby-saved')
    if naples:
        food(p,saved.locator('.nearby-naples-food').first,None)
        p.screenshot(path=out/'napoli-saved.png')
        saved.locator(':scope > .nearby-shared-credits > button').click()
        expect(saved.locator('dialog[open]')).to_contain_text('CC BY')
        p.keyboard.press('Escape')
    summary=saved.get_by_text(expected,exact=True)
    expect(summary).to_have_count(1)
    assert not summary.locator('..').evaluate('e=>e.open')
    summary.click()
    expect(saved.locator('summary').filter(has_text='Ferðafróðleikur')).to_have_count(1)
    if naples:
        expect(saved).to_contain_text('Typical dishes')
    else:
        opened=summary.locator('..')
        adeje(opened)
        before=p.evaluate('JSON.stringify([...saved])')
        opened.get_by_text('Endurnýja fróðleik',exact=True).click()
        more=opened.get_by_text('Sækja meira',exact=True)
        expect(opened.get_by_text('Endurnýja fróðleik',exact=True)).to_be_enabled()
        if more.is_enabled():more.click()
        adeje(opened)
        assert p.evaluate('JSON.stringify([...saved])')==before
        for name in ['Panaderia Pasteleria Arca de Noe','Horno de Pan']:
            expect(saved).to_contain_text(name)
    p.keyboard.press('Escape')
    outer.locator(':scope > summary').click()
    expect(p.locator('#panel .nearby-result-bar > .nearby-shared-credits')).to_have_count(1)
    outer.locator(':scope > summary').click()
    expect(info).to_have_count(1)
    expect(outer.locator(':scope > .nearby-shared-credits > button')).to_be_visible()
    return p

def adeje(guide):
    tr=guide.locator('[data-topic="Matarhefðir"]')
    expect(tr).to_contain_text('land (ES) · staðbundin tenging óstaðfest')
    expect(tr).to_contain_text('Mediterranean diet · skráð 2013')
    expect(tr.locator('a[href$="/00884"]')).to_have_count(1)
    expect(guide.locator('[data-topic*="matarstaðir"]')).to_have_count(0)
    for name in ['Panaderia Pasteleria Arca de Noe','Horno de Pan']:
        expect(guide).not_to_contain_text(name)
    expect(guide.locator('img,.nearby-photo-frame')).to_have_count(0)

def shot(p,el,name):
    el.evaluate("e=>e.scrollIntoView({block:'start',behavior:'instant'})")
    el.locator('.nearby-food-picture img').evaluate_all('imgs=>Promise.all(imgs.map(i=>i.decode()))')
    p.screenshot(path=out/(name+'.png'))

def food(p,item,name):
    image=item.locator('img').first
    image.evaluate('i=>i.decode()')
    assert image.evaluate("i=>getComputedStyle(i).borderRadius==='12px'&&getComputedStyle(i).objectFit==='contain'")
    expect(item.locator('[data-food-detail][open]')).to_have_count(0)
    for key in ('availability','history'):
        detail=item.locator('[data-food-detail='+key+']')
        detail.locator('summary').first.click()
        expect(detail).not_to_contain_text('Typical dishes')
        if key=='history' and name:shot(p,item,name)
        for w,h in [(852,393),(393,852)]:
            p.set_viewport_size(dict(width=w,height=h))
            p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
            assert detail.evaluate("""e=>{
              const item=e.closest('article'),box=x=>x.getBoundingClientRect();
              const text=box(e.querySelector('summary + *')),img=box(item.querySelector('img'));
              return text.top>=img.bottom-1 && text.width>=box(item).width-5 && item.scrollWidth<=item.clientWidth+1
            }""")
        detail.locator('summary').first.click()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for cat in os.getenv('CASES','naples rome food practical webcams sights events outdoors').split():
        p=setup(browser,'food' if cat in ('naples','rome') else cat,cat=='naples',cat=='rome')
        print(cat,'OK',flush=True)
        p.close()
    browser.close()
