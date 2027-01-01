"""PARIS=pairs python -Bu tests/nearby/favorites-browser.py
Offline replay of Paris Data 127485 / 128772 and OSM way 152843972. Test dates only.
"""
import json
from pathlib import Path
from playwright.sync_api import expect

root=Path(__file__).resolve().parents[2]
catalog=json.loads((root/'nearby-generated.json').read_text())
osm=next(item for batch in catalog['batches'].values() for item in batch if item.get('wikidata')=='Q3289836')
city=next(i for i in json.loads((root/'nearby-paris.json').read_text())['items'] if i['id']=='paris-market-73')
names=[
    "Venez visiter le Village de Noël sur le parvis de l'Hôtel de Ville",
    "Come visit the Christmas Village on the plaza in front of City Hall",
]
slugs=['venez-visiter-le-village-de-noel-sur-le-parvis-de-l-hotel-de-ville-127485',
       'come-visit-the-christmas-village-on-the-plaza-in-front-of-city-hall-128772']
events=[dict(id=slug[-6:],name=name,source='https://www.paris.fr/evenements/'+slug,
             kind='event',provider='paris_events',country='FR',latitude=48.8566869911185,
             longitude=2.35157188126248,dates=['2026-12-29'],address='Parvis de l’Hôtel de Ville')
        for name,slug in zip(names,slugs)]


def check(device,rows):
    p=device('first')
    p.set_default_timeout(4000)
    p.clock.set_fixed_time('2026-12-29T12:00:00Z')
    # Hours visible on the supplied iPhone screenshots; the photo adapter remains offline.
    hours={'shifts':[{'weekdays':list(range(1,8)),'from':'08:00','to':'19:30'}]}
    live=[events[1],dict(osm,marketHours=hours,marketNote=dict(lang='is',text='Lýsing úr prófi')),events[0]]
    p.route('**/functions/v1/nearby-supplement',lambda r:r.fulfill(json=dict(
        version=1,reviewedOn='2026-12-29',feeds={},items=[dict(i,validUntil='2026-12-30') for i in live])))
    # Monitor the exact photo identity passed to the existing loader without external network requests.
    p.route('**/nearby-photos.js*',lambda r:r.fulfill(content_type='text/javascript',body="""
    window.NearbyPhotos={mount:()=>({reset(){},watch(p,summary,card){
      if(p.wikidata==='Q3289836')card.dataset.photo=p.wikidata;
    }})};
    """))
    cards=p.locator('[data-nearby-result]')
    def search():
        p.reload()
        p.locator('#nearbyOpenBtn').click()
        p.locator('[data-nearby-category=events]').click()
        p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
    def verify(group):
        flower=group.filter(has_text='Reine')
        village=group.filter(has_text='Village')
        expect(flower).to_have_count(1)
        expect(village).to_have_count(1)
        expect(flower).to_have_attribute('data-photo','Q3289836')
        expect(flower).to_contain_text('Venjulega alla daga kl. 08:00–19:30.')
        expect(flower).to_contain_text(city['schedule'].replace('2026-12-23','23-12-2026'))
        expect(flower).to_contain_text('Lýsing úr prófi')
        for card,items in [(flower,[osm,city]),(village,events)]:
            for i in items:
                expect(card.locator('a[href="'+i['source']+'"]')).to_have_count(1)
        return flower,village
    search()
    expect(cards).to_have_count(23)
    assert p.evaluate('testPins.size')==23
    for card in verify(cards):
        card.locator('.nearby-star').click()
        expect(card.locator('.nearby-star')).to_have_text('★')
    assert len(rows)==2
    def collection():
        p.reload()
        p.locator('#nearbyOpenBtn + button').click()
        saved=p.locator('.nearby-saved article')
        expect(saved).to_have_count(2)
        return verify(saved)
    collection()
    # Both old keys must still exist until explicit removal.
    for row in list(rows.values()):
        row['snapshot'].pop('alternateSource',None)
        row['snapshot'].pop('citySchedule',None)
    for i in [events[1],city]:
        key='reviewed-'+i['id'] if i==city else json.dumps([i['source'],i['name'],i['dates']],ensure_ascii=False,separators=(',',':'))
        rows['shared','events',key]=dict(category='events',item_key=key,snapshot=dict(i,description=i.get('schedule','Ensk lýsing')))
    flower,village=collection()
    expect(village).to_contain_text('Ensk lýsing')
    assert len(rows)==4
    search()
    for card in verify(cards):
        expect(card.locator('.nearby-star')).to_have_text('★')
        card.locator('.nearby-star').click()
        expect(card.locator('.nearby-star')).to_have_text('☆')
    assert not rows
    # The English card in the screenshot shows 31 December. Both source calendars include it.
    live[0]=dict(events[1],dates=['2026-12-31'])
    live[2]=dict(events[0],dates=['2026-12-31'])
    search()
    for field in ('last','first'):
        getattr(p.locator('#nearbyPanel input[type=date]'),field).evaluate(
            "e=>{e.value='2026-12-31';e.dispatchEvent(new Event('change'))}")
        p.wait_for_function("!document.querySelector('#nearbyPanel').hasAttribute('aria-busy')")
    flower,village=verify(cards)
    expect(village).to_contain_text('31-12-2026')
    for card in (flower,village):
        card.locator('.nearby-star').click()
        expect(card.locator('.nearby-star')).to_have_text('★')
    _,saved_village=collection()
    expect(saved_village).to_contain_text('31-12-2026')
    live[2]=events[0]
    for change in [dict(latitude=48.859),dict(source='https://www.paris.fr/evenements/other-128772')]:
        live[0]=dict(events[1],**change)
        search()
        expect(cards.filter(has_text='Village')).to_have_count(2)
    live[0]=dict(events[1],dates=['2026-12-29','2026-12-30'])
    search()
    expect(cards.filter(has_text='Village')).to_have_count(2)
    live[0]=dict(events[1],dates=['2026-12-30'])
    live[1]=dict(osm,wikidata='Q1234')
    search()
    p.locator('#nearbyPanel input[type=date]').last.evaluate("e=>{e.value='2026-12-30';e.dispatchEvent(new Event('change'))}")
    expect(cards.filter(has_text='Village')).to_have_count(2)
    expect(cards.filter(has_text='Reine')).to_have_count(2)
    print('PASS Paris: pairs, pins, links, QID, hours, saved aliases, dates, location, conflicting IDs')
