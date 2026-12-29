// Offline contract tests for the two event feeds and their shared lookup path.
import assert from 'node:assert/strict';
import {createHandler} from '../../supabase/functions/nearby-supplement/handler.mjs';
import {normalize, sources} from '../../supabase/functions/nearby-supplement/providers.mjs';

const today='2027-01-15', trip='00000000-0000-4000-8000-000000000001';
const cities=[['FR',2.35,48.86,'paris_events'],['FI',24.94,60.17,'helsinki_events']];
const env={SUPABASE_URL:'https://fixture.invalid',SUPABASE_ANON_KEY:'fixture',SUPABASE_SERVICE_ROLE_KEY:'fixture'};
const slot=d=>d+'T10:00:00+01:00_'+d+'T11:00:00+01:00';
const paris={url:'https://www.paris.fr/evenements/series',title:'Series',address_street:'Rue Test',
  lat_lon:{lat:48.86,lon:2.35},date_start:'2025-12-09T10:00:00Z',date_end:'2035-12-30T10:00:00Z',
  occurrences:[...Array(690).fill(slot('2026-12-31')),slot(today),slot(today),slot('2027-01-16'),slot('2027-01-17')].join(';')};
const hel={id:'helsinki:sample',name:{fi:'Test'},event_status:'EventScheduled',
  start_time:'2027-01-14T22:00:00Z',end_time:'2027-01-14T23:30:00Z',
  location:{name:{fi:'Halli'},street_address:{fi:'Testitie 1'},position:{type:'Point',coordinates:[24.94,60.17]}}};
for(const [country,lon,lat,feed] of cities){
  const body={trip_id:trip,category:'events',subtype:'event',country,center:[lon,lat],radius_km:5,start:today,end:'2027-01-17'};
  const q={...body,today,lat,lon,radius:5000,first:today,last:body.end};
  const fr=country==='FR';
  const payload=fr?{results:[paris,paris]}:{data:[hel,hel]};
  const count=fr?3:1;
  for(const category of ['webcams','outdoors']){
    assert.ok(!sources({...q,category}).includes(feed),category);
  }
  assert.ok(!sources({...q,subtype:'market'}).includes(feed));
  const bad=fr?[{...paris,lat_lon:{lat:49,lon}},{...paris,lat_lon:{lat:lon,lon:lat}},
    {...paris,occurrences:slot('2027-02-30')},{...paris,occurrences:slot('2027-01-18')}]:
    [{...hel,location:{...hel.location,id:'helsinki:internet'}},{...hel,location:{...hel.location,deleted:true}},
     {...hel,event_status:'EventCancelled'},{...hel,end_time:hel.start_time},
     {...hel,location:{position:{type:'Point',coordinates:[lon,lat+0.1]}}}];
  assert.deepEqual((await normalize(feed,fr?{results:bad}:{data:bad},q)).items,[]);
  let calls=[],claims=0,mode='ok';
  const handler=createHandler({env:k=>env[k],now:()=>Date.parse(today+'T12:00:00Z'),fetcher:async(target,opts)=>{
    const url=new URL(target);
    if(url.hostname==='fixture.invalid'){
      if(url.pathname==='/auth/v1/user')return Response.json({}, {status:mode==='invalid'?401:200});
      if(url.pathname==='/rest/v1/trips')return Response.json(mode==='forbidden'?[]:[{id:trip}]);
      if(url.pathname.endsWith('_claim')){
        claims++;
        assert.equal(JSON.parse(opts.body).p_group,feed);
        return Response.json({status:mode==='budget'?'budget':'fetch'});
      }
      assert.ok(url.pathname.endsWith('_finish'));
      return Response.json({});
    }
    assert.equal(url.hostname,fr?'opendata.paris.fr':'api.hel.fi');
    calls.push(url);
    return mode==='error'?new Response(null,{status:503}):Response.json(payload);
  }});
  const request=(changes={},token='Bearer test')=>handler(new Request('https://fixture.invalid/test',{
    method:'POST',headers:{authorization:token,'content-type':'application/json'},body:JSON.stringify({...body,...changes})}));
  for(const category of ['food','practical','sights'])assert.equal((await request({category})).status,400);
  assert.equal((await request({},'')).status,401);
  assert.equal((await request({end:'2026-12-31'})).status,400);
  mode='invalid'; assert.equal((await request()).status,401);
  mode='forbidden'; assert.equal((await request()).status,403);
  mode='ok';
  for(const dates of [{start:'2026-01-01',end:'2026-01-02'},{start:'2027-02-15',end:'2027-02-15'}]){
    assert.deepEqual((await (await request(dates)).json()).items,[]);
  }
  assert.equal(claims,0);
  mode='budget';assert.equal((await (await request()).json()).feeds[feed],'budget');
  assert.equal(calls.length,0);
  mode='ok';
  const data=await (await request()).json();
  assert.equal(calls.length,count);
  assert.equal(data.items.length,1);
  assert.deepEqual(data.items[0].dates,fr?[today,'2027-01-16','2027-01-17']:[today]);
  assert.equal(data.items[0].address,fr?'Rue Test':'Halli, Testitie 1');
  if(fr)assert.ok(calls.some(url=>url.searchParams.get('where').includes("occurrences like '2027-01-16T*'")));
  mode='error';
  assert.equal((await (await request()).json()).feeds[feed],'http_503');
  console.log('PASS',feed,'auth, trip, dates, long series, position, address, duplicates, quota and outage');
}

// Real client selection, isolated market catalogues. Never send network requests.
globalThis.window={};
globalThis.document={currentScript:{src:'https://fixture.invalid/nearby-reviewed.js'},querySelector:()=>null};
await import('../../nearby-reviewed.js');
const clientDay=window.NearbyReviewed.today();
for(const [country,lon,lat,feed] of cities){
  const market={id:'kept',kind:'market',name:'Test market',latitude:lat,longitude:lon,country,
    source:country==='FI'?'https://www.hel.fi/test':'https://www.paris.fr/lieux/test',validUntil:clientDay};
  const catalogue=items=>Response.json({version:1,reviewedOn:clientDay,items});
  globalThis.fetch=async url=>catalogue(url.pathname.endsWith('nearby-reviewed.json')?[market]:[]);
  for(const status of ['http_503','empty','budget']){
    const result=await window.NearbyReviewed.search({country,category:'events',subtype:'all',
      start:clientDay,end:clientDay,radiusKm:5,center:[lon,lat],distanceTo:()=>0,supplementOwner:status,
      supplementTrip:trip,requestSupplement:async()=>Response.json({
        version:1,reviewedOn:new Date().toISOString().slice(0,10),items:[],feeds:{[feed]:status}})});
    assert.deepEqual(result.results.map(r=>r.name),[market.name]);
    assert.equal(result.partial,status!=='empty');
  }
  console.log('PASS market retained',country);
}
