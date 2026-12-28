// Run the actual entry point with a local, closed transport. No network or real keys.
import assert from 'node:assert/strict';
const trip='00000000-0000-4000-8000-000000000001';
const day=new Date().toISOString().slice(0,10);
for(const scenario of ['off','missing','unauthorized','forbidden','budget','badKey','quota','network','empty','noGoods','goods','outdoors']){
  const env={SUPABASE_URL:'https://fixture.invalid',SUPABASE_ANON_KEY:'test',SUPABASE_SERVICE_ROLE_KEY:'test',
    NEARBY_GEOAPIFY_FREE_CONFIRMED:scenario==='off'?undefined:'1',GEOAPIFY_API_KEY:scenario==='missing'?undefined:'synthetic'};
  let handler,calls=0,read=false,reserved=false;
  globalThis.Deno={serve:f=>handler=f,env:{get:k=>{if(k==='GEOAPIFY_API_KEY')read=true;return env[k]}}};
  globalThis.fetch=async(target,options)=>{
    const url=new URL(target);
    if(url.hostname==='fixture.invalid'){
      if(url.pathname==='/auth/v1/user')return Response.json({});
      if(url.pathname==='/rest/v1/trips')return Response.json(scenario==='forbidden'?[]:[{id:trip}]);
      if(url.pathname.endsWith('_claim')){
        reserved=true;
        return Response.json({status:scenario==='budget'?'budget':'fetch'});
      }
      assert.ok(url.pathname.endsWith('_finish'));
      return Response.json({});
    }
    calls++;
    assert.ok(reserved);
    assert.equal(url.origin,'https://api.geoapify.com');
    assert.equal(url.searchParams.get('categories'),'commercial.marketplace');
    assert.equal(url.searchParams.get('apiKey'),'synthetic');
    if(scenario==='network')throw Error('offline');
    if(['quota','badKey'].includes(scenario))return new Response(null,{status:scenario==='quota'?429:403});
    const raw={osm_type:'w',osm_id:123,product:scenario==='goods'?'bread;fruit':undefined};
    return Response.json({features:scenario==='empty'?[]:[{geometry:{type:'Point',coordinates:[12.57,55.68]},
      properties:{name:'Sample',country_code:'dk',categories:['commercial.marketplace'],datasource:{raw}}}]});
  };
  await import('../../supabase/functions/nearby-supplement/index.ts?'+scenario);
  assert.equal(read,scenario!=='off');
  const outdoors=scenario==='outdoors';
  const response=await handler(new Request('https://fixture.invalid',{method:'POST',
    headers:{'content-type':'application/json',...(scenario==='unauthorized'?{}:{authorization:'Bearer fixture'})},
    body:JSON.stringify({trip_id:trip,category:outdoors?'outdoors':'events',subtype:outdoors?'all':'market',
      center:[12.57,55.68],country:'DK',radius_km:5,start:day,end:day})}));
  const result=await response.json();
  assert.ok(!JSON.stringify(result).includes('synthetic'));
  assert.equal(response.status,scenario==='unauthorized'?401:scenario==='forbidden'?403:200);
  const expected={off:'free_key_unconfirmed',missing:'free_key_unconfirmed',budget:'budget',badKey:'http_403',
    quota:'http_429',network:'network_error',empty:'empty',noGoods:'ok',goods:'ok'};
  assert.equal(result.feeds?.geoapify_markets,expected[scenario]);
  assert.equal(calls,Number(['badKey','quota','network','empty','noGoods','goods'].includes(scenario)));
  if(expected[scenario]==='ok')assert.deepEqual(result.items[0].offerings,scenario==='goods'?['bread','fruit']:[]);
  console.log('PASS',scenario);
}
for(const [flag,expected] of [[undefined,true],['0',false]]){
  let read=false;
  globalThis.Deno={serve(){},env:{get:key=>{
    if(key==='SUPABASE_URL')return 'https://omvfsaokykpclzecfqlw.supabase.co';
    if(key==='NEARBY_GEOAPIFY_FREE_CONFIRMED')return flag;
    if(key==='GEOAPIFY_API_KEY')read=true;
  }}};
  await import('../../supabase/functions/nearby-supplement/index.ts?project='+flag);
  assert.equal(read,expected);
}

// Geoapify proximity accepts a point. Only the circle filter takes a radius.
const {endpoint}=await import('../../supabase/functions/nearby-supplement/providers.mjs');
const params=endpoint('geoapify_markets',{lon:12.57,lat:55.68,radius:6000}).searchParams;
assert.equal(params.get('bias'),'proximity:12.57,55.68');
assert.equal(params.get('filter'),'circle:12.57,55.68,6000');
