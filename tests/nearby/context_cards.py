"""Offline inputs at the data boundary. Keep the real section, card and saved renderers."""
from playwright.sync_api import expect

def check(page,root):
    def fixture(r):
        name=r.request.url.split('/')[-1]
        js=(root/name).read_text()
        if name=='nearby-culture.js':
            js=js.replace('const identity=await identify(stop,current.signal);',"""
            if(!window.checkTransport){
            const names=['Vesúvíus','Villa Comunale','Parco Virgiliano','Botanical Garden of Naples'];
            const rowsForTest=names.map((heading,i)=>({heading,original:true,
              source:{title:heading,revision:'https://en.wikipedia.org/wiki/Test'+i,license:'https://creativecommons.org/licenses/by-sa/4.0/'},
              subject:{id:'Q'+(101+i),type:'item'},text:'Napoli example. '.repeat(i%2?2:100)}));
            window.parks=rowsForTest.slice(1).map(description=>({description,place:description.subject,
              point:{latitude:40.85,longitude:14.26},type:'Garður',title:description.heading,facts:[],heritage:[],story:description}));
            const sample=rowsForTest[0];
            if(category==='food')Object.assign(sample,{id:sample.subject.id,scope:'prufa'});
            render({id:'Q2634',claims:{P625:[{rank:'normal',mainsnak:{snaktype:'value',datavalue:{value:{latitude:40.85,longitude:14.26,globe:'http://www.wikidata.org/entity/Q2'}}}}]}},'Napólí',null,null,category==='food'?[{foodExample:sample}]:[sample],current.signal,own);
            loaded=true;return;
            }
            stop={...stop,country_code:'AT',name:'Vín',label:'🇦🇹 Vín'};
            const identity={entity:{id:'Q1741'},title:'Vín'};""").replace('await nearbyNature(entity,is,en,signal)','window.parks').replace('await sharedLandmarks(entity,is,en,signal)','window.parks')
        else:
            start='async function load(place,signal,knownEntity,showReference){'
            js=js.replace(start,start+"""
            if(!['Q101','Q102','Q2634'].includes(place.wikidata))return;
            const file=place.wikidata+'.jpg';
            const info={mime:'image/jpeg',descriptionurl:'https://commons.wikimedia.org/wiki/File:'+file,
              thumburl:'https://upload.wikimedia.org/wikipedia/commons/thumb/a/ab/'+file,extmetadata:{
              Artist:{value:'Fixture'},Credit:{value:'Own work'},ObjectName:{value:file},
              LicenseShortName:{value:'CC BY-SA 3.0'},LicenseUrl:{value:'https://creativecommons.org/licenses/by-sa/3.0/'}}};
            const testPhoto=metadata({query:{pages:[{ns:6,pageid:100,title:'File:'+file,imageinfo:[info]}]}},file);
            testPhoto.url='data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="300" height="160"><rect width="300" height="160" fill="green"/></svg>';
            return testPhoto;""")
        r.fulfill(body=js,content_type='text/javascript')
    page.route('**/nearby-{culture,photos}.js',fixture)
    page.reload()
    page.locator('#open').click()
    page.evaluate('window.checkTransport=true')
    page.locator('[data-nearby-category=sights]').click()
    page.locator('.nearby-culture > summary').click()
    for scope in ['.nearby-culture','.nearby-saved']:
        if scope=='.nearby-saved':
            page.locator('#open + button').click()
        guide=page.locator(scope+' .nearby-guide-card').first
        guide.locator('summary').first.click()
        expect(guide.get_by_text('Samgöngur ↗')).to_be_visible()
        for w,h in [(393,852),(852,393),(320,568)]:
            page.set_viewport_size(dict(width=w,height=h))
            for size in (100,150):
                page.evaluate("s=>document.documentElement.style.fontSize=s+'%'",size)
                assert guide.evaluate('c=>!c.querySelector("img") && c.scrollWidth<=c.clientWidth+1')
        if scope=='.nearby-culture':
            guide.locator(':scope > .nearby-star').click()
            expect(guide.locator(':scope > .nearby-star')).to_have_text('★')
    print('practical search and saved links OK')
    for cat in ('outdoors','sights','food','events'):
        check_category(page,cat)


