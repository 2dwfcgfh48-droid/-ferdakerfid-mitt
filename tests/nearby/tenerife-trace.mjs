// Offline only. Compare historical Edge output with OSM tags in a simulated provider envelope.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {normalize} from '../../supabase/functions/nearby-supplement/providers.mjs';
const {sample}=JSON.parse(fs.readFileSync(new URL('tenerife-trace.json',import.meta.url)));
const input=process.argv[2] ? JSON.parse(fs.readFileSync(process.argv[2])) : sample.map(s=>s.edge);
const today=new Date().toISOString().slice(0,10);
const out={edge:[],osm:[]};
for(const {edge,osm} of sample){
  const matches=input.filter(r=>r.source===edge.source && r.provider===edge.provider && r.country==='ES');
  if(!matches.length)continue;
  assert.equal(matches.length,1);
  const [row]=matches;
  assert.equal(row.name,edge.name);
  assert.ok(Math.abs(row.latitude-edge.latitude)<0.0004 && Math.abs(row.longitude-edge.longitude)<0.0004);
  assert.equal(osm.amenity,'marketplace');
  const raw={...osm,osm_type:'n',osm_id:Number(edge.source.split('/').pop())};
  const feature={geometry:{type:'Point',coordinates:[edge.longitude,edge.latitude]},
    properties:{country_code:'es',name:edge.name,categories:['commercial.marketplace'],datasource:{raw}}};
  const {items}=await normalize(edge.provider,{features:[feature]},
    {lat:28.09,lon:-16.68,country:'ES',radius:20000,today});
  assert.equal(items[0].source,row.source);
  assert.equal(Boolean(items[0].marketHours),Boolean(osm.opening_hours));
  out.edge.push({...row,validUntil:items[0].validUntil});
  out.osm.push(items[0]);
}
assert.ok(out.edge.length);
console.log(JSON.stringify(out));
