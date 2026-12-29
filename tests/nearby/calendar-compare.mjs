// Offline only. Arguments: v16 providers.mjs, v16 Paris JSON, candidate Paris JSON, Helsinki JSON.
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import * as proposed from '../../supabase/functions/nearby-supplement/providers.mjs';
const [baseline,frBefore,frAfter,fi]=process.argv.slice(2);
const installed=await import(pathToFileURL(resolve(baseline)));
const day='2027-01-15';
for(const [country,provider,lat,lon,files] of [
  ['FR','paris_events',48.86,2.35,[frBefore,frAfter]],
  ['FI','helsinki_events',60.17,24.94,[fi,fi]],
]){
  const q={country,lat,lon,first:day,last:day,today:'2026-12-29',radius:6000};
  const previous=new Set();
  for(const [i,code] of [installed,proposed].entries()){
    const payload=JSON.parse(readFileSync(files[i]));
    const {items}=await code.normalize(provider,payload,q);
    const rad=Math.PI/180;
    const visible=items.filter(p=>12742000*Math.asin(Math.sqrt(
      Math.sin((lat-p.latitude)*rad/2)**2+Math.cos(lat*rad)*Math.cos(p.latitude*rad)*
      Math.sin((lon-p.longitude)*rad/2)**2))<=5000);
    assert.ok(visible.length);
    assert.equal(visible.length,new Set(visible.map(p=>p.source)).size);
    for(const p of visible){
      assert.deepEqual(p.dates,[day]);
      if(!i)previous.add(p.source);
    }
    const earlier=visible.filter(p=>payload.results?.find(r=>r.url===p.source)?.date_start.slice(0,10)<day);
    const online=visible.filter(p=>payload.data?.find(r=>p.source.endsWith('/'+r.id))?.location.id==='helsinki:internet');
    if(i)assert.equal(online.length,0);
    console.log(provider,i?'candidate':'v16',{items:items.length,visible:visible.length,
      addresses:visible.filter(p=>p.address).length,earlier:earlier.length,online:online.length,
      retained:visible.filter(p=>previous.has(p.source)).length});
  }
}
