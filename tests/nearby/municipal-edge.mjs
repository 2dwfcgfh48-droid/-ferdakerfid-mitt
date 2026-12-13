// Synthetic access/cache layer. Only public municipality URLs may leave the process in live mode.
import assert from 'node:assert/strict';
import {createHandler} from '../../supabase/functions/nearby-supplement/handler.mjs';
const [mode, json] = process.argv.slice(2);
const body = JSON.parse(json);
const trip = '00000000-0000-4000-8000-000000000001';
assert.equal(body.trip_id,trip);
assert.equal(body.category,'events');
const env = {SUPABASE_URL:'https://fixture.invalid',SUPABASE_ANON_KEY:'fixture',SUPABASE_SERVICE_ROLE_KEY:'fixture'};
const handler=createHandler({env:k=>env[k],now:()=>Date.parse(body.start+'T12:00:00Z'),fetcher:async(target, options)=>{
  const url=new URL(target);
  if(url.hostname==='fixture.invalid'){
    if(url.pathname==='/auth/v1/user')return Response.json({});
    if(url.pathname==='/rest/v1/trips')return Response.json([{id:trip}]);
    if(url.pathname.endsWith('_claim'))return Response.json({status:'fetch'});
    assert.ok(url.pathname.endsWith('_finish'));
    return Response.json({});
  }
  assert.ok(['opendata.brussels.be','opendata.paris.fr','api.hel.fi','data.toulouse-metropole.fr'].includes(url.hostname));
  if(mode==='live')return fetch(url,options);
  if(mode==='error')return new Response(null,{status:503});
  if(mode==='empty')return Response.json({results:[]});
  assert.equal(mode,'fixture');
  if(url.hostname==='opendata.brussels.be')return Response.json({results:[{name_fr:'Marché témoin',openingdays_fr:'mardi et jeudi',type_infrastructure_fr:'Marché alimentaire',coordonnees_geographiques:{lat:50.85,lon:4.35}}]});
  const event={title:'Concert témoin',url:'https://www.paris.fr/evenements/concert-temoin',lat_lon:{lat:48.86,lon:2.35},date_start:body.start+'T15:00:00Z',date_end:body.start+'T16:00:00Z'};
  return Response.json({results:[event,{...event,url:'https://www.paris.fr/evenements/ailleurs',lat_lon:{lat:50.85,lon:4.35}},{...event,url:'https://www.paris.fr/evenements/hors-periode',date_start:'2026-12-21T12:00:00Z',date_end:'2026-12-21T14:00:00Z'}]});
}});
const res=await handler(new Request('https://fixture.invalid/test',{method:'POST',headers:{authorization:'Bearer fixture','content-type':'application/json'},body:json}));
assert.equal(res.status,200);
process.stdout.write(await res.text());
