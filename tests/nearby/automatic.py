"""Replay public Action API responses and isolated trip store."""
import os, json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

here=Path(__file__).resolve().parent
root=here.parents[1]
# Reuse the device harness without running the old city assertions.
import runpy
h=runpy.run_path(str(here/'pr48-cities.py'))
env=h['demo'].__globals__

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for name,qid,cc,country,lat,lon in [
        ('Graz','Q13298','AT','Q40',47.071,15.439),
        ('Porto','Q36433','PT','Q45',41.149,-8.61),
        ('Tallinn','Q1770','EE','Q191',59.437,24.745)]:
        env.update(name=name,qid=qid,cc=cc,country=country,lat=lat,lon=lon)
        response=json.loads((Path(os.getenv('PAGES','/tmp'))/(name+'.json')).read_text())['parse']
        assert response['properties']['wikibase_item']==qid
        wiki=json.loads((Path(os.getenv('PAGES','/tmp'))/(name+'wiki.json')).read_text())
        def route(r):
            if os.getenv('BEFORE') and r.request.url.endswith('nearby-culture.js'):
                return r.fulfill(path=os.environ['BEFORE'])
            if r.request.url.endswith('device.js'):
                js=h['demo']().replace('labels:{is:', 'sitelinks:window.wiki.links,labels:{is:')
                js=js.replace('const args = url.searchParams;', """const args = url.searchParams;
                const entry=window.wiki?.[url.hostname];
                if(entry && args.get('titles')===entry.q.query.pages[0].title)return Promise.resolve(jsonResponse(entry.q));
                if(entry && args.get('pageid')==entry.p.parse.pageid)return Promise.resolve(jsonResponse(entry.p));""")
                js=js.replace("if (url.origin !== location.origin)", """if(url.hostname==='en.wikivoyage.org')return Promise.resolve(jsonResponse(args.get('action')==='query'?
                window.wiki.rights:{parse:window.response}));
                if (url.origin !== location.origin)""")
                return r.fulfill(content_type='text/javascript',body=js)
            return h['route'](r)
        for cat in h['anchors']:
            page=browser.new_page(viewport=dict(width=393,height=852))
            page.route('**/*',route)
            page.goto('http://fixture.test/')
            page.evaluate('w=>{window.wiki=w}',wiki)
            page.evaluate('p=>{window.response=p}',response)
            page.locator('#open').click()
            page.locator('[data-nearby-category='+cat+']').click()
            page.locator('.nearby-culture > summary').click()
            body=page.locator('.nearby-culture-body')
            page.wait_for_function("""()=>{const b=document.querySelector(".nearby-culture-body");return b.textContent.length>0 && !b.hasAttribute("aria-busy")}""")
            expect(body).not_to_have_attribute('aria-busy','true',timeout=12000)
            if os.getenv('BEFORE'):
                print(name,cat,body.locator('p[lang],.nearby-culture-original p').evaluate_all('els=>els.map(e=>e.textContent.slice(0,75))'),flush=True)
                page.close()
                continue
            card=body.locator('article').filter(has_text='Ferðafróðleikur ·').first
            expect(card).to_be_visible()
            if not card.locator(':scope > details').evaluate('el=>el.open'):
                card.locator(':scope > details > summary').click()
            if cat in ('events','sights'):
                expect(card).to_contain_text('land ('+cc+') · staðbundin tenging óstaðfest')
                expect(card).to_contain_text('Heimsminjar')
            if cat=='practical':
                expect(card).to_contain_text('Samgöngur')
            assert not card.locator('img').count()
            prose=card.locator('p[lang=en]').all_text_contents()
            assert prose
            print(name,cat,card.locator('strong').all_text_contents(),prose[0][:100],flush=True)
            assert card.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            panel=card.locator('xpath=preceding-sibling::*[1]')
            panel.locator('button').first.click()
            expect(panel.locator('dialog a[href*=creativecommons]').first).to_be_visible()
            expect(panel.locator('dialog a[href*="oldid="]')).to_have_count(1)
            panel.locator('dialog button').first.click()
            card.locator(':scope > .nearby-star').click()
            dialog=page.locator('.nearby-saved')
            page.locator('#open + button').click()
            dialog.get_by_text('Loka',exact=True).click()
            page.locator('#open + button').click()
            dialog.locator('article > details > summary').first.click()
            expect(dialog.locator('p[lang=en]')).to_have_text(prose)
            dialog.locator('.nearby-shared-credits > button').first.click()
            expect(dialog.locator('dialog a[href*="oldid="]')).to_have_count(1)
            page.close()
