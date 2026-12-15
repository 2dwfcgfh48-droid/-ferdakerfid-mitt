"""Measure the actual app card against the isolated /windy/ device-server fixture."""
import sys
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page()
    url = sys.argv[1]
    page.route('**/*', lambda route: route.continue_() if urlsplit(route.request.url).netloc == urlsplit(url).netloc else route.abort())
    page.goto(url)
    page.locator('#open').click()
    page.locator('[data-nearby-category=webcams]').click()
    card = page.locator('[data-nearby-result]').filter(has_text='Róm · Windy-próf')
    card.locator('summary').click()
    play = card.get_by_role('button', name='Spila 24 klst. tímarunu')
    for width in (320,393,1024):
        page.set_viewport_size({'width':width,'height':852})
        play.click()
        frame = card.locator('iframe')
        expect(frame).to_be_visible()
        w,h,available = frame.evaluate('''f=>{
          const parent=f.parentElement, s=getComputedStyle(parent), r=f.getBoundingClientRect();
          return [r.width,r.height,parent.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight)]
        }''')
        assert abs(w-available)<1 and abs(h-w*9/16)<1 and 0<w<=width, (width,w,h,available)
        expect(card.get_by_role('link',name='Opna hjá Windy ↗')).to_be_visible()
        expect(page.locator('#panel .nearby-windy-credit')).to_be_visible()
        card.get_by_role('button',name='Loka spilara').click()
        expect(frame).to_have_count(0)
        expect(play).to_be_focused()
        print(f'{width}px viewport: {w:.1f} × {h:.1f}px')
    browser.close()
