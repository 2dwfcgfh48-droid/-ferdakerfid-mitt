"""Exercise the app's discovery buttons, search cards and shared store adapter offline."""
from pathlib import Path
import os
import re
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[2]
app = re.sub(r'^import .*?;\n|^const SUPABASE_.*?;\n', '', (root/'index.html').read_text(), flags=re.M)
app = app.replace('const supabase=createClient(SUPABASE_URL,SUPABASE_KEY);', """
const supabase={from(table){
 const op={table};
 const q={select(){return this},eq(k,v){op[k]=v;return this},order(){return this},
 range(){return fixtureQuery({...op,method:'list'})},delete(){op.method='remove';return this},
 then(ok,fail){return fixtureQuery(op).then(ok,fail)},
 upsert(row,options){return fixtureQuery({table,method:'add',...row,options})}};
 return q;
}};
""")
app = app.replace('\ninit();', """
window.testTheme=theme=>applySettings({theme});
window.maplibregl={Marker:class{setLngLat(){return this}addTo(){return this}remove(){}}};
state.map={easeTo:options=>window.focusedPoint=options.center};
window.switchFixture=trip=>{
 nearbyDiscovery.reset();state.user={id:actor};state.trip={id:trip};
 state.stops=[{id:'dest',name:'Prufuborg',latitude:60,longitude:10,country_code:'IS'}];
 nearbyDiscovery.contextChanged();
};
switchFixture('shared');
for(let el=$('nearbyOpenBtn');el;el=el.parentElement){el.classList.remove('hidden');el.style.display='block'}
""")
categories = ['sights','events','food','outdoors','webcams','practical']
rows = {}
writes = []

def query(actor, op):
    assert op['table']=='nearby_favorites',op
    trip=op['trip_id']
    if actor=='outside' or trip=='private' and actor!='first':
        return {'error':'denied'}
    if op['method']=='list':
        return {'data':[r for (t,_,_),r in rows.items() if t==trip]}
    key=(trip,op['category'],op['item_key'])
    writes.append((actor,key))
    if op['method']=='add':
        assert op['options']=={'ignoreDuplicates':True,'onConflict':'trip_id,category,item_digest'}
        rows.setdefault(key,{k:op[k] for k in ('category','item_key','snapshot')})
    else:
        rows.pop(key,None)
    return {'error':None}

