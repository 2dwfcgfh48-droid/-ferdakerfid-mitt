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
 state.stops=[{id:'dest',name:'Prufuborg',latitude:window.registryPlace?.latitude??60,longitude:window.registryPlace?.longitude??10,country_code:window.registryPlace?'ES':'IS'}];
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

areas=os.getenv('TENERIFE')=='areas'
market_point=os.getenv('TENERIFE')=='point'
paris=os.getenv('PARIS') in ('search','pairs')
catalogue=os.getenv("OPEN_DATA") in ("search","merge","sources","astroni")
direct=catalogue or areas or market_point or paris or os.getenv('TENERIFE') in ('search','adeje')
if direct:
    app=app.replace('const supabase={from(table)',"""const SUPABASE_URL=location.origin,SUPABASE_KEY='test';
const supabase={auth:{getSession:async()=>({data:{session:{access_token:'test'}}})},from(table)""")
    app=app.replace('Marker:class{setLngLat(){return this}addTo(){return this}remove(){}}', """Marker:class{
      constructor({element}){this.el=element}
      setLngLat(coords){this.coords=coords;return this}
      addTo(){window.testPins.add(this);return this}
      remove(){window.testPins.delete(this)}
    }""").replace('window.maplibregl=', 'window.testPins=new Set();window.maplibregl=')
    app=app.replace("window.registryPlace?.latitude??60","28.37").replace("window.registryPlace?.longitude??10","-16.55").replace("window.registryPlace?'ES':'IS'","'ES'")

if os.getenv('TENERIFE')=='adeje':
    app=app.replace('latitude:28.37','latitude:28.122').replace('longitude:-16.55','longitude:-16.726')
if areas:
    app=app.replace("latitude:28.37","latitude:28.47").replace("longitude:-16.55","longitude:-16.28")
if paris:
    app=app.replace("latitude:28.37","latitude:48.8566").replace("longitude:-16.55","longitude:2.3522").replace("'ES'","'FR'")
if catalogue:
    app=app.replace("latitude:28.37,longitude:-16.55,country_code:'ES'",'...window.testStop')
    app=app.replace("switchFixture('shared');","""
    window.testStop={latitude:41.9,longitude:12.48,country_code:'IT'};
    maplibregl.LngLatBounds=class{points=[];extend(pt){this.points.push(pt)}};
    Object.assign(state.map,{
      isStyleLoaded:()=>true,addSource:(id,s)=>window.track=s.data.geometry,
      getSource:()=>window.track,removeSource:()=>window.track=null,
      addLayer:l=>window.layer=l,getLayer:()=>window.layer,removeLayer:()=>window.layer=null,
      fitBounds:bounds=>window.bounds=bounds.points.length
    });
    switchFixture('shared');""")
