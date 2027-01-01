"""PR 71. Offline Chromium, temporary stars and local event edition only."""
from playwright.sync_api import expect, sync_playwright
from live_food import local


def check(browser, width):
    page = browser.new_page(viewport=dict(width=width, height=852))
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route('**/*', local)
    page.goto('http://localhost/')
    page.clock.set_fixed_time('2027-01-01T12:00:00Z')
    for lib in ['open', 'reviewed']:
        page.add_script_tag(url=f'http://localhost/nearby-{lib}.js')
    page.evaluate("""async () => {
      const mount=NearbyFavorites.mount, rows=new Map();
      NearbyFavorites.mount=opts=>{
        window.options=opts;
        return window.collection=mount(opts);
      };
      window.rows=rows;
      NearbyDiscovery.mount({host:document.querySelector('#panel'),button:document.querySelector('#open'),
        context:()=>({owner:'local',tripId:'test',stopId:'city',stops:[{id:'city',name:'Bolzano',
          country_code:'IT',latitude:46.5,longitude:11.35,start_date:'2027-01-01',end_date:'2027-01-01'}]}),
        store:{list:async()=>structuredClone([...rows.values()]),set:async(t,r,remove)=>
          remove?rows.delete(r.item_key):rows.set(r.item_key,structuredClone(r))},
        request:async()=>null,showPoints:points=>window.points=points,showArea(){},clearPoints(){}});
      await collection.refresh();
    }""")
    page.locator('#open').click()
    page.locator('[data-nearby-category=events]').click()
    events = page.locator('#panel .nearby-results article').filter(has_text='Bolzano Old Town')
    expect(events).to_have_count(2)
    saved = page.locator('.nearby-saved')
    show = page.locator('#open + button')

    def dates(cards):
        expect(cards).to_have_count(2)
        for card in cards.all():
            card.locator('summary').first.click()
            date = card.locator('time[datetime="2027-01-01"]').first
            expect(date).to_be_visible()
            expect(date).to_have_text('01-01-2027')
            expect(date).to_have_css('white-space', 'nowrap')
            assert date.evaluate('e=>e.getClientRects().length===1')
        text = ' '.join(cards.all_inner_texts())
        for hour in ('14', '15'):
            assert '01-01-2027 kl. '+hour+':00' in text

    dates(events)
    for star in events.locator('.nearby-star').all():
        star.click()
        expect(star).to_have_text('★')
    assert page.evaluate("()=>[...rows.values()].every(r=>r.snapshot.description.includes('2027-01-01'))")
    show.click()
    expect(saved.locator('.nearby-star')).to_have_count(2)
    page.keyboard.press('Escape')
    show.click()
    dates(saved.locator('article').filter(has_text='Bolzano Old Town'))
    for _ in range(2):
        saved.locator('.nearby-star').first.click()
    page.keyboard.press('Escape')
    expect(events.locator('.nearby-star')).to_have_text(['☆','☆'])

    # Use actual reading cards and star handlers, without looking up a real destination.
    page.evaluate("""() => {
      const root=document.querySelector('#panel');
      for(const [name,category,location] of [
        ['Garður','outdoors',{latitude:28.12,longitude:-16.73}],
        ['Safn','sights',{latitude:46.5,longitude:11.35}],
        ['Almennt','sights',{}],['Ógilt','outdoors',{latitude:91,longitude:1}],
        ['Tilvísun','outdoors',{latitude:28,longitude:-16,referenceOnly:true}]
      ]){
        const p={name,...location,readingSection:'Fróðleikur',readingLanguage:'is',description:'Lýsing',
          source:'https://is.wikipedia.org/w/index.php?oldid=1',license:'https://creativecommons.org/licenses/by-sa/4.0/'};
        const card=options.readingCard(p);
        root.append(card);
        collection.star(card,category,name,p);
      }
    }""")
    stars = page.locator('#panel .nearby-reading-card > .nearby-star')
    expect(stars).to_have_count(5)
    for star in stars.all():
        star.click()
        expect(star).to_have_text('★')
    show.click()
    cards = saved.locator('.nearby-reading-card')
    expect(cards).to_have_count(5)
    page.keyboard.press('Escape')
    page.evaluate('()=>collection.reset()')
    show.click()
    expect(cards).to_have_count(5)
    for name in ['Almennt','Ógilt']:
        expect(cards.filter(has_text=name).locator('.nearby-actions')).to_have_count(0)
    ref = cards.filter(has_text='Tilvísun')
    expect(ref.locator('.nearby-actions a')).to_have_count(0)
    expect(ref.locator('.nearby-actions button')).to_contain_text('tilvísunarpunkt')
    for name,coords in [('Garður',[28.12,-16.73]), ('Safn',[46.5,11.35])]:
        card = cards.filter(has_text=name)
        expect(card.locator('.nearby-star')).to_have_text('★')
        link = card.locator('.nearby-actions a')
        expect(link).to_be_visible()
        assert link.evaluate("a=>new URL(a.href).searchParams.get('destination')")==','.join(map(str,coords))
        assert card.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        card.get_by_text('Sýna á korti',exact=True).click()
        expect(saved).to_be_hidden()
        assert page.evaluate('()=>[points[0].latitude,points[0].longitude]')==coords
        show.click()
        card.locator('.nearby-star').click()
        expect(card).to_have_count(0)
    page.keyboard.press('Escape')
    # Keep each date together even when the whole range cannot fit on one line.
    page.evaluate("""() => {
      const line=options.dateLine('2026-12-31 – 01.01.2027');
      line.id='range-test';
      line.style.width='8em';
      document.body.append(line);
      const record={provider:'hub',date:'2027-01-01',id:'demo',source:'https://example.org/',
        credit:'Test',license:'https://creativecommons.org/publicdomain/zero/1.0/'};
      NearbyOpen.render(document.body,{record,provider:'hub'},options.node,options.sourceInfo,options.dateLine);
    }""")
    span=page.locator('#range-test time')
    expect(span).to_have_text(['31-12-2026','01-01-2027'])
    assert span.evaluate_all('els=>els.every(e=>e.getClientRects().length===1)')
    assert span.first.bounding_box()['y'] < span.last.bounding_box()['y']
    expect(page.locator('body > .nearby-open-record time.date-nowrap')).to_have_text('01-01-2027')
    assert not errors, errors
    print(width,'OK')
    page.close()


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    for width in (320,393):
        check(browser,width)
    browser.close()
