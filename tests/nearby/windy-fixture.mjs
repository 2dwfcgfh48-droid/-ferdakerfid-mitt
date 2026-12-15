import assert from 'node:assert/strict';
import {createHandler} from '../../supabase/functions/nearby-supplement/handler.mjs';

const trip = '00000000-0000-4000-8000-000000000001';
let center = [139.65,35.68];
const camera = (id,title) => ({
  webcamId:id, title, status:'active', location:{latitude:center[1],longitude:center[0],country_code:'JP'},
  urls:{detail:'https://www.windy.com/webcams/'+id},
  images:{current:{preview:'https://unused.invalid/?ephemeral'}},
});
const cameras = Array.from({length:50},(_,i)=>camera(i+1,'Gata '+i));
async function exercise(enabled,rows) {
  let calls=0;
  const env={SUPABASE_URL:'https://fixture.invalid',SUPABASE_ANON_KEY:'anon',
    SUPABASE_SERVICE_ROLE_KEY:'fixture-service',NEARBY_WINDY_FREE_CONFIRMED:enabled?'1':'0',WINDY_API_KEY:'fixture'};
  const handler=createHandler({env:key=>env[key],fetcher:async(target,options)=>{
    const url=new URL(target);
    if(url.hostname==='api.windy.com'){
      assert.equal(options.headers['x-windy-api-key'],'fixture');
      assert.equal(url.searchParams.get('nearby'),[center[1],center[0],6].join(','));
      assert.equal(url.searchParams.get('limit'),'50');
      assert.ok(!url.href.includes(trip));calls++;
      return Response.json({webcams:rows});
    }
    assert.equal(url.hostname,'fixture.invalid');
    if(url.pathname==='/auth/v1/user')return Response.json({});
    if(url.pathname==='/rest/v1/trips')return Response.json([{id:trip}]);
    assert.ok(enabled);
    if(url.pathname.endsWith('_claim'))return Response.json({status:'fetch'});
    assert.ok(url.pathname.endsWith('_finish'));
    assert.ok(!options.body.includes('ephemeral'));
    return Response.json({});
  }});
  const res=await handler(new Request('https://fixture.invalid/edge',{method:'POST',
    headers:{authorization:'Bearer fixture','content-type':'application/json'},
    body:JSON.stringify({trip_id:trip,center,category:'webcams',subtype:'all',radius_km:5,country:'JP'})}));
  assert.equal(res.status,200);
  const data=await res.json();
  assert.equal(calls,Number(enabled));
  return data;
}
assert.equal((await exercise(false,[])).feeds.windy,'free_key_unconfirmed');
const generic=await exercise(true,cameras);
assert.equal(generic.items.length,50);
assert.ok(generic.items.every(row=>row.view==='Önnur sýn' && !row.livePlayer));
center=[141.35,43.06]; // Second search, Sapporo.
// V37 compatibility case, with aliases actually consumed by its API.
const scenic={id:'510051',name:'City panorama',location:{lat:'43.06',lng:'141.35',countryCode:'JP'},
  images:{daylight:{thumbnail:'https://unused.invalid/?ephemeral'}}};
scenic.player={day:'https://webcams.windy.com/webcams/public/embed/player/510051/day?token=ephemeral',live:'https://other.invalid/live'};
const street=camera(1,'Gata');
street.player={live:'https://webcams.windy.com/player/live/1'};
const labels=[['Old town','Gamli bær'],['Castle','Kennileiti'],['Harbour','Vatn / höfn'],['Mountain','Náttúra']];
const tagged=await exercise(true,labels.map(([title],i)=>camera(i+10,title)));
for(const [title,label] of labels)assert.equal(tagged.items.find(x=>x.name===title).view,label);
const data=await exercise(true,[street,scenic,scenic,{...camera(3,'Óvirk'),status:'inactive'}]);
assert.equal(data.items.length,2);
assert.equal(data.items.find(x=>x.name==='Gata').id,generic.items[0].id);
const view=data.items.find(x=>x.name===scenic.name);
assert.ok(view.dayPlayer && view.hasStill && !view.livePlayer);
assert.equal(view.view,'Borgaryfirlit');
assert.equal(view.dayPlayer,view.source);
assert.equal(view.source,'https://www.windy.com/webcams/510051');
const official={...street,webcamId:1358084658,location:{...street.location,country_code:'JP'},
  urls:{detail:'https://www.windy.com/webcams/1358084658'},
  player:{day:'https://webcams.windy.com/webcams/public/embed/player/1358084658/day'}};
const objectPlayer=await exercise(true,[{...official,player:{day:{available:true,embed:official.player.day},live:{available:false,embed:official.player.day}}}]);
assert.equal(objectPlayer.items[0].dayPlayer,official.player.day);
assert.equal(objectPlayer.items[0].livePlayer,null);
const checked=await exercise(true,[official,{...official,webcamId:'-1'},{...official,webcamId:35,location:{lat:null,lng:null}}]);
assert.equal(checked.items.length,1);
assert.equal(checked.items[0].dayPlayer,official.player.day);
process.stdout.write(JSON.stringify(data));
