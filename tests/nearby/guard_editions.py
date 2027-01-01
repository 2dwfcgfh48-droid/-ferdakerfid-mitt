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
import regional
from unittest.mock import patch

def reject(call):
    try:call()
    except (ValueError,TypeError,KeyError,TimeoutError):return
    raise AssertionError('Unsafe candidate accepted')

now=datetime.now(timezone.utc)
headers={'Date':now.strftime('%a, %d %b %Y %H:%M:%S GMT')}
guard.fresh(headers,now)
reject(lambda:guard.fresh(dict(headers,Age='4000'),now))
reject(lambda:guard.fresh({'Date':'Thu, 01 Jan 1970 00:00:00 GMT'},now))
with tempfile.TemporaryDirectory() as folder:
    def respond(url,path,**kwargs):
        path.write_text(json.dumps(payload))
        return path
    with patch.object(regional,'download',respond):
        payload=dict(CurrentPage=1,TotalResults=0,TotalPages=0,Items=[])
        assert regional.hub(Path(folder)) is guard.CONFIRMED_EMPTY
        payload.update(TotalResults=1,TotalPages=1)
        reject(lambda:regional.hub(Path(folder)))
        payload['Items']=[dict(Id='A'*32,Detail={},GpsInfo=[],LicenseInfo=dict(License='CC0',ClosedData=False),Active=True,OdhActive=True,EventDate=[dict(Cancelled='1')])]
        assert regional.hub(Path(folder)) is guard.CONFIRMED_EMPTY
        payload['partial']=True
        reject(lambda:regional.hub(Path(folder)))
        for build,metadata,zero,bad in [
            (regional.paris,dict(metas=dict(default=dict(license_url='odbl'))),
             dict(results=[],total_count=0),dict(results=[],total_count=1)),
            (regional.helsinki,dict(result=dict(results=[dict(name='linked-events-tapahtumarajapinta',
                 license_url='https://creativecommons.org/licenses/by/4.0/')])),
             dict(data=[],meta=dict(count=0)),dict(data=[],meta=dict(count=2)))]:
            def run(reply):
                def mock(url,path,**kwargs):
                    path.write_text(json.dumps(reply if path.name=='events' else metadata))
                    return path
                with patch.object(regional,'download',mock):
                    return build(Path(folder))
            assert run(zero) is guard.CONFIRMED_EMPTY
            reject(lambda:run(bad))
            reject(lambda:run(dict(zero,partial=True)))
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
            today=now.date()
            reject(lambda:guard.stage(tmp,root,name,lambda _:[],tmp,today))
            assert guard.stage(tmp,root,name,lambda _:guard.empty_result([],0,bool),tmp,today)==0
            assert json.loads((tmp/file).read_text())==dict(version=1,reviewedOn=str(today),items=[],complete=True,count=0)
            assert (tmp/'previous'/file).read_bytes()==original
        p=b.new_page(viewport={'width':393,'height':852})
        p.route('**/*',local)
        p.goto('http://localhost/')
        p.add_script_tag(url='http://localhost/nearby-reviewed.js')
        p.clock.set_fixed_time(str(day)+'T12:00:00Z')
        row=data['items'][0]
        p.evaluate("""r=>{window.getEdition=()=>NearbyReviewed.regional(window.q={center:[r.longitude,r.latitude],country:r.country,
            distanceTo:([x,y])=>x===r.longitude&&y===r.latitude?0:999999,category:'events',subtype:'all',radiusKm:1,start:r.dates[0],end:r.dates[0]})}""",row)
        assert p.evaluate('async()=> (await getEdition()).results.length>0')
        for status in [429,503]:
            pattern='**/'+file+'*'
            p.route(pattern,lambda r:r.fulfill(status=status,json=dict(data,items=[])))
            assert p.evaluate('''async()=>{NearbyReviewed.refreshEditions();const e=await getEdition();
                return e.partial&&e.retryable&&e.results.length>0&&e.results.every(r=>r.stale)}''')
            p.unroute(pattern)
        empty=dict(data,items=[],complete=True,count=0)
        for malformed in [dict(data,items=[]),dict(data,items=data["items"][:1]),dict(empty,count=1),dict(empty,partial=True)]:
            p.route(pattern,lambda r:r.fulfill(json=malformed))
            assert p.evaluate("async()=>{NearbyReviewed.refreshEditions();const e=await getEdition();return e.invalid&&e.retryable&&!e.results.length}")
            p.unroute(pattern)
        if name in ('paris','helsinki'):
            assert p.evaluate("""async provider=>{
                const query={...q,requestSupplement:async()=>Response.json({version:1,reviewedOn:NearbyReviewed.today(),items:[],feeds:{[provider]:'empty'}})};
                NearbyReviewed.refreshEditions();
                if((await NearbyReviewed.search(query)).results.some(r=>r.provider===provider))return false;
                NearbyReviewed.refreshEditions();
                query.requestSupplement=async()=>{throw Error('offline')};
                return !(await NearbyReviewed.search(query)).results.some(r=>r.provider===provider);
            }""",row['provider'])
        for status in [200,503]:
            p.route(pattern,lambda r:r.fulfill(status=status,json=empty))
            assert p.evaluate("async status=>{NearbyReviewed.refreshEditions();const e=await getEdition();return !e.results.length&&!e.invalid&&e.calendarAvailable===(status===200)}",status)
            p.unroute(pattern)
        p.clock.set_fixed_time('2035-01-01T00:01:00Z')
        assert p.evaluate('async()=>{let r=await getEdition();return r.expired&&!r.results.length}')
        print(name,'PASS',len(data['items']))
        p.close()
    b.close()
