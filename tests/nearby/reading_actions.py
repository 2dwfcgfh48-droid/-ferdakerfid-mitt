"""No external requests. Only refresh, expansion, quota and saved-view behavior."""
import runpy
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

here=Path(__file__).resolve().parent
h=runpy.run_path(str(here/'pr48-cities.py'))
h['demo'].__globals__.update(name='Porto',cc='PT',lat=41.15,lon=-8.61,country='Q45',qid='Q36433')
setup="""cat=>{
 const original=fetch;
 const answer=o=>new Response(JSON.stringify(o));
 window.generation=1;window.reads=0;
 window.fetch=async(target,options)=>{
   const url=new URL(target,location.href);
   if(url.pathname.endsWith('nearby-heritage.json'))return answer({whc001:{rows:[]},ich001:{rows:[]}});
   if(url.hostname==='en.wikivoyage.org'){
    if(url.searchParams.get('action')==='query')return answer({query:{rightsinfo:{url:'https://creativecommons.org/licenses/by-sa/4.0/'}}});
    reads++;
    if(generation===4)return new Response('',{status:429,headers:{'Retry-After':'120'}});
    const heading={sights:'See',events:'Do',outdoors:'Do',food:'Eat',practical:'Get around'}[cat];
    const text='<h2>'+heading+'</h2>'+[1,2,2,3,4,5].map(i=>'<p>Edition '+generation+' example '+i+' '+('Local food festival and walking tours in this museum. '.repeat(2))+'</p>').join('');
    return answer({parse:{properties:{wikibase_item:'Q36433'},revid:generation,text}});
   }
   const res=await original(target,options);
   if(url.pathname.endsWith('Q36433.json')){
    const data=await res.json();
    data.entities.Q36433.sitelinks={enwikivoyage:{title:'Porto'}};
    return answer(data);
   }
   return res;
 };
}"""
def guides(pw):
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for cat in ['food','events','outdoors','sights']:
        p=browser.new_page(viewport=dict(width=320,height=568))
        p.set_default_timeout(15000)
        p.route('**/*',h['route'])
        p.goto('http://fixture.test/')
        p.evaluate(setup,cat)
        p.locator('#open').click()
        p.locator('[data-nearby-category='+cat+']').click()
        p.locator('.nearby-culture > summary').click()
        outer=p.locator('.nearby-culture')
        card=outer.locator('article[data-credit-name^="Ferðafróðleikur"]').first
        expect(card).to_contain_text('Edition 1')
        sections=outer.locator('.nearby-culture-body > .nearby-culture-section')
        guide=card.locator(':scope > [data-guide]')
        count={'food':2,'sights':4,'events':3,'outdoors':3}[cat]
        expect(sections).to_have_count(count)
        assert sections.evaluate_all('ss=>ss.every(s=>s.open)')
        labels=sections.locator(':scope > summary').all_text_contents()
        assert len(set(labels))==count
        assert not guide.evaluate('g=>g.open')
        sections.first.locator(':scope > summary').click()
        card.locator('[data-guide] > summary').click()
        star=card.locator(':scope > .nearby-star')
        star.click()
        expect(star).to_have_text('★')
        p.evaluate("""()=>{const r=[...saved.values()][0];r.note='Minn texti';r.snapshot.name='Breytt heiti';window.beforeSave=JSON.stringify([...saved]);}""")
        for scope,generation in [(outer,2),(p.locator('.nearby-saved'),3)]:
            if generation==3:
                p.locator('#open + button').click()
                card=scope.locator('article').first
                card.locator('summary').first.click()
                expect(card).to_contain_text('Edition 2')
            bar=scope.locator('.nearby-reading-actions')
            update=bar.get_by_text('Endurnýja fróðleik',exact=True)
            more=bar.get_by_text('Sækja meira',exact=True)
            p.evaluate('n=>generation=n',generation)
            update.click()
            expect(card).to_contain_text('Edition '+str(generation))
            expect(card).not_to_contain_text('Edition '+str(generation-1))
            expect(card.locator(':scope > .nearby-star')).to_have_text('★')
            before=p.evaluate('reads')
            assert before==generation
            more.click()
            more.click()
            expect(more).to_be_disabled()
            expect(bar).to_contain_text('Ekkert meira')
            if generation==2:
                expect(p.locator('[data-nearby-category]')).to_have_count(6)
                expect(outer.locator('[data-guide]')).to_have_count(1)
                assert guide.evaluate('g=>g.open && !g.parentElement.nextElementSibling')
                assert sections.locator(':scope > summary').all_text_contents()==labels
                assert not sections.first.evaluate('s=>s.open')
                assert 'Edition' not in ''.join(sections.all_text_contents())
            rows=card.locator('.nearby-reading-card').evaluate_all("cards=>cards.map(c=>[...c.querySelectorAll('p[lang=en]')].map(p=>p.textContent).join(' '))")
            assert len(rows)==len(set(rows))==5,rows
            assert p.evaluate('reads')==before
            assert p.evaluate('JSON.stringify([...saved])===beforeSave')
            assert bar.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
            control=scope.locator('.nearby-shared-credits > button')
            expect(control).to_have_count(1)
            control.click()
            expect(scope.locator('dialog[open] a[href*="oldid='+str(generation-1)+'"]')).to_have_count(0)
            expect(scope.locator('dialog[open] a[href*="oldid='+str(generation)+'"]')).to_have_count(1)
            p.keyboard.press('Escape')
        print(cat,'5 distinct items, refresh and saved OK')
        p.close()
    browser.close()

