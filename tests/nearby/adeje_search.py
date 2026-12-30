"""TENERIFE=adeje python -B tests/nearby/favorites-browser.py"""
from playwright.sync_api import expect


def check(device, rows):
    for cat in ['sights','food','events','outdoors','practical']:
        rows.clear()
        p=device('first')
        p.set_default_timeout(8000)
        p.locator('#nearbyOpenBtn').click()
        p.locator('[data-nearby-category='+cat+']').click()
        p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
        cards=p.locator('[data-nearby-result]')
        print(cat,cards.count(),flush=True)
        if cards.count():
            star=cards.first.locator('.nearby-star')
            star.click()
            expect(star).to_have_text('★')
            before=repr(rows)
            p.reload()
            p.locator('#nearbyOpenBtn + button').click()
            saved=p.locator('.nearby-saved article')
            saved.locator('summary').first.click()
            expect(saved.locator('.nearby-registry-facts')).to_be_visible()
            assert before==repr(rows)
        p.context.close()
