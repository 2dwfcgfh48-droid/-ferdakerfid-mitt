"""Render actual public editions on their retrieval day. No live or private trip inputs."""
import json,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from live_food import local,root

out=Path(os.environ.get('GUIDE_SHOTS','/tmp/finalshots'))
out.mkdir(exist_ok=True,parents=True)
def check(browser,cat,city,code,lat,lon,day,edition=None):
    if os.getenv('ONLY') and os.getenv('ONLY') not in (cat,city):return
    p=browser.new_page(viewport=dict(width=393,height=852))
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.route('**/*',local)
    p.goto('http://localhost/')
    p.clock.set_fixed_time((edition['reviewedOn'] if edition else day)+'T12:00:00Z')
    for lib in ['open','reviewed']:
        p.add_script_tag(url='http://localhost/nearby-'+lib+'.js')
    print(city,cat,p.evaluate("""async()=>self.Translator?await Translator.availability({sourceLanguage:'en',targetLanguage:'is'}):'no Translator'"""))
    p.evaluate("""s=>{
      const saved=new Map();
      NearbyDiscovery.mount({host:document.querySelector('#panel'),button:document.querySelector('#open'),
       context:()=>({owner:'local',tripId:'local',stopId:'city',stops:[{id:'city',...s}]}),
       store:{list:async()=>[...saved.values()],set:async(t,row,remove)=>remove?saved.delete(row.item_key):saved.set(row.item_key,row)},
       request:async()=>{throw Error('offline')},showArea(){},showPoints(){},clearPoints(){}});
    }""",dict(name=city,label=city,country_code=code,latitude=lat,longitude=lon,start_date=day,end_date=day))
    p.locator('#open').click()
    p.locator('[data-nearby-category='+cat+']').click()
    p.wait_for_selector('#panel:not([aria-busy])')
    list_=p.locator('#panel .nearby-results').last
    articles=list_.locator('article')
    print(articles.count(),list_.inner_text()[:100])
    assert articles.count()>0
    if city=='Adeje':
        p.locator('#panel input[type=range]').first.fill('10')
        p.wait_for_selector('#panel:not([aria-busy])')
        more=p.locator('button.nearby-more:visible').first
        for _ in range(15):
            if 'Ferðamannaupplýsingar' in list_.inner_text() or not more.count():break
            more.click()
            p.wait_for_selector('#panel:not([aria-busy])')
        articles=articles.filter(has_text='Ferðamannaupplýsingar')
        assert articles.count()>0
    if city=='Teide':
        assert 'Waymarked Trails' in list_.text_content()
        articles=articles.filter(has_text='Waymarked Trails')
    if edition:
        names=[r['name'] for r in edition['items'] if day in r['dates']]
        assert any(n in list_.inner_text() for n in names)
        labels=articles.evaluate_all("els=>els.map(a=>a.innerText)")
        assert len(set(labels))==len(labels),labels
    info=p.locator('#panel .nearby-shared-credits > button:visible')
    expect(info).to_have_count(1)
    assert info.bounding_box()['y']<articles.first.bounding_box()['y']
    articles.first.scroll_into_view_if_needed()
    p.screenshot(path=out/(city+'-'+cat+'.png'))
    star=articles.first.locator('.nearby-star').first
    star.click()
    expect(star).to_have_text('★')
    p.locator('#open + button').click()
    saved=p.locator('.nearby-saved')
    expect(saved.locator('.nearby-shared-credits > button')).to_be_visible()
    expect(saved.locator('.nearby-star').first).to_have_text('★')
    assert not errors,errors
    print('PASS',city,cat)
    p.close()

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for file in ['helsinki','bretagne','hub','paris']:
        edition=json.loads((root/f'nearby-{file}-events.json').read_text())
        day=edition['reviewedOn']
        row=min(edition['items'],key=lambda r:r['dates'][0])
        day=row['dates'][0]
        check(b,'events',file,row['country'],row['latitude'],row['longitude'],day,edition)
    day=edition['reviewedOn']
    check(b,'practical','Adeje','ES',28.12,-16.73,day)
    check(b,'outdoors','Teide','ES',28.272,-16.642,day)
    for cat in ['practical','sights','outdoors','food']:
        check(b,cat,'Bolzano','IT',46.5,11.35,day)
    check(b,'webcams','Bardolino','IT',45.547,10.719,day)
    b.close()
