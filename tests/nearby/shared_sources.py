"""OPEN_DATA=sources python -Bu tests/nearby/favorites-browser.py"""
from playwright.sync_api import expect


def measure_variants(card):
    # CSS stress test on disposable copies of the rendered card, never stored.
    card.evaluate("""original=>{
      for(const photo of [false,true])for(const length of [1,120]){
        const c=original.cloneNode(true);
        c.querySelector(':scope > .nearby-photo-frame')?.remove();
        const d=c.querySelector(':scope > details'),s=d.querySelector('summary');
        const text=document.createElement('p');
        text.textContent='Fróðleikur um staðinn. '.repeat(length);
        d.append(text);d.open=false;
        if(photo){
          const frame=document.createElement('span');
          frame.className='nearby-photo-frame';
          frame.innerHTML='<img class="nearby-place-photo" width="160" height="90" alt="">';
          c.prepend(frame);
        }
        original.after(c);
        try{
          const box=e=>e.getBoundingClientRect(),b=box(c),img=c.querySelector(':scope > .nearby-photo-frame img');
          const before=img&&box(img),star=box(c.querySelector(':scope > .nearby-star'));
          d.open=true;
          const p=box(text);
          if(p.width<b.width-8||p.top<box(s).bottom-1||star.right<b.right-5||box(s).right>star.left+1||
            (photo?(getComputedStyle(img).objectFit!=='contain'||before.height!==box(img).height||
            box(img).bottom>p.top+1||before.right>box(s).left+1):box(s).left>b.left+20))
            throw Error(JSON.stringify([c.dataset.creditName,b,box(s),p,before,star]));
        }finally{c.remove()}
      }
    }""")


def verify(p,root,card,name):
    button=root.locator('.nearby-shared-credits > button')
    modal=root.locator('.nearby-source-dialog')
    expect(button).to_have_count(1)
    expect(button).to_have_accessible_name('Heimildir og leyfi')
    expect(root.locator('article .nearby-camera-info')).to_have_count(0)
    for w,h in [(393,852),(852,393),(320,568)]:
        p.set_viewport_size(dict(width=w,height=h))
        for size in [100,150]:
            p.evaluate("s=>document.documentElement.style.fontSize=s+'%'",size)
            measure_variants(card)
            expect(button).to_be_visible()
            # Measure both boxes in the same frame, even while the browser scrolls to focus.
            box,first=button.evaluate('(button,card)=>[button,card].map(e=>e.getBoundingClientRect().toJSON())',card.element_handle())
            assert min(box['width'],box['height'])>=44
            assert box['y']+box['height']<=first['y']+1,(box,first)
            assert abs(box['x']+box['width']-first['x']-first['width'])<3,(box,first)
            button.focus()
            button.press('Enter')
            expect(modal).to_be_visible()
            expect(modal).to_contain_text(name)
            close=modal.get_by_role('button',name='Loka heimildum',exact=True)
            expect(close).to_be_focused()
            assert modal.evaluate('d=>d.scrollWidth<=d.clientWidth+1')
            if size==100:close.click()
            else:p.keyboard.press('Escape')
            expect(modal).to_be_hidden()
            expect(button).to_be_focused()
    p.evaluate("document.documentElement.style.fontSize='100%'")
    p.set_viewport_size(dict(width=393,height=852))


def check(device,rows):
    for cat in ['outdoors','webcams','sights','events','food','practical']:
        rows.clear()
        p=device('first')
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(15000)
        p.set_default_navigation_timeout(30000)
        lat,lon,cc=(45.6495,13.7768,'IT') if cat=='webcams' else (
          (28.1903,-16.6656,'ES') if cat=='outdoors' else (28.37,-16.55,'ES'))
        p.evaluate("x=>{testStop=x;switchFixture('shared')}",dict(latitude=lat,longitude=lon,country_code=cc))
        p.locator('#nearbyOpenBtn').click()
        p.locator('[data-nearby-category='+cat+']').click()
        p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
        root=p.locator('#nearbyPanel')
        cards=root.locator('.nearby-results > article')
        card=cards.first
        expect(card).to_be_visible()
        if cat=='outdoors':
            lajas=cards.filter(has_text='Las Lajas')
            expect(lajas).to_have_count(4)
            assert set(lajas.evaluate_all('els=>els.map(e=>e.dataset.facility)'))=={
              'Bílastæði','Útivistarsvæði','Tjaldsvæði','Hjólhýsasvæði'}
            for item in lajas.all():
                expect(item.locator('summary').first).to_contain_text(item.get_attribute('data-facility'))
                expect(item).to_contain_text('Parque Natural de Corona Forestal')
        name=card.get_attribute('data-credit-name')
        verify(p,root,card,name)
        card.locator('.nearby-star').click()
        expect(card.locator('.nearby-star')).to_have_text('★')
        p.reload()
        p.locator('#nearbyOpenBtn + button').click()
        saved=p.locator('.nearby-saved')
        verify(p,saved,saved.locator('article').first,name)
        assert not errors,errors
        p.context.close()
        print('PASS',cat,name)
