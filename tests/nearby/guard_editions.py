"""Failure injection only. Positive inputs are the real reviewed editions."""
from copy import deepcopy
from datetime import datetime,timezone,date
import json
from pathlib import Path
import sys,tempfile
from playwright.sync_api import sync_playwright
from live_food import root, local
sys.path.insert(0,str(root/'tools'))
import event_guard as guard

def reject(call):
    try:call()
    except (ValueError,TypeError,KeyError,TimeoutError):return
    raise AssertionError('Unsafe candidate accepted')

now=datetime.now(timezone.utc)
headers={'Date':now.strftime('%a, %d %b %Y %H:%M:%S GMT')}
guard.fresh(headers,now)
reject(lambda:guard.fresh(dict(headers,Age='4000'),now))
reject(lambda:guard.fresh({'Date':'Thu, 01 Jan 1970 00:00:00 GMT'},now))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium')
    for name in guard.SOURCES:
        file='nearby-'+name+'-events.json'
        original=(root/file).read_bytes()
        data=json.loads(original)
        day=date.fromisoformat(data['reviewedOn'])
        guard.validate(name,data,day,data)
        for patch in [dict(validUntil='2099-12-31'),dict(dates=[]),dict(source='https://example.com/'),dict(latitude=0),dict(country='XX')]:
            candidate=deepcopy(data)
            candidate['items'][0].update(patch)
            reject(lambda:guard.validate(name,candidate,day,data))
        for rows in [[],data['items'][:1],data['items']*2]:
            reject(lambda:guard.validate(name,dict(data,items=rows),day,data))
        with tempfile.TemporaryDirectory() as folder:
            tmp=Path(folder)
            def fail(_):raise TimeoutError()
            reject(lambda:guard.stage(tmp,root,name,fail,tmp,day))
            assert not (tmp/file).exists() and (tmp/'previous'/file).read_bytes()==(root/file).read_bytes()==original
        p=b.new_page()
        p.route('**/*',local)
        p.goto('http://localhost/')
        p.add_script_tag(url='http://localhost/nearby-reviewed.js')
        p.clock.set_fixed_time(str(day)+'T12:00:00Z')
        row=data['items'][0]
        p.evaluate("""r=>{window.getEdition=()=>NearbyReviewed.regional({center:[r.longitude,r.latitude],country:r.country,
            distanceTo:([x,y])=>x===r.longitude&&y===r.latitude?0:999999,category:'events',subtype:'all',radiusKm:1,start:r.dates[0],end:r.dates[0]})}""",row)
        assert p.evaluate('async()=> (await getEdition()).results.length>0')
        for status in [429,503,200]:
            pattern='**/'+file+'*'
            p.route(pattern,lambda r:r.fulfill(status=status,json=dict(data,items=[])))
            assert p.evaluate('''async()=>{NearbyReviewed.refreshEditions();const e=await getEdition();
                return e.partial&&e.retryable&&e.results.length>0&&e.results.every(r=>r.stale)}''')
            p.unroute(pattern)
        p.clock.set_fixed_time('2035-01-01T00:01:00Z')
        assert p.evaluate('async()=>{let r=await getEdition();return r.expired&&!r.results.length}')
        print(name,'PASS',len(data['items']))
        p.close()
    b.close()
