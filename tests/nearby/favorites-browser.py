"""Exercise the app's discovery buttons, search cards and shared store adapter offline."""
from pathlib import Path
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
        open_results(first,cat).click();back(first)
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
    d.locator('summary').click()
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
        group.locator('.nearby-food-item > .nearby-star').first.click()
    culture.locator('#open + button').click()
    dishes=collection(culture)
    expect(dishes.locator('article')).to_have_count(2)
    expect(dishes.locator('img').first).to_be_visible()
    dishes.locator('article summary').first.click()
    expect(dishes.get_by_text('Heimild ↗').first).to_be_visible()
    expect(dishes.get_by_text('Sýna á korti')).to_have_count(0)
    browser.close()
print('393 px, six categories, both counters, filtering, two clients, reopen, trip switch, event identity, removals and denied access passed.')
