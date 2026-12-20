import assert from 'node:assert/strict';
import {createHandler} from '../../supabase/functions/nearby-supplement/handler.mjs';
import {sources,endpoint,normalize} from '../../supabase/functions/nearby-supplement/providers.mjs';

// Relevant fields of the public Place response for Trafalgar Square.
const q={category:'webcams',country:'GB',lat:51.5074,lon:-0.1278,radius:500,today:new Date().toISOString().slice(0,10)};
const row={id:'JamCams_00001.06502',placeType:'JamCam',commonName:'Trafalgar Square',lat:51.5074,lon:-0.12765,
 additionalProperties:[{category:'payload',key:'available',value:'true'},
 {category:'payload',key:'imageUrl',value:'https://s3-eu-west-1.amazonaws.com/jamcams.tfl.gov.uk/00001.06502.jpg'}]};
assert.deepEqual(sources(q),['windy','tfl']);
assert.deepEqual(sources({...q,country:''}),['windy','tfl']);
assert.deepEqual(sources({...q,lat:55}),['windy']);
assert.deepEqual(sources({...q,country:'IT'}),['windy']);
assert.equal(endpoint('tfl',q).searchParams.get('radius'),'500');
const inactive={...row,additionalProperties:row.additionalProperties.slice(1)};
const wrongImage={...row,additionalProperties:[row.additionalProperties[0],{...row.additionalProperties[1],value:'https://example.org/image.jpg'}]};
const result=await normalize('tfl',{places:[inactive,wrongImage,{...row,lat:52},row,row]},q);
assert.equal(result.status,'ok');assert.equal(result.items.length,1);
assert.equal(result.items[0].source,'https://api.tfl.gov.uk/Place/JamCams_00001.06502');
assert.equal(result.items[0].still,row.additionalProperties[1].value);
const offline={...row,additionalProperties:[{category:'payload',key:'available',value:'false'}]};
assert.equal((await normalize('tfl',{places:[offline]},q)).status,'empty');
assert.equal((await normalize('tfl',{places:[]},q)).status,'empty');
assert.equal((await normalize('tfl',{},q)).status,'invalid_response');
const trip='00000000-0000-4000-8000-000000000001';
const env={SUPABASE_URL:'https://fixture.invalid',SUPABASE_ANON_KEY:'fixture',SUPABASE_SERVICE_ROLE_KEY:'fixture'};
let calls=0;
const handler=createHandler({env:key=>env[key], fetcher:async(target,options)=>{
 const url=new URL(target);
 if(url.hostname==='api.tfl.gov.uk'){
  calls++;assert.equal(url.pathname,'/Place');assert.equal(url.searchParams.get('type'),'JamCam');
  assert.equal(url.searchParams.get('radius'),'6000');assert.equal(options.headers.Authorization,undefined);
  return Response.json({places:[row,inactive]});
 }
 assert.equal(url.hostname,'fixture.invalid');
 if(url.pathname==='/auth/v1/user')return Response.json({});
 if(url.pathname==='/rest/v1/trips')return Response.json([{id:trip}]);
 if(url.pathname.endsWith('_claim'))return Response.json({status:'fetch'});
 assert.ok(url.pathname.endsWith('_finish'));return Response.json({});
}});
const response=await handler(new Request('https://fixture.invalid/edge',{method:'POST',
 headers:{authorization:'Bearer fixture','content-type':'application/json'},
 body:JSON.stringify({trip_id:trip,center:[q.lon,q.lat],category:'webcams',subtype:'all',radius_km:5,country:'GB'})}));
assert.equal(response.status,200);assert.equal(calls,1);
const data=await response.json();assert.deepEqual(data.items,result.items);assert.equal(data.feeds.tfl,'ok');
console.log(JSON.stringify(data));
