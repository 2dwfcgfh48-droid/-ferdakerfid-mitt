"""Opt-in public Wikimedia sample. Stored coordinates are test inputs, not current listings."""
import json, sys
live="--live" in sys.argv
products="--products" in sys.argv
reviewed="--pages" in sys.argv
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[2]
data=json.loads((root/'nearby-generated.json').read_text())
records={r['name']:r for batch in data['batches'].values() for r in batch if r['kind']=='market' and r.get('wikidata')}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    rows=[records[n] for n in ['Torvehallerne','Vanha Kauppahalli','Marché couvert des Enfants Rouges','Hakaniemen kauppahalli']]
    if reviewed:rows.pop(2)
    if '--pair' in sys.argv:
        assert live
        rows=[r for r in records.values() if r['wikidata'] in ('Q3289836','Q7123382')]
    if '--sydney' in sys.argv:
        assert live
        rows=[r for batch in data['batches'].values() for r in batch if r['kind']=='market' and r['country']=='AU']
    if not live and not reviewed:
        rows=[dict(id=case,name='Same name',wikidata='Q123',latitude=48.85,longitude=2.35,
                   country='FR',kind='event',dates=['2026-12-10'],tickets='https://example.org/tickets')
              for case in ['match','other','empty','quota']]
    if products:
        rows=[dict(id=case,name='Test Market',latitude=48.85,longitude=2.35,
                   country='FR',kind='market',provider='geoapify_markets',offerings=['bread'] if case=='osm' else [])
              for case in ['alias','ambiguous','osm']]
    guide='--guide' in sys.argv
    if guide:
        assert not (products or live or reviewed)
        rows=[dict(id=case,name='Test Market',wikidata='Q123',latitude=48.85,longitude=2.35,
                   country='FR',kind='market',provider='geoapify_markets')
              for case in ['valid','rights','duplicate','far','country','wrong','hours','quota']]
    fields='--fields' in sys.argv
    if fields:
        import subprocess
        rows=json.loads(subprocess.check_output(['node',str(root/'tests/nearby/products.mjs'),'--rows']).splitlines()[-1])
    wait_ms=20000 if '--pair' in sys.argv else 4500 if '--sydney' in sys.argv else 10000
    for index,row in enumerate(rows):
        page=browser.new_page(viewport=dict(width=393,height=852))
        page.route('https://fixture.invalid/',lambda r:r.fulfill(content_type='text/html',body='<button id="open">Open</button><section id="panel"></section>'))
        page.on('response',lambda r:print('HTTP',r.status,r.url[:75]) if r.status>=400 else None)
        page.on('pageerror',lambda e:print('ERROR',e))
        page.goto('https://fixture.invalid/')
        page.add_style_tag(path=root/'nearby-discovery.css')
        for s in ['culture','photos','favorites','discovery']:
            page.add_script_tag(path=root/f'nearby-{s}.js')
        if reviewed:page.route("https://**/*",lambda route:route.abort())
        elif not live:
            page.context.route('https://**/*',lambda route:route.abort())
            page.evaluate('''scenario=>{
              const claim=value=>[{mainsnak:{snaktype:'value',datavalue:{value}}}];
              window.fetch=async url=>{
                if(String(url).includes('Q142.json'))
                  return Response.json({entities:{Q142:{id:'Q142',type:'item',claims:{P297:claim(scenario==='country'?'IT':'FR')}}}});
                if(String(url).includes('en.wikivoyage.org')){
                  window.guideRequested=true;
                  if(scenario==='quota')return new Response('',{status:429});
                  const content='The market has stalls selling cheese and fresh bread.'+(scenario==='hours'?' Open daily.':'');
                  const listing='{{buy | name=Test Market | wikidata='+(scenario==='wrong'?'Q88':'Q123')+
                    '| lat='+(scenario==='far'?'49.850':'48.850')+'| long=2.350 | content='+content+'}}';
                  const main={content:scenario==='duplicate'?listing+listing:listing};
                  return Response.json({query:{rightsinfo:{url:scenario==='rights'?'':'https://creativecommons.org/licenses/by-sa/4.0/'},
                    pages:[{ns:0,pageid:42,revisions:[{revid:99,slots:{main}}]}]}});
                }
                if(['valid','rights','duplicate','far','country','wrong','hours','quota'].includes(scenario)&&String(url).includes('Q123.json'))
                  return Response.json({entities:{Q123:{type:'item',id:'Q123',labels:{en:{value:'Test Market'}},
                    claims:{P31:claim({id:'Q132510'}),P17:claim({id:'Q142'}),P625:claim({latitude:48.85,longitude:2.35,
                     globe:'http://www.wikidata.org/entity/Q2'})}}}});
                if(['alias','ambiguous','osm'].includes(scenario)){
                  const u=new URL(url);
                  if(u.hostname.endsWith('.wikipedia.org'))return Response.json({query:{pages:[{ns:0,pageprops:{wikibase_item:'Q101'}}]}});
                  if(u.searchParams.get('action')==='wbsearchentities')return Response.json({search:[{id:'Q102'}]});
                  const id=u.pathname.match(/Q[0-9]+/)?.[0];
                  if(!id)return Response.json({});
                  const latitude=id==='Q101'&&scenario!=='ambiguous'?47:48.85;
                  return Response.json({entities:{[id]:{type:'item',id,labels:{en:{value:'Test Market'}},
                    claims:{P31:claim({id:'Q132510'}),P625:claim({latitude,longitude:2.35,globe:'http://www.wikidata.org/entity/Q2'}),
                      P1056:[...claim({id:'Q10943'}),...claim({id:'Q11004'}),...claim({id:'Q42'})]}}}});
                }
                if(scenario==='quota')return new Response('',{status:429});
                if(!String(url).includes('Q123.json'))return Response.json({});
                return Response.json({entities:{Q123:{type:'item',id:'Q123',labels:{en:{value:'Same name'}},
                  descriptions:scenario==='empty'?{}:{en:{value:'Festival featuring local choirs'}},
                  claims:{P31:claim({id:'Q132241'}),P625:claim({latitude:scenario==='other'?44:48.85,
                   longitude:2.35,globe:'http://www.wikidata.org/entity/Q2'})}}}});
              };
            }''',row['id'])
        if fields:
            page.route('https://fixture.invalid/reviewed.js',lambda route:route.fulfill(path=root/'nearby-reviewed.js'))
            page.add_script_tag(url='https://fixture.invalid/reviewed.js')
            row=page.evaluate('''async row=>{
              const day=new Date().toISOString().slice(0,10);
              row.validUntil=day;
              const result=await NearbyReviewed.search({center:[2.35,48.86],country:'FR',category:'events',
                subtype:'market',radiusKm:5,distanceTo:()=>0,start:day,end:day,
                requestSupplement:async()=>Response.json({version:1,reviewedOn:day,items:[row],feeds:{geoapify_markets:'ok'}})});
              return result.results[0];
            }''',row)
            assert row
        page.evaluate("""rows=>{
          window.NearbyReviewed={isDay:Boolean,today:()=>'2026-12-10',search:async()=>({results:rows})};
          const saved=new Map(),stop={...rows[0],id:'sample',country_code:rows[0].country};
          NearbyDiscovery.mount({button:document.querySelector('#open'),host:document.querySelector('#panel'),
            context:()=>({owner:'test',tripId:'test',stopId:'sample',stops:[stop]}),showPoints(){},clearPoints(){},
            store:{list:async()=>[...saved.values()],set:async(t,r)=>saved.set(r.item_key,r)}});
        }""",[row])
        page.locator('#open').click()
        page.locator('[data-nearby-category=events]').click()
        for view in ['#panel','.nearby-saved']:
            cards=page.locator(view+' .nearby-event-card')
            cards.first.wait_for()
            assert cards.count()==1
            for card in cards.all():
                card.locator('.nearby-result-overview').click()
            page.wait_for_timeout(wait_ms if live else 2100 if products else 1200)
            for card in cards.all():
                if fields:
                    content=card.inner_text()
                    if index==0:
                        assert 'Bændamarkaður' in content and 'mjólk, egg' in content and 'Bændur selja' in content
                        assert 'Á ensku' not in content
                    elif index==1:
                        assert 'Flóamarkaður' in content and 'Á ensku · OpenStreetMap · Stalls selling used books.' in content
                    else:
                        assert 'Staðfest lýsing fannst ekki' in content and 'Unlabelled' not in content
                        assert card.locator('.nearby-market-type').inner_text()=='Markaður'
                elif guide:
                    from playwright.sync_api import expect
                    if row['id']!='country':
                        page.wait_for_function('window.guideRequested===true',timeout=5000)
                    if row['id']=='valid':
                        expect(card).to_contain_text('stalls selling cheese')
                        card.get_by_role('button',name='Heimild ferðafróðleiks').click()
                        dialog=card.locator('dialog[open]')
                        assert dialog.locator('a[href$="oldid=99"]').count()==1
                        assert dialog.locator('a[href$="/by-sa/4.0/"]').count()==1
                        dialog.get_by_role('button',name='Loka').click()
                    else:
                        assert 'stalls selling' not in card.inner_text()
                elif products:
                    from playwright.sync_api import expect
                    if row['id']=='alias':
                        expect(card).to_contain_text('ostar, grænmeti')
                        assert card.locator('a[href$="/Q102"]').count()==1
                    elif row['id']=='ambiguous':
                        assert 'Staðfest lýsing fannst ekki' in card.inner_text()
                    else:assert 'brauð' in card.inner_text() and 'ostar' not in card.inner_text()
                elif reviewed:
                    card.locator('.nearby-event-more summary').click()
                    link=card.locator('a').filter(has_text='Nánar um markaðinn')
                    expected={'Torvehallerne':('torvehallerne-gdk545401','ensku','grænmeti'),
                              'Vanha Kauppahalli':('vanha-kauppahalli/','finnsku','skelfiski'),
                              'Hakaniemen kauppahalli':('hakaniemi-market-hall/?lng=en-GB','ensku','blóm')}
                    path,lang,goods=expected[row['name']]
                    assert link.get_attribute('href').endswith(path) and lang in link.inner_text() and goods in card.inner_text()
                elif not live:
                    assert ('Festival featuring' in card.inner_text())==(row['id']=='match')
                    if row['id']=='match':assert 'Á ensku' in card.inner_text()
                    assert ('10.12.2026' if view=='#panel' else '2026-12-10') in card.inner_text()
                    assert card.locator('a[href="https://example.org/tickets"]').count()==1
                photo=card.locator('img.nearby-place-photo').count()
                info=card.locator('.nearby-event-photo-info>button')
                if photo and info.count():
                    info.click()
                    dialog=card.locator('.nearby-event-photo-dialog')
                    assert dialog.locator('.nearby-photo-credit a').count()>=2
                    dialog.get_by_role('button',name='Loka').click()
                elif photo:assert card.locator('.nearby-photo-credit').count()
                print('RESULT',row['name'],view,photo,card.inner_text().replace('\n',' ')[:220],flush=True)
                if view=='#panel':card.locator('.nearby-star').click()
            if view=='#panel':page.locator('#open + button').click()
        page.close()
