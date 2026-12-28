"""Actual search, date controls and collection, isolated from all external services."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[2]
markets = next(batch for batch in json.loads((root/'nearby-generated.json').read_text())['batches'].values()
               if any(row['name']=='Højbro Plads Julemarked' for row in batch))
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    page = browser.new_page(viewport=dict(width=393,height=852))
    page.route('**/*', lambda route: route.abort())
    page.route('https://fixture.invalid/', lambda route: route.fulfill(content_type='text/html; charset=utf-8',
               body='<button id="open">Open</button><section id="panel"></section>'))
    page.goto('https://fixture.invalid/')
    page.add_style_tag(path=root/'nearby-discovery.css')
    page.route('https://fixture.invalid/reviewed.js',lambda r:r.fulfill(path=root/'nearby-reviewed.js'))
    page.add_script_tag(url='https://fixture.invalid/reviewed.js')
    for script in ['favorites','discovery']:
        page.add_script_tag(path=root/f'nearby-{script}.js')
    page.evaluate("""rows=>{
      const day=NearbyReviewed.today();
      for(const row of rows)row.validUntil=day;
      window.fetch=async url=>Response.json({version:1,reviewedOn:day,items:String(url).includes('generated')?rows:[]});
      const saved=new Map(),stop={...rows[0],id:'test',country_code:'DK',start_date:'2026-12-20',end_date:'2026-12-21'};
      NearbyDiscovery.mount({button:document.querySelector('#open'),host:document.querySelector('#panel'),
        context:()=>({owner:'test',tripId:'test',stopId:'test',stops:[stop]}),showPoints(){},clearPoints(){},
        store:{list:async()=>[...saved.values()],set:async(t,r)=>saved.set(r.item_key,r)}});
    }""",[markets[0],markets[1]])
    page.locator('#open').click()
    page.locator('[data-nearby-category=events]').click()
    cards=page.locator('#panel .nearby-event-card')
    market=cards.filter(has_text='Højbro')
    expect(market).to_have_count(1)
    expect(cards.filter(has_text='Torvehallerne')).to_contain_text('Starfstímabil óstaðfest')
    market.locator('.nearby-star').click()
    page.locator('input[type=date]').first.evaluate("e=>{e.value='2026-12-21';e.dispatchEvent(new Event('change'))}")
    expect(market).to_have_count(0)
    expect(cards).to_have_count(1)
    page.locator('#open + button').click()
    saved=page.locator('.nearby-saved .nearby-event-card')
    expect(saved).to_contain_text('Utan valinna ferðadaga')
    saved.locator('.nearby-result-overview').click()
    expect(saved).to_contain_text('2026-12-20')
    expect(saved.locator('a[href*="kbhjulemarked.dk"]')).to_have_count(1)
    print('PASS Højbro inclusive end, unknown schedule, date change and saved status')
