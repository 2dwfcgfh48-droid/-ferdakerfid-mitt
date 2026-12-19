"""Measure the actual app card against the isolated /windy/ device-server fixture."""
import sys
import os
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE','/usr/bin/chromium'), args=['--no-sandbox'])
    page = browser.new_page()
    url = sys.argv[1]
    page.route('**/*', lambda route: route.continue_() if urlsplit(route.request.url).netloc == urlsplit(url).netloc else route.abort())
    page.goto(url)
    page.locator('#open').click()
    page.locator('[data-nearby-category=webcams]').click()
    card = page.locator('[data-nearby-result]').filter(has_text='Róm · Windy-próf')
    card.locator('summary').first.click()
    play = card.get_by_role('button', name='24 klst. tímaruna')
    options = card.get_by_text('Fleiri valkostir', exact=True)
    external = card.get_by_role('link',name='Opna hjá Windy ↗')
    expect(external).to_be_hidden()
    options.click()
    expect(external).to_be_visible()
    options.click()
    play.click()
    dialog=page.locator('.nearby-camera-dialog')
    frame=dialog.locator('iframe')
    original=frame.element_handle()
    for width,height in ((393,852),(852,393),(568,320),(320,568)):
        page.set_viewport_size({'width':width,'height':height})
        for expanded in (True,False):
            dialog.get_by_text('Fleiri valkostir',exact=True).click()
            external = dialog.get_by_role('link',name='Opna hjá Windy ↗')
            if expanded:
                expect(external).to_be_visible()
            else:
                expect(external).to_be_hidden()
            box=frame.bounding_box()
            stage=dialog.locator('.nearby-camera-stage').bounding_box()
            assert abs(box['width']-min(stage['width'],stage['height']*16/9))<1
            assert abs(box['height']-box['width']*9/16)<1 and box['y']+box['height']<=height
            assert original.evaluate('f=>f.isConnected')
            dialog.get_by_role('button',name='Loka spilara').click(trial=True)
        print(width,height,box)
    normal_width=frame.bounding_box()['width']
    dialog.get_by_role('button',name='Stækka',exact=True).click()
    for width,height in ((320,568),(852,393),(393,852),(568,320),(320,568)):
        page.set_viewport_size({'width':width,'height':height})
        box=frame.bounding_box()
        stage=dialog.locator('.nearby-camera-stage').bounding_box()
        assert abs(box['width']-min(stage['width'],stage['height']*16/9))<1
        assert abs(box['height']-box['width']*9/16)<1
        assert 0<=box['y'] and box['y']+box['height']<=height
        assert original.evaluate('f=>f.isConnected') and len(page.context.pages)==1
        expect(dialog.locator('.nearby-windy-credit')).to_be_in_viewport()
        dialog.get_by_role('button',name='Loka spilara').click(trial=True)
        print('Stækka',width,height,box)
    info=dialog.get_by_role('button',name='Um heimild · Windy')
    info.click()
    dialog.get_by_role('dialog',name='Um heimild · Windy').get_by_role('button',name='Loka').click()
    expect(info).to_be_focused()
    assert original.evaluate('f=>f.isConnected')
    expect(page.locator('.nearby-windy-credit:visible')).to_have_count(1)
    assert box['width']>normal_width
    dialog.get_by_role('button',name='Minnka',exact=True).click()
    assert abs(frame.bounding_box()['width']-normal_width)<1
    expect(dialog.get_by_text('Fleiri valkostir',exact=True)).to_be_visible()
    dialog.get_by_role('button',name='Stækka',exact=True).click()
    dialog.get_by_role('button',name='Loka spilara').click()
    expect(frame).to_have_count(0)
    expect(play).to_be_focused()
    # Escape and context reset must unload the frame and return focus.
    play.click()
    page.keyboard.press('Escape')
    expect(page.locator('.nearby-camera-dialog')).to_have_count(0)
    expect(play).to_be_focused()
    play.click()
    page.evaluate("document.querySelector('#panel .nearby-toolbar button').click()")
    expect(page.locator('.nearby-camera-dialog')).to_have_count(0)
    expect(page.locator('iframe')).to_have_count(0)
    browser.close()
