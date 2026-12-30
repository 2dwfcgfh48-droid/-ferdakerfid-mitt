"""Public response replay in an isolated device fixture. Run collect before replay."""
import json, os, runpy, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

here=Path(__file__).resolve().parent
h=runpy.run_path(str(here/'pr48-cities.py'))
env=h['demo'].__globals__
folder=Path(os.getenv('PAGES','/tmp'))
cases=[('Tenerife','Q40846','ES','Q29'),('Adeje','Q353618','ES','Q29'),
       ('Bologna','Q1891','IT','Q38'),('Salzburg','Q34713','AT','Q40'),('Lyon','Q456','FR','Q142')]
if 'collect' in sys.argv:
    from urllib.request import Request, urlopen
    from urllib.parse import urlencode
    folder.mkdir(exist_ok=True,parents=True)
    def read(url):
        request=Request(url,headers={'User-Agent':'FerdakerfidMitt/155 (https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt)'})
        with urlopen(request,timeout=30) as response:
            return json.load(response)
    def api(site,**params):
        return read('https://'+site+'/w/api.php?'+urlencode(dict(**params,format='json',formatversion=2,origin='*',maxlag=5)))
    rights=api('en.wikivoyage.org',action='query',meta='siteinfo',siprop='rightsinfo')
    (folder/'rights').write_text(json.dumps(rights))
    for name,qid,*_ in cases:
        data=read('https://www.wikidata.org/wiki/Special:EntityData/'+qid+'.json')
        (folder/qid).write_text(json.dumps(data))
        page=data['entities'][qid]['sitelinks'].get('enwikivoyage')
        if page:
            result=api('en.wikivoyage.org',action='parse',page=page['title'],prop='text|properties|revid')
            (folder/(name+'.json')).write_text(json.dumps(result))
    sys.exit()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for name,qid,cc,country in cases:
        e=json.loads((folder/qid).read_text())['entities'][qid]
        point=e['claims']['P625'][0]['mainsnak']['datavalue']['value']
        env.update(name=name,qid=qid,cc=cc,country=country,lat=point['latitude'],lon=point['longitude'])
        voyage=json.loads((folder/(name+'.json')).read_text()) if 'enwikivoyage' in e['sitelinks'] else {}
        def route(r):
            if r.request.url.endswith('nearby-culture.js'):
                source=Path(os.getenv('BEFORE',here.parents[1]/'nearby-culture.js')).read_text()
                return r.fulfill(content_type='text/javascript',body=source.replace('300-(Date.now()-lastCall)','0'))
            if r.request.url.endswith('device.js'):
                js=h['demo']().replace('const args = url.searchParams;',"""const args = url.searchParams;
                  if(url.hostname==='en.wikivoyage.org')return Promise.resolve(jsonResponse(args.get('action')==='query'?window.rights:window.guide));
                  if(url.pathname.endsWith('/'+window.entity.id+'.json'))return Promise.resolve(jsonResponse({entities:{[window.entity.id]:window.entity}}));""")
                return r.fulfill(content_type='text/javascript',body=js)
            return h['route'](r)
        for cat in h['anchors']:
            page=browser.new_page(viewport=dict(width=393,height=852))
            page.route('**/*',route)
            page.goto('http://fixture.test/')
            page.evaluate('v=>Object.assign(window,v)',dict(entity=e,guide=voyage,rights=json.loads((folder/'rights').read_text())))
            page.locator('#open').click()
            page.locator('[data-nearby-category='+cat+']').click()
            page.locator('.nearby-culture > summary').click()
            body=page.locator('.nearby-culture-body')
            page.wait_for_function("""()=>{const b=document.querySelector(".nearby-culture-body");return b.textContent.length && !b.hasAttribute("aria-busy")}""")
            card=body.locator('article').filter(has_text='Ferðafróðleikur ·').first
            print(name,cat,body.locator('strong').all_text_contents(),body.text_content()[:95],flush=True)
            if not os.getenv('BEFORE'):
                expect(card).to_be_visible()
                assert 'Wine Horses' not in body.text_content() or cat!='food'
                if cat=='outdoors':
                    assert 'Covo Club' not in body.text_content()
                    assert '· Bílastæði' not in card.text_content()
                if cat=='food' and name in ('Tenerife','Bologna','Salzburg'):
                    assert card.locator('a[href*="eambrosia-api/api/v2"]').count()
                if cat=='events':
                    assert 'Montée du Gourguillon' not in card.text_content()
                if cat!='sights':
                    assert not body.locator('.nearby-culture-hero img').count()
                assert card.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                headings=card.locator('strong').all_text_contents()
                prose=card.locator('p[lang=en]').all_text_contents()
                card.locator(':scope > .nearby-star').click()
                dialog=page.locator('.nearby-saved')
                page.locator('#open + button').click()
                dialog.get_by_text('Loka',exact=True).click()
                page.locator('#open + button').click()
                dialog.locator('article > details > summary').first.click()
                expect(dialog.locator('article > details strong').first).to_be_attached()
                for heading in headings: expect(dialog).to_contain_text(heading)
                if prose:
                    expect(dialog.locator('p[lang=en]')).to_have_text(prose)
            page.close()
