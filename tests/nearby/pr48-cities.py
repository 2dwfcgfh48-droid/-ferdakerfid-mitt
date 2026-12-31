"""Offline PR 48 checks. Use the device demo's entity lookup and the favorites point fixture."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from playwright.sync_api import sync_playwright, expect

here = Path(__file__).resolve().parent
root = here.parents[1]
styles = ''.join(re.findall(r'<style>.*?</style>', (root/'index.html').read_text().split('</head>')[0], re.S))
html = (here/'device.html').read_text().replace('<link rel=', styles+'<link rel=', 1)
html = html.replace('<script src="./nearby-discovery.js">','<script src="./nearby-favorites.js"></script><script src="./nearby-discovery.js">')
cities = [
    ('Vín','Q1741','AT','Q40',48.2082,16.3738,5450282,'01106','Sachertorte'),
    ('Basel','Q78','CH','Q39',47.5596,7.5886,5471619,'01262',None),
    ('Valencia','Q8818','ES','Q29',39.4699,-0.3763,5471250,'00859','Paella valenciana'),
]
anchors = dict(sights=['See'], events=['Buy'], food=['Eat','Drink'],
               outdoors=['Do'], practical=['Get_around','Cope'])
sizes = [(393,852,100),(852,393,100),(393,852,150),(852,393,150),(320,568,150)]

def demo():
    js = (here/'device.js').read_text()
    js = js.replace("['naples','Napólí',40.8518,14.2681,'IT']",json.dumps(['naples',name,lat,lon,cc]))
    js = js.replace('Q2634',qid).replace('Q38',country).replace("'IT'",repr(cc))
    return """const saved=new Map();
    NearbyReviewed.search=async({category})=>({results:[{id:'point',name:'Prufa '+category,
      latitude:%s,longitude:%s,kind:category==='events'?'event':'sight'}]});
    """ % (lat,lon) + js.replace('host:panel,', '''host:panel,
      store:{list:async()=>[...saved.values()],set:async(t,row,remove)=>{
        if(remove)saved.delete(row.item_key);else saved.set(row.item_key,row)}},''')

def route(r):
    url = urlsplit(r.request.url)
    if url.hostname != 'fixture.test':
        return r.abort()
    file = url.path.split('/')[-1]
    if not file:
        return r.fulfill(content_type='text/html', body=html)
    if file == 'device.js':
        return r.fulfill(content_type='text/javascript',body=demo())
    if file.endswith(('.css','.js','.json')) and (root/file).is_file():
        return r.fulfill(path=root/file)
    return r.abort()

def layout(container):
    for width,height,size in sizes:
        page.set_viewport_size(dict(width=width,height=height))
        page.evaluate("s=>document.documentElement.style.fontSize=s+'%'",size)
        errors = container.evaluate("""el=>{
          const errors=[];
          if(el.scrollWidth>el.clientWidth+1)errors.push(['overflow',el.scrollWidth,el.clientWidth]);
          for(const card of el.querySelectorAll('article.nearby-star-card')){
            const star=card.querySelector(':scope > .nearby-star')?.getBoundingClientRect();
            if(!star?.width)continue;
            if(star.width<43||star.height<43)errors.push('star size');
            for(const text of card.querySelectorAll('p,a,summary')){
              const range=document.createRange();range.selectNodeContents(text);
              if([...range.getClientRects()].some(r=>r.width && r.left<star.right && r.right>star.left+1 &&
                  r.top<star.bottom-1 && r.bottom>star.top+1))errors.push(text.textContent.slice(0,40));
            }
          }
          return errors;
        }""")
        assert not errors,(name,cat,width,height,size,errors)
    page.set_viewport_size(dict(width=393,height=852))
    page.evaluate("document.documentElement.style.fontSize='100%'")

def check(container):
    links=container.locator('a[href*="en.wikivoyage.org/"]')
    expect(links.first).to_be_visible()
    assert links.evaluate_all('links=>links.map(a=>a.href)')==[
        f'https://en.wikivoyage.org/w/index.php?oldid={rev}#{anchor}' for anchor in anchors[cat]]
    for a in links.all():
        assert a.inner_text().strip() and a.get_attribute('target')=='_blank'
        a.click()
        assert page.evaluate('openedLinks.at(-1)')==a.get_attribute('href')
    ich=container.locator('a[href*="ich.unesco.org/"]')
    if cat in ('sights','events'):
        expect(ich).to_be_visible()
        assert ich.get_attribute('href').endswith(ref)
        expect(container.get_by_text('Handvalið og yfirfarið efni')).to_be_visible()
        text='Á Fallas-hátíðinni' if ref=='00859' and cat=='events' else tradition
        expect(container.get_by_text(text,exact=False).first).to_be_visible()
        view=page.locator('.nearby-saved[open]') if page.locator('.nearby-saved[open]').count() else page.locator('.nearby-culture')
        control=view.locator('.nearby-shared-credits > button')
        expect(control).to_have_count(1)
        control.click()
        modal=view.locator('.nearby-source-dialog[open]')
        expect(modal.locator('a[href*="dataset/ich001"]').first).to_be_visible()
        expect(modal.get_by_text('Handvaldar færslur',exact=False).first).to_be_visible()
        expect(modal.locator('a[href="https://creativecommons.org/licenses/by-sa/4.0/"]').first).to_be_visible()
        page.keyboard.press('Escape')
    else:
        expect(ich).to_have_count(0)
    layout(container)

def point(card):
    card.locator(':scope > details > summary').first.click()
    if cat=='events':
        card.locator('.nearby-event-more > summary').click()
    a=card.locator('a[href*="google.com/maps/dir/"]')
    expect(a).to_be_visible()
    a.click()
    assert page.evaluate('openedLinks.at(-1)')==a.get_attribute('href')
    args=parse_qs(urlsplit(a.get_attribute('href')).query)
    assert args['destination']==[f'{lat},{lon}'] and args['travelmode']
    card.get_by_text('Sýna á korti',exact=True).click()
    expect(page.locator('#points')).to_have_text('Valinn kortapunktur: 1 · Prufa '+cat)

if __name__ == '__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
        for name,qid,cc,country,lat,lon,rev,ref,dish in cities:
            tradition=next(row['text'] for row in json.loads((root/'nearby-unesco.json').read_text()) if row['ref']==ref)
            for cat in anchors:
                print(name,cat,flush=True)
                page=browser.new_page(viewport=dict(width=393,height=852))
                page.set_default_timeout(4000)
                page.route('**/*',route)
                page.goto('http://fixture.test/')
                page.evaluate('''()=>{
                  window.openedLinks=[];
                  document.addEventListener('click',e=>{
                    const a=e.target.closest('a');
                    if(a){e.preventDefault();openedLinks.push(a.href)}
                  },true);
                }''')
                page.locator('#open').click()
                page.locator('[data-nearby-category='+cat+']').click()
                page.locator('.nearby-culture > summary').click()
                body=page.locator('.nearby-culture-body')
                expect(body.locator('a[href*="en.wikivoyage.org/"]').first).to_be_visible()
                if cat=='sights':
                    body.locator('.nearby-culture-section > summary').filter(has_text='Saga og menning').click()
                if cat=='food' and dish:
                    expect(body.get_by_text(dish,exact=False).first).to_be_visible()
                    body.locator('.nearby-food-detail > summary').first.click()
                check(body)
                for article in body.locator('article.nearby-star-card').all():
                    if article.locator('a[href*="en.wikivoyage.org/"],a[href*="ich.unesco.org/"]').count():
                        assert not article.locator('img,a[href*="maps/dir/"]').count()
                        article.locator(':scope > .nearby-star').click()
                card=page.locator('[data-nearby-result=point]')
                card.locator('.nearby-star').click()
                point(card)
                page.locator('#open + button').click()
                dialog=page.locator('.nearby-saved')
                expect(dialog).to_be_visible()
                dialog.get_by_text('Loka',exact=True).click()
                page.locator('#open + button').click()
                for summary in dialog.locator('article > details:first-child > summary').all():
                    if 'Prufa' not in summary.inner_text():summary.click()
                check(dialog)
                assert dialog.locator('a[href*="maps/dir/"]').count()==1
                point(dialog.locator('article').filter(has_text='Prufa '+cat))
                page.close()
        browser.close()
    print('PASS 15 city/category pairs')
