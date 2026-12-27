"""Naples only. Real profile with an in-memory trip and no external requests."""
import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import expect, sync_playwright

here = Path(__file__).resolve().parent
root = here.parents[1]
styles = ''.join(re.findall(r'<style>.*?</style>', (root/'index.html').read_text().split('</head>')[0], re.S))
html = (here/'device.html').read_text().replace('<link rel=', styles+'<link rel=', 1)
html = html.replace('<script src="./nearby-discovery.js">','<script src="./nearby-favorites.js"></script><script src="./nearby-discovery.js">')
script = 'const saved=new Map();' + (here/'device.js').read_text().replace('host:panel,', '''host:panel,
    store:{list:async()=>[...saved.values()],set:async(t,row,remove)=>{
      if(remove)saved.delete(row.item_key);else saved.set(row.item_key,row)}},''')

def route(r):
    url = urlsplit(r.request.url)
    if url.hostname != 'fixture.test':
        return r.abort()
    name = url.path.split('/')[-1]
    if not name:
        return r.fulfill(content_type='text/html', body=html)
    if name == 'device.js':
        return r.fulfill(content_type='text/javascript', body=script)
    if name.endswith(('.css','.js','.json')) and (root/name).is_file():
        return r.fulfill(path=root/name)
    return r.abort()

def measure(card, count):
    return card.evaluate("""(card,count)=>{
      const box=e=>e.getBoundingClientRect(), rect=box(card);
      const image=box(card.querySelector('img')), copy=box(card.querySelector('.nearby-food-copy'));
      const star=box(card.querySelector(':scope > .nearby-star'));
      const open=[...card.querySelectorAll('.nearby-food-detail[open]')];
      if(open.length!==count || Math.abs(image.width*.75-image.height)>1 ||
         Math.abs(image.left-rect.left)>1 || image.right>copy.left ||
         Math.abs(star.right-rect.right)>2 || star.top-rect.top>3 || star.width<44 ||
         card.scrollWidth>card.clientWidth+1 || open.some(d=>{
           const r=box(d);
           return r.top<Math.max(image.bottom,copy.bottom)-1 ||
             Math.abs(r.width-rect.width)>1 || Math.abs(r.left-rect.left)>1
         }))throw Error(card.querySelector('h5').innerText+' '+JSON.stringify({rect,image,copy,star,open:open.map(box)}));
      return [image.width,image.height,Math.round(image.top-rect.top),copy.width,copy.height];
    }""",count)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or shutil.which('chromium'))
    page = browser.new_page(viewport=dict(width=393,height=852))
    page.route('**/*',route)
    page.set_default_timeout(4500)
    page.goto('http://fixture.test/')
    page.locator('#open').click()
    page.locator('[data-nearby-category=food]').click()
    page.locator('.nearby-culture > summary').click()
    cards = page.locator('.nearby-naples-food')
    expect(cards).to_have_count(7)
    for group in page.locator('.nearby-food-section').all():
        star = group.locator('.nearby-naples-food > .nearby-star').first
        star.click()
        expect(star).to_have_attribute('aria-pressed','true')
        credits = group.locator('.nearby-list-credits')
        credits.locator('summary').click()
        expect(credits.locator('li').first).to_be_visible()
        credits.locator('summary').click()
    for width,height in [(393,852),(852,393),(320,568)]:
        page.set_viewport_size(dict(width=width,height=height))
        for card in cards.all():
            card.scroll_into_view_if_needed()
            card.locator('img').evaluate('img=>img.decode()')
            before = measure(card,0)
            links = card.locator('a').evaluate_all('a=>a.map(e=>e.href)')
            history,places = card.locator('.nearby-food-detail > summary').all()
            for control,count in [(history,1),(places,2),(history,1),(places,0)]:
                control.click()
                assert measure(card,count)==before
            assert links == card.locator('a').evaluate_all('a=>a.map(e=>e.href)')
        print(width,height,'OK')
    item = cards.first
    for summary in item.locator('.nearby-food-detail > summary').all():
        summary.click()
    for width,height in [(320,568),(852,393),(393,852)]:
        page.set_viewport_size(dict(width=width,height=height))
        before = measure(item,2)
        item.locator('.nearby-food-detail p').first.evaluate("p=>p.textContent+=' Langur texti '.repeat(80)+'x'.repeat(150)")
        assert measure(item,2)==before
    page.locator('#open + button').click()
    collection = page.locator('.nearby-saved')
    expect(collection.locator('article')).to_have_count(2)
    expect(collection.locator('article img')).to_have_count(2)
    collection.locator('.nearby-star').first.click()
    expect(collection.locator('article')).to_have_count(1)
    collection.get_by_text('Loka',exact=True).click()
    expect(item.locator(':scope > .nearby-star')).to_have_attribute('aria-pressed','false')
    browser.close()
