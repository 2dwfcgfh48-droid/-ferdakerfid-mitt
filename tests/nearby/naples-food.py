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
      const img=card.querySelector('img'), image=box(img.parentElement),copy=box(card.querySelector('.nearby-food-copy'));
      const star=box(card.querySelector(':scope > .nearby-star'));
      const [story,places]=card.querySelectorAll('.nearby-food-detail');
      const [first,last]=[story,places].map(d=>box(d.querySelector('summary')));
      const open=[story,places].filter(d=>d.open);
      const near=(a,b)=>Math.abs(a-b)<1;
      if(getComputedStyle(img).borderRadius!=='12px'||open.length!==count || !img.naturalWidth || getComputedStyle(img).objectFit!=='contain' ||
         Math.abs(image.top-rect.top)>1 || (!count&&!near(image.height,Math.min(rect.height-parseFloat(getComputedStyle(card).borderTopWidth),Math.max(110,Math.min(innerWidth*.35,200))))) ||
         !near(image.left,rect.left) || image.right>copy.left || !near(copy.left,first.left) ||
         !near(last.left,story.open?rect.left:copy.left) || last.top<box(story).bottom-1 ||
         Math.abs(star.right-rect.right)>2 || star.top-rect.top>3 || star.width<44 ||
         card.scrollWidth>card.clientWidth+1 || open.some(d=>{
           const r=box(d.querySelector('summary + *'));
           return r.top<Math.max(image.bottom,copy.bottom,box(d.querySelector('summary')).bottom)-1 ||
             !near(r.width,rect.width) || !near(r.left,rect.left)
         }))throw Error(JSON.stringify([rect,image,copy,star,first,last,card.scrollWidth,card.clientWidth,open.map(d=>box(d.querySelector('summary + *'))),image.width,img.naturalWidth,getComputedStyle(img).objectFit]));
      return [image,box(card.querySelector('h5')),box(card.querySelector('.nearby-food-copy p')),star,first]
        .map(r=>[r.left-rect.left,r.top-rect.top,r.width,r.height]);
    }""",count)

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or shutil.which('chromium'))
    page = browser.new_page(viewport=dict(width=393,height=852))
    page.route('**/*',route)
    page.set_default_timeout(15000)
    page.goto('http://fixture.test/')
    if os.getenv("PHOTO_SOURCES"):
        from photo_sources import check
        check(page,root)
        browser.close()
        raise SystemExit
    if os.getenv("CONTEXT_CARDS"):
        from context_cards import check
        check(page,root)
        browser.close()
        raise SystemExit
    page.locator('#open').click()
    page.locator('[data-nearby-category=food]').click()
    page.locator('.nearby-culture > summary').click()
    cards = page.locator('.nearby-naples-food')
    expect(cards).to_have_count(6)
    for group in page.locator('.nearby-food-section').all():
        expect(group.locator('.nearby-naples-food')).to_have_count(3)
    page.locator('.nearby-reading-actions').get_by_text('Sækja meira',exact=True).click()
    expect(cards).to_have_count(7)
    for group in page.locator('.nearby-food-section').all():
        star = group.locator('.nearby-naples-food > .nearby-star').first
        star.click()
        expect(star).to_have_attribute('aria-pressed','true')
        credits = page.locator('.nearby-culture > .nearby-shared-credits')
        credits.locator(':scope > button').click()
        expect(credits.locator('dialog li').first).to_be_visible()
        credits.locator('dialog button').first.click()
    for width,height,size in [(320,568,150),(393,852,100),(852,393,100),(320,568,100),(393,852,150),(852,393,150)]:
        page.evaluate("size=>document.documentElement.style.fontSize=size+'%'",size)
        page.set_viewport_size(dict(width=width,height=height))
        page.wait_for_function("""()=> {
            const heights=Array.from(document.querySelectorAll('.nearby-naples-food'),e=>e.offsetHeight);
            return new Set(heights).size===1
        }""")
        for card in cards.all():
            card.scroll_into_view_if_needed()
            card.locator('img').evaluate('img=>img.decode()')
            before = measure(card,0)
            links = card.locator('a').evaluate_all('a=>a.map(e=>e.href)')
            history,places = card.locator('.nearby-food-detail > summary').all()
            for control,count in [(history,1),(places,2),(history,1),(places,0),
                                  (places,1),(history,2),(places,1),(history,0)]:
                control.click()
                assert measure(card,count)==before
            assert links == card.locator('a').evaluate_all('a=>a.map(e=>e.href)')
        print(width,height,size,'OK',flush=True)
    item = cards.first
    for summary in item.locator('.nearby-food-detail > summary').all():
        summary.click()
    for width,height in [(320,568),(852,393),(393,852)]:
        page.set_viewport_size(dict(width=width,height=height))
        page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())))")
        before = measure(item,2)
        item.locator('.nearby-food-detail p').first.evaluate("p=>p.textContent+=' Langur texti '.repeat(80)+'x'.repeat(150)")
        assert measure(item,2)==before
    page.locator('#open + button').click()
    collection = page.locator('.nearby-saved')
    expect(collection.locator('article')).to_have_count(2)
    expect(collection.locator('.nearby-food-picture img')).to_have_count(2)
    collection.locator('.nearby-naples-food > .nearby-star').first.click()
    expect(collection.locator('article')).to_have_count(1)
    collection.get_by_text('Loka',exact=True).click()
    expect(item.locator(':scope > .nearby-star')).to_have_attribute('aria-pressed','false')
    browser.close()
