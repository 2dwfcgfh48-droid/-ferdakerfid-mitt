"""Offline edition, attribution and warm-cache identity checks for PR 61."""
import json
import runpy
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

here=Path(__file__).resolve().parent
root=here.parents[1]
h=runpy.run_path(str(here/'pr48-cities.py'))
h['demo'].__globals__.update(name='Porto',cc='PT',lat=41.15,lon=-8.61,country='Q45',qid='Q36433')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    p=browser.new_page(viewport=dict(width=393,height=852))
    p.route('**/*',h['route'])
    p.goto('http://fixture.test/')
    for file in ('bretagne','hub'):
        data=json.loads((root/f'nearby-{file}-events.json').read_text())
        rows=data['items']
        assert len({r['id'] for r in rows})==len(rows)>0
        p.clock.set_fixed_time(data['reviewedOn']+'T12:00:00Z')
        p.evaluate("""async rows=>{
          for(const r of rows){
            const q={category:'events',country:r.country,center:[r.longitude,r.latitude],distanceTo:()=>0,
              subtype:'all',radiusKm:10,start:r.dates[0],end:r.dates[0]};
            const result=await NearbyReviewed.regional(q);
            const event=result.results.find(x=>x.source===r.source);
            if(!event||event.dates.join()!==q.start||NearbyReviewed.regional({...q,country:'PT'}))throw Error(r.id);
          }
        }""",rows)
        p.clock.set_fixed_time('2035-01-01T12:00:00Z')
        assert p.evaluate("""async r=>(await NearbyReviewed.regional({category:'events',country:r.country,
          center:[r.longitude,r.latitude],distanceTo:()=>0,subtype:'all',radiusKm:10,start:r.dates[0],end:r.dates[0]})).expired""",rows[0])
        print(file,len(rows),'day, country and expiry OK')
    p.clock.set_fixed_time('2026-12-30T12:00:00Z')
    p.evaluate("""()=>{
      const original=fetch,answer=o=>new Response(JSON.stringify(o));
      window.mode='ok';
      window.fetch=async(target,options)=>{
        const url=new URL(target,location.href);
        if(url.hostname==='en.wikivoyage.org'){
          if(url.searchParams.get('action')==='query')return answer({query:{rightsinfo:{url:'https://creativecommons.org/licenses/by-sa/4.0/'}}});
          if(mode==='offline')return new Response('',{status:500});
          return answer({parse:{properties:{wikibase_item:mode==='wrong'?'Q1':'Q36433'},revid:91,
             text:'<h2>Eat</h2><p>'+('Traditional dish. '.repeat(8))+'<img src="https://invalid.test/x"></p>'}});
        }
        const response=await original(target,options);
        if(url.pathname.endsWith('Q36433.json')){
          const data=await response.json();
          const city=data.entities.Q36433;
          city.sitelinks={enwikivoyage:{title:'Porto'}};
          if(mode==='country')city.claims.P17.push({...city.claims.P17[0],mainsnak:{snaktype:'value',datavalue:{value:{id:'Q11111'}}}});
          return answer(data);
        }
        return response;
      };
    }""")
    p.locator('#open').click()
    p.locator('[data-nearby-category=food]').click()
    toggle=p.locator('.nearby-culture > summary')
    body=p.locator('.nearby-culture-body')
    for hour,mode in [(12,'ok'),(14,'wrong'),(15,'offline'),(17,'country')]:
        p.clock.set_fixed_time(f'2026-12-30T{hour}:00:00Z')
        p.evaluate('m=>window.mode=m',mode)
        toggle.click()
        p.wait_for_function("""()=>{const b=document.querySelector('.nearby-culture-body');return b.textContent.length&&!b.hasAttribute('aria-busy')}""")
        if mode=='ok':
            card=body.locator('article').filter(has_text='Ferðafróðleikur ·').first
            expect(card).to_contain_text('Traditional dish.')
            expect(card).to_contain_text('uppruna rétta og drykkja eru óstaðfestar')
            expect(card).to_contain_text('land (PT) · staðbundin tenging óstaðfest')
            expect(card.locator('img')).to_have_count(0)
            panel=card.locator('xpath=preceding-sibling::*[1]')
            panel.locator('button').first.click()
            expect(panel.locator('dialog a[href*="oldid=91"]')).to_be_visible()
            expect(panel.locator('dialog a[href*="ich001"]')).to_be_visible()
            p.keyboard.press('Escape')
            card.locator(':scope > .nearby-star').click()
            p.locator('#open + button').click()
            saved=p.locator('.nearby-saved')
            saved.locator('article summary').first.click()
            expect(saved).to_contain_text('Traditional dish.')
            saved.locator('.nearby-shared-credits > button').click()
            expect(saved.locator('dialog a[href*="oldid=91"]')).to_be_visible()
            p.keyboard.press('Escape')
            saved.get_by_text('Loka',exact=True).click()
        else:
            expect(body).not_to_contain_text('Traditional dish.')
            if mode=='country':expect(body).not_to_contain_text('land (PT)')
            else:expect(body).to_contain_text('land (PT)')
        print(mode,'OK')
        toggle.click()
        p.wait_for_function("()=>!document.querySelector('.nearby-culture-body').childElementCount")
    browser.close()
