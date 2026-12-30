"""Test public metadata from the three articles without displaying their photos."""
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[2]
with sync_playwright() as pw:
    page=pw.chromium.launch(executable_path='/usr/bin/chromium').new_page()
    page.add_script_tag(content=(root/'nearby-photos.js').read_text().replace(
        'window.NearbyPhotos={','window.check=metadata;window.NearbyPhotos={'))
    for city in ['Graz','Porto','Tallinn']:
        data=json.loads((Path(os.getenv('PAGES','/tmp'))/(city+'.json')).read_text())
        file=data['parse']['properties']['page_image_free']
        args=urlencode(dict(action='query',formatversion=2,titles='File:'+file,prop='imageinfo',
                            iiprop='url|mime|extmetadata',iiurlwidth=960,iiextmetadatalanguage='en',format='json'))
        url='https://commons.wikimedia.org/w/api.php?'+args
        with urlopen(Request(url,headers={'User-Agent':'FerdakerfidMitt/155 (https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt)'}),timeout=20) as response:
            info=json.load(response)
        result=page.evaluate("""([info,file])=>{
          const photo=check(info,file);
          const meta=info.query.pages[0].imageinfo[0].extmetadata;
          const label=meta.LicenseShortName.value;
          if(check(info,'Another.jpg'))throw Error('wrong subject');
          meta.Restrictions={value:'restricted'};
          if(check(info,file))throw Error('restricted');
          delete meta.Restrictions;
          delete meta.Artist;
          if(check(info,file))throw Error('missing author');
          return [label,!!photo?.author];
        }""",[info,file])
        print(city,file,result)