def route(req):
    u=urlsplit(req.request.url)
    if u.netloc!='fixture.test':
        return req.abort()
    path=u.path.lstrip('/')
    if catalogue and path in ['nearby-'+name+'.json' for name in ['roma','napoli','madrid','wmt','odh']]:
        return req.fulfill(path=root/path)
    if path=='nearby-tenerife.json':
        return req.fulfill(path=root/path)
    if not path:
        return req.fulfill(content_type='text/html',body=app)
    if direct and path in ('nearby-reviewed.json','nearby-generated.json','nearby-paris.json'):
        return req.fulfill(path=root/path)
    if direct and path=='functions/v1/nearby-places':
        body=req.request.post_data_json
        return req.fulfill(json=dict(results=[],filter=dict(subtype=body['subtype'],cuisines=body.get('cuisines',[]))))
    if direct and path=='functions/v1/nearby-supplement':
        return req.fulfill(json=dict(version=1,items=[],feeds={},reviewedOn='2026-12-28'))
    if not direct and path=='nearby-reviewed.js':
        return req.fulfill(content_type='text/javascript',body="""
window.NearbyReviewed={today:()=>'2026-12-05',isDay:x=>!!x,
 search:async({category})=>({results:[window.registryPlace||{id:category+'-'+variant,name:'Prufa '+category,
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
        page.goto('https://fixture.test/' if os.getenv('OPEN_DATA')=='astroni' else 'http://fixture.test/')
        return page
    if direct:
        if os.getenv("OPEN_DATA")=="astroni": from astroni_links import check
        elif os.getenv("OPEN_DATA")=="sources": from shared_sources import check
        elif os.getenv("OPEN_DATA")=="merge": from open_search import check_enrichment as check
        elif catalogue: from open_search import check
        elif areas: from paris_search import check_areas as check
        elif market_point: from paris_search import check_point as check
        elif os.getenv('PARIS')=='pairs': from paris_pairs import check
        elif paris: from paris_search import check
        elif os.getenv('TENERIFE')=='adeje': from adeje_search import check
        else: from tenerife_search import check
        check(device, rows)
        browser.close()
        raise SystemExit
    if os.getenv('TENERIFE'):
        from tenerife import check
        check(device, rows)
        browser.close()
        raise SystemExit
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
    expect(culture.locator('.nearby-food-sources')).to_have_count(0)
    overview_info=culture.locator('.nearby-culture > .nearby-shared-credits')
    overview_info.locator('button').first.click()
    expect(overview_info.locator('dialog')).to_contain_text('Íslenskar samantektir')
    culture.keyboard.press('Escape')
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
        assert abs(photo['x']-box['x'])<2 and abs(photo['height']-box['height'])<=1 and item.locator('img').evaluate('img=>getComputedStyle(img).objectFit')=='contain'
        expect(item.locator(':scope > .nearby-star')).to_have_css('color','rgb(255, 220, 66)')
        notices=overview_info
        notices.locator(':scope > button').click();expect(notices.locator('dialog li').first).to_be_visible();notices.locator('dialog button').first.click()
        for detail in item.locator('.nearby-food-detail').all():
            detail.locator('summary').click();assert detail.evaluate('e=>e.open')
            assert item.locator('img').bounding_box()['height']==photo['height']
            assert abs(detail.bounding_box()['width']-box['width'])<2
            detail.locator('summary').click()
        if width==393 and os.environ.get('NEARBY_CARD_SCREENSHOT'):
            item.screenshot(path=Path(os.environ['NEARBY_CARD_SCREENSHOT']).with_name('napoli-rettur.png'))
    culture.locator('#open + button').click()
    dishes=collection(culture)
    expect(dishes.locator('article')).to_have_count(2)
    expect(dishes.locator('article img').first).to_be_visible()
    dishes.get_by_label('Heimildir og leyfi',exact=True).click()
    expect(dishes.locator('.nearby-shared-credits li')).to_have_count(2)
    expect(dishes.locator('.nearby-shared-credits')).to_contain_text('Kos88')
    culture.keyboard.press('Escape')
    saved=dishes.locator('article').first
    assert 80<=saved.locator('img').bounding_box()['height']<=120
    expect(saved.locator('.nearby-star')).to_have_css('color','rgb(255, 220, 66)')
    dishes.locator('article summary').first.click()
    dishes.get_by_label('Heimildir og leyfi',exact=True).click()
    expect(dishes.locator('.nearby-source-dialog').get_by_text('Heimild ↗').first).to_be_visible()
    culture.keyboard.press('Escape')
    expect(dishes.get_by_text('Sýna á korti')).to_have_count(0)
    # Real search and photo rendering with isolated Commons and Wikidata responses.
    layout=device('first')
    title='Tónleikar og markaður í gamla leikhúsinu við höfnina'
    def claim(v):
        return [{'rank':'normal','mainsnak':{'snaktype':'value','datavalue':{'value':v}}}]
    entity={'id':'Q40','type':'item','labels':{'is':{'value':title}},'claims':{
        'P31':claim({'id':'Q1656682'}),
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
                if garibaldi=='other':meta.update(LicenseShortName={'value':'CC BY 3.0'},UsageTerms={'value':'Creative Commons Attribution 3.0'},License={'value':'cc-by-3.0'})
            if garibaldi=='local':
                meta.update(Artist={'value':'Xerse / Prufuhöfundur'},Attribution={'value':'Display both names beside the photograph.'})
        r.fulfill(json={'entities':{'M42':{'id':'M42','type':'mediainfo'}}} if 'wbgetentities' in r.request.url else {'query':{'pages':[page]}})
    layout.route('https://commons.wikimedia.org/w/api.php*',commons)
    layout.route(thumb,lambda r:r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 90"><rect width="160" height="90" fill="#287c89"/><path d="M15 75 65 20 100 60 125 40 160 75" fill="#b8e2d3"/><text x="80" y="85" text-anchor="middle" font-size="12" fill="white">Tilbúin mynd</text></svg>'))
    layout.route(thumb.replace('Fixture.png','Other.png'),lambda r:r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="60" height="40"><rect width="60" height="40" fill="navy"/></svg>'))
    layout.evaluate("t=>{let n=0;NearbyReviewed.search=async()=>({page:{offset:n?20:0,has_more:!n,next_offset:n?null:20,capped:false},results:n++?[{id:'later',name:t,kind:'event',latitude:60,longitude:10,wikidata:'Q41'},{id:'layout',name:t,latitude:60,longitude:10}]:[{id:'layout',name:t,kind:'event',provider:'helsinki_events',dates:['2026-12-05'],latitude:60,longitude:10,wikidata:'Q40'},{id:'plain',name:t+' II',kind:'event',latitude:60,longitude:10}]})}",title)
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
        layout.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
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
        credit=sources.get_by_label('Heimildir og leyfi',exact=True)
        more=bar.get_by_role('button',name='Sækja meira')
        mb=more.bounding_box()
        target=credit.bounding_box()
        assert target['width']>=44 and target['height']>=44
        assert target['y']>=mb['y']+mb['height'] and abs(target['x']+44-mb['x']-mb['width'])<2
        icon=credit.locator('span')
        assert icon.evaluate("e=>[getComputedStyle(e).color,getComputedStyle(e).backgroundColor]")==['rgb(255, 255, 255)','rgb(16, 24, 32)']
        credit.focus();credit.press('Enter')
        expect(sources.locator('dialog')).to_be_visible()
        expect(sources.locator('dialog button')).to_be_focused()
        layout.keyboard.press('Escape')
        credit.click()
        assert not card.locator('.nearby-result-overview').evaluate('e=>e.parentElement.open')
        expect(card.locator('.nearby-star')).to_have_text('☆')
        expect(sources.get_by_text('Helsinki · Linked Events')).to_be_visible()
        expect(sources.locator('.nearby-photo-credit strong')).to_have_text(title)
        expect(card.locator('.nearby-event-photo-info')).to_have_count(0)
        expect(plain.locator('.nearby-event-photo-info')).to_have_count(0)
        for expanded in (True,False):
            if not expanded:layout.keyboard.press('Escape')
            box,pic=card.bounding_box(),image.bounding_box()
            assert abs(pic['x']-box['x'])<=1 and abs(pic['y']-box['y'])<=1
            assert abs(pic['y']+pic['height']-card.locator('.nearby-event-more summary').evaluate('e=>e.getBoundingClientRect().bottom'))<=2 and pic['width']>=80
            assert image.evaluate("e=>getComputedStyle(e).objectFit")=='contain'
        if width==393 and os.environ.get('NEARBY_CARD_SCREENSHOT'):
            layout.locator('.nearby-results').screenshot(path=os.environ['NEARBY_CARD_SCREENSHOT'])
    layout.set_viewport_size({'width':393,'height':852})
    # Keep the same image geometry when either section expands, including saved cards.
    def event_layout(item,in_collection=False):
        expect(item.locator('img')).to_be_visible()
        for w,h in [(320,568),(393,852),(852,393)]:
            layout.set_viewport_size({'width':w,'height':h})
            for scale in (100,150):
                layout.evaluate("s=>document.documentElement.style.fontSize=s+'%'",scale)
                layout.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                panel=collection(layout).locator(':scope > .nearby-photo-sources') if in_collection else sources
                info=panel.locator(':scope > button')
                expect(item).not_to_contain_text('Mynd: Prufuhöfundur')
                assert min(info.bounding_box()[k] for k in ('width','height'))>=44
                assert info.bounding_box()['y'] < item.bounding_box()['y']
                info.click()
                entry=panel.locator('li.nearby-photo-credit')
                expect(entry).to_have_count(1)
                expect(entry.locator('strong')).to_have_text(title)
                expect(entry).to_contain_text('Mynd: Prufuhöfundur')
                for url in (license,source):
                    expect(entry.locator(f'a[href="{url}"]')).to_have_count(1)
                assert panel.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                if scale==100:panel.locator('dialog button').click()
                else:layout.keyboard.press('Escape')
                expect(entry).to_be_hidden()
                item.evaluate("""async c=>{
                  const [a,b]=c.querySelectorAll(':scope > details');
                  const img=c.querySelector('img'), box=e=>e.getBoundingClientRect();
                  const height=box(img).height;
                  const text=a.querySelector('p:not(.nearby-result-overview p)');
                  const initial=text.textContent;
                  text.textContent+=' Langur próftexti.'.repeat(40);
                  const full=e=>Math.abs(box(e).width-c.clientWidth)<2&&Math.abs(box(e).left-box(c).left)<=2;
                  if(!img.naturalWidth||Math.abs(box(img).width-Math.min(.37*c.clientWidth,200))>2||
                     Math.abs(box(img).bottom-box(b.querySelector('summary')).bottom)>2)throw Error('closed photo bounds');
                  for(const [one,two] of [[true,false],[true,true],[false,true],[false,false]]){
                    a.open=one;b.open=two;
                    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
                    if(one&&(!full(text)||box(text).top<box(img).bottom-1)||two&&!full(b.children[1]))
                      throw Error('full width '+JSON.stringify([box(text),box(c),box(img),box(b.children[1])]));
                    const pic=box(img),next=box(b.querySelector('summary'));
                    if(getComputedStyle(img).objectFit!=='contain'||Math.abs(pic.height-height)>1||
                       c.scrollWidth>c.clientWidth+1||one&&(
                         box(a.children[1]).top<pic.bottom-1||next.top<box(a).bottom-1||
                         Math.abs(next.left-box(c).left)>20)||!one&&next.left<pic.right||
                       two&&box(b.children[1]).top<pic.bottom-1)throw Error('event layout '+JSON.stringify([pic,next,box(c),c.scrollWidth]));
                  }
                  text.textContent=initial;
                }""")
        layout.evaluate("document.documentElement.style.fontSize=''")
        layout.set_viewport_size({'width':393,'height':852})
    event_layout(card)
    card.locator('.nearby-star').click()
    outer(layout).click()
    saved=collection(layout).locator('article').filter(has_text=title).first
    event_layout(saved,True)
    saved.locator('.nearby-event-more summary').click()
    expect(saved.locator('.nearby-event-more .nearby-photo-credit')).to_have_count(0)
    expect(saved.locator('a[href*="google.com/maps/dir"]')).to_be_visible()
    saved.get_by_text('Sýna á korti').click()
    assert layout.evaluate('focusedPoint')==[10,60]
    card.locator('.nearby-star').click()
    more.click()
    expect(more).to_be_hidden()
    expect(sources.locator('li.nearby-photo-credit')).to_have_count(2)
    for file in ('Fixture.png','Other.png'):
        expect(sources.locator('li a[href="'+source.replace('Fixture.png',file)+'"]')).to_have_count(1)
    back(layout)
    expect(credit).to_be_hidden()
    credit=sources.get_by_label('Heimildir og leyfi',exact=True)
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
        assert photo.evaluate("e=>getComputedStyle(e).objectFit")=='contain'
        bounds=hall.bounding_box()
        assert abs(pic['width']-min(.34*(bounds['width']-2),160))<2
        assert 80<=pic['height']<=120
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
        layout.keyboard.press('Escape');overview.press('Enter')
        assert overview.evaluate('e=>e.parentElement.open') and not sources.locator('dialog').is_visible()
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
    expect(hall.locator('p.nearby-photo-credit')).to_contain_text('Prufuhöfundur')
    info.click()
    expect(sources).to_contain_text('Krafa um sýnilega myndmerkingu: Display credit directly beside the photograph.')
    layout.keyboard.press('Escape')
    for width in (320,393):
        layout.set_viewport_size({'width':width,'height':852})
        card_height=hall.bounding_box()['height']
        image_height=hall.locator('img').bounding_box()['height']
        assert 0<image_height<=hall.locator('.nearby-photo-frame').bounding_box()['height']<=120 and hall.locator('.nearby-photo-frame').bounding_box()['height']>=80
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
            info.click()
            if local:
                expect(sources).to_contain_text('Display both names beside the photograph.')
                expect(hall.locator('p.nearby-photo-credit')).to_contain_text('Xerse / Prufuhöfundur')
                expect(hall).not_to_contain_text('Own work')
            else:
                expect(sources).to_contain_text('Xerse')
                expect(sources).to_contain_text('Smámynd.')
                for name,url in [('Garibaldi Statua Napoli 2011 C',source),('CC BY-SA 3.0',license),('Xerse','https://commons.wikimedia.org/w/index.php?title=User:Xerse&action=edit&redlink=1')]:
                    expect(sources.get_by_role('link',name=name,exact=True)).to_have_attribute('href',url)
                if width==393 and os.environ.get('NEARBY_CARD_SCREENSHOT'):
                    bar.screenshot(path=Path(os.environ['NEARBY_CARD_SCREENSHOT']).with_name('garibaldi-heimild.png'))
            after=picture.bounding_box()
            assert (before['width'],before['height'])==(after['width'],after['height'])
            if local: print(f"Local credit at {width}px: {after['width']:.1f} × {after['height']:.1f}px before and after")
            layout.keyboard.press('Escape')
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
        expect(hall.locator('details.nearby-photo-credit')).to_have_count(0)
        info.click()
        expect(sources.get_by_role('link',name='P199')).to_have_attribute('href','https://commons.wikimedia.org/wiki/User:P199')
        expect(sources.get_by_role('link',name='Lake on the Mountain')).to_have_attribute('href',source)
        if garibaldi=='unknown':
            expect(sources).to_contain_text('separate terms')
            expect(hall.locator('p.nearby-photo-credit')).to_have_count(0)
        else:expect(hall.locator('.nearby-photo-credit')).to_have_count(0)
        layout.keyboard.press('Escape')
        if garibaldi=='unknown':
            if star.get_attribute('aria-pressed')=='false':star.click()
            outer(layout).click();saved=collection(layout)
            saved.locator('select').select_option('sights')
            expect(saved.locator('article p.nearby-photo-credit')).to_have_count(0)
            saved.locator('.nearby-shared-credits > button').click()
            expect(saved.locator('.nearby-source-dialog')).to_contain_text('separate terms')
            layout.keyboard.press('Escape')
            saved.locator('select').select_option('events')
            expect(saved.locator('article p.nearby-photo-credit')).to_have_count(0)
            saved.get_by_text('Loka',exact=True).click()
        back(layout)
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
            if cat=='events':layout.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
            box=hall.bounding_box();pic=hall.locator('img').bounding_box()
            assert abs(pic['x']-box['x'])<=2 and abs(pic['height']-(hall.locator('.nearby-event-more summary').evaluate('e=>e.getBoundingClientRect().bottom')-pic['y'] if cat=='events' else min(120,max(80,width*.24))))<=2
        if star.get_attribute('aria-pressed')=='true':star.click()
        star.click();expect(star).to_have_css('color','rgb(255, 220, 66)')
        star.click();expect(star).to_have_text('☆')
    extra_credit=True
    license='https://creativecommons.org/licenses/by/4.0/'
    layout.reload();layout.evaluate(sight_fixture,sight_title)
    layout.locator('#nearbyOpenBtn').click();open_results(layout,'events')
    expect(hall.locator('p.nearby-photo-credit')).to_be_visible()
    expect(hall.locator('.nearby-event-photo-info')).to_have_count(0)
    print('Search cards, independent controls, photo bounds and attribution passed at 320, 393 and 1024 px.')
    browser.close()
print('393 px, six categories, both counters, filtering, two clients, reopen, trip switch, event identity, removals and denied access passed.')
