"""OPEN_DATA=search python -Bu tests/nearby/favorites-browser.py"""
import json
from collections import Counter
from playwright.sync_api import expect


def check(device,rows):
    for city,lat,lon,cat in [
        ('roma',41.9,12.48,'sights'),('napoli',40.85,14.26,'sights'),
        ('roma',41.9,12.48,'practical'),('napoli',40.85,14.26,'practical'),
        ('wmt',41.9,12.48,'outdoors'),('wmt',40.84,14.15,'outdoors'),
        ('odh',46.5,11.35,'outdoors'),('madrid',40.42,-3.7,'events'),('madrid',40.42,-3.7,'food'),
        ('madrid',40.42,-3.7,'practical')]:
        rows.clear()
        p=device('first')
        p.set_default_timeout(12000)
        p.set_default_navigation_timeout(30000)
        p.clock.set_fixed_time('2026-12-29T12:00:00Z')
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        cards=p.locator('[data-nearby-result]')
        def settle():
            p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
        def all_pages():
            settle()
            more=p.locator('.nearby-more').last
            for _ in range(18):
                if not more.is_visible():break
                more.click()
                settle()
            assert p.evaluate('testPins.size')==cards.count()
        def launch():
            p.evaluate("""s=>{testStop=s;switchFixture('shared')}""",dict(latitude=lat,longitude=lon,country_code='ES' if city=='madrid' else 'IT'))
            p.locator('#nearbyOpenBtn').click()
            p.locator('[data-nearby-category='+cat+']').click()
            all_pages()
        url='**/nearby-'+city+'.json*'
        p.route(url,lambda r:r.fulfill(status=503))
        launch()
        baseline=cards.count()
        p.unroute(url)
        p.reload()
        launch()
        ids=cards.evaluate_all("els=>els.map(el=>el.dataset.nearbyResult)")
        assert len(set(ids))==len(ids)
        print(city,lat,cat,'baseline',baseline,'5km',len(ids),'records',cards.locator('.nearby-open-record').count(),errors,flush=True)
        expected={('roma','sights'):138,('napoli','sights'):44,('roma','practical'):9,
                  ('napoli','practical'):2,('odh','outdoors'):4,('madrid','events'):36,
                  ('madrid','food'):12,('madrid','practical'):12,('wmt','outdoors'):17 if lat==41.9 else 1}
        assert not baseline and len(ids)==expected[city,cat]
        assert cards.locator('.nearby-open-record').count()==len(ids)
        print('types',Counter(t.split(' · ')[-1] for t in cards.locator('.nearby-result-copy .notice').all_text_contents()))
        card=cards.first
        card.locator('summary').first.click()
        details=card.locator('.nearby-open-record')
        expect(details).to_be_visible()
        if details.locator('summary').count():details.locator('summary').click()
        for w,h in [(393,852),(852,393),(320,568)]:
            p.set_viewport_size(dict(width=w,height=h))
            for size in (100,150):
                p.evaluate("size=>document.documentElement.style.fontSize=size+'%'",size)
                assert card.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
        p.set_viewport_size(dict(width=393,height=852))
        p.evaluate("document.documentElement.style.fontSize='100%'")
        card.locator('.nearby-star').click()
        expect(card.locator('.nearby-star')).to_have_text('★')
        snap=next(iter(rows.values()))['snapshot']
        assert snap['record']['license'] and len(json.dumps(snap,ensure_ascii=False).encode())<32000
        if city in ('roma','napoli'):
            expect(card.locator('img')).to_have_count(0)
            expect(card).to_contain_text('Inngangur óstaðfestur')
        if city=='wmt':
            card.get_by_text('Sýna leið á korti',exact=True).click()
            assert p.evaluate("track.type==='MultiLineString'&&bounds>1")
            assert not card.locator('a[href*="google.com/maps/dir"]').count()
        p.locator('.nearby-radius input').first.evaluate("el=>{el.value='1';el.dispatchEvent(new Event('change'))}")
        all_pages()
        print('1km',cards.count())
        assert cards.count()<=len(ids)
        if city=='wmt':assert p.evaluate('!window.track')
        if cat in ('sights','events','practical','food'):
            for f in dict(sights=['museums','historic','churches'],events=['event'],practical=['pharmacy'],food=['restaurants'])[cat]:
                p.locator('[data-nearby-filter='+f+']').click()
                all_pages()
                print(f,cards.count())
                if cat!='sights':assert not cards.count()
        p.route(url,lambda r:r.fulfill(status=429))
        p.clock.set_fixed_time('2027-05-01T12:00:00Z')
        p.reload()
        p.locator('#nearbyOpenBtn + button').click()
        saved=p.locator('.nearby-saved article')
        saved.locator('summary').first.click()
        expect(saved).to_contain_text('Meira en 90 dagar')
        panel=p.locator('.nearby-saved .nearby-shared-credits')
        panel.locator(':scope > button').click()
        expect(panel.locator('dialog')).to_contain_text(snap['name'])
        expect(panel.locator('a[href="'+snap['record']['license']+'"]')).to_be_visible()
        if city!='wmt':expect(panel.locator('dialog')).to_contain_text(snap['record']['credit'])
        panel.locator('dialog button').click()
        if city in ('roma','napoli'):expect(saved.locator('img')).to_have_count(0)
        if city=='wmt':
            expect(saved).to_contain_text('© OpenStreetMap contributors')
            expect(saved.locator('a[href*="google.com/maps/dir"]')).to_have_count(0)
            saved.get_by_text('Sýna leið á korti',exact=True).click()
            assert p.evaluate("track.type==='MultiLineString'&&bounds>1")
        assert not errors,errors
        p.context.close()
    check_enrichment(device,rows)


def check_enrichment(device,rows):
    """Synthetic primary feed with three real Ministry names and points."""
    from pathlib import Path
    rows.clear()
    p=device('first')
    p.set_default_timeout(5000)
    sample=json.loads((Path(__file__).parents[2]/'nearby-roma.json').read_text())['rows']
    sample=[r for r in sample if abs(r['x']-12.48)<.018 and abs(r['y']-41.90)<.012 and r['hours']][:3]
    assert len(sample)==3
    places=[dict(id='test-'+r['id'],name=r['name'],latitude=r['y'],longitude=r['x'],country='IT',address=r['address']) for r in sample]
    p.route('**/functions/v1/nearby-places',lambda r:r.fulfill(json={'results':places}))
    p.locator('#nearbyOpenBtn').click()
    p.locator('[data-nearby-category=sights]').click()
    cards=p.locator('[data-nearby-result]')
    for r in sample:
        item=cards.locator('xpath=self::*[@data-nearby-result="test-'+r['id']+'"]')
        expect(item).to_contain_text(r['hours'])
        assert not p.locator('[data-nearby-result="'+r['id']+'"]').count()
    cards.first.locator('.nearby-star').click()
    expect(cards.first.locator('.nearby-star')).to_have_text('★')
    old=next(iter(rows.values()))['snapshot']
    record=old.pop('record')
    p.reload()
    p.locator('#nearbyOpenBtn + button').click()
    saved=p.locator('.nearby-saved article')
    saved.locator('summary').first.click()
    expect(saved).to_contain_text(record['hours'])
    assert 'record' not in old
    print('PASS merged three points and enriched prior snapshot without writing')
    p.context.close()
