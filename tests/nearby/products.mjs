import assert from 'node:assert/strict';
import {normalize} from '../../supabase/functions/nearby-supplement/providers.mjs';
const q={country:'FR',lat:48.86,lon:2.35,radius:5000,today:'2026-12-10',first:'2026-12-10',last:'2026-12-11'};
const raw={osm_type:'w',osm_id:123,product:'fish;cheese;unknown;bread'};
const feature={geometry:{type:'Point',coordinates:[q.lon,q.lat]},properties:{name:'Test',country_code:'fr',
 categories:['commercial.marketplace'],datasource:{raw}}};
const market=await normalize('geoapify_markets',{features:[feature]},q);
assert.deepEqual(market.items[0]?.offerings,['fish','cheese','bread']);
const event=await normalize('paris_events',{results:[{title:'Example',url:'https://www.paris.fr/evenements/example',
 date_start:q.first+'T12:00:00Z',date_end:q.first+'T14:00:00Z',lat_lon:{lat:q.lat,lon:q.lon},qfap_tags:'Concert;Musique;concert;unknown'}]},q);
assert.deepEqual(event.items[0]?.offerings,['concert','music']);
const helsinki=await normalize('helsinki_events',{data:[{
 id:'helsinki:abc123',name:{fi:'Example'},event_status:'EventScheduled',
 location:{position:{type:'Point',coordinates:[24.94,60.17]}},
 start_time:q.first+'T12:00:00Z',end_time:q.first+'T13:00:00Z',
 keywords:[{'@id':'https://api.hel.fi/linkedevents/v1/keyword/yso:p2739/'},{id:'yso:p3670'},{id:'unknown'}],
}]},{...q,lat:60.17,lon:24.94,country:'FI'});
assert.deepEqual(helsinki.items[0]?.offerings,['art','food']);
async function sample(tags){
  feature.properties.datasource.raw={osm_type:'w',osm_id:123,...tags};
  return (await normalize('geoapify_markets',{features:[feature]},q)).items[0];
}
const is=await sample({marketplace:'farmers',product:'milk;milk;milk;milk;milk;milk;eggs',
 'description:is':'Bændur selja eigin afurðir.', 'description:en':'Farmers sell local produce.'});
assert.deepEqual(is.offerings,['milk','eggs']);
assert.equal(is.marketClass,'farmers');
assert.deepEqual(is.marketNote,{lang:'is',text:'Bændur selja eigin afurðir.'});
const en=await sample({marketplace:'flea','description:en':'Stalls selling used books.'});
assert.deepEqual(en.marketNote,{lang:'en',text:'Stalls selling used books.'});
assert.deepEqual(en.offerings,[]);
const missing=await sample({marketplace:'unknown',description:'Unlabelled text',product:'unknown',
 'description:is':'<script>ignore</script>', 'description:en':'Contact test@example.invalid'});
assert.equal(missing.marketNote,undefined);
assert.equal(missing.marketClass,undefined);
assert.deepEqual(missing.offerings,[]);
console.log(process.argv.includes('--rows') ? JSON.stringify([is,en,missing]) : 'PASS');
const winter=await sample({opening_hours:'2026 Dec 1-2027 Jan 03 10:00-19:00',product:'nuts;jam;books'});
assert.deepEqual([winter.start,winter.end,winter.validUntil],['2026-12-01','2027-01-03','2026-12-11']);
assert.deepEqual(winter.offerings,['nuts','jam','books']);
for(const opening_hours of ['Nov-Dec','2026 Feb 29-2026 Mar 1','2026 Dec 20-2026 Dec 1',
 '2026 Dec 1-2026 Dec 20; Su off','2026 Dec 1-2026 Dec 20 22:00-02:00']){
 assert.equal((await sample({opening_hours})).start,undefined);
}
const weekly=await sample({opening_hours:'Mo-Th 07:00-14:00; Fr, Sa 07:00-19:30; PH off'});
assert.deepEqual(weekly.marketHours,{shifts:[
  {weekdays:[1,2,3,4],from:'07:00',to:'14:00'},
  {weekdays:[5,6],from:'07:00',to:'19:30'}],holidaysClosed:true});
assert.equal(weekly.start,undefined);
assert.equal(weekly.marketDays,undefined);
for(const opening_hours of ['Su 25:00-26:00','Mo 10:00-09:00','Mo-Fr 07:00-09:00; We off',
 'Sa 08:00-14:00; Sa 09:00-15:00','Sa-Su 08:00-14:00; PH unknown','Mo 08:00-14:00; <script>',
 'XY 10:00-11:00','PH off','Mo 08:00-14:00; 2026 Dec 25 off']){
 assert.equal((await sample({opening_hours})).marketHours,undefined);
}
feature.properties.opening_hours='Sa,Su 08:00-13:30';
assert.deepEqual((await sample({})).marketHours.shifts[0].weekdays,[6,7]);
assert.equal((await sample({opening_hours:'Sa off'})).marketHours,undefined);
