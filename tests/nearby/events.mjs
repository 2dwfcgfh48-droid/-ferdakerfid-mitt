// Synthetic public catalogues. The live adapter is disabled (no centre).
import assert from 'node:assert/strict';
globalThis.window = {};
globalThis.document = {currentScript:{src:'https://fixture.invalid/nearby-reviewed.js'},querySelector:()=>null};
await import('../../nearby-reviewed.js');
const {search,today}=window.NearbyReviewed;
const day=today();
const market={kind:'market',country:'FR',id:'market',name:'Marché Test',latitude:48.85,
  longitude:2.35,source:'https://www.paris.fr/lieux/test',validUntil:day,
  marketDays:[7],start:'2027-03-28',end:'2027-04-03'};
const event={...market,id:'match',kind:'event',name:'Fótboltaleikur',source:'https://www.paris.fr/evenements/match',
  dates:['2027-03-27','2027-03-28','2027-03-28'],tickets:'https://www.billetterie-parismusees.paris.fr/test'};
const rows=[market,event,{...market,id:'expired',name:'Old',source:'https://www.paris.fr/old',validUntil:'2000-01-01'}];
const generated=[{...event,id:'duplicate',provider:'paris_events',dates:['2027-03-28','2027-03-29'],tickets:null},
  {...market,id:'other',provider:'geoapify_markets',source:'https://www.openstreetmap.org/node/42',start:null,end:null}];
globalThis.fetch=async url=>Response.json({version:1,reviewedOn:day,items:url.pathname.includes('generated')?generated:rows});
const query={category:'events',subtype:'all',country:'FR',radiusKm:1,distanceTo:()=>100,
  start:'2027-03-28',end:'2027-03-29'};
const {results,expired}=await search(query);
assert.ok(expired);
assert.equal(results.length,2);
const match=results.find(r=>r.kind==='event');
assert.deepEqual(match.dates,['2027-03-28','2027-03-29']);
assert.equal(match.tickets,event.tickets);
for(const changes of [{start:'2027-03-29',end:'2027-04-04'},{start:'2027-04-04',end:'2027-04-11'},{country:'BE'},{distanceTo:()=>1001}]){
  assert.deepEqual((await search({...query,subtype:'market',...changes})).results,[]);
}
// Two rows describing the same recurring market must not hide the second weekday.
rows.push({...market,id:'second-day',marketDays:[1]});
const monday={...query,subtype:'market',start:'2027-03-29'};
assert.deepEqual((await search(monday)).results.map(r=>r.marketDays),[[1,7]]);
assert.deepEqual((await search({...monday,start:'2027-03-30',end:'2027-03-30'})).results,[]);
// A different seasonal window on the same official page has its own days.
rows.push({...market,id:'summer',start:'2027-06-01',end:'2027-06-30',marketDays:[2]});
const june={...monday,start:'2027-06-01',end:'2027-06-01'};
assert.deepEqual((await search(june)).results.map(r=>r.marketDays),[[2]]);
assert.deepEqual((await search({...june,start:'2027-06-07',end:'2027-06-07'})).results,[]);
console.log('PASS event dates, tickets, expiry, duplicate weekdays, multiple seasons, country and radius');

const {marketRange,marketStatus}=window.NearbyReviewed;
const listing={provider:'geoapify_markets',country:'DK',name:'Højbro Plads Julemarked',
  source:'https://www.openstreetmap.org/node/8124949022',validUntil:day};
const range=marketRange(listing);
assert.deepEqual(range,['2026-11-13','2026-12-20']);
assert.equal(marketRange({...listing,source:'https://www.openstreetmap.org/node/42'}),undefined);
assert.equal(marketStatus(listing,day,day),'unknown');
assert.equal(marketStatus({range},'2026-11-12','2026-11-13'),'inside');
assert.equal(marketStatus({range},'2026-12-21','2027-01-01'),'outside');
assert.equal(marketStatus({range},'2027-11-13','2027-12-20'),'outside');
assert.equal(marketStatus({range:['2026-02-29','2026-12-01']},day,day),'unknown');
