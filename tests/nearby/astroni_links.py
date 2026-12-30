"""OPEN_DATA=astroni python -Bu tests/nearby/favorites-browser.py"""
from playwright.sync_api import expect


def check(device,rows):
    p=device('first')
    p.clock.set_fixed_time('2026-12-30T12:00:00Z')
    p.evaluate("()=>{testStop={latitude:40.84,longitude:14.15,country_code:'IT'};switchFixture('shared')}")
    p.locator('#nearbyOpenBtn').click()
    p.locator('[data-nearby-category=outdoors]').click()
    for scope in ['#nearbyPanel','.nearby-saved']:
        if scope=='.nearby-saved':
            p.reload()
            p.locator('#nearbyOpenBtn + button').click()
        root=p.locator(scope)
        card=root.locator('article').filter(has_text='Astroni').first
        card.locator('summary').first.click()
        expect(card.get_by_text('Upphaf og færð eru óstaðfest.',exact=False)).to_be_visible()
        for label in ['© OpenStreetMap contributors','Waymarked Trails · ODbL']:
            link=card.get_by_text(label,exact=True).first
            expect(link).to_be_visible()
            expect(link).to_have_css('color','rgb(103, 170, 255)')
        button=root.locator('.nearby-shared-credits > button:visible')
        button.click()
        dialog=root.locator('.nearby-source-dialog:visible')
        expect(dialog).to_contain_text('wmt-9082234')
        expect(dialog.locator('a[href="https://fixture.test/nearby-wmt.json"]')).to_have_count(1)
        for link in dialog.locator('a[href]').all():
            expect(link).to_have_css('color','rgb(103, 170, 255)')
        p.keyboard.press('Escape')
        if scope=='#nearbyPanel':
            card.locator('.nearby-star').click()
            expect(card.locator('.nearby-star')).to_have_text('★')
        print(scope,'Astroni OK')
