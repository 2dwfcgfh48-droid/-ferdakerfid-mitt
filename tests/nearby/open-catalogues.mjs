import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
globalThis.window={};
globalThis.document={currentScript:{src:'https://fixture.invalid/nearby-reviewed.js'},querySelector:()=>null};
await import('../../nearby-reviewed.js');
await import('../../nearby-open.js');
const {search,matching,geometry}=window.NearbyOpen;
const calls=[];
globalThis.fetch=async url=>{
  calls.push(url);
  const name=url.split('?')[0].slice(2);
  return Response.json(JSON.parse(readFileSync(new URL('../../'+name,import.meta.url))));
};
function distance([x,y],[lon,lat]){
  const a=Math.PI/180;
  return 12742000*Math.asin(Math.sqrt(Math.sin((lat-y)*a/2)**2+
    Math.cos(y*a)*Math.cos(lat*a)*Math.sin((lon-x)*a/2)**2));
}
const rome=[12.48,41.9],naples=[14.26,40.85],madrid=[-3.7,40.42],bolzano=[11.35,46.50];
const run=(center,key,subtype='all',start='2027-06-14',radiusKm=5)=>
  search(key,center,center===madrid?'ES':'IT',{subtype,cuisines:[],radiusKm},distance,start,start);
for(const [center,key,filter] of [[rome,'events'],[rome,'food'],[rome,'webcams'],[madrid,'events','event'],
  [madrid,'food','restaurants'],[naples,'practical','pharmacy'],[bolzano,'sights']]){
  assert.equal(run(center,key,filter),null);
}
assert.equal(calls.length,0);
for(const center of [rome,naples]){
  const places=await run(center,'sights');
  console.log(center,places.length,'descriptions',places.filter(p=>p.record.text).length,
    'hours',places.filter(p=>p.record.hours).length);
  assert.ok(places.every(p=>p.record.text&&p.record.language==='it'));
  for(const filter of ['museums','historic','churches']){
    const filtered=await run(center,'sights',filter);
    assert.deepEqual(filtered,places.filter(p=>p.record.filter===filter));
  }
  assert.deepEqual((await run(center,'practical')).map(p=>p.id),places.filter(p=>p.record.filter==='library').map(p=>p.id));
  const p=places[0];
  assert.equal(matching(places,p,distance),p);
  assert.equal(matching(places,{...p,address:p.record.address},distance),p);
  for(const changes of [{country:'DE'},{latitude:p.latitude+.002},{name:p.name+' II'},{address:'Different 27'}]){
    assert.equal(matching(places,{...p,...changes},distance),null);
  }
  assert.equal(matching([p,{...p,id:'other'}],p,distance),null);
}
assert.equal(calls.length,2);
const tracks=await run(rome,'outdoors');
for(const p of tracks){
  assert.ok(p.referenceOnly);
  assert.ok(p.record.metres>0&&geometry(p.record).length);
  assert.ok(distance(rome,[p.longitude,p.latitude])<=5000);
  assert.ok(JSON.stringify(p).length<30000);
}
const summer=await run(bolzano,'outdoors');
assert.ok(summer.length&&summer.every(p=>!p.referenceOnly&&p.record.season==='summer'&&!p.record.metres));
assert.ok((await run(bolzano,'outdoors','all','2027-01-15')).every(p=>p.record.season==='winter'));
const markets=await run(madrid,'events');
const food=await run(madrid,'food');
assert.equal(markets.length,36);
assert.equal(food.length,12);
assert.ok(food.every(p=>p.record.products.length>=2));
assert.deepEqual(food,await run(madrid,'practical','groceries'));
assert.ok((await run(madrid,'events','market','2027-06-13')).every(p=>!p.marketDays.length||p.marketDays.includes(7)));
assert.equal(calls.length,5);
console.log('Madrid',markets.length,'product categories',food.reduce((sum,p)=>sum+p.record.products.length,0));
console.log('PASS area, category, country, season, dates, deduplication, route geometry, caching');

// Exercise the production navigation guard independently of the provider flag.
const app=readFileSync(new URL('../../nearby-discovery.js',import.meta.url),'utf8');
const guard=app.slice(app.indexOf('function isReference('),app.indexOf('function mount('));
const directions=Function('isMarketArea',guard+';return directions;')(()=>false);
for(const kind of ['walking_trail','bicycle_trail']){
  const trail={kind,referenceOnly:false,longitude:12.48,latitude:41.9};
  for(const provider of [undefined,'wmt','wiki_trails','swiss_trails','brest_trails']){
    assert.equal(directions({...trail,provider},'walking'),null);
  }
  assert.equal(directions({...trail,record:{provider:'wmt'}},'walking'),null);
  assert.ok(directions({...trail,record:{provider:'odh'}},'walking'));
}
console.log('PASS no directions to unconfirmed trailheads in legacy records');
