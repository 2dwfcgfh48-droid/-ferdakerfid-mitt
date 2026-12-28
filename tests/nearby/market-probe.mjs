// Only the diagnostics path. No real transport, account or storage.
import assert from 'node:assert/strict';
import {createHandler} from '../../supabase/functions/nearby-supplement/handler.mjs';
const trip='00000000-0000-4000-8000-000000000001';
const now=Date.parse('2026-12-28T20:00Z');
const env=k=>k==='NEARBY_GEOAPIFY_FREE_CONFIRMED'?'1':
  k==='SUPABASE_URL'?'https://fixture.invalid':'fixture';
let cache, hit=false, calls=0;
async function fetcher(target, options){
  const url=new URL(target);
  if(url.pathname.endsWith('/user'))return Response.json({});
  if(url.pathname.endsWith('/trips'))return Response.json([{id:trip}]);
  if(url.pathname.endsWith('_claim'))return Response.json(hit?
    {status:'ok',items:cache,stale:hit==='stale'}:{status:'fetch'});
  if(url.pathname.endsWith('_finish')){
    cache=JSON.parse(options.body).p_items;
    return Response.json({});
  }
  calls++;
  return Response.json({features:[8842635647,123].map(osm_id=>({
    geometry:{type:'Point',coordinates:[-16.54,28.04]},
    properties:{country_code:'es',name:'Sample',categories:['commercial.marketplace'],
      opening_hours:'We 08:00-13:00',datasource:{raw:{osm_type:'n',osm_id,
        'description:en':'blocked@example.invalid',opening_hours:'private text',product:'bread;unknown'}}}
  }))});
}
async function run(traceStart){
  const handler=createHandler({env,fetcher,now:()=>now,traceStart});
  const res=await handler(new Request('https://fixture.invalid',{method:'POST',
    headers:{'content-type':'application/json',authorization:'Bearer fixture'},
    body:JSON.stringify({trip_id:trip,category:'events',subtype:'market',
      center:[-16.54,28.04],country:'ES',radius_km:5,start:'2026-12-28',end:'2026-12-28'})}));
  const data=await res.json();
  assert.equal(data.items.length,2);
  assert.doesNotMatch(JSON.stringify(data),/marketProbe|private text|blocked@/);
  return data;
}
const baseline=await run();
assert.ok(cache.every(i=>!i.marketProbe));
await run(now-10800000);
assert.ok(cache.every(i=>!i.marketProbe));
assert.deepEqual(await run(now),baseline);
assert.equal(cache.filter(i=>i.marketProbe).length,1);
const item=cache.find(i=>i.marketProbe);
assert.ok(item.source.endsWith('/8842635647'));
assert.equal(item.marketProbe.properties.clock,'We 08:00-13:00');
assert.equal(item.marketProbe.raw.clock,null);
assert.equal(item.marketProbe.selectedHours,'raw');
assert.equal(item.marketProbe.notePolicy[1],'filtered');
assert.equal(item.marketProbe.products,2);
assert.deepEqual(item.offerings,['bread']);
assert.doesNotMatch(JSON.stringify(cache),/private text|blocked@|unknown|fixture/);
hit=true;
assert.deepEqual(await run(),baseline);
hit='stale';
await run();
assert.equal(calls,3);
console.log('PASS private market probe');
