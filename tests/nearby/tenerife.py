"""TENERIFE=1 python tests/nearby/favorites-browser.py"""
from playwright.sync_api import expect


def check(device, rows):
    for cat, name, lat, lon, address, facts in [
        ('food','Arepera Gocharepa',28.12,-16.72,'Calle Grande 33, 38670 Adeje',['Sæti inni 30','Sæti á verönd 20']),
        ('events','Mercado del Agricultor de La Guancha',28.388819,-16.665644,'',['Bændamarkaður','Santa Catalina']),
        ('practical','¡A Comer! Dulceria panaderia',28.480112,-16.433462,'',['panaderia pasteleria']),
        ('sights','Cañada Blanca',28.223986,-16.626988,'',['Centro de visitantes','Parque Nacional del Teide']),
        ('outdoors','Cruz de Luis',28.341139,-16.575719,'',['Área de descanso','Parque Natural de Corona Forestal']),
    ]:
        rows.clear()
        p=device('first')
        place=dict(id=cat,name=name,latitude=lat,longitude=lon,address=address,country='ES',
                   kind='market' if cat=='events' else cat)
        p.evaluate('x=>{window.registryPlace=x;switchFixture("shared")}',place)
        calls=[]
        p.on('request',lambda r: calls.append(r.url) if 'nearby-tenerife' in r.url else None)
        p.locator('#nearbyOpenBtn').click()
        p.locator('[data-nearby-category='+cat+']').click()
        card=p.locator('.nearby-result').first
        def verify(card):
            card.locator('summary').first.click()
            for fact in facts:
                expect(card.get_by_text(fact,exact=False).first).to_be_visible()
            for width,height in [(393,852),(852,393),(320,568)]:
                p.set_viewport_size(dict(width=width,height=height))
                assert card.evaluate('el=>el.scrollWidth<=el.clientWidth+1'),cat
            panel=p.locator('.nearby-shared-credits:visible').last
            panel.locator(':scope > button').click()
            expect(panel.locator('dialog section').first.locator('a')).to_have_count(3)
            panel.locator('dialog button').click()
        verify(card)
        card.locator('.nearby-star').click()
        expect(card.locator('.nearby-star')).to_have_text('★')
        assert len(calls)==1
        p.reload()
        def reopen():
            p.locator('#nearbyOpenBtn + button').click()
            return p.locator('.nearby-saved article').first
        verify(reopen())
        assert len(calls)==2
        snapshot=next(iter(rows.values()))['snapshot']
        original=snapshot.copy()
        if cat=='food':
            snapshot['description']='Calle Grande 34, 38670 Adeje'
        else:
            snapshot['latitude']+=0.002
        with p.expect_response('**/nearby-tenerife.json*') as response:
            p.reload()
            wrong=reopen()
        assert response.value.body()
        wrong.locator('summary').first.click()
        expect(wrong.locator('.nearby-registry-facts')).to_have_count(0)
        snapshot.update(original)
        p.route('**/nearby-tenerife.json*',lambda r:r.fulfill(status=429))
        p.reload()
        saved=reopen()
        saved.locator('summary').first.click()
        if cat=="events": saved.locator("summary").last.click()
        expect(saved.get_by_text('Sýna á korti')).to_be_visible()
        expect(saved.locator('.nearby-registry-facts')).to_have_count(0)
        for fact in facts:
            assert fact not in saved.inner_text()
        p.context.close()
        print(cat,'PASS',facts)