def route(req):
    u=urlsplit(req.request.url)
    if u.netloc!='fixture.test':
        return req.abort()
    path=u.path.lstrip('/')
    if not path:
        return req.fulfill(content_type='text/html',body=app)
    if path=='nearby-reviewed.js':
        return req.fulfill(content_type='text/javascript',body="""
window.NearbyReviewed={today:()=>'2026-12-05',isDay:x=>!!x,
 search:async({category})=>({results:[{id:category+'-'+variant,name:'Prufa '+category,
 latitude:window.fixtureLat??60,longitude:10,wikidata:window.fixtureQid,kind:category==='events'?'event':'sight',source:category==='practical'?null:'https://fixture.example/source',
 dates:category==='events'?[eventDay]:undefined}]})};
""")
    if path.endswith(('.css','.js')) and '/' not in path and (root/path).is_file():
        return req.fulfill(content_type='text/css' if path.endswith('.css') else 'text/javascript',body=(root/path).read_bytes())
    return req.abort()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    def device(actor):
        ctx=browser.new_context(viewport={'width':393,'height':852},service_workers='block')
        ctx.route('**/*',route)
        ctx.expose_function('fixtureQuery',lambda op:query(actor,op))
        ctx.add_init_script(f"window.actor='{actor}';window.variant=1;window.eventDay='2026-12-05'")
        page=ctx.new_page()
        page.goto('http://fixture.test/')
        return page
    first,second=device('first'),device('second')
    def collection(p):return p.locator('.nearby-saved')
    def outer(p):return p.locator('#nearbyOpenBtn + button')
    def inner(p):return p.locator('#nearbyPanel .nearby-toolbar + button')
    def open_results(p,cat):
        p.locator('[data-nearby-category='+cat+']').click()
        return p.locator('.nearby-result .nearby-star').first
    def back(p):p.locator('.nearby-toolbar button').first.click()
    for p in (first,second):p.locator('#nearbyOpenBtn').click()
    first.evaluate("fixtureQid='Q12345'")
    second.evaluate("fixtureQid='Q12345';variant=8")
    a,b=open_results(first,'food'),open_results(second,'food')
    expect(a).to_have_text('☆')
    a.evaluate('b=>{b.click();b.click()}')
    b.click()
    assert len(rows)==1 and len(writes)==2
    first.evaluate('fixtureQid=null')
    second.evaluate('fixtureQid=null')
    back(first)
    for cat in categories:
        if cat=='food':continue
        b=open_results(first,cat);b.click();expect(b).to_have_css('color','rgb(255, 220, 66)');b.click();expect(b).to_have_attribute('aria-pressed','false');b.click();back(first)
    for btn in (inner(first),outer(first)):expect(btn).to_have_text('⭐ Geymt til seinna (6)')
    first.evaluate('variant=2')
    expect(open_results(first,'events')).to_have_text('★')
    back(first);first.evaluate("eventDay='2026-12-06'")
    open_results(first,'events').click();back(first)
    expect(outer(first)).to_have_text('⭐ Geymt til seinna (7)')
    inner(first).click()
    d=collection(first)
    for cat in categories:
        d.locator('select').select_option(cat)
        expect(d.locator('article')).to_have_count(2 if cat=='events' else 1)
    d.locator('article summary').click()
    expect(d.get_by_text('Sýna á korti')).to_be_visible()
    expect(d.get_by_text('Heimild ↗')).to_have_count(0)
    assert d.bounding_box()['width']<=393
    assert 'destination=60%2C10' in d.get_by_text('Leiðsögn í Google Maps ↗').get_attribute('href')
    d.get_by_text('Sýna á korti').click()
    assert first.evaluate('focusedPoint')==[10,60]
    first.reload();outer(first).click();expect(collection(first).locator('article')).to_have_count(7)
    collection(first).get_by_text('Loka',exact=True).click()
    outer(second).click()
    coll=collection(second);coll.locator('select').select_option('food')
    coll.locator('.nearby-star').click();expect(outer(second)).to_have_text('⭐ Geymt til seinna (6)')
    coll.get_by_text('Loka',exact=True).click()
    first.locator('#nearbyOpenBtn').click();expect(open_results(first,'food')).to_have_text('☆')
    back(first);open_results(first,'outdoors').click()
    expect(outer(first)).to_have_text('⭐ Geymt til seinna (5)')
    first.evaluate("switchFixture('private')");outer(first).click()
    expect(collection(first).locator('article')).to_have_count(0)
    expect(outer(first)).to_have_text('⭐ Geymt til seinna (0)')
    outsider=device('outside');outer(outsider).click()
    expect(collection(outsider).get_by_text('Ekki tókst',exact=False)).to_be_visible()
    assert len(rows)==5
    first.evaluate("switchFixture('private');fixtureQid='Q12345'")
    first.locator('#nearbyOpenBtn').click()
    sight=open_results(first,'sights');sight.click()
    expect(outer(first)).to_have_text('⭐ Geymt til seinna (1)')
    back(first);first.evaluate('variant=3')
    sight=open_results(first,'sights');expect(sight).to_have_text('★')
    sight.click();expect(outer(first)).to_have_text('⭐ Geymt til seinna (0)')
    sight.click()
    back(first);first.evaluate("fixtureLat=60.001")
    expect(open_results(first,'sights')).to_have_text('☆')
    back(first);first.evaluate("fixtureLat=60;variant=4;fixtureQid='Q12346'")
    expect(open_results(first,'sights')).to_have_text('☆')
    back(first);first.evaluate("variant=5;fixtureQid=null")
    expect(open_results(first,'sights')).to_have_text('☆')
    # Restore the old provider-key row, and add a separate cultural subject with the same QID.
    old=next(r for (t,_,_),r in rows.items() if t=='private')
    rows.pop(('private','sights',old['item_key']))
    old['snapshot'].pop('providerId',None)
    for item_key,snapshot in [('provider-old',old['snapshot']),('Q12345',{'name':'Prufa sights','wikidata':'Q12345','subject':True})]:
        rows['private','sights',item_key]={'category':'sights','item_key':item_key,'snapshot':snapshot}
    before=len(writes)
    first.evaluate("switchFixture('private');fixtureQid='Q12345';variant=6")
    first.locator('#nearbyOpenBtn').click()
    sight=open_results(first,'sights');expect(sight).to_have_text('★')
    assert len(writes)==before
    sight.click()
    assert ('private','sights','provider-old') not in rows and ('private','sights','Q12345') in rows
    expect(sight).to_have_text('☆')
    sight.click();outer(first).click()
    collection(first).locator('article').filter(has_text='Prufuborg').locator('.nearby-star').click()
    expect(outer(first)).to_have_text('⭐ Geymt til seinna (1)')
    # The existing food-culture fixture supplies a reviewed dish and drink with licensed images.
    culture=browser.new_page(viewport={'width':393,'height':852})
    def culture_route(req):
        path=urlsplit(req.request.url).path.lstrip('/')
        if path=='':
            html=(root/'tests/nearby/device.html').read_text().replace('<script src="./nearby-discovery.js">',
                '<script src="./nearby-favorites.js"></script><script src="./nearby-discovery.js">')
            style=re.search(r'<style>.*?</style>',app,re.S).group()
            html=html.replace('<link rel="stylesheet"',style+'<link rel="stylesheet"',1)
            return req.fulfill(content_type='text/html',body=html)
        if path=='device.js':
            js=(root/'tests/nearby/device.js').read_text().replace('host:panel,', """host:panel,
              store:{list:async()=>[...fixtureFood.values()],set:async(t,r,remove)=>{
               if(remove)fixtureFood.delete(r.item_key);else fixtureFood.set(r.item_key,r)}},
            """)
            return req.fulfill(content_type='text/javascript',body='const fixtureFood=new Map();'+js)
        return route(req)
    culture.route('**/*',culture_route)
    culture.goto('http://fixture.test/')
    culture.locator('#open').click();culture.locator('[data-nearby-category=food]').click()
    culture.locator('.nearby-culture > summary').click()
    for group in culture.locator('.nearby-food-section').first, culture.locator('.nearby-food-section').nth(1):
        b=group.locator('.nearby-food-item > .nearby-star').first
        b.click();expect(b).to_have_css('color','rgb(255, 220, 66)')
        b.click();expect(b).to_have_attribute('aria-pressed','false');b.click()
    item=culture.locator('.nearby-food-item').first
    toggle=item.locator(':scope > .nearby-star')
    for theme in ('light','cockpit'):
        first.evaluate('t=>testTheme(t)',theme)
        palette=first.evaluate('()=>[document.documentElement.style.cssText,document.body.className]')
        culture.evaluate('([vars,classes])=>{document.documentElement.style.cssText=vars;document.body.className=classes}',palette)
        toggle.click()
        expect(toggle).to_have_text('☆')
        neutral={'light':'rgb(244, 247, 248)','cockpit':'rgb(16, 40, 51)'}[theme]
        expect(toggle).to_have_css('background-color',neutral)
        expect(toggle).to_have_css('color','rgb(237, 245, 247)' if theme=='cockpit' else 'rgb(18, 35, 44)')
        if theme=='cockpit':
            assert max(map(int,re.findall(r'\d+',neutral)[:3]))<128
            if os.environ.get('NEARBY_CARD_SCREENSHOT'):
                item.screenshot(path=Path(os.environ['NEARBY_CARD_SCREENSHOT']).with_name('napoli-ovistad.png'))
        toggle.click()
        expect(toggle).to_have_css('color','rgb(255, 220, 66)')
        expect(toggle).to_have_css('background-color','rgb(36, 52, 71)')
        box=toggle.bounding_box();assert box['width']==44 and box['height']==44
    for width in (320,393,1024):
        culture.set_viewport_size({'width':width,'height':852})
        photo=item.locator('img').bounding_box();box=item.bounding_box()
        assert abs(photo['x']-box['x'])<2 and abs(photo['height']-box['height'])<=2
        expect(item.locator(':scope > .nearby-star')).to_have_css('color','rgb(255, 220, 66)')
        notices=culture.locator('.nearby-food-section').first.locator('.nearby-list-credits')
        notices.locator('summary').click();expect(notices.locator('li').first).to_be_visible();notices.locator('summary').click()
        for detail in item.locator('.nearby-food-detail').all():
            detail.locator('summary').click();assert detail.evaluate('e=>e.open');detail.locator('summary').click()
        if width==393 and os.environ.get('NEARBY_CARD_SCREENSHOT'):
            item.screenshot(path=Path(os.environ['NEARBY_CARD_SCREENSHOT']).with_name('napoli-rettur.png'))
    culture.locator('#open + button').click()
    dishes=collection(culture)
    expect(dishes.locator('article')).to_have_count(2)
    expect(dishes.locator('article img').first).to_be_visible()
    dishes.get_by_label('Myndheimildir',exact=True).click()
    expect(dishes.locator('.nearby-list-credits li')).to_have_count(2)
    expect(dishes.locator('.nearby-list-credits')).to_contain_text('Kos88')
    dishes.get_by_label('Myndheimildir',exact=True).click()
    saved=dishes.locator('article').first
    assert abs(saved.locator('img').bounding_box()['height']-saved.bounding_box()['height'])<=2
    expect(saved.locator('.nearby-star')).to_have_css('color','rgb(255, 220, 66)')
    dishes.locator('article summary').first.click()
    expect(dishes.get_by_text('Heimild ↗').first).to_be_visible()
    expect(dishes.get_by_text('Sýna á korti')).to_have_count(0)
    sample=("This fictional coastal landmark overlooks a sheltered harbour. "
            "Visitors can follow the old stone walkway to a courtyard where the harbour wall meets the shore. "
            "From the upper terrace the path turns inland through a small garden before returning to the water. "
            "This passage was written for the layout test and describes an invented setting.")
    for cat,long_text,has_photo in [('sights',True,True),('outdoors',True,True),('sights',False,True),('sights',True,False)]:
        culture.reload()
        culture.evaluate((root/'tests/nearby/narrative-fixture.js').read_text(),{
            'category':cat,'passage':sample if long_text else sample.split('. ')[0]+'.','hasPhoto':has_photo})
        culture.route('**/Narrative_fixture.png',lambda r:r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 180"><rect width="320" height="180" fill="#588a9e"/><path d="M0 140L76 83l82 38 65-55 97 60v54H0" fill="#295361"/><text x="16" y="160" fill="white">Tilbúin mynd</text></svg>'))
        culture.locator('#open').click();culture.locator('[data-nearby-category='+cat+']').click()
        culture.locator('.nearby-culture > summary').click()
        section=culture.locator('.nearby-culture-section').filter(has=culture.get_by_text(
            'Vinsælir staðir' if cat=='sights' else 'Náttúrustaðir við áfangastað',exact=True)).first
        section.locator(':scope > summary').click(timeout=30000)
        article=section.locator('.nearby-landmark-item').first
        text=article.locator('.nearby-food-copy > .nearby-culture-original p[lang=en]')
        expect(text).to_contain_text('fictional coastal landmark',timeout=30000)
        expect(article.locator('.nearby-food-copy > .nearby-culture-original strong')).to_have_text('Á ensku')
        expect(text).to_have_text(sample if long_text else sample.split('. ')[0]+'.')
        expect(article.get_by_role('link',name='Texti: höfundar Wikipedia').first).to_have_attribute('href','https://en.wikipedia.org/w/index.php?oldid=903')
        if cat=='sights':
            history=article.locator('.nearby-food-detail').first
            history.locator('summary').click();assert history.evaluate('e=>e.open')
            history.locator('summary').click()
        button=article.get_by_role('button',name='Afrita texta').first
        button.click()
        expect(article.locator('.nearby-culture-original [role=status]').first).to_contain_text(re.compile('afritaður|valinn'))
        if has_photo:
            credits=section.get_by_label('Myndheimildir',exact=True)
            credits.click();expect(section.locator('.nearby-photo-sources li')).to_contain_text('Prufuhöfundur');credits.click()
        for width in (320,393,1024):
            culture.set_viewport_size({'width':width,'height':852})
            frame=article.locator(':scope > .nearby-photo-frame')
            if not has_photo:
                expect(frame).to_have_count(0)
                assert text.bounding_box()['width']>=article.bounding_box()['width']*.94
                continue
            expect(frame).to_be_visible(timeout=15000)
            picture=frame.bounding_box();copy=text.bounding_box();box=article.bounding_box()
            if long_text:
                assert copy['y']>=picture['y']+picture['height'] and copy['width']>=box['width']*.94
                assert picture['width']>box['width']*.75 and picture['height']<=picture['width']*9/16+1
                star=article.locator(':scope > .nearby-star')
                assert star.bounding_box()['x']>=picture['x']+picture['width']
                star.click();expect(star).to_have_text('★');star.click()
                if cat=='sights' and os.environ.get('NEARBY_CARD_SCREENSHOT'):
                    article.screenshot(path=Path(os.environ['NEARBY_CARD_SCREENSHOT']).with_name(f'narrative-{width}.png'))
            else:assert copy['x']>=picture['x']+picture['width']
    # Real search and photo rendering with isolated Commons and Wikidata responses.
    layout=device('first')
    title='Tónleikar og markaður í gamla leikhúsinu við höfnina'
    def claim(v):
        return [{'rank':'normal','mainsnak':{'snaktype':'value','datavalue':{'value':v}}}]
    entity={'id':'Q40','type':'item','labels':{'is':{'value':title}},'claims':{
        'P625':claim({'latitude':60,'longitude':10,'globe':'http://www.wikidata.org/entity/Q2'}),
        'P18':claim('Fixture.png')}}
    layout.route('https://www.wikidata.org/wiki/Special:EntityData/Q40.json',
                 lambda r:r.fulfill(json={'entities':{'Q40':entity}}))
    source='https://commons.wikimedia.org/wiki/File:Fixture.png'
    license='https://creativecommons.org/licenses/by-sa/4.0/'
    thumb='https://upload.wikimedia.org/wikipedia/commons/thumb/f/ff/Fixture.png'
    extra_credit=False
    garibaldi=False
    def commons(r):
        page={'ns':6,'pageid':42,'title':'File:Fixture.png','imageinfo':[{'mime':'image/png',
              'descriptionurl':source,'thumburl':thumb,'extmetadata':{'Artist':{'value':'Prufuhöfundur'},
              'LicenseShortName':{'value':'CC BY-SA 4.0'},'LicenseUrl':{'value':license}}}]}
        if 'Other.png' in r.request.url:
            page['title']='File:Other.png'
            page['imageinfo'][0].update(descriptionurl=source.replace('Fixture.png','Other.png'),thumburl=thumb.replace('Fixture.png','Other.png'))
        if extra_credit:
            meta=page['imageinfo'][0]['extmetadata']
            meta.update(Artist={'value':'Photograph by <a rel="author" href="https://commons.wikimedia.org/wiki/User:Fixture">Prufuhöfundur</a> (<a href="https://www.fixture.example/">www.fixture.example</a>)'},Credit={'value':'Own work'},CopyrightNotice={'value':'© 2026 Prufuhöfundur'},LicenseShortName={'value':'CC BY 4.0'})
            if extra_credit is True:
                meta['Attribution']={'value':'Display credit directly beside the photograph.'}
        if garibaldi:
            page['title']='File:Garibaldi Statua Napoli 2011 C.jpg'
            meta=page['imageinfo'][0]['extmetadata']
            meta.update(Artist={'value':'<a href="//commons.wikimedia.org/w/index.php?title=User:Xerse&amp;action=edit&amp;redlink=1">Xerse</a>'},Credit={'value':'Own work'},LicenseShortName={'value':'CC BY-SA 3.0'},ObjectName={'value':'Garibaldi Statua Napoli 2011 C'})
            meta.update(License={'value':'cc-by-sa-3.0'},UsageTerms={'value':'Creative Commons Attribution-Share Alike 3.0'},AttributionRequired={'value':'true'})
            if garibaldi in ('lake','unknown','other','ported'):
                page['title']='File:Lake on the Mountain.JPG'
                meta.update(Artist={'value':'<a href="//commons.wikimedia.org/wiki/User:P199">P199</a>'},ObjectName={'value':'Lake on the Mountain'})
                if garibaldi=='unknown':meta['UsageTerms']={'value':'Refer to the separate terms supplied by the photographer.'}
                if garibaldi=='other':meta['LicenseShortName']={'value':'CC BY 3.0'}
            if garibaldi=='local':
                meta.update(Artist={'value':'Xerse / Prufuhöfundur'},Attribution={'value':'Display both names beside the photograph.'})
        r.fulfill(json={'entities':{'M42':{'id':'M42','type':'mediainfo'}}} if 'wbgetentities' in r.request.url else {'query':{'pages':[page]}})
    layout.route('https://commons.wikimedia.org/w/api.php*',commons)
    layout.route(thumb,lambda r:r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 90"><rect width="160" height="90" fill="#287c89"/><path d="M15 75 65 20 100 60 125 40 160 75" fill="#b8e2d3"/><text x="80" y="85" text-anchor="middle" font-size="12" fill="white">Tilbúin mynd</text></svg>'))
    layout.route(thumb.replace('Fixture.png','Other.png'),lambda r:r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="60" height="40"><rect width="60" height="40" fill="navy"/></svg>'))
    layout.evaluate("t=>{let n=0;NearbyReviewed.search=async()=>({page:{offset:n?20:0,has_more:!n,next_offset:n?null:20,capped:false},results:n++?[{id:'later',name:t,kind:'event',latitude:60,longitude:10,wikidata:'Q41'},{id:'layout',name:t,latitude:60,longitude:10}]:[{id:'layout',name:t,kind:'event',latitude:60,longitude:10,wikidata:'Q40'},{id:'plain',name:t+' II',kind:'event',latitude:60,longitude:10}]})}",title)
    later={**entity,'id':'Q41','labels':{'is':{'value':title}}}
    later['claims']={**entity['claims'],'P18':claim('Other.png')}
    layout.route('https://www.wikidata.org/wiki/Special:EntityData/Q41.json',lambda r:r.fulfill(json={'entities':{'Q41':later}}))
    layout.locator('#nearbyOpenBtn').click()
    open_results(layout,'events')
    card=layout.locator('[data-nearby-result=layout]')
    image=card.locator('img')
    expect(image).to_be_visible()
    plain=layout.locator('[data-nearby-result=plain]')
    expect(plain.locator('img')).to_have_count(0)
    for width in (320,393,1024):
        layout.set_viewport_size({'width':width,'height':852})
        for c in (card,plain):
            box=c.bounding_box()
            star=c.locator('.nearby-star')
            overview=c.locator('.nearby-result-overview')
            b,s=star.bounding_box(),overview.bounding_box()
            assert abs(b['x']+b['width']-box['x']-box['width'])<5 and abs(b['y']-box['y'])<5
            assert b['width']>=44 and b['height']>=44 and s['width']>=44 and s['height']>=44
            assert s['x']+s['width']<=b['x'] and box['x']+box['width']<=width
            star.focus();star.press('Space');expect(star).to_have_text('★')
            assert not overview.evaluate('e=>e.parentElement.open')
            overview.focus();overview.press('Enter')
            assert overview.evaluate('e=>e.parentElement.open')
            expect(star).to_have_text('★');overview.press('Enter');star.click()
            expect(star).to_have_text('☆')
        bar=layout.locator('.nearby-result-bar')
        sources=bar.locator('.nearby-photo-sources')
        credit=sources.get_by_label('Myndheimildir',exact=True)
        more=bar.get_by_role('button',name='Sýna fleiri')
        mb=more.bounding_box()
        target=credit.bounding_box()
        assert target['width']>=44 and target['height']>=44
        assert target['y']>=mb['y']+mb['height'] and abs(target['x']+44-mb['x']-mb['width'])<2
        icon=credit.locator('span')
        assert icon.evaluate("e=>[getComputedStyle(e).color,getComputedStyle(e).backgroundColor]")==['rgb(255, 255, 255)','rgb(16, 24, 32)']
        credit.focus();credit.press('Enter')
        assert credit.evaluate('e=>e.parentElement.open')
        assert credit.evaluate("e=>getComputedStyle(e).outlineStyle")=='solid'
        credit.press('Space')
        credit.click()
        assert not card.locator('.nearby-result-overview').evaluate('e=>e.parentElement.open')
        expect(card.locator('.nearby-star')).to_have_text('☆')
        expect(sources.get_by_text('Mynd: Prufuhöfundur',exact=False)).to_be_visible()
        expect(sources.locator('a[href="'+license+'"]')).to_be_visible()
        expect(sources.locator('a[href="'+source+'"]').first).to_be_visible()
        expect(sources.get_by_text('skorin að ramma',exact=False)).to_be_visible()
        for expanded in (True,False):
            if not expanded:credit.click()
            box,pic=card.bounding_box(),image.bounding_box()
            assert abs(pic['x']-box['x'])<=1 and abs(pic['y']-box['y'])<=1
            assert abs(pic['height']-box['height'])<=2 and pic['width']>=80
            assert image.evaluate("e=>getComputedStyle(e).objectFit")=='cover'
        if width==393 and os.environ.get('NEARBY_CARD_SCREENSHOT'):
            layout.locator('.nearby-results').screenshot(path=os.environ['NEARBY_CARD_SCREENSHOT'])
    layout.set_viewport_size({'width':393,'height':852})
    expect(sources.locator('li')).to_have_count(1)
    if os.environ.get('NEARBY_CARD_SCREENSHOT'):
        bar.screenshot(path=Path(os.environ['NEARBY_CARD_SCREENSHOT']).with_name('myndheimildir-stika.png'))
    credit.click();more.click()
    expect(more).to_be_hidden()
    expect(sources.locator('li')).to_have_count(2)
    expect(sources.locator('li strong',has_text=title)).to_have_count(2)
    for entry,file in zip(sources.locator('li').all(),('Fixture.png','Other.png')):
        expect(entry.locator('img')).to_have_attribute('src',thumb.replace('Fixture.png',file))
        expect(entry.get_by_role('link',name='Heimild',exact=True)).to_have_attribute('href',source.replace('Fixture.png',file))
    if os.environ.get('NEARBY_CARD_SCREENSHOT'):
        bar.screenshot(path=Path(os.environ['NEARBY_CARD_SCREENSHOT']).with_name('myndheimildir-listi.png'))
    back(layout)
    expect(credit).to_be_hidden()
    expect(sources.locator('li')).to_have_count(0)
    sight_title='Menningarsögusafnið við torgið'
    entity['labels']['is']['value']=sight_title
    sight_fixture="t=>{NearbyReviewed.search=async()=>({results:[{id:'hall',name:t,kind:'sight',provider:'geoapify_sights',latitude:60,longitude:10,wikidata:'Q40'},{id:'square',name:'Gamla torgið',kind:'sight',latitude:60.1,longitude:10}]})}"
    layout.evaluate(sight_fixture,sight_title)
    open_results(layout,'sights')
    hall=layout.locator('[data-nearby-result=hall]')
    info=credit
    expect(sources.locator('li strong')).to_have_text(sight_title)
    overview=hall.locator('.nearby-result-overview')
    star=hall.locator('.nearby-star')
    expect(info).to_be_visible()
    for width in (320,393,1024):
        layout.set_viewport_size({'width':width,'height':852})
        photo=hall.locator('img')
        target,pic=info.bounding_box(),photo.bounding_box()
        assert target['width']==44 and target['height']==44
        assert target['y']+44<=pic['y']
        assert photo.evaluate("e=>getComputedStyle(e).objectFit")=='cover'
        bounds=hall.bounding_box()
        assert abs(pic['width']-min(.37*(bounds['width']-2),240))<2
        assert bounds['height']-15<=pic['height']<=bounds['height']
        copy=hall.locator('.nearby-result-copy')
        assert copy.bounding_box()['x']>=pic['x']+pic['width'] and copy.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        assert layout.locator('[data-nearby-result=square] .nearby-photo-frame').count()==0
        assert overview.bounding_box()['x']+overview.bounding_box()['width']<=star.bounding_box()['x']
        star.click();expect(star).to_have_text('★')
        info.click()
        assert not overview.evaluate('e=>e.parentElement.open')
        expect(star).to_have_text('★')
        expect(sources.get_by_text('Mynd: Prufuhöfundur',exact=False)).to_be_visible()
        expect(sources.locator('a[href="'+license+'"]')).to_be_visible()
        expect(sources.locator('a[href="'+source+'"]').first).to_be_visible()
        info.press('Space');overview.press('Enter')
        assert overview.evaluate('e=>e.parentElement.open') and not info.evaluate('e=>e.parentElement.open')
        overview.press('Enter');star.click();expect(star).to_have_text('☆')
        if width==393 and os.environ.get('NEARBY_CARD_SCREENSHOT'):
            layout.locator('.nearby-results').screenshot(path=Path(os.environ['NEARBY_CARD_SCREENSHOT']).with_name('uppgotva-stadur-393.png'))
    license='https://creativecommons.org/licenses/by/4.0/'
    extra_credit='ordinary'
    layout.reload();layout.evaluate(sight_fixture,sight_title)
    layout.locator('#nearbyOpenBtn').click();open_results(layout,'sights')
    info.click()
    expect(sources).to_contain_text('Photograph by Prufuhöfundur (www.fixture.example)')
    expect(sources).to_contain_text('© 2026 Prufuhöfundur')
    expect(sources.locator('a[href="https://www.fixture.example/"]')).to_be_visible()
    expect(sources.get_by_role('link',name='CC BY 4.0')).to_be_visible()
    extra_credit=True
    layout.reload();layout.evaluate(sight_fixture,sight_title)
    layout.locator('#nearbyOpenBtn').click();open_results(layout,'sights')
    expect(hall.locator('.nearby-photo-credit>summary')).to_contain_text('Prufuhöfundur')
    expect(info).to_be_hidden()
    for width in (320,393):
        layout.set_viewport_size({'width':width,'height':852})
        card_height=hall.bounding_box()['height']
        image_height=hall.locator('img').bounding_box()['height']
        assert card_height-15<=image_height
        print(f'{width}px with inline credit: photo {image_height:.1f}px / card {card_height:.1f}px')
    for label in ('Powered by Geoapify','© OpenStreetMap contributors'):
        expect(layout.get_by_role('link',name=label)).to_be_visible()
    garibaldi=True
    extra_credit=False
    source='https://commons.wikimedia.org/wiki/File:Garibaldi_Statua_Napoli_2011_C.jpg'
    license='https://creativecommons.org/licenses/by-sa/3.0'
    entity['claims']['P18']=claim('Garibaldi Statua Napoli 2011 C.jpg')
    entity['labels']['is']['value']='Piazza Garibaldi'
    for local in (False,True):
        garibaldi='local' if local else True
        layout.reload();layout.evaluate(sight_fixture,'Piazza Garibaldi')
        layout.locator('#nearbyOpenBtn').click();open_results(layout,'sights')
        for width in (320,393,1024):
            layout.set_viewport_size({'width':width,'height':852})
            picture=hall.locator('img')
            expect(picture).to_be_visible()
            before=picture.bounding_box()
            disclosure=hall.locator('.nearby-photo-credit>summary') if local else info
            disclosure.click()
            if local:
                panel=layout.locator('.nearby-local-credit-body')
                expect(panel).to_contain_text('Display both names beside the photograph.')
                expect(disclosure).to_contain_text('Xerse / Prufuhöfundur')
                assert panel.bounding_box()['y']>=hall.bounding_box()['y']+hall.bounding_box()['height']-1
            else:
                expect(sources).to_contain_text('Xerse')
                expect(sources).to_contain_text('skorin að ramma')
                for name,url in [('Garibaldi Statua Napoli 2011 C',source),('CC BY-SA 3.0',license),('Xerse','https://commons.wikimedia.org/w/index.php?title=User:Xerse&action=edit&redlink=1')]:
                    expect(sources.get_by_role('link',name=name,exact=True)).to_have_attribute('href',url)
                if width==393 and os.environ.get('NEARBY_CARD_SCREENSHOT'):
                    bar.screenshot(path=Path(os.environ['NEARBY_CARD_SCREENSHOT']).with_name('garibaldi-heimild.png'))
            after=picture.bounding_box()
            assert (before['width'],before['height'])==(after['width'],after['height'])
            if local: print(f"Local credit at {width}px: {after['width']:.1f} × {after['height']:.1f}px before and after")
            disclosure.click()
    source='https://commons.wikimedia.org/wiki/File:Lake_on_the_Mountain.JPG'
    entity['claims']['P18']=claim('Lake on the Mountain.JPG')
    entity['labels']['is']['value']='Lake on the Mountain'
    for garibaldi in ('lake','unknown','other','ported'):
        license={'other':'https://creativecommons.org/licenses/by/3.0/','ported':'https://creativecommons.org/licenses/by-sa/3.0/de/'}.get(garibaldi,'https://creativecommons.org/licenses/by-sa/3.0/')
        layout.reload();layout.evaluate(sight_fixture,'Lake on the Mountain')
        layout.locator('#nearbyOpenBtn').click()
        if garibaldi=='ported':
            # A depiction search follows rejection of the primary file by the validator.
            with layout.expect_request(lambda r:'srsearch=' in r.url):
                open_results(layout,'sights')
            expect(hall.locator('img')).to_have_count(0);expect(info).to_be_hidden()
            continue
        open_results(layout,'sights')
        if garibaldi=='lake':
            info.click()
            expect(sources.get_by_role('link',name='P199')).to_have_attribute('href','https://commons.wikimedia.org/wiki/User:P199')
            expect(sources.get_by_role('link',name='Lake on the Mountain')).to_have_attribute('href',source)
        else:
            local_summary=hall.locator('.nearby-photo-credit>summary')
            local_summary.click();panel=layout.locator('.nearby-results > .nearby-local-credit-body')
            expect(panel).to_be_visible()
            assert abs(panel.bounding_box()['width']-hall.bounding_box()['width'])<2
            if garibaldi=='unknown':
                expect(panel).to_contain_text('separate terms')
                if star.get_attribute('aria-pressed')=='false':star.click()
                outer(layout).click();saved=collection(layout)
                saved.locator('select').select_option('sights')
                saved_card=saved.locator('article').filter(has_text='Lake on the Mountain').first
                expect(saved.locator('.nearby-local-credit-body')).to_have_count(1)
                saved_card.locator('.nearby-photo-credit>summary').press('Enter')
                expect(saved.locator('.nearby-local-credit-body:visible')).to_have_count(1)
                saved.locator('select').select_option('events')
                expect(saved.locator('.nearby-local-credit-body')).to_have_count(0)
                saved.get_by_text('Loka',exact=True).click()
        back(layout);expect(layout.locator('.nearby-results > .nearby-local-credit-body')).to_have_count(0)
    garibaldi=False
    source='https://commons.wikimedia.org/wiki/File:Fixture.png'
    entity['claims']['P18']=claim('Fixture.png')
    entity['labels']['is']['value']=sight_title
    extra_credit=False
    license='https://creativecommons.org/licenses/by-sa/4.0/'
    for cat in categories:
        layout.reload();layout.evaluate(sight_fixture,sight_title)
        layout.locator('#nearbyOpenBtn').click();open_results(layout,cat)
        expect(hall.locator('img')).to_be_visible()
        expect(info).to_be_visible()
        for width in (320,393,1024):
            layout.set_viewport_size({'width':width,'height':852})
            box=hall.bounding_box();pic=hall.locator('img').bounding_box()
            assert abs(pic['x']-box['x'])<=2 and abs(pic['height']-box['height'])<=2
        if star.get_attribute('aria-pressed')=='true':star.click()
        star.click();expect(star).to_have_css('color','rgb(255, 220, 66)')
        star.click();expect(star).to_have_text('☆')
    print('Search cards, independent controls, photo bounds and attribution passed at 320, 393 and 1024 px.')
    browser.close()
print('393 px, six categories, both counters, filtering, two clients, reopen, trip switch, event identity, removals and denied access passed.')
