// Public OSM fields in the provider's shape. No raw Geoapify response was retained.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {normalize} from '../../supabase/functions/nearby-supplement/providers.mjs';
const lines=fs.readFileSync(new URL('market-sample.tsv',import.meta.url),'utf8').trim().split('\n').slice(1);
const results=[];
for(const line of lines){
  const [country,path,name,lat,lon,hours,qid]=line.split('\t');
  const [type,id]=path.split('/');
  const raw={osm_type:type[0],osm_id:Number(id)};
  if(hours!=='-' && !process.argv.includes('--cache'))raw.opening_hours=hours;
  if(qid!=='-')raw.wikidata=qid;
  const feature={geometry:{type:'Point',coordinates:[+lon,+lat]},properties:{
    country_code:country.toLowerCase(),name,categories:['commercial.marketplace'],datasource:{raw}}};
  const result=await normalize('geoapify_markets',{features:[feature]},
    {lat:+lat,lon:+lon,country,radius:1000,today:new Date().toISOString().slice(0,10)});
  assert.equal(result.items[0].source,'https://www.openstreetmap.org/'+path);
  assert.equal(Boolean(result.items[0].marketHours),Boolean(raw.opening_hours));
  assert.equal(result.items[0].start,undefined);
  results.push(result.items[0]);
}
console.log(JSON.stringify(results));
