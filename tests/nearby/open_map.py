"""python -B tests/nearby/open_map.py DIR (local MapLibre GL 6.11.2 dist directory)."""
from pathlib import Path
from urllib.parse import urlsplit
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
dist = Path(sys.argv[1])
code = (root/'index.html').read_text()
focus = code[code.index(" const trackId='nearby-selected-track'"):code.index(' const clear=()=>{clearTrack();')]
app = """<!doctype html><meta charset="utf-8"><div id="map" style="width:100vw;height:80vh"></div>
<script src="/nearby-open.js"></script><script type="module">
import * as maplibregl from './maplibre-gl.mjs';
maplibregl.setWorkerUrl(new URL('./maplibre-gl-worker.mjs',location).href);
const map=new maplibregl.Map({container:'map',center:[12.48,41.9],zoom:12,
 style:{version:8,sources:{},layers:[{id:'base',type:'background',paint:{'background-color':'#fff'}}]}});
""" + focus + """
map.on('error',e=>console.error(String(e.error)));
map.once('load',async()=>{
 const data=await (await fetch('nearby-wmt.json')).json();
 const row=data.rows.find(r=>r.label==='Hjólaleið');
 const record={...row,provider:data.provider};
 if(!row)throw Error("missing route");
 focusPlace(map,{record,longitude:12.48,latitude:41.9});
 map.once('idle',()=>{
   window.count=map.getLayer(trackId)?map.queryRenderedFeatures({layers:[trackId]}).length:0;
   clearTrack();
   window.cleaned=!map.getSource(trackId)&&!map.getLayer(trackId);
 });
});
</script>"""
def route(req):
    file=urlsplit(req.request.url).path[1:]
    if not file:return req.fulfill(content_type='text/html',body=app)
    if file in ('nearby-open.js','nearby-wmt.json'):return req.fulfill(path=root/file)
    if file in ('maplibre-gl.mjs','maplibre-gl-worker.mjs','maplibre-gl-shared.mjs'):
        return req.fulfill(path=dist/file,content_type='text/javascript')
    return req.abort()

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader'])
    p=browser.new_page(viewport={'width':393,'height':852})
    p.on('pageerror',lambda e:print(str(e.stack)[:350]))
    p.on('console',lambda m:print(m.text[:120]) if m.type=='error' else None)
    p.route('**/*',route)
    p.goto('http://fixture.test/')
    p.wait_for_function('window.cleaned!==undefined',timeout=15000)
    print(p.evaluate("[window.count,window.cleaned]"))
    assert p.evaluate('window.count>0 && window.cleaned')
    print('PASS MapLibre rendered and removed route')
    browser.close()
