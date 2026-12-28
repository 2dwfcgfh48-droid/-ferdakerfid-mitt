// Only the diagnostics path. No real transport, account or storage.
import assert from 'node:assert/strict';
import {createHandler} from '../../supabase/functions/nearby-supplement/handler.mjs';
import {readFileSync} from 'node:fs';
const {sample}=JSON.parse(readFileSync(new URL('./tenerife-trace.json',import.meta.url)));
const points=sample.map(({edge})=>[Number(edge.source.split('/').pop()),edge.longitude,edge.latitude]);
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
  assert.equal(url.searchParams.get('filter'),'circle:-16.59,28.1,11000');
  assert.equal(url.searchParams.get('categories'),'commercial.marketplace');
  return Response.json({features:[...points,[123,-16.59,28.1]].map(([osm_id,lon,lat],index)=>({
    geometry:{type:'Point',coordinates:[lon,lat]},
    properties:{country_code:'es',name:'Sample',categories:['commercial.marketplace'],
      opening_hours:index===0?'We 08:00-13:00':undefined,datasource:{raw:{osm_type:'n',osm_id,
        ...(index===1?{marketplace:'fish',product:'fish','description:en':'Synthetic market note',opening_hours:'We 08:00-13:00'}:index===2?{}:{
        'description:en':'blocked@example.invalid',opening_hours:'private text',product:'bread;unknown'})}}}
  }))});
}
async function run(traceStart){
  const handler=createHandler({env,fetcher,now:()=>now,traceStart});
  const res=await handler(new Request('https://fixture.invalid',{method:'POST',
    headers:{'content-type':'application/json',authorization:'Bearer fixture'},
    body:JSON.stringify({trip_id:trip,category:'events',subtype:'market',
      center:[-16.59,28.1],country:'ES',radius_km:10,start:'2026-12-28',end:'2026-12-28'})}));
  const data=await res.json();
  assert.equal(data.items.length,4);
  assert.doesNotMatch(JSON.stringify(data),/marketProbe|private text|blocked@/);
  return data;
}
const baseline=await run();
assert.ok(cache.every(i=>!i.marketProbe));
await run(now-10800000);
assert.ok(cache.every(i=>!i.marketProbe));
const before=calls;
assert.deepEqual(await run(now),baseline);
assert.equal(calls-before,1);
assert.equal(cache.filter(i=>i.marketProbe).length,3);
const [item,kept,missing]=sample.map(({edge})=>cache.find(i=>i.source===edge.source));
assert.equal(kept.marketProbe.raw.marketplace,'present');
assert.equal(kept.marketClass,'fish');
assert.equal(kept.marketProbe.notePolicy[1],'eligible');
assert.equal(kept.marketNote.lang,'en');
assert.equal(kept.marketHours.shifts[0].from,'08:00');
assert.deepEqual(kept.offerings,['fish']);
assert.equal(missing.marketProbe.selectedHours,'none');
assert.equal(missing.marketProbe.raw.en,'absent');
assert.equal(missing.marketProbe.raw.product,'absent');
assert.equal(missing.marketProbe.raw.marketplace,'absent');
assert.equal(missing.marketNote,undefined);
assert.equal(missing.marketHours,undefined);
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
