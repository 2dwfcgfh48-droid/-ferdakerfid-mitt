"""PARIS=search python -B tests/nearby/favorites-browser.py"""
from playwright.sync_api import expect

def check(device,rows):
    p=device('first')
    p.set_default_timeout(3500)
    p.on('pageerror',lambda e:print('ERROR',e))
    p.clock.set_fixed_time('2026-12-29T12:00:00Z')
    cards=p.locator('[data-nearby-result]')
    def settle():
        p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
        for _ in range(12):
            more=p.locator('.nearby-more').last
            if not more.is_visible(): break
            more.click()
            p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
        assert cards.count()==p.evaluate('testPins.size')
        print(cards.count(),p.locator('#nearbyPanel input').evaluate_all('els=>els.map(e=>e.value)')[:6],cards.first.text_content()[:240] if cards.count() else '-')
    def search():
        p.locator('#nearbyOpenBtn').click()
        p.locator('[data-nearby-category=events]').click()
        settle()
    def week():
        p.locator('#nearbyPanel input[type=date]').last.evaluate("e=>{e.value='2027-01-04';e.dispatchEvent(new Event('change'))}")
        settle()
    p.route('**/nearby-paris.json*',lambda r:r.fulfill(status=404))
    search()
    week()
    assert cards.count()==1
    p.unroute('**/nearby-paris.json*')
    p.reload()
    search()
    assert cards.count()>1
    assert cards.count()==22
    week()
    assert cards.count()==69
    assert cards.filter(has_text='Bastille').count()==1
    expect(cards.filter(has_text='Bastille')).to_contain_text('ostum')
    assert not cards.filter(has_text='Telegraphe').count()
    assert cards.locator('.nearby-market-record').filter(has_text='Skrá Parísarborgar').count()==cards.count()
    assert all('–' in s for s in cards.locator('.nearby-market-record').all_text_contents())
    coords=p.evaluate('()=>{const pin=[...testPins][0];pin.el.click();return pin.coords}')
    assert p.evaluate('focusedPoint')==coords
    card=cards.first
    card.locator('.nearby-star').click()
    expect(card.locator('.nearby-star')).to_have_text('★')
    p.locator('[data-nearby-filter=event]').click()
    settle()
    assert not cards.count()
    p.reload()
    p.locator('#nearbyOpenBtn + button').click()
    saved=p.locator('.nearby-saved article')
    saved.locator('summary').first.click()
    expect(saved).to_contain_text('Skrá Parísarborgar')
    expect(saved).to_contain_text('Matvörumarkaður')
    expect(p.locator('.nearby-saved')).to_contain_text('ODbL')
    for w,h in [(393,852),(852,393),(320,568)]:
        p.set_viewport_size(dict(width=w,height=h))
        for size in (100,150):
            p.evaluate("size=>document.documentElement.style.fontSize=size+'%'",size)
            assert saved.evaluate('el=>el.scrollWidth<=el.clientWidth+1')


    p.clock.set_fixed_time('2027-03-24T12:00:00Z')
    p.reload()
    search()
    assert not cards.count()


def check_areas(device,rows):
    p=device('first')
    p.set_default_timeout(4000)
    for empty in [True,False]:
        if empty:
            p.route('**/nearby-tenerife.json*',lambda r:r.fulfill(status=404))
        else:
            p.unroute('**/nearby-tenerife.json*')
            p.reload()
        p.locator('#nearbyOpenBtn').click()
        p.locator('[data-nearby-category=events]').click()
        p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
        cards=p.locator('[data-nearby-result]')
        assert cards.count()==p.evaluate('testPins.size')==(0 if empty else 3)
    assert cards.filter(has_text='Reiknaður miðpunktur').count()==3
    assert cards.filter(has_text='Bændamarkaður').count()==0
    cards.first.locator('.nearby-star').click()
    expect(cards.first.locator('.nearby-star')).to_have_text('★')
    p.route('**/nearby-tenerife.json*',lambda r:r.fulfill(status=429))
    p.reload()
    p.locator('#nearbyOpenBtn + button').click()
    saved=p.locator('.nearby-saved article')
    saved.locator('summary').first.click()
    expect(saved).to_contain_text('CC BY')
    expect(saved).to_contain_text('fiskur')
    print('PASS Tenerife 3 areas, saved snapshot during outage')
