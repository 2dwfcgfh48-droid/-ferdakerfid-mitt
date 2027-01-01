"""Offline regression only. Real local catalogues with isolated identity and save storage."""
import runpy
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

def check_date(view):
    date=view.locator('time.date-nowrap').first
    expect(date).to_be_attached()
    assert date.text_content()=='-'.join(date.get_attribute('datetime').split('-')[::-1])

h=runpy.run_path(str(Path(__file__).with_name('pr48-cities.py')))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for name,qid,lat,lon in [('Valencia','Q8818',39.4699,-0.3763),('Adeje','Q353618',28.12,-16.73)]:
        h['demo'].__globals__.update(name=name,qid=qid,cc='ES',country='Q29',lat=lat,lon=lon)
        p=b.new_page(viewport=dict(width=393,height=852))
        p.route('**/*',h['route'])
        p.goto('http://fixture.test/')
        p.locator('#open').click()
        p.locator('[data-nearby-category=events]').click()
        outer=p.locator('.nearby-culture')
        outer.locator(':scope > summary').click()
        overview=outer.locator('[data-guide]')
        expect(overview).to_have_count(1)
        expect(outer).not_to_contain_text('Asturian cider culture')
        expect(outer.locator('.nearby-topic-empty')).to_have_count(0)
        if name=='Valencia':
            topic=overview.locator('[data-topic="Menningarhefðir"]')
            expect(topic).to_contain_text('Fallas')
            check_date(overview)
            expect(outer.locator('.nearby-culture-body > .nearby-culture-section')).not_to_have_count(0)
            assert 'Fallas' not in ''.join(outer.locator('.nearby-culture-body > .nearby-culture-section').all_text_contents())
            outer.locator('.nearby-guide-card > .nearby-star').click()
            p.locator('#open + button').click()
            saved=p.locator('.nearby-saved')
            saved.locator('.nearby-guide-card > details > summary').click()
            expect(saved.locator('[data-topic="Menningarhefðir"]')).to_contain_text('Fallas')
            expect(saved).not_to_contain_text('Asturian cider culture')
            check_date(saved)
        else:
            expect(outer.locator('.nearby-reading-status')).to_contain_text('Ekkert viðeigandi efni fannst')
            p.route('**/nearby-heritage.json*',lambda r:r.abort())
            outer.get_by_text('Endurnýja fróðleik',exact=True).click()
            expect(outer.locator('.nearby-reading-status')).to_contain_text('Sókn mistókst')
            expect(outer.locator('.nearby-shared-credits > button')).to_be_visible()
        print(name,'OK')
        p.close()
    b.close()
