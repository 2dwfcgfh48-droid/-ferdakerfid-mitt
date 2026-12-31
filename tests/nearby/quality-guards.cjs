// Isolate production selectors without live API requests or a trip store.
const fs=require('node:fs'), assert=require('node:assert/strict');
const read=file=>fs.readFileSync(__dirname+'/../../nearby-'+file+'.js','utf8');
function part(file,first,last){
 const source=read(file),a=source.indexOf(first),b=source.indexOf(last,a+1);
 assert(a>=0&&b>a);
 return source.slice(a,b);
}
const {matches,destinationKind,get,cache,extractJourney}=new Function(
 part('culture','const selectionVersion','const CONFIG')+
 part('culture','const qid=', 'const distinctLinks')+
 part('culture','const coords=', 'function articleText')+
 part('culture','function cache(', 'async function read(')+
 part('culture','function matches(entity','async function page(')+
 part('culture','function extractJourney','async function journey(')+
 'return {matches,destinationKind,get,cache,extractJourney}')();
const claim=value=>[{rank:'normal',mainsnak:{snaktype:'value',datavalue:{value}}}];
const stop={latitude:28.12,longitude:-16.72,wikidata:'Q353618'};
const item={id:stop.wikidata,labels:{en:{value:'Adeje'}},claims:{P625:claim({...stop,globe:'http://www.wikidata.org/entity/Q2'})}};
for(const [type,kind] of Object.entries({Q2074737:'municipality',Q1161185:'island',Q515:'town',Q123705:'district',Q79007:null,Q41176:null,Q33506:null})){
 item.claims.P31=claim({id:type});
 assert.equal(destinationKind(item),kind);
 assert.equal(matches(item,stop,'Adeje'),!!kind);
 assert(!matches(item,{...stop,wikidata:'Q40846'},'Adeje'));
 assert(!matches(item,{...stop,latitude:30},'Adeje'));
}
const map=new Map([['x',{version:1,until:Date.now()+3600000,value:'wrong'}]]);
assert.equal(get(map,'x'),undefined);
cache(map,'x','valid');
assert.equal(get(map,'x'),'valid');
assert.throws(()=>extractJourney({properties:{wikibase_item:'Q40846'},text:'',revid:1},stop.wikidata),/identity/);
const checked=new Function('api','metadata',
 'const thumbnailWidth=960;'+part('photos','const qid=','const https=')+
 part('photos','async function checkedPhoto','async function resolvePlace')+'return checkedPhoto');
(async()=>{
 const photo={pageid:1};
 const check=id=>checked(async()=>({entities:{M1:{id:'M1',type:'mediainfo',claims:{P180:claim({id})}}}}),()=>photo);
 assert.equal(await check(stop.wikidata)('Calle_de_Adeje.jpg',{...stop,overview:true},false),null);
 assert.equal(await check('Q40846')('Dish.jpg',stop,true),null);
 assert.equal(await check(null)('Dish.jpg',stop,true),null);
 assert.equal(await check(stop.wikidata)('Adeje.jpg',{...stop,overview:true},false),photo);
 console.log('Scope, namesakes, version, guide identity and depiction checks passed');
})();

const guideTopic=new Function(part('culture','const CONFIG=', 'const LANDMARK_SECTION')+
 part('culture','function guideTopic(', 'function journeyText(')+'return guideTopic')();
for(const [section,name,text,expected] of [
 ['Eat','','Typical dishes include fish soup.','Dæmigerðir réttir'],
 ['Drink','','Try traditional drinks with a meal.','Dæmigerðir drykkir'],
 ['Eat','','Food customs vary between regions.','Matarhefðir'],
 ['Eat','Bakery','Our local dishes include bread.','Veitingastaðir og verslanir'],
 ['Eat','','Restaurants serve food throughout the day.','Ferðafróðleikur']
])assert.equal(guideTopic('food',{section,name,text,sub:''}),expected);
console.log('Food and drink topics, customs, venue and overview OK');
