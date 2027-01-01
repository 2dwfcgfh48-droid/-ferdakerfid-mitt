"""Read the branch's public regional files. Network only for Wikimedia and the catalogued CC0 image."""
import json,os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from live_food import local,root
out=Path(os.getenv('GUIDE_SHOTS','/tmp/coverage72'))
out.mkdir(parents=True,exist_ok=True)
catalog=json.loads((root/'nearby-hub.json').read_text())
events=json.loads((root/'nearby-hub-events.json').read_text())
def check(b,key,guide=False,photo=False,target=None):
    p=b.new_page(viewport={'width':393,'height':852},ignore_https_errors=bool(os.getenv('HTTPS_PROXY')))
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    def route(r):
        if r.request.url.startswith('http://localhost/'):return local(r)
        if photo and os.getenv('OFFLINE') and r.request.url==item['picture']['url']:
            return r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="100" height="60"/>')
        if os.getenv('OFFLINE'):return r.abort()
        if r.request.url.startswith('https://doc.lts.it/') or guide and any(h in r.request.url for h in ['.wikidata.org/','.wikipedia.org/','.wikivoyage.org/','.wikimedia.org/']):return r.continue_()
        return r.abort()
    p.route('**/*',route)
    p.goto('http://localhost/')
    for lib in ['reviewed','open']:p.add_script_tag(url='http://localhost/nearby-'+lib+'.js')
    x,y=11.35,46.5
    day=events['reviewedOn']
    if target:
        item=next(r for r in catalog['rows'] if r['name']==target)
        x,y=item['x'],item['y']
    if photo:
        item=next(r for r in catalog['rows'] if r.get('picture'))
        x,y=item['x'],item['y']
        day=day[:4]+'-07-01'
    p.evaluate("""s=>{
      const saved=window.testSaved=new Map();
      NearbyDiscovery.mount({host:document.querySelector('#panel'),button:document.querySelector('#open'),
       context:()=>({owner:'local',tripId:'local',stopId:'city',stops:[{id:'city',...s}]}),
       store:{list:async()=>[...saved.values()],set:async(t,row,remove)=>remove?saved.delete(row.item_key):saved.set(row.item_key,row)},
       request:async()=>{throw Error('offline')},showArea(){},showPoints(){},clearPoints(){}});
    }""",dict(name=item['name'] if photo else 'Bolzano',label=item['name'] if photo else 'Bolzano',country_code='IT',latitude=y,longitude=x,start_date=day,end_date=day))
    p.locator('#open').click()
    p.locator('[data-nearby-category='+key+']').click()
    p.wait_for_selector('#panel:not([aria-busy])')
    cards=p.locator('#panel .nearby-results article[data-nearby-result]')
    label=key+('-guide' if guide else '-photo' if photo else '')
    print(label,cards.count(),cards.first.inner_text(timeout=5000)[:110],flush=True)
    info=p.locator('#panel .nearby-shared-credits > button:visible')
    if guide:
        outer=p.locator('.nearby-culture')
        outer.locator(':scope>summary').click()
        details=outer.locator('[data-guide]')
        expect(details).to_have_count(1,timeout=105000)
        assert not details.evaluate('d=>d.open')
        details.locator(':scope>summary').click()
        expect(details).to_contain_text('Úr opnum skrám')
        if key=='outdoors':
            expect(outer.locator('.nearby-culture-body > .nearby-culture-section').nth(1)).to_contain_text('upphafspunktur hjólaleiðar')
        details.evaluate("d=>d.scrollIntoView({block:'start'})")
        star=outer.locator('.nearby-guide-card > .nearby-star')
    else:
        first=cards.first
        if target:
            first=cards.filter(has_text=target).first
            expect(first).to_contain_text(item['labels'][key])
        if photo:
            first=cards.filter(has_text=item['name']).first
            expect(first.locator('img.nearby-place-photo')).to_be_visible(timeout=35000)
        if key=='webcams':
            expect(first.locator('a[href*="feratel.com/en/webcams"]')).to_have_count(1)
        if key=='sights':
            first=cards.filter(has_text='Lýsing · Á ensku').first
            first.locator('summary').first.click()
            first.get_by_text('Lýsing · Á ensku',exact=True).click()
        first.evaluate("d=>d.scrollIntoView({block:'start'})")
        star=first.locator('.nearby-star').first
    expect(info).to_have_count(1)
    if key=='sights' and not guide:
        item=next(r for r in catalog['rows'] if r.get('text') and r['text'] in first.text_content())
    def verify(panel):
        dialog=panel.locator('dialog[open]')
        links=dialog.locator('a').evaluate_all('as=>as.map(a=>a.href)')
        for ident in [item['id'],*item.get('aliases',[])]:
            assert any(url.endswith('/'+ident[4:]) for url in links),ident
        if photo:
            assert item['picture']['author'] in dialog.inner_text() and 'CC0' in dialog.inner_text()
            assert panel.locator('img.nearby-place-photo').first.evaluate('i=>i.src')==item['picture']['url']
    inspect=photo or target or key=='sights' and not guide
    if inspect:
        info.click()
        verify(p.locator('#panel'))
        p.keyboard.press('Escape')
    p.screenshot(path=out/(label+'.png'))
    star.click()
    expect(star).to_have_text('★')
    p.locator('#open + button').click()
    saved=p.locator('.nearby-saved')
    expect(saved.locator('.nearby-star').first).to_have_text('★')
    if inspect:
        p.keyboard.press('Escape')
        p.locator('#open + button').click()
        expect(saved.locator('.nearby-star').first).to_have_text('★')
        if target:expect(saved).to_contain_text(item['labels'][key])
        if key=='sights':expect(saved).to_contain_text(item['text'])
    if key=='events':
        assert p.evaluate('()=>[...testSaved.values()][0].snapshot.calendarUntil')==events['items'][0]['validUntil']
        p.keyboard.press('Escape')
        p.clock.set_fixed_time('2035-01-01T12:00:00Z')
        p.locator('#open + button').click()
        expect(saved).to_contain_text('Gildistími vistaðrar dagskrár er liðinn')
    if guide:
        d=saved.locator('.nearby-guide-card > details')
        d.locator(':scope>summary').click()
        expect(d).to_contain_text('Úr opnum skrám',timeout=70000)
    if photo:expect(saved.locator('img.nearby-place-photo').first).to_be_visible(timeout=20000)
    if key=='sights' and not guide:expect(saved.get_by_text('Lýsing · Á ensku',exact=True)).to_have_count(1)
    if key=='webcams':expect(saved.locator('a[href*="feratel.com/en/webcams"]')).to_have_count(1)
    saved.locator('.nearby-shared-credits > button').click()
    credits=saved.locator('dialog[open]').inner_text()
    assert 'Open Data Hub' in credits or 'CC0' in credits,credits[:240]
    if inspect:verify(saved)
    assert not errors,errors
    print('PASS',label,flush=True)
    p.close()

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',proxy={'server':os.environ['HTTPS_PROXY']} if os.getenv('HTTPS_PROXY') else None)
    for arg in sys.argv[1:] or ['sights','food','practical','outdoors','events','webcams','outdoors-photo']:
        check(b,arg.split('-')[0],arg.endswith('-guide'),arg.endswith('-photo'),{'outdoors-park':'Talvera Promenade','practical-shop':'Waltherpark','sights-castle':'Hocheppan Castle'}.get(arg))
    b.close()