def check_category(page,cat):
    page.reload()
    page.locator('#open').click()
    page.locator(f'[data-nearby-category={cat}]').click()
    page.locator('.nearby-culture > summary').click()
    nested={'outdoors':'Náttúrustaðir við áfangastað','sights':'Vinsælir staðir'}
    if cat in nested:
        expect(page.get_by_text(nested[cat],exact=True).locator('..')).to_have_attribute('open','')
    count=4 if cat in nested else 1
    for scope in ['.nearby-culture','.nearby-saved']:
        if scope=='.nearby-saved':
            page.locator('#open + button').click()
        cards=page.locator(scope+' article')
        expect(cards).to_have_count(count)
        for card in cards.all():
            card.scroll_into_view_if_needed()
        expect(cards.locator(':scope > .nearby-photo-frame img')).to_have_count(min(count,2))
        for w,h in [(393,852),(852,393),(320,568)]:
            page.set_viewport_size(dict(width=w,height=h))
            for size in (100,150):
                page.evaluate("s=>document.documentElement.style.fontSize=s+'%'",size)
                if cat in ('food','events'):
                    page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                cards.evaluate_all("""cards=>cards.forEach(c=>{
                  const box=e=>e.getBoundingClientRect(),d=c.querySelector('details'),star=c.querySelector('.nearby-star');
                  const img=c.querySelector(':scope > .nearby-photo-frame img'),s=d.querySelector('summary'),b=box(c),before=img&&box(img);
                  d.open=true;
                  const p=d.querySelector('p[lang]')||Array.from(d.querySelectorAll(':scope > p')).find(p=>p.textContent.startsWith('Napoli')),r=box(p);
                  if(c.scrollWidth>c.clientWidth+1||r.width<b.width-5||r.top<box(s).bottom-1||
                    box(star).right<b.right-4||(box(s).right>box(star).left&&box(s).top<box(star).bottom-1)||
                    (img?(getComputedStyle(img).objectFit!=='contain'||before.height!==box(img).height||
                     before.right>box(s).left||box(img).bottom>r.top+1):box(s).left>b.left+3))
                    throw Error(JSON.stringify([c.dataset.creditName,b,box(s),before,r,box(star)]));
                  d.open=false;
                })""")
        expect(cards.locator('details.nearby-photo-credit')).to_have_count(0)
        assert not any('Own work' in t for t in cards.all_text_contents())
        panel=page.locator('.nearby-culture > .nearby-shared-credits' if scope=='.nearby-culture' else '.nearby-saved > .nearby-shared-credits')
        if scope=='.nearby-culture' and cat!='sights':
            expect(page.locator('.nearby-culture-hero img')).to_have_count(1 if cat=='food' else 0)
            if cat=='food':
                expect(cards.locator('[data-food-detail=availability]')).to_contain_text('staðfesta matseðilsheimild')
        expect(panel).to_have_count(1)
        panel.locator(':scope > button').click()
        dialog=panel.locator('dialog')
        file='Q2634.jpg' if scope=='.nearby-culture' and cat=='sights' else 'Q101.jpg'
        expect(dialog.locator('a[href="https://commons.wikimedia.org/wiki/File:'+file+'"]')).to_have_count(1)
        for value in ('Own work','Fixture','Smámynd.','CC BY-SA 3.0'):
            expect(dialog).to_contain_text(value)
        page.keyboard.press('Escape')
        if scope=='.nearby-culture':
            button=panel.locator(':scope > button')
            assert button.bounding_box()['y']+44<=cards.first.bounding_box()['y']+1
            button.click()
            expect(dialog).to_contain_text('Fixture')
            expect(dialog).to_contain_text('Own work')
            expect(dialog.get_by_text('Texti: höfundar Wikipedia',exact=True)).to_have_count(count)
            page.keyboard.press('Escape')
            for card in cards.all():
                card.locator('summary').first.click()
                if cat=='food':
                    expect(card.locator('[data-food-detail=history] p[lang]')).to_be_visible()
                else:
                    expect(card.get_by_text('Afrita texta').first).to_be_visible()
                expect(card.locator('.nearby-culture-source:visible')).to_have_count(0)
                card.locator('.nearby-star').click()
                expect(card.locator('.nearby-star')).to_have_text('★')
            if cat in nested:
                expect(cards.last.get_by_text('Staðarheimild',exact=False)).to_be_visible()
            if cat=='sights':
                cards.last.get_by_text('Saga',exact=True).click()
                expect(cards.last.locator('.nearby-food-detail p[lang]')).to_be_visible()
        print(cat,scope,count,'cards x 6 sizes OK')
