import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {normalize} from '../../supabase/functions/nearby-supplement/providers.mjs';
const query={country:'FR',lat:48.86,lon:2.35,radius:5000,today:'2026-12-29',first:'2026-12-29',last:'2027-01-05'};
const row={title:'Test',url:'https://www.paris.fr/evenements/test',lat_lon:{lat:48.86,lon:2.35},
  address_name:'Hall',address_street:'Rue 1',date_start:'2026-12-29T10:00:00Z',date_end:'2027-02-01T12:00:00Z'};
const slot=day=>day+'T10:00:00Z_'+day+'T12:00:00Z';
const run=async changes=>(await normalize('paris_events',{results:[{...row,...changes}]},query)).items;
const [series]=await run({occurrences:['2026-12-29','2027-01-04','2027-01-04','2027-01-06'].map(slot).join(';')});
assert.deepEqual(series.dates,['2026-12-29','2027-01-04']);
assert.equal(series.address,'Hall, Rue 1');
for(const changes of [{},{occurrences:'invalid'},{occurrences:slot(query.first),cancelled:true},
  {occurrences:slot(query.first),lat_lon:{lat:43,lon:2}}])assert.deepEqual(await run(changes),[]);
console.log('PASS explicit dates, address, cancellation, radius');
if(process.argv.length===5){
  const old=await import(process.argv[2]);
  for(const [name,path,q] of [['paris_events',process.argv[3],query],
    ['helsinki_events',process.argv[4],{...query,country:'FI',lat:60.20,lon:24.88,first:'2027-02-01',last:'2027-02-28'}]]){
    const payload=JSON.parse(readFileSync(path));
    for(const fn of [old.normalize,normalize]){
      const {items}=await fn(name,payload,q);
      console.log(name,items.length,items.filter(i=>i.address).length,items.flatMap(i=>i.dates).length);
    }
  }
}
