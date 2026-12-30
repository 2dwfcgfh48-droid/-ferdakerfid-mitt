"""TENERIFE=search python -B tests/nearby/favorites-browser.py
Use the entire local register and real search code. External functions return empty pages.
"""
from playwright.sync_api import expect
from collections import Counter
from math import radians, asin, sqrt, cos, sin
from pathlib import Path
import json


def distance(x,y):
    a=sin(radians(y-28.37)/2)**2+cos(radians(28.37))*cos(radians(y))*sin(radians(x+16.55)/2)**2
    return 12742000*asin(sqrt(a))


def check(device, rows):
    registry=json.loads((Path(__file__).parents[2]/'nearby-tenerife.json').read_text())
    total=set()
    fields=set()
    for cat,negative in [('sights','churches'),('events','event'),('food','restaurants'),
                         ('outdoors',None),('practical','pharmacy')]:
        rows.clear()
        p=device('first')
        p.set_default_timeout(12000)
        p.set_default_navigation_timeout(30000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        # Baseline: the same search and empty external responses without the local file.
        p.route('**/nearby-tenerife.json*',lambda r:r.fulfill(status=404))
        p.locator('#nearbyOpenBtn').click()
        p.locator('[data-nearby-category='+cat+']').click()
        p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
        assert not p.locator('[data-nearby-result]').count() and not p.evaluate('testPins.size')
        p.unroute('**/nearby-tenerife.json*')
        p.reload()
        p.locator('#nearbyOpenBtn').click()
        p.locator('[data-nearby-category='+cat+']').click()
        cards=p.locator('[data-nearby-result]')
        def settle():
            p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
        def measure(km):
            settle()
            more=p.locator('.nearby-more').last
            for _ in range(15):
                if not more.is_visible(): break
                more.click()
                settle()
            points=p.evaluate('Array.from(testPins,x=>[x.el.title,...x.coords])')
            expected=set()
            for source,name,x,y,facts,*groups in registry['rows']:
                if not source or cat not in groups[0] or distance(x,y)>km*1000: continue
                if cat=='food' and facts not in ('panaderia pasteleria','comidas preparadas','vinoteca'): continue
                expected.add((name.strip(),x,y))
            assert len(points)==cards.count()==len(expected),(cat,km,len(points),cards.count(),len(expected),errors)
            assert set(map(tuple,points))==expected
            return expected
        found=measure(5)
        total.update(found)
        lines=cards.locator('.nearby-registry-facts').all_text_contents()
        assert len(lines)==len(found)
        for point,line in zip(p.evaluate('Array.from(testPins,x=>[x.el.title,...x.coords])'),lines):
            for fact in line.split(' · ',2)[-1].split(' · ') if line.startswith('Eldri gögn · ') else line.split(' · '):
                fields.add((*point,fact))
        print(cat,len(found),Counter(line.split(' · ')[0] for line in lines),flush=True)
        coords=p.evaluate('()=>{const pin=[...testPins][0];pin.el.click();return pin.coords}')
        assert p.evaluate('focusedPoint')==coords
        card=cards.first
        expect(card.locator('details').first).to_have_attribute('open','')
        card.locator('.nearby-star').click()
        expect(card.locator('.nearby-star')).to_have_text('★')
        p.locator('.nearby-radius input').first.evaluate("el=>{el.value='1';el.dispatchEvent(new Event('change'))}")
        print('1 km',cat,len(measure(1)))
        if cat in ('events','practical'):
            positive='market' if cat=='events' else 'groceries'
            p.locator('.nearby-radius input').first.evaluate("el=>{el.value='5';el.dispatchEvent(new Event('change'))}")
            settle()
            p.locator('[data-nearby-filter='+positive+']').click()
            settle()
            assert cards.count()
            if cat=='practical':
                assert all(json.loads(id.split(':',1)[1])[0]==1 for id in cards.evaluate_all('els=>els.map(e=>e.dataset.nearbyResult)'))
        if cat=='food':
            p.locator('.nearby-cuisines summary').click()
            p.locator('.nearby-cuisines input').first.check()
            p.locator('.nearby-cuisines button').click()
            settle()
            assert not cards.count()
        if negative:
            p.locator('[data-nearby-filter='+negative+']').click()
            settle()
            assert not cards.count()
        p.reload()
        p.locator('#nearbyOpenBtn + button').click()
        saved=p.locator('.nearby-saved article')
        saved.locator('summary').first.click()
        expect(saved.locator('.nearby-registry-facts')).to_be_visible()
        if cat=='events': saved.locator('summary').last.click()
        saved.get_by_text('Sýna á korti').click()
        assert p.evaluate('focusedPoint')==coords
        p.route('**/nearby-tenerife.json*',lambda r:r.fulfill(status=429))
        p.reload()
        p.locator('#nearbyOpenBtn + button').click()
        saved.locator('summary').first.click()
        p.locator('.nearby-saved .nearby-shared-credits > button').click()
        expect(p.locator('.nearby-saved .nearby-source-dialog a[href^="https://datos.tenerife.es/"]')).to_be_visible()
        assert not errors,errors
        p.context.close()
    print('Unique',len(total),'distinct facts',len(fields))
    assert (len(total),len(fields))==(185,200),(len(total),len(fields))
    check_merge(device)


def check_merge(device):
    # Synthetic overlap test only. Reuse the first item actually found, never count it as coverage.
    p=device('first')
    p.set_default_timeout(5000)
    p.locator('#nearbyOpenBtn').click()
    p.locator('[data-nearby-category=food]').click()
    cards=p.locator('[data-nearby-result]')
    expect(cards).to_have_count(20)
    name,lon,lat=p.evaluate('Array.from(testPins,x=>[x.el.title,...x.coords])[0]')
    def provider(r):
        offset=r.request.post_data_json['offset']
        places=[] if not offset else [dict(name=name,latitude=lat,longitude=lon,id='existing',country='ES',
                                           website='https://fixture.test/original')]
        r.fulfill(json=dict(results=places,page=dict(offset=offset,has_more=not offset,
            next_offset=None if offset else 20,capped=False)))
    p.route('**/functions/v1/nearby-places',provider)
    p.reload()
    p.locator('#nearbyOpenBtn').click()
    p.locator('[data-nearby-category=food]').click()
    expect(cards).to_have_count(20)
    p.locator('.nearby-more').last.click()
    existing=p.locator('[data-nearby-result=existing]')
    expect(existing).to_have_count(1)
    expect(existing.locator('a[href="https://fixture.test/original"]')).to_have_count(1)
    expect(existing.locator('.nearby-registry-facts')).to_have_count(1)
    assert p.evaluate('point=>[...testPins].filter(p=>JSON.stringify(p.coords)===JSON.stringify(point)).length',[lon,lat])==1
    p.context.close()
    print('Delayed duplicate PASS')
