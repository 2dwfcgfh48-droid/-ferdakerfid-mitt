"""Run against committed public records, isolated Chromium and fixed edition day."""
import json
import runpy
from pathlib import Path
from playwright.sync_api import sync_playwright

here=Path(__file__).resolve().parent
root=here.parents[1]
h=runpy.run_path(str(here/'pr48-cities.py'))
h['route'].__globals__['html']=h['html'].replace('<script src="./nearby-reviewed.js">','<script src="./nearby-open.js"></script><script src="./nearby-reviewed.js">')
h['demo'].__globals__.update(name='Bolzano',cc='IT',lat=46.5,lon=11.35,country='Q38',qid='Q6526')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    page=browser.new_page(viewport=dict(width=393,height=852))
    page.route('**/*',h['route'])
    page.goto('http://fixture.test/')
    for file in ['hub','bretagne','paris','helsinki']:
        data=json.loads((root/f'nearby-{file}-events.json').read_text())
        day=data['reviewedOn']
        page.clock.set_fixed_time(day+'T12:00:00Z')
        for row in data['items']:
            found=page.evaluate('''async r=>{
             const q={center:[r.longitude,r.latitude],country:r.country,distanceTo:()=>0,category:'events',subtype:'all',radiusKm:10,start:r.dates[0],end:r.dates[0]};
             const result=await NearbyReviewed.regional(q);
             return result.results.find(x=>x.source===r.source)?.dates;
            }''',row)
            assert found==row['dates'][:1],row
        page.clock.set_fixed_time('2035-01-01T12:00:00Z')
        assert page.evaluate("""async r=>(await NearbyReviewed.regional({center:[r.longitude,r.latitude],country:r.country,distanceTo:()=>0,category:'events',subtype:'all',radiusKm:10,start:r.dates[0],end:r.dates[0]})).expired""",row)
        print(file,len(data['items']),'dates and expiry')
    import sys
    if '--editions' in sys.argv:
        browser.close()
        sys.exit(0)
    totals=page.evaluate("""async ()=>{
      const o={radiusKm:10,subtype:'all',cuisines:[]},counts=[];
      for(const key of ['sights','practical','food','outdoors']){
       const rows=await NearbyOpen.search(key,[11.35,46.5],'IT',o,()=>0);
       counts.push(rows.filter(r=>r.provider==='hub'&&r.record.label&&r.record.license.includes('/zero/')).length);
      }
      const routes=await NearbyOpen.search('outdoors',[-16.6,28.4],'ES',o,()=>0);
      counts.push(routes.filter(r=>r.referenceOnly&&NearbyOpen.geometry(r.record).length).length);
      return counts;
    }""")
    print(totals)
    assert all(n>=prior for n,prior in zip(totals,[5,10,5,5,4]))
    checks=page.evaluate("""async()=>{
      const results={},hub=await (await fetch('./nearby-hub.json')).json();
      for(const [key,filters] of Object.entries({sights:['historic','museums','churches'],
       food:['restaurants','cafes','wine'],practical:['atm','medical','dentist','pharmacy','groceries','charging','water']})){
       for(const subtype of filters){
        const options={radiusKm:10,subtype,cuisines:[]};
        const rows=await NearbyOpen.search(key,[11.35,46.5],'IT',options,()=>0);
        const ids=hub.rows.filter(r=>r.filters?.[key]?.includes(subtype)).map(r=>r.id);
        if(!ids.length||rows.length!==ids.length||rows.some(r=>!ids.includes(r.id)))throw Error(subtype);
        results[subtype]=rows.length;
       }
      }
      const opts={radiusKm:5,subtype:'all',cuisines:[]};
      if(await NearbyOpen.search('webcams',[11.35,46.5],'AT',opts,()=>0))throw Error('country');
      if((await NearbyOpen.search('webcams',[11.35,46.5],'IT',opts,()=>5100)).length)throw Error('radius');
      const cams=await NearbyOpen.search('webcams',[11.35,46.5],'IT',opts,()=>0);
      if(cams.length!==6||cams.some(c=>c.provider!=='feratel'||!c.source.endsWith(c.id.split('_').at(-1))))throw Error('camera');
      return results;
    }""")
    print(checks)
    if '--coverage' in sys.argv:
        browser.close()
        sys.exit(0)
    # A disallowed licence, a different city or a quota error must never inject prose.
    for failure in ['license','identity','429','empty']:
        page=browser.new_page(viewport=dict(width=320,height=568))
        page.route('**/*',h['route'])
        page.goto('http://fixture.test/')
        page.evaluate("""mode=>{
          const original=fetch;
          window.fetch=async (target,options)=>{
            const url=new URL(target,location.href);
            const answer=o=>new Response(JSON.stringify(o));
            if(url.hostname==='en.wikivoyage.org'){
              if(mode==='429')return new Response('',{status:429,headers:{'Retry-After':'30'}});
              if(url.searchParams.get('action')==='query')return answer({query:{rightsinfo:{url:
                mode==='license'?'https://invalid.test/':'https://creativecommons.org/licenses/by-sa/4.0/'}}});
              return answer({parse:{properties:{wikibase_item:mode==='identity'?'Q1':'Q6526'},revid:1,
                text:mode==='empty'?'':'<h2>See</h2><p>'+('WRONG '.repeat(20))+'<img src="https://invalid.test/x"></p>'}});
            }
            const response=await original(target,options);
            if(url.pathname.endsWith('Q6526.json')){
              const data=await response.json();
              data.entities.Q6526.sitelinks={enwikivoyage:{title:'Bolzano'}};
              return answer(data);
            }
            return response;
          };
        }""",failure)
        page.locator('#open').click()
        page.locator('[data-nearby-category=sights]').click()
        page.locator('.nearby-culture > summary').click()
        page.wait_for_function("""()=>{const b=document.querySelector(".nearby-culture-body");return b.textContent.length>0 && !b.hasAttribute("aria-busy")}""")
        body=page.locator('.nearby-culture-body')
        assert 'WRONG' not in body.text_content() and 'Óáþreifanlegur' in body.text_content(),body.text_content()[:260]
        assert not body.locator('img[src*="invalid.test"]').count()
        if failure!='empty':
            assert 'Ekki tókst að sækja allar' in body.text_content()
        print(failure,'OK')
        page.close()
    # Test the same catalogue through the destination UI and its saved card.
    for name,qid,cc,country,lat,lon,cat,needle in [
        ('Bolzano','Q6526','IT','Q38',46.5,11.35,'events','Skráðir dagar'),
        ('Bolzano','Q6526','IT','Q38',46.5,11.35,'food','Open Data Hub'),
        ('Lamballe-Armor','Q100001','FR','Q142',48.470337,-2.51823,'events','Balade en calèche'),
        ('Los Realejos','Q100002','ES','Q29',28.38,-16.58,'outdoors','Leiðarlengd')]:
        h['demo'].__globals__.update(name=name,qid=qid,cc=cc,country=country,lat=lat,lon=lon)
        page=browser.new_page(viewport=dict(width=393,height=852))
        page.clock.set_fixed_time(day+'T12:00:00Z')
        page.route('**/*',h['route'])
        page.goto('http://fixture.test/')
        page.locator('#open').click()
        page.locator('[data-nearby-category='+cat+']').click()
        page.locator('.nearby-culture > summary').click()
        card=page.locator('.nearby-culture-body article').filter(has_text=needle).first
        card.wait_for(timeout=10000)
        card.locator(':scope > .nearby-star').click()
        page.locator('#open + button').click()
        saved=page.locator('.nearby-saved')
        saved.locator('article > details > summary').first.click()
        saved.get_by_text(needle,exact=False).first.wait_for(timeout=10000)
        print(name,cat,'saved OK')
        page.close()
