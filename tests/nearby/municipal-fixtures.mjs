// Run the shipped source-selection and normalization functions with synthetic rows.
import assert from 'node:assert/strict';
import {sources,normalize} from '../../supabase/functions/nearby-supplement/providers.mjs';

const day='2026-12-13';
async function one(provider,country,lat,lon,category,payload){
  const query={today:day,first:day,last:day,radius:5000,subtype:'all',country,lat,lon,category};
  assert.ok(sources(query).includes(provider),provider);
  const {items}=await normalize(provider,payload,query);
  assert.equal(items.length,1,provider);
  assert.equal(items[0].latitude,lat);
  assert.equal(items[0].longitude,lon);
  assert.ok(items[0].source.startsWith('https://'));
  return items[0];
}
const market=await one('brussels_markets','BE',50.85,4.35,'events',{results:[{
  type_infrastructure_fr:'Marché alimentaire',name_fr:'Marché fixture',openingdays_fr:'mardi et jeudi',
  coordonnees_geographiques:{lat:50.85,lon:4.35},
}]});
assert.deepEqual(market.marketDays,[2,4]);assert.equal(market.dates,undefined);
const paris=await one('paris_events','FR',48.86,2.35,'events',{results:[{
  title:'Fixture Paris',date_start:'2026-12-12T23:05:00Z',date_end:'2026-12-13T01:00:00Z',
  lat_lon:{lat:48.86,lon:2.35},url:'https://www.paris.fr/evenements/fixture',
}]});
const helsinki=await one('helsinki_events','FI',60.17,24.94,'events',{data:[{
  name:{en:'Fixture Helsinki'},id:'helsinki:fixture',event_status:'EventScheduled',
  start_time:'2026-12-12T22:10:00Z',end_time:'2026-12-12T23:00:00Z',
  location:{position:{type:'Point',coordinates:[24.94,60.17]}},
}]});
const toulouse=await one('toulouse_events','FR',43.6,1.44,'events',{results:[{
  identifiant:'FIXTURE001',commune:'Toulouse',code_postal:'31000',nom_de_la_manifestation:'Fixture Toulouse',
  geo_point:{lat:43.6,lon:1.44},date_debut:day,date_fin:day,
}]});
for(const event of [paris,helsinki,toulouse])assert.deepEqual(event.dates,[day]);
const geometry=(lon,lat)=>({type:'LineString',coordinates:[[lon,lat],[lon+.001,lat+.001]]});
const brest=await one('brest_trails','FR',48.39,-4.49,'outdoors',{type:'FeatureCollection',features:[{
  type:'Feature',id:31,properties:{OBJECTID_12:31,DESIG:'Circuit fixture',TYPE:'APIEDS'},geometry:geometry(-4.49,48.39),
}]});
assert.equal(brest.kind,'walking_trail');
for(const [provider,kind] of [['wanderland','walking_trail'],['veloland','bicycle_trail']]){
  const trail=await one(provider,'CH',46.95,7.45,'outdoors',{results:[{
    type:'Feature',id:'21.1',featureId:'21.1',layerBodId:'ch.astra.'+provider,
    properties:{chmobil_route_number:21,chmobil_title:'Fixture Suisse'},geometry:geometry(7.45,46.95),
  }]});
  assert.equal(trail.kind,kind);
  assert.equal(trail.geometry,undefined);
}
console.log('PASS: Brussels market, Paris/Helsinki/Toulouse dates, Brest and two Swiss trail layers');