def extra(pw):
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for cat in ['practical','food','sights','events','outdoors','webcams']:
        p=browser.new_page()
        p.set_default_timeout(4000)
        p.route('**/*',h['route'])
        js=h['demo']().replace("request:async () => ({error:'Hermt svar fyrri staðaleitar.'})","request:q=>answerSearch(q)")
        p.route('**/device.js',lambda r:r.fulfill(content_type='text/javascript',body=js))
        p.goto('http://fixture.test/')
        p.evaluate("""()=>{
          window.calls=[];
          NearbyReviewed.search=window.answerSearch=async q=>{
            calls.push(q.offset||0);
            const more=q.offset===0;
            return {results:(q.offset?[1,2]:[1]).map(id=>({id:'test'+id,name:'TestPlace'+id+'v'+calls.length,
              latitude:41.15,longitude:-8.61,kind:'sight'})),
              page:{offset:q.offset||0,has_more:more,capped:false,next_offset:more?20:null}};
          }
        }""")
        p.locator('#open').click()
        p.locator('[data-nearby-category='+cat+']').click()
        results=p.locator('.nearby-results').last
        expect(results).to_contain_text('TestPlace1v1')
        if cat in ['practical','food','sights']:
            p.locator('.nearby-more:visible').first.click()
            expect(results).to_contain_text('TestPlace2v2')
            expect(results).not_to_contain_text('TestPlace1v2')
            expect(p.locator('body')).to_contain_text('Ekkert meira fannst')
        update=p.get_by_text('Endurnýja leit',exact=True)
        update.click()
        expect(results).to_contain_text('TestPlace1v'+('3' if cat in ['practical','food','sights'] else '2'))
        expect(results).not_to_contain_text('TestPlace2')
        update.click()
        expect(p.locator('body')).to_contain_text('Bíddu í smástund')
        print(cat,p.evaluate('calls'))
        if cat=='practical':
            p.evaluate(setup,cat)
            p.locator('.nearby-culture > summary').click()
            bar=p.locator('.nearby-culture .nearby-reading-actions')
            expect(bar).to_contain_text('Meira efni')
            p.evaluate('generation=4')
            bar.get_by_text('Endurnýja fróðleik').click()
            expect(bar).to_contain_text('kvóta')
            p.evaluate('()=>{const now=Date.now;Date.now=()=>now()+16000}')
            bar.get_by_text('Endurnýja fróðleik').click()
            expect(bar).to_contain_text('kvóta')
            assert p.evaluate('reads')==2
            print('429 respected')
        p.close()
    browser.close()
def wikipedia(pw):
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    p=browser.new_page()
    p.route('**/*',h['route'])
    p.goto('http://fixture.test/')
    p.evaluate("""()=>{
      const orig=fetch,reply=o=>new Response(JSON.stringify(o));
      window.fetch=async(url,opts)=>{
        const u=new URL(url,location.href);
        if(u.pathname.endsWith('nearby-heritage.json'))return reply({whc001:{rows:[]},ich001:{rows:[]}});
        if(u.hostname==='is.wikipedia.org'){
          if(u.searchParams.get('action')==='parse'){
            const text='<h2>Hátíðir</h2>'+['Fyrsta','Önnur','Önnur'].map(n=>'<p>'+n+' hátíð borgarinnar er haldin árlega á aðaltorgi bæjarins og í nærliggjandi götum.</p>').join('');
            return reply({parse:{pageid:42,revid:77,text}});
          }
          return reply({query:{rightsinfo:{url:'https://creativecommons.org/licenses/by-sa/4.0/'},pages:[{ns:0,title:'Porto',pageid:42,pageprops:{wikibase_item:'Q36433'}}]}});
        }
        const response=await orig(url,opts);
        if(!u.pathname.endsWith('Q36433.json'))return response;
        const data=await response.json();
        data.entities.Q36433.sitelinks={iswiki:{title:'Porto'}};
        return reply(data);
      };
    }""")
    p.locator('#open').click()
    p.locator('[data-nearby-category=events]').click()
    p.locator('.nearby-culture > summary').click()
    scope=p.locator('.nearby-culture')
    expect(scope).to_contain_text('Fyrsta hátíð')
    expect(scope).not_to_contain_text('Önnur hátíð')
    scope.get_by_text('Sækja meira',exact=True).click(timeout=4000)
    expect(scope.get_by_text('Önnur hátíð')).to_have_count(1)
    print('Wikipedia overflow OK')
    browser.close()

with sync_playwright() as pw:
    for test in (guides,extra,wikipedia):
        import sys
        if not sys.argv[1:] or test.__name__ in sys.argv[1:]:
            test(pw)
