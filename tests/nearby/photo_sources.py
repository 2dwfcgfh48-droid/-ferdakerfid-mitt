"""Focused Commons metadata and Naples overview regression. No live requests."""
from playwright.sync_api import expect


def check(page,root):
    page.locator('#open').click()
    page.locator('[data-nearby-category=food]').click()
    page.locator('.nearby-culture > summary').click()
    info=page.locator('.nearby-culture > .nearby-shared-credits')
    info.locator(':scope > button').click()
    expect(info.locator('dialog')).to_contain_text('Íslenskar samantektir')
    expect(info.locator('dialog li')).to_have_count(8)
    page.keyboard.press('Escape')
    expect(info.locator(':scope > button')).to_be_focused()
    print('Naples food overview OK')
    # Expose the parser only in this isolated page.
    script=(root/'nearby-photos.js').read_text()
    page.add_script_tag(content=script.replace('window.NearbyPhotos={','window.parsePhoto=metadata;window.NearbyPhotos={'))
    assert page.evaluate("""()=>{
      const m={Artist:{value:'Prufa'},Credit:{value:'Own work'}};
      const file='Fixture.jpg',photo=()=>window.parsePhoto({query:{pages:[{ns:6,pageid:4,title:'File:'+file,imageinfo:[{
        descriptionurl:'https://commons.wikimedia.org/wiki/File:'+file,mime:'image/jpeg',
        thumburl:'https://upload.wikimedia.org/wikipedia/commons/thumb/ab/'+file,extmetadata:m}]}]}},file);
      let count=0;
      for(const kind of ['by','by-sa'])for(const version of ['1.0','2.0','2.5','3.0','4.0']){
        m.LicenseShortName={value:'CC '+kind.toUpperCase()+' '+version};
        m.LicenseUrl={value:'https://creativecommons.org/licenses/'+kind+'/'+version+'/'};
        const p=photo();
        if(!p||p.inline||p.author!=='Prufa'||!p.details.includes('Own work'))throw Error(kind+version);
        count++;
      }
      m.Credit={value:'https://www.flickr.com/photos/example/123/'};
      for(const value of ['Other terms apply.', 'Credit next to the image is not required.', 'Display credit in the sources.']){
        m.Permission={value};
        if(photo().inline||!photo().details.includes(value))throw Error(value);
      }
      m.Permission={value:'Display the byline next to the image.'};
      if(!photo().inline||photo().inlineReason!==m.Permission.value||!photo().details.includes(m.Permission.value))throw Error('special permission');
      m.Restrictions={value:'restricted'};
      if(photo())throw Error('restricted photo');
      return count;
    }""")==10
    print('10 licences, local notice and restrictions OK')
