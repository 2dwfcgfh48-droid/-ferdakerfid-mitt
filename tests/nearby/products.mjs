import assert from 'node:assert/strict';
import {normalize} from '../../supabase/functions/nearby-supplement/providers.mjs';
const q={country:'FR',lat:48.86,lon:2.35,radius:5000,today:'2026-12-10',first:'2026-12-10',last:'2026-12-11'};
const raw={osm_type:'w',osm_id:123,product:'fish;cheese;unknown;bread'};
const feature={geometry:{type:'Point',coordinates:[q.lon,q.lat]},properties:{name:'Test',country_code:'fr',
 categories:['commercial.marketplace'],datasource:{raw}}};
const market=await normalize('geoapify_markets',{features:[feature]},q);
assert.deepEqual(market.items[0]?.offerings,['fish','cheese','bread']);
const event=await normalize('paris_events',{results:[{title:'Example',url:'https://www.paris.fr/evenements/example',
 date_start:q.first+'T12:00:00Z',date_end:q.first+'T14:00:00Z',lat_lon:{lat:q.lat,lon:q.lon},tags:'Concert;Musique;concert;unknown'}]},q);
assert.deepEqual(event.items[0]?.offerings,['concert','music']);
console.log('PASS');
