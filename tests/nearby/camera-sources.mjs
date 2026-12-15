import assert from 'node:assert/strict';
import {sources,endpoint,normalize} from '../../supabase/functions/nearby-supplement/providers.mjs';
const q={category:'webcams',country:'FI',lat:60.17,lon:24.94,radius:6000,today:'2026-12-15'};
assert.deepEqual(sources(q),['windy','digitraffic']);
assert.equal(endpoint('digitraffic',q).href,'https://tie.digitraffic.fi/api/weathercam/v1/stations');
const station={type:'Feature',geometry:{type:'Point',coordinates:[24.94,60.17,0]},
 properties:{id:'C01503',name:'Prófstöð',presets:[{id:'C0150301',inCollection:true}]}};
const features=[...Array(105).fill({...station,geometry:{type:'Point',coordinates:[25,65]}}),station,station];
const load=payload=>normalize('digitraffic',payload,q);
const result=await load({type:'FeatureCollection',features});
assert.equal(result.items.length,1);
assert.equal(result.items[0].still,'https://weathercam.digitraffic.fi/C0150301.jpg');
assert.equal(result.items[0].source,'https://tie.digitraffic.fi/api/weathercam/v1/stations/C01503');
assert.equal((await load({features:[]})).status,'empty');
assert.equal((await load({})).status,'invalid_response');
console.log('PASS: Finnish locations, duplicates, empty and invalid responses');
