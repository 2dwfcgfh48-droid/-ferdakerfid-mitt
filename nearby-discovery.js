/* HUG-03/04: isolated, temporary discovery state; never writes trip or booking data. */
(function(){'use strict';
const categories=[['sights','🏛️','Áhugaverðir staðir'],['events','🎭','Viðburðir og markaðir'],['food','🍷','Matur og drykkur'],['outdoors','🚴','Afþreying og útivist'],['webcams','📷','Vefmyndavélar'],['practical','🧰','Hagnýtt nálægt mér']];
const active=new Set(['sights','food','practical']);
const filters={sights:[['all','Allt'],['historic','Sögustaðir'],['museums','Söfn'],['churches','Kirkjur']],food:[['all','Allt'],['restaurants','Veitingastaðir'],['wine','Vínbarir'],['cafes','Kaffihús']],practical:[['all','Allt'],['pharmacy','💊 Apótek'],['medical','🏥 Læknisþjónusta'],['dentist','🦷 Tannlæknar'],['atm','🏧 Hraðbankar'],['groceries','🛒 Matvöruverslanir'],['toilets','🚻 Almenningssalerni'],['hairdresser','💇 Hárgreiðsla'],['luggage','🧳 Farangursgeymsla',true],['water','🚰 Drykkjarvatn'],['charging','🔌 Hleðslustöðvar'],['bikerepair','🛠️ Hjólaviðgerðir',true]]};
const reviewedKinds={event:'Viðburður',market:'Markaður',walking:'Gönguleið',
 bicycle_rental:'Hjólaleiga',boat_rental:'Bátaleiga',nature_reserve:'Friðlýst náttúrusvæði',
 walking_trail:'Skráð gönguleið',bicycle_trail:'Skráð hjólaleið',
 webcam:'Vefmyndavél',sight:'Áhugaverður staður',food:'Matur og drykkur',practical:'Hagnýt þjónusta'};
const listingDetails={restaurant:'Veitingastaður',cafe:'Kaffihús',bar:'Bar',pub:'Krá',fast_food:'Skyndibitastaður',
 pharmacy:'Apótek',supermarket:'Matvöruverslun',atm:'Hraðbanki',toilet:'Almenningssalerni',drinking_water:'Drykkjarvatn'};
const marketWeekdays=['mánudaga','þriðjudaga','miðvikudaga','fimmtudaga','föstudaga','laugardaga','sunnudaga'];
const cuisineOptions=[['indian','Indverskur'],['nepalese','Nepalskur'],['japanese','Japanskur'],['sushi','Sushi'],['mexican','Mexíkóskur'],['lebanese','Líbanskur'],['moroccan','Marokkóskur'],['italian','Ítalskur'],['steak_house','Steikhús'],['regional','Staðbundinn matur']];
const hasCategory=(p,key)=>(Array.isArray(p.categories)?p.categories:[]).some(c=>typeof c==='string'&&(c===key||c.startsWith(key+'.')));
const safe=v=>{try{const u=new URL(v);return u.protocol==='https:'&&!u.username&&!u.password?u.href:null}catch{return null}};
const point=s=>s&&typeof s.latitude==='number'&&typeof s.longitude==='number'&&Number.isFinite(s.latitude)&&Number.isFinite(s.longitude)&&Math.abs(s.latitude)<=90&&Math.abs(s.longitude)<=180?[s.longitude,s.latitude]:null;
function distanceMeters(center,target){
 const radians=Math.PI/180;
 const dLat=(target[1]-center[1])*radians,dLon=(target[0]-center[0])*radians;
 const a=Math.sin(dLat/2)**2+Math.cos(center[1]*radians)*Math.cos(target[1]*radians)*Math.sin(dLon/2)**2;
 return 12742000*Math.asin(Math.sqrt(Math.min(1,a)));
}
const node=(tag,text,cls)=>{const el=document.createElement(tag);if(text!=null)el.textContent=text;if(cls)el.className=cls;return el};
// Only app-generated dates and saved schedules. Never rewrite stored keys, input values or article prose.
function dateLine(text,cls){
 const line=node('p',null,cls);
 const pattern=/\b(?:(\d{4})-(\d{2})-(\d{2})|(\d{2})[.-](\d{2})[.-](\d{4}))\b/g;
 let start=0;
 for(const m of text.matchAll(pattern)){
  const year=m[1]||m[6],month=m[2]||m[5],day=m[3]||m[4];
  const iso=year+'-'+month+'-'+day;
  const date=new Date(iso);
  if(!Number.isFinite(date.getTime())||!date.toISOString().startsWith(iso))continue;
  const time=node('time',day+'-'+month+'-'+year,'date-nowrap');
  time.dateTime=iso;
  line.append(text.slice(start,m.index),time);
  start=m.index+m[0].length;
 }
 line.append(text.slice(start));
 return line;
}
function cameraLink(text,url){
 const a=document.createElement('a');a.textContent=text;a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;
}
// Image embeds supplied by Share → Embed on these specific camera pages.
const skylinePreviews=new Map([
 ['https://www.skylinewebcams.com/en/webcam/espana/canarias/santa-cruz-de-tenerife/playa-los-cristianos.html',['340','【LIVE】 Webcam Tenerife - Playa de Los Cristianos | SkylineWebcams']],
 ['https://www.skylinewebcams.com/en/webcam/espana/canarias/santa-cruz-de-tenerife/playa-de-fanabe.html',['383','【LIVE】 Webcam Tenerife - Playa de Fañabé | SkylineWebcams']],
 ['https://www.skylinewebcams.com/en/webcam/italia/friuli-venezia-giulia/trieste/piazza-unita-italia.html',['422',"【LIVE】 Webcam Trieste - Piazza Unità d'Italia | SkylineWebcams"]]
]);
const cameraProviders={
 windy:['Windy'],
 tfl:['TfL'],
 usgs:['USGS','https://www.usgs.gov/volcanoes/kilauea/v2cam-kilauea-volcano-hawaii-east-halemaumau-crater'],
 digitraffic:['Fintraffic / Digitraffic'],
 skyline:['SkylineWebcams','https://www.skylinewebcams.com/en/terms-of-use.html'],
 feratel:['feratel'],
 livecamcroatia:['LiveCamCroatia','https://www.livecamcroatia.com/en/page/terms-of-use-the-legal-stuff']
};
// Keep each entry with its owner so removed, filtered or replaced cards leave no credits.
function sourceInfo(label,populate){
 const entry=node('template');
 entry.dataset.credit=label;
 populate(entry.content);
 return entry;
}
function sourcesPanel(){
 const panel=node('div',null,'nearby-photo-sources nearby-shared-credits');
 const toggle=node('button',null,'nearby-camera-info');
 const icon=node('span','ⓘ');icon.setAttribute('aria-hidden','true');
 toggle.type='button';toggle.append(icon);
 toggle.setAttribute('aria-label','Heimildir og leyfi');
 toggle.setAttribute('aria-haspopup','dialog');
 panel.append(toggle);panel.hidden=true;
 return panel;
}
function observeSources(panel,roots,data,photos){
 const toggle=panel.firstElementChild;
 const dialog=node('dialog',null,'nearby-source-dialog');
 dialog.setAttribute('aria-label','Heimildir niðurstaðna');
 const close=node('button','Loka heimildum','btn small');close.type='button';
 const header=node('div',null,'nearby-source-header');
 header.append(node('strong','Heimildir og leyfi'),close);
 const entries=node('div'),heading=node('h4','Myndheimildir');
 dialog.append(header,data,entries,heading,photos);panel.append(dialog);
 function refresh(){
  const selector='template[data-credit],a[data-source-label],.nearby-culture-source,.nearby-food-history-sources';
  const owners=new Map();
  const activeRoots=roots.filter(root=>!root.closest('.nearby-culture:not([open])'));
  for(const root of activeRoots)for(const item of root.querySelectorAll(selector)){
   if(panel.contains(item))continue;
   const card=item.closest('[data-credit-name],article,.nearby-culture-section')||root;
   if(!owners.has(card))owners.set(card,[]);
   owners.get(card).push(item);
  }
  for(const item of Array.from(photos.children))if(item.ownerCard&&!item.ownerCard.isConnected)item.remove();
  heading.hidden=!photos.childElementCount;
  panel.hidden=!owners.size&&!data.childElementCount&&heading.hidden;
  if(panel.hidden&&dialog.open)dialog.close();
  if(!dialog.open)return;
  const active=document.activeElement;
  const focusedLink=entries.contains(active)&&active.href;
  const fragment=document.createDocumentFragment();
  const seen=new Set();
  for(const [card,items] of owners){
   const section=node('section');
   const name=card.dataset.creditName||card.querySelector('h5,h4,summary strong,summary')?.textContent||'Ferðafróðleikur';
   section.append(node('h4',[name,card.dataset.facility].filter(Boolean).join(' · ')));
   for(const item of items){
    // Description and history may cite exactly the same revision and licence.
    const voyage=item.dataset.credit?.startsWith('Wikivoyage');
    const key=JSON.stringify([voyage?'Wikivoyage':name,card.dataset.facility,item.outerHTML]);
    if(seen.has(key))continue;
    seen.add(key);
    if(item.matches('template')){
     const block=node('div',null,'nearby-source-entry');
     block.append(node('strong',item.dataset.credit),item.content.cloneNode(true));
     if(voyage){
      const titles=new Set(Array.from(owners).filter(([,credits])=>credits.some(t=>t.outerHTML===item.outerHTML))
       .map(([owner])=>owner.dataset.creditName).filter(t=>t&&t!==name));
      if(titles.size)block.append(node('p',Array.from(titles).join(' · '),'notice'));
     }
     section.append(block);
    }else if(item.matches('a[data-source-label]')){
     const a=cameraLink(item.dataset.sourceLabel+' ↗',item.href);
     const line=node('p');line.append(a);section.append(line);
    }else{
     section.append(item.cloneNode(true));
    }
   }
   if(section.childElementCount>1)fragment.append(section);
  }
  entries.replaceChildren(fragment);
  if(focusedLink)(Array.from(entries.querySelectorAll('a')).find(a=>a.href===focusedLink)||close).focus({preventScroll:true});
 }
 refresh();
 const observer=new MutationObserver(records=>{
  // Rebuild from current owners, including delayed credits, without observing dialog clones.
  if(records.some(({target})=>!entries.contains(target)))refresh();
 });
 for(const root of roots){
  observer.observe(root,{subtree:true,childList:true,attributes:true,attributeFilter:['hidden']});
  root.closest('.nearby-culture')?.addEventListener('toggle',refresh);
 }
 for(const root of [photos,data])observer.observe(root,{childList:true});
 toggle.onclick=()=>{dialog.showModal();refresh();close.focus({preventScroll:true});dialog.scrollTop=0};
 close.onclick=()=>dialog.close();
 dialog.onclose=()=>{if(dialog.open)return;entries.replaceChildren();if(!panel.hidden&&toggle.isConnected)toggle.focus({preventScroll:true})};
 return ()=>{if(dialog.open)dialog.close();photos.replaceChildren();refresh()};
}
const facilityTypes=new Map([
 ['BAR','Bar'],['RESTAURANTE','Veitingastaður'],['BAR-CAFETERIA','Bar og kaffihús'],['CAFETERIA','Kaffihús'],
 ['Área de descanso','Áningarstaður'],['supermercados','Matvöruverslun'],['frutas verduras','Ávextir og grænmeti'],
 ['panaderia pasteleria','Bakarí'],['comidas preparadas','Tilbúinn matur'],['vinoteca','Vínbúð'],
 ['Oficina de información turística','Ferðamannaupplýsingar'],
 ['Zona de aparcamiento','Bílastæði'],['Área recreativa','Útivistarsvæði'],
 ['Zona de acampada (casetas)','Tjaldsvæði'],['Zona de acampada (caravanas)','Hjólhýsasvæði']
]);
function registryFacts(facts){
 const parts=facts.split(' · ');
 return [facilityType(facts),...parts.filter(x=>/^(Sæti (inni|á verönd) [0-9]+|Markaðssvæði|Markaður)$/.test(x))].filter(Boolean).join(' · ');
}
function facilityType(facts){return facilityTypes.get(facts.split(' · ')[0])}
// One local extract for search and saved cards. Never send the user's location.
let tenerifeIndex;
function registryKey(value){
 return String(value||'').normalize('NFC').trim().toLocaleLowerCase('es').replace(/\s+/g,' ');
}
function streetKey(value){
 return registryKey(value).replace(/^c\s*\/\s*/, 'calle ').replace(/^avda\.\s*/, 'avenida ').replace(/,\s*(?=\d{1,4}[a-z]?(?:,|$))/g,' ');
}
function registryIndex(){
 if(!tenerifeIndex)tenerifeIndex=fetch('./nearby-tenerife.json?v=5',{cache:'no-cache',signal:AbortSignal.timeout(8000)}).then(async response=>{
  if(!response.ok)throw Error('registry');
  const {sources,rows}=await response.json(),names=new Map();
  if(!Array.isArray(rows)||!Array.isArray(sources)||![3,4].includes(sources.length)||
     (sources.length===4&&sources[3].slug!=='oficinas-de-informacion-turistica-de-tenerife')||
     sources.some(s=>!s.author||!/^[-a-z0-9]+$/.test(s.slug)||!/^\d{4}-\d{2}-\d{2}$/.test(s.date)))throw Error('registry');
  const points=[];
  for(const row of rows){
   const [source,name,x,y,facts,categories]=row;
   if(typeof name!=='string'||!name.trim()||typeof facts!=='string'||!facts)continue;
   if(source!==0){
    if((!Number.isInteger(source)||source<1||source>=sources.length)||!Number.isFinite(x)||!Number.isFinite(y)||
       x<=-17||x>=-16||y<=27.9||y>=28.7||!Array.isArray(categories))continue;
    points.push(row);
   }
   const key=registryKey(name);
   if(!names.has(key))names.set(key,[]);
   names.get(key).push(row);
  }
  return {sources,names,points};
 }).catch(()=>{tenerifeIndex=null;return null});
 return tenerifeIndex;
}
function registryMatch(row,category,p){
 const [source,,x,y,,categories]=row;
 if(source!==0)return categories.includes(category)&&distanceMeters(point(p),[x,y])<=20;
 if(category!=='food')return false;
 // Saved food descriptions contain the original address. Never match a street without its number and postcode.
 const address=streetKey(p.address||p.description);
 const [street,...rest]=address.split(/\s*,\s*/);
 return street===streetKey(x)&&rest.some(part=>part.split(' ')[0]===y);
}
function registryRows(index,category,p){
 if(!point(p)||p.subject||(p.country&&String(p.country).toUpperCase()!=='ES')||
    (category==='events'&&p.kind!=='market'))return [];
 const rows=index.names.get(registryKey(p.name))||[];
 const matches=rows.filter(row=>registryMatch(row,category,p));
 // Different facilities at precisely the same named site share one card.
 if(p.provider==='tenerife')return matches.filter(row=>row[2]===p.longitude&&row[3]===p.latitude);
 if(!matches.length||(!matches[0][0]&&matches.length>1))return [];
 return new Set(matches.map(registryId)).size===1?matches:[];
}
function registryId([source,name,x,y]){
 return 'tenerife:'+JSON.stringify([source,registryKey(name),x,y]);
}
// Old snapshots predate the explicit area flag and may contain referenceOnly:false.
function isMarketArea(p){
 return p.kind==='market'&&(p.marketArea===true||p.referenceOnly===true||
  p.marketClass==='Markaðssvæði'||p.marketNote?.facts?.startsWith?.('Markaðssvæði · '));
}
function registryCandidates(index,key,center,options){
 const places=new Map();
 for(const row of index.points){
  const [source,name,longitude,latitude,facts,categories]=row;
  if(!categories.includes(key))continue;
  // A grocery store or wine shop is not a restaurant or a wine bar.
  if(key==='food'&&!['panaderia pasteleria','comidas preparadas','vinoteca'].includes(facts))continue;
  if(options.subtype==='groceries'&&source!==1)continue;
  const distance=distanceMeters(center,[longitude,latitude]);
  if(distance>options.radiusKm*1000)continue;
  const id=registryId(row);
  if(places.has(id))continue;
  places.set(id,{id,name,latitude,longitude,country:'ES',provider:'tenerife',
   ...(key==='events'?{marketArea:row[6]==='area',marketClass:facts.split(' · ')[0],marketNote:{facts,date:index.sources[source].date,credit:'Cabildo de Tenerife · CC BY'}}:{}),
   facility:facilityType(facts),kind:key==='events'?'market':key, distance_m:Math.round(distance),
   source:'https://datos.tenerife.es/es/datos/conjuntos-de-datos/'+index.sources[source].slug});
 }
 return [...places.values()].sort((a,b)=>a.distance_m-b.distance_m||a.id.localeCompare(b.id));
}
function registryArea(key,[lon,lat],country,options){
 return key!=='webcams'&&(!country||country==='ES')&&lon>=-17.21&&lon<=-15.79&&lat>=27.71&&lat<=28.89&&
   !(key==='food'&&options.cuisines.length)&&
   (options.subtype==='all'||(key==='events'&&options.subtype==='market')||
    (key==='practical'&&options.subtype==='groceries'));
}
function registryNote(parent,category,p){
 const location=point(p);
 if(!location||location[0]<=-17||location[0]>=-16||location[1]<=27.9||location[1]>=28.7||
    (p.country&&String(p.country).toUpperCase()!=='ES')||category==='webcams'||p.subject||
    (category==='events'&&p.kind!=='market'))return;
 const slot=node('div');
 // Saved registry places retain their source even if the local extract is unavailable or changes.
 if(p.provider==='tenerife'&&safe(p.source)?.startsWith('https://datos.tenerife.es/es/datos/conjuntos-de-datos/')){
  const link=node('a','Cabildo de Tenerife ↗','btn small');
  link.href=p.source;link.rel='noopener noreferrer';link.target='_blank';
  slot.append(sourceInfo('Cabildo de Tenerife',fragment=>{
   fragment.append(link,' · ',cameraLink('CC BY','https://www.opendefinition.org/licenses/cc-by'));
  }));
  if(p.marketNote?.facts)slot.append(dateLine([p.marketNote.date,registryFacts(p.marketNote.facts)].join(' · '),'notice'));
 }
 parent.append(slot);
 registryIndex().then(index=>{
  if(!index)return;
  const matches=registryRows(index,category,p);
  if(!matches.length)return;
  const source=index.sources[matches[0][0]];
  const facts=[...new Set(matches.flatMap(row=>row[4].split(' · ')))].join(' · ');
  const card=slot.closest('article');
  const type=facilityType(facts);
  if(type&&card&&!card.dataset.facility){
   card.dataset.facility=type;
   card.querySelector('summary')?.append(node('span',' · '+type,'notice'));
  }
  const line=dateLine((Date.now()-Date.parse(source.date)>90*86400000?'Eldri gögn · '+source.date+' · ':'')+[...new Set(matches.map(r=>registryFacts(r[4])).filter(Boolean))].join(' · '),'notice nearby-registry-facts');
  line.append(sourceInfo('Um skrá Cabildo de Tenerife',dialog=>{
   dialog.append(dateLine(source.author+' · Cabildo de Tenerife · '+source.date+'. Útdráttur og þýðing reita. Skráning staðfestir ekki núverandi opnun.'));
   for(const [label,url] of [['Gagnasafn','https://datos.tenerife.es/es/datos/conjuntos-de-datos/'+source.slug],
     ['CC BY','https://www.opendefinition.org/licenses/cc-by'],['Skilmálar','https://datos.tenerife.es/es/terminos-de-uso']]){
    const link=node('a',label,'btn small');link.href=url;link.target='_blank';link.rel='noopener noreferrer';dialog.append(link);
   }
  }));
  slot.replaceChildren(line);
 }).catch(()=>{});
}
function cameraInfo(provider){
 const [name,url]=cameraProviders[provider];
 return sourceInfo('Um heimild · '+name,dialog=>{
  const note=document.createElement('p');
  note.textContent=provider==='usgs'?'Myndir frá Hawaiian Volcano Observatory (USGS). Public Domain.':'Yfirfarin myndavélasíða fyrir þetta svæði.';
  dialog.append(note);if(provider!=='usgs')dialog.append(cameraLink('Notkunarskilmálar',url));
 });
}
function windyCredit(){
 const line=document.createElement('div');line.className='nearby-provider-credit nearby-windy-credit';
 line.append('Webcams provided by ',cameraLink('windy.com','https://www.windy.com/'),' — ',cameraLink('add a webcam','https://www.windy.com/webcams/add'));
 return line;
}
function tflCredit(){
 const line=document.createElement('div');line.className='nearby-provider-credit';
 line.append(cameraLink('Powered by TfL Open Data','https://tfl.gov.uk/corporate/terms-and-conditions/transport-data-service'),' · Contains OS data © Crown copyright and database rights 2016 and Geomni UK Map data © and database rights [2019].');
 return line;
}
function fintrafficCredit(source){
 const line=document.createElement('div');line.className='nearby-provider-credit';
 line.append(cameraLink('Fintraffic / Digitraffic',safe(source)||'https://www.digitraffic.fi/'),' · ',cameraLink('CC BY 4.0','https://creativecommons.org/licenses/by/4.0/'));
 return line;
}
// Keep the provider URL as the stored identity, including on older saved cards.
// The public web viewer may ignore filters. Only the shared notice links to it.
const brusselsData='https://opendata.brussels.be/explore/assets/marches-alimentaires-region-bruxelloise/view/';
const ccBy='https://creativecommons.org/licenses/by/4.0/';
const openLicence='https://www.data.gouv.fr/pages/legal/licences/etalab-2-0';
const parisData='https://opendata.paris.fr/explore/dataset/que-faire-a-paris-/';
function brusselsMarket(p){
 const href=safe(p.source);
 const host=href&&new URL(href).hostname;
 return p.provider==='brussels_markets'||['marches.bruxelles.be','markten.brussel.be'].includes(host)||
     (host==='opendata.brussels.be'&&href.includes('/marches-alimentaires-region-bruxelloise/'));
}
// Same public catalogue as nearby-supplement. Never send a user's selection,
// saved data, coordinates or trip to the publisher.
const brusselsRecords='https://opendata.brussels.be/api/explore/v2.1/catalog/datasets/marches-alimentaires-region-bruxelloise/records?limit=100';
let marketRequest,marketExpiry=0;
function marketCatalogue(){
 if(marketRequest&&Date.now()<marketExpiry)return marketRequest;
 marketExpiry=Date.now()+60000;
 marketRequest=(async()=>{
  const abort=new AbortController(),timer=setTimeout(()=>abort.abort(),8000);
  try{
   const response=await fetch(brusselsRecords,{credentials:'omit',referrerPolicy:'no-referrer',
    redirect:'error',signal:abort.signal});
   if(!response.ok)throw Error('market catalogue unavailable');
   const data=await response.json();
   if(!Array.isArray(data.results)||data.results.length!==data.total_count||data.total_count>100)
    throw Error('incomplete market catalogue');
   marketExpiry=Date.now()+600000;
   return data.results;
  }finally{clearTimeout(timer)}
 })();
 return marketRequest;
}
function selectedMarket(rows,p){
 const name=value=>typeof value==='string'?value.normalize('NFC').trim():'';
 if(!point(p)||!name(p.name))return null;
 const matches=rows.filter(row=>{
  const coordinates=row?.coordonnees_geographiques;
  return row?.type_infrastructure_fr==='Marché alimentaire'&&
   name(row.name_fr||row.name_nl)===name(p.name)&&
   coordinates?.lon===p.longitude&&coordinates?.lat===p.latitude;
 });
 return matches.length===1?matches[0]:null;
}
// Reviewed landing pages. Never identify a market by its (often shared) name alone.
const marketPages=[
 ...[['11032795817',28.04791,-16.71114],['11032773447',28.04737,-16.71063],['11032779272',28.09174,-16.73630]]
  .map(([id,lat,lon])=>({osm:'node/'+id,country:'ES',name:'MagicBelt',lat,lon,type:'Söluaðili á markaði',
   text:'OpenStreetMap skráir MagicBelt sem söluaðila á markaði. Skráðir tímar eiga við söluaðilann.'})),
 {osm:'way/51185358',country:'ES',name:'Marketplace',lat:28.04756,lon:-16.71082,type:'Markaður',
  text:'Samkvæmt lýsingu í OpenStreetMap er markaðurinn einkum ætlaður ferðafólki og þar er helst seldur fatnaður.'},
 {osm:'way/398695641',country:'ES',name:'Fresh Fish Market',lat:28.00787,lon:-16.65824,type:'Fiskmarkaður',
  text:'OpenStreetMap staðsetur fiskmarkaðinn við Rambla Dionisio González 31. Heitið er skráð á ensku.'},
 {osm:'way/170783972',country:'ES',name:'Agromercado Adeje',lat:28.12772,lon:-16.73870,type:'Bændamarkaður',
  url:'https://www.adeje.es/agromercado/el-agromercado-de-adeje/223-agromercado',lang:'es',
  text:'Á Las Torres í Adeje selja framleiðendur landbúnaðarafurðir og handverk.',
  schedule:'Sveitarfélagið tilgreinir laugardaga og sunnudaga kl. 08:00–13:30. Miðvikudagar óstaðfestir.'},
 {osm:'node/7057694897',country:'ES',name:'Mercado del Agricultor de San Miguel de Abona',lat:28.04948,lon:-16.61776,type:'Bændamarkaður',
  url:'https://www.sanmigueldeabona.es/areas-municipales-y-concejalias/',lang:'es',
  text:'Bændamarkaðurinn er í Las Chafiras við Avenida Modesto Hernández González 42.',
  schedule:'Samkvæmt sveitarfélaginu á miðvikudögum kl. 14:30–19:30 og um helgar kl. 08:00–14:00.'},
 {osm:'node/865021896',country:'ES',name:'Mercadillo de Fañabé',lat:28.09155,lon:-16.73624,type:'Götumarkaður',
  url:'https://www.mercadillosemanal.com/en.tenerife/mercadillo-de-costa-adeje',lang:'es',
  text:'Markaðurinn við Avenida de Bruselas í Fañabé er einnig þekktur sem Mercadillo de Costa Adeje.',
  schedule:'Fimmtudaga og laugardaga frá kl. 09:00. Heimildir greinir á um lokunartíma.'},
 {osm:'node/12986658170',country:'ES',name:'Los Cristianos Market',lat:28.04801,lon:-16.71095,type:'Götumarkaður',
  url:'https://mercadillos.org/en/los-cristianos/los-cristianos-market',lang:'en',
  text:'Á Avenida Juan Carlos I í Los Cristianos er vikulegur markaður með blönduðu vöruúrvali.',
  schedule:'Venjulega þriðjudaga og sunnudaga kl. 09:00–14:00.'},
 ...[['97833535','Nuovo Mercato Esquilino',41.89575,12.50620],['97833537','Mercato Esquilino',41.89544,12.50674]]
  .map(([id,name,lat,lon])=>({osm:'way/'+id,country:'IT',name,lat,lon,type:'Hverfismarkaður',lang:'it',
   url:'https://turismoroma.it/it/page/mercati-rionali',
   text:'Við Via Principe Amedeo 184 er fjölþjóðlegur markaður með meðal annars kryddi, hrísgrjónum og grænmeti.'})),
 ...[['124873519',41.88576,12.51730],['124873522',41.88466,12.51721]]
  .map(([id,lat,lon])=>({osm:'way/'+id,country:'IT',name:'Mercato di Via Orvieto',lat,lon,type:'Götumarkaður',lang:'it',
   url:'https://www.mercatidiroma.com/mercati-d-abbigliamento/17-mercato-tuscolano-1',
   text:'Básar Tuscolano I liggja eftir Via Orvieto. Þar er meðal annars verslað með fisk, brauð og smávöru.'})),
 {osm:'way/172777159',country:'IT',name:'Mercato Nomentano',lat:41.91125,lon:12.50156,type:'Markaðshöll',lang:'it',
  url:'https://www.turismoroma.it/it/luoghi/mercato-rionale-nomentano-di-piazza-alessandria',
  text:'Elena Luzzato hannaði markaðshöllina við Piazza Alessandria. Háir gluggar hleypa dagsbirtu inn í salinn.'},
 {osm:'node/4573901189',country:'IT',name:'Mercato di Campagna Amica Circo Massimo',lat:41.88882,lon:12.48322,type:'Bændamarkaður',lang:'it',
  url:'https://mercatocircomassimo.campagnamica.it/info/',
  text:'Á markaðnum við Circo Massimo selja framleiðendur afurðir sínar beint til gesta.',
  schedule:'Venjulega laugardaga og sunnudaga kl. 08:00–15:00.'},
 {name:'Højbro Plads Julemarked',lat:55.6783959,lon:12.5798866,type:'Jólamarkaður',
  url:'https://kbhjulemarked.dk/',lang:'da',
  text:'Á jólamarkaðnum á Højbro Plads árið 2026 voru sölubásar og talandi ævintýratré fyrir börn.'},
 {name:'Torvehallerne',lat:55.68387910605614,lon:12.569566233583721,type:'Markaðshöll',lang:'en',
  url:'https://www.visitcopenhagen.com/copenhagen/planning/torvehallerne-gdk545401',
  text:'Í markaðshöllinni fást ferskt grænmeti, sælkeravörur og eldhúsáhöld. Litlir veitingastaðir bjóða rétti frá ýmsum löndum.'},
 {name:'Vanha Kauppahalli',lat:60.166161462627265,lon:24.95278094000873,type:'Markaðshöll',lang:'fi',
  url:'https://www.myhelsinki.fi/fi/places/vanha-kauppahalli/',
  text:'Matarmarkaður innandyra með ostum, fiski, skelfiski, kjöti, ávöxtum, kryddi og kaffi.'},
 {name:'Hakaniemen kauppahalli',lat:60.18004645473915,lon:24.95137608416306,type:'Markaðshöll',lang:'en',
  url:'https://www.myhelsinki.fi/places/hakaniemi-market-hall/?lng=en-GB',
  text:'Á tveimur hæðum fást meðal annars matvörur, blóm, skartgripir og vefnaðarvara. Kaffihús og veitingastaðir bjóða bakkelsi og hádegisverð.'},
 {name:'Marché Gourmet',lat:50.84126727427724,lon:4.354730595988883,type:'Sælkeramarkaður',
  url:'https://belgianmarkt.be/fr/bruxelles/marche-gourmet-sablon',
  text:'Sælkeramarkaður með smökkun. Þar fást ávextir, grænmeti, mjólkurvörur, brauð og sjávarfang.'},
 {name:'Marché du vendredi',lat:50.8640789612817,lon:4.295192082025738,type:'Matvælamarkaður',
  url:'https://belgianmarkt.be/fr/berchem-sainte-agathe/marche-vendredi-berchem-sainte-agathe',
  text:'Matvælamarkaður. Nánari lýsing á vöruúrvali fannst ekki.',
  warning:'Tími samkvæmt borgarskrá. Heimildum ber ekki saman um lokunartíma.'},
 {name:'Marché du vendredi',lat:50.86446263187711,lon:4.41720061086118,type:'Matvælamarkaður',
  url:'https://evere.brussels/fr/que-faire/marches/marche-du-vendredi',
  text:'Matvælamarkaður með grænmeti, lífrænum vörum og handunnum matvælum.'},
 {name:'Marché Bastille',lat:48.855255,lon:2.37008,type:'Matvælamarkaður',
  url:'https://www.paris.fr/lieux/marche-bastille-5477',
  text:'Matvælamarkaður með ostum, kjöti, fiski, ávöxtum og grænmeti.',
  // Vöruúrval samkvæmt https://parisjetaime.com/shopping/marche-bastille-p2267
  hours:'Venjulega fimmtudaga kl. 07:00–13:30 og sunnudaga kl. 07:00–14:30 samkvæmt Parísarborg. Sjá frávik á síðu markaðarins.',
  days:'4,7'},
 {name:'Tuomaan Markkinat',lat:60.16954,lon:24.95246,type:'Jólamarkaður',
  url:'https://tuomaanmarkkinat.fi/en/info-3/',
  text:'Jólamarkaður utandyra með veitingum og handunnum gjöfum frá handverksfólki.',
  hours:'Sunnudaga til fimmtudaga kl. 11:00–19:00 og föstudaga og laugardaga kl. 11:00–20:00.',
  season:'2026-11-27,2026-12-22'},
 {name:'Marché du parvis (Jeudi)',lat:50.83052727792685,lon:4.3453046237276,type:'Matar- og blómamarkaður',
  url:'https://belgianmarkt.be/fr/saint-gilles/marche-parvis-saint-gilles',
  text:'Matar- og blómamarkaður með ferskvöru á virkum dögum.'},
 {name:'Marché Peter Benoit',lat:50.89605149807514,lon:4.387625816868962,type:'Matvælamarkaður',
  url:'https://belgianmarkt.be/fr/neder-over-heembeek/marche-peter-benoit',
  text:'Lítill hverfismarkaður með brauði, ávöxtum, grænmeti, býlisvörum og vefnaðarvöru.'},
 {name:'Marché Werrie',lat:50.86822616074028,lon:4.334985686171507,type:'Matvælamarkaður',
  url:'https://belgianmarkt.be/fr/jette/marche-werrie-jette',
  text:'Hverfismarkaður með matvæli. Nánari lýsing á vöruúrvali fannst ekki.'},
 {name:"Marché chaussée d'Anvers",lat:50.864076,lon:4.357409,type:'Götumarkaður',
  url:'https://belgianmarkt.be/fr/bruxelles/marche-chaussee-anvers',
  text:'Stór götumarkaður með ávöxtum, grænmeti, fiski, fatnaði og heimilisvörum.'},
 {name:'Marché chasseurs ardennais',lat:50.849146988212084,lon:4.390514499674936,type:'Matvælamarkaður',
  url:'https://belgianmarkt.be/fr/schaerbeek/marche-chasseurs-ardennais',
  text:'Matvælamarkaður þar sem fólk hittist gjarnan í fordrykk. Nánari lýsing á vöruúrvali fannst ekki.'}
];
// Only accept a definition of the verified subject, never a keyword in its name.
function marketType(p,page,source){
 if(p.provider==='paris_markets'&&p.marketClass)return p.marketClass;
 if(p.provider==='tenerife')return p.marketClass||'Bændamarkaður';
 if(page)return page.type;
 const classes={flea:'Flóamarkaður',farmers:'Bændamarkaður',food:'Matvælamarkaður',fish:'Fiskmarkaður',christmas:'Jólamarkaður'};
 if(p.provider==='geoapify_markets'&&Object.hasOwn(classes,p.marketClass))return classes[p.marketClass];
 // The supplement accepts only type_infrastructure_fr === 'Marché alimentaire'.
 if(p.provider==='brussels_markets')return 'Matvælamarkaður';
 // Only explicit compound names, never a product guessed from a place name.
 if(p.provider==='geoapify_markets'){
  const name=p.name.trim();
  for(const [pattern,label] of [
   [/^mercad(?:o|illo) del agricultor(?: |$)/iu,classes.farmers],
   [/^mercadillo y rastro(?: |$)/iu,classes.flea],
   [/^mercato rionale(?: |$)/iu,'Hverfismarkaður'],
   [/^loppemarked i .+/iu,classes.flea],
   [/^marché couvert .+/iu,'Markaðshöll'],
   [/^marché aux fleurs(?: |$)/iu,'Blómamarkaður'],
   [/^marché biologique(?: |$)/iu,'Lífrænn markaður'],
   [/^marché .+ - alimentaire$/iu,classes.food],
   [/^pokrita tržnica$/iu,'Yfirbyggður markaður'],
   [/(?:\bfish markets?|fiskmarkaður|fiskemarked|marché aux poissons)$/iu,classes.fish],
   [/(?:\bfarmers[’']? markets?|bændamarkaður|bauernmarkt)$/iu,classes.farmers],
   [/(?:\bflea markets?|loppemarked|flóamarkaður|flohmarkt|marché aux puces)$/iu,classes.flea],
   [/(?:\bchristmas market|julemarked|jólamarkaður|weihnachtsmarkt|marché de noël)$/iu,classes.christmas],
   [/(?:kauppahalli|markthalle|marché couvert)$/iu,'Markaðshöll']
  ])if(pattern.test(name))return label;
 }
 const lead=source?.intro[0]?.trim().toLowerCase()||'';
 const subject=[p.name,source?.title].find(name=>name&&
  [name,'the '+name].some(n=>lead.startsWith(n.toLowerCase()+' ')));
 if(!subject)return 'Markaður';
 const prefix=lead.startsWith(subject.toLowerCase()+' ')?subject:'the '+subject;
 const definition=lead.slice(prefix.length).match(/^ (?:is (?:an? |the )?|er )(?:(?:traditional|weekly|annual|outdoor|covered|public|indoor) )*([^.,;]+)/u)?.[1]||'';
 for(const [term,label] of [
  ['christmas market','Jólamarkaður'],['flea market','Flóamarkaður'],
  ['farmers market','Bændamarkaður'],["farmers' market",'Bændamarkaður'],
  ['fish market','Fiskmarkaður'],['flower market','Blómamarkaður'],
  ['food market','Matvælamarkaður'],['street market','Götumarkaður']
 ]){
  const phrase=definition.replaceAll('’',"'")+' ';
  if(phrase.startsWith(term+' ')||phrase.startsWith(label.toLowerCase()+' '))return label;
 }
 return 'Markaður';
}
function weeklySummary(hours){
 if(!Array.isArray(hours?.shifts)||!hours.shifts.length||hours.shifts.length>7)return '';
 const clock=t=>typeof t==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(t);
 const lines=[],seen=new Set();
 for(const shift of hours.shifts){
  if(!Array.isArray(shift?.weekdays)||!shift.weekdays.length||!clock(shift.from)||!clock(shift.to)||shift.from>=shift.to)return '';
  const days=shift.weekdays;
  for(const d of days){
   if(!Number.isInteger(d)||d<1||d>7||seen.has(d))return '';
   seen.add(d);
  }
  const label=days.length===7?'alla daga':days.length>2&&days.every((d,i)=>d===days[0]+i)?
   marketWeekdays[days[0]-1]+'–'+marketWeekdays[days.at(-1)-1]:days.map(d=>marketWeekdays[d-1]).join(', ');
  lines.push(label+' kl. '+shift.from+'–'+shift.to);
 }
 return 'Venjulega '+lines.join(' · ')+'.'+(hours.holidaysClosed===true?' Lokað á almennum frídögum.':'')+' (OpenStreetMap)';
}
function marketSummary(p){
 const page=marketPages.find(m=>m.name===p.name&&(m.osm?
  p.provider==='geoapify_markets'&&p.source==='https://www.openstreetmap.org/'+m.osm&&p.country===m.country&&
  Math.abs(m.lat-p.latitude)<0.0004&&Math.abs(m.lon-p.longitude)<0.0004:
  m.lat===p.latitude&&m.lon===p.longitude||
  (p.provider==='paris_markets'&&p.country==='FR'&&Math.abs(m.lat-p.latitude)<1e-6&&Math.abs(m.lon-p.longitude)<1e-6)));

 if(p.provider==='paris_markets'){
  const regular=p.schedule||'';
  return {page,regular,summary:[regular,p.address].filter(Boolean).join(' · ')};
 }
 const useHours=page?.hours&&((page.days&&page.days===p.marketDays?.join())||
  (page.season&&page.season===p.range?.join()));
 const weekdays=[...new Set(p.marketDays||[])].map(d=>marketWeekdays[d-1]);
 const weekly=p.provider==='geoapify_markets'&&!p.stale?weeklySummary(p.marketHours):'';
 if(p.citySchedule){
  const regular=[p.citySchedule,weekly&&'OpenStreetMap · '+weekly].filter(Boolean).join(' · ');
  const summary=[...new Set([regular,p.address,p.description].filter(Boolean).flatMap(v=>v.split(' · ')))].join(' · ');
  return {page,regular,summary};
 }
 const regular=page?.schedule||weekly||(useHours?page.hours:weekdays.length?
  'Venjuleg markaðsdagskrá: '+weekdays.join(', ')+'. Sjá frávik hjá markaðinum.':'');
 return {page,regular,summary:[regular,p.address].filter(Boolean).join(' · ')};
}
function offeringText(p){
 if(!Array.isArray(p.offerings))return '';
 const market=p.provider==='geoapify_markets'&&p.kind==='market';
 if(!market&&!(p.kind==='event'&&['paris_events','helsinki_events'].includes(p.provider)))return '';
 const labels=market?{fish:'fiskur',fruit:'ávextir',vegetables:'grænmeti',cheese:'ostar',
  flowers:'blóm',bread:'brauð',meat:'kjöt',honey:'hunang',eggs:'egg',milk:'mjólk',wine:'vín',coffee:'kaffi',tea:'te',
  seafood:'sjávarfang',spices:'krydd',nuts:'hnetur',mushrooms:'sveppir',herbs:'kryddjurtir',
  jam:'sulta',potatoes:'kartöflur',apples:'epli',berries:'ber',crafts:'handverk',clothes:'fatnaður',books:'bækur'}:
  {story:'sögustund',walk:'gönguferð',hockey:'íshokkí',art:'myndlist',literature:'bókmenntir',
   food:'matur',jazz:'djass',concert:'tónleikar',music:'tónlist',theatre:'leikhús',exhibition:'sýning',workshop:'vinnusmiðja',
   dance:'dans',film:'kvikmyndir',sport:'íþróttir',tour:'leiðsögn',talk:'fyrirlestur',show:'sviðslistir'};
 const words=[...new Set(p.offerings.filter(k=>Object.hasOwn(labels,k)).map(k=>labels[k]))];
 if(!words.length)return '';
 return (market?'Skráð vöruúrval samkvæmt OpenStreetMap: ':'Efni samkvæmt viðburðaskrá: ')+words.join(', ')+'.';
}
function marketSections(details,more,actions,p,culture){
 if(p.provider==='madrid')return;
 const {page,regular,summary}=marketSummary(p);
 const municipal=brusselsMarket(p);
 const label=node('span',marketType(p,page),'nearby-market-type');
 actions.marketType=type=>{if(label.textContent==='Markaður')label.textContent=type};
 const meta=details.querySelector('summary .notice');
 if(meta){
  if(meta.textContent)meta.prepend(' · ');
  meta.prepend(label);
 }
 const fallback=(regular&&p.provider==='geoapify_markets'?summary:p.description||summary)||'Opnunartími óstaðfestur.';
 const record=dateLine(fallback,'nearby-market-record');
 const note=p.provider==='geoapify_markets'&&p.marketNote;
 const original=note&&['is','en'].includes(note.lang)&&typeof note.text==='string'&&note.text.length<=245
  ?(note.lang==='en'?'Á ensku · ':'')+'OpenStreetMap · '+note.text:'';
 const goods=p.provider==='paris_markets'?'Parísarborg flokkar markaðinn sem '+({
  'Matvörumarkaður':'matvörumarkað','Lífrænn matvörumarkaður':'markað með lífrænar matvörur',
  'Blómamarkaður':'blómamarkað','Flóamarkaður':'flóamarkað','Listamarkaður':'listamarkað',
  'Frímerkjamarkaður':'frímerkjamarkað'
 }[p.marketClass]||'útimarkað')+'.':offeringText(p);
 const description=node('p',page?.text||goods||(original?'':'Staðfest lýsing fannst ekki.'),'nearby-market-description');
 const status=node('p','Staðfest upplýsingasíða fannst ekki.','notice');
 record.setAttribute('aria-live','polite');
 if(p.provider!=='tenerife')details.append(description);
 if(!page&&original)details.append(node('p',original,'nearby-market-note'));
 details.append(record);
 actions.prepend(status);
 function showPage(url,lang){
  const language=lang==='es'?'spænsku':lang==='it'?'ítölsku':lang==='da'?'dönsku':lang==='fi'?'finnsku':lang==='is'?'íslensku':lang==='en'?'ensku':'frönsku';
  const link=cameraLink('Nánar um markaðinn ↗',url);
  link.className='btn small';
  link.append(node('span',' · Á '+language));
  status.replaceWith(link);
 }
 if(page?.url)showPage(page.url,page.lang||(page.url.includes('/en/')?'en':'fr'));
 else if(p.provider==='paris_markets')showPage(p.source,'fr');
 else if(!page)actions.eventBackground=entity=>culture?.eventBackground?.(entity,details,{more,name:p.name,country:p.country,latitude:p.latitude,longitude:p.longitude,sourceInfo,showPage,description,hasGoods:!!goods||!!(original&&note.lang==='is'),
  classify:source=>actions.marketType(marketType(p,page,source))});
 let requested=false;
 async function update(){
  if(more.open&&!details.open)actions.prepend(record);
  else details.append(record);
  if(requested||!municipal||!(more.open||details.open))return;
  requested=true;
  const message=text=>{record.replaceChildren(...dateLine([fallback,text].filter(Boolean).join(' · ')).childNodes)};
  message('Sæki færslu úr markaðsskrá Brussel…');
  try{
   const row=selectedMarket(await marketCatalogue(),p);
   if(!row){message('Ekki tókst að staðfesta eina færslu fyrir þennan markað.');return}
   record.replaceChildren(...dateLine(marketText(row,p,regular,page?.warning)).childNodes);
   if(!page&&description.isConnected&&!description.children.length)
    description.textContent='Matvælamarkaður. Nánari lýsing á vöruúrvali fannst ekki.';
  }catch{message('Markaðsskrá Brussel er ekki tiltæk núna.')}
 }
 details.addEventListener('toggle',update);
 more.addEventListener('toggle',update);
 update();
}
function marketText(row,p,regular,warning){
 const street=[row.street_source_fr,row.number_box_source].filter(Boolean).join(' ');
 const city=[row.postalcode_source,row.city_source_fr].filter(Boolean).join(' ');
 const address=[street,city].filter(Boolean).join(', ');
 const french=['lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche'];
 const days=String(row.openingdays_fr||'').trim().toLowerCase().split(/\s*[,;/]\s*|\s+et\s+/)
  .map(day=>marketWeekdays[french.indexOf(day)]);
 const hours=/^((?:[01]\d|2[0-3]):[0-5]\d):00 - ((?:[01]\d|2[0-3]):[0-5]\d):00$/.exec(row.openinghours_fr);
 const schedule=days.every(Boolean)?'Venjulega '+[...new Set(days)].join(', ')+(hours?' kl. '+hours[1]+'–'+hours[2]:'')+'.':'';
 return [schedule||regular,address||p.address,hours&&warning].filter(Boolean).join(' · ');
}
function eventSources(panel,roots,saved=false){
 const data=document.createElement('div'),notice=document.createElement('div');
 data.className='nearby-event-sources';
 notice.className='notice nearby-event-notice';
 notice.hidden=true;
 panel.before(notice);
 const photos=node('ul');
 const clear=observeSources(panel,roots,data,photos);
 const seen=new Set(),licences=new Map(),seenNames=new Map();
 function reset(){
  seen.clear();licences.clear();seenNames.clear();notice.replaceChildren();notice.hidden=true;data.replaceChildren();
  clear();
 }
 function line(target,key,...parts){
  if(seen.has(key))return;
  seen.add(key);
  const row=document.createElement('p');
  row.append(...parts);target.append(row);
  if(target===notice)notice.hidden=false;
 }
 function licensed(key,publisher,url,name){
  if(seen.has(key)){
   const names=seenNames.get(key);
   if(names&&name)names.append(document.createTextNode(', '+name));
   return;
  }
  seen.add(key);
  if(!licences.has(url)){
   const providers=document.createElement('span');
   const licence=url.includes('/zero/')?'CC0':url===ccBy?'CC BY 4.0':'Licence Ouverte 2.0';
   line(data,url,providers,' · ',cameraLink(licence,url),' · Síað úrtak.');
   licences.set(url,providers);
  }
  const providers=licences.get(url);
  if(providers.childNodes.length)providers.append(' / ');
  const names=node('span',name);seenNames.set(key,names);
  providers.append(publisher,' · ',names);
 }
 function add(p){
  if(p.subject)return;
  const provider=p.provider;
  if(provider==='geoapify_markets'&&p.alternateSource)add({provider:'paris_markets'});
  if(brusselsMarket(p)){
   licensed('brussels',cameraLink('Brussels Open Data · Ville de Bruxelles/Stad Brussel',brusselsData),ccBy,p.name);
  }else if(provider==='paris_markets'){
   line(notice,'paris-markets',cameraLink('Ville de Paris · Marchés découverts','https://opendata.paris.fr/explore/dataset/marches-decouverts/'),
    ' · ',cameraLink('ODbL','https://opendatacommons.org/licenses/odbl/1-0/'),' · ',
    cameraLink('Þýddur útdráttur',new URL('./nearby-paris.json',location.href).href));
  }else if(provider==='paris_events'){
   line(notice,'paris','Gögn frá ',cameraLink('Paris Data',parisData),' · ',cameraLink('ODbL','https://opendatacommons.org/licenses/odbl/1-0/'));
  }else if(provider==='odh_events'){
   licensed('odh_events','Open Data Hub','https://creativecommons.org/publicdomain/zero/1.0/',p.name);
  }else if(provider==='helsinki_events'){
   licensed('helsinki',cameraLink('Helsinki · Linked Events','https://avoindata.suomi.fi/data/en_GB/dataset/linked-events-tapahtumarajapinta'),ccBy,p.name);
  }else if(provider==='toulouse_events'||provider==='openagenda'){
   const publisher=provider==='toulouse_events'?'Toulouse Team · Toulouse Métropole':p.publisher||'OpenAgenda';
   const dataset=provider==='toulouse_events'?'https://data.toulouse-metropole.fr/explore/dataset/agenda-des-manifestations-culturelles-so-toulouse/':null;
   licensed(provider+':'+publisher,dataset?cameraLink(publisher,dataset):publisher,openLicence,p.name);
  }else if(saved&&provider==='geoapify_markets'){
   line(notice,'geoapify',cameraLink('Powered by Geoapify','https://www.geoapify.com/'),' · ',cameraLink('© OpenStreetMap contributors','https://www.openstreetmap.org/copyright'));
  }
 }
 return {add,reset,addCredit(entry,card){entry.ownerCard=card;photos.append(entry)}};
}
function addPlaceSource(card,p){
 if(!p.subject&&['event','market'].includes(p.kind)&&safe(p.source)){
  card.append(sourceInfo(p.kind==='event'?'Dagskrá':'Markaður',entry=>entry.append(cameraLink('Upprunaskrá ↗',safe(p.source)))));
 }
 if(p.kind==='webcam'&&safe(p.source)){
  const provider=cameraProviders[p.provider]?.[0]||'Vefmyndavél';
  card.append(sourceInfo('Vefmyndavél · '+provider,entry=>entry.append(cameraLink('Síða myndavélar ↗',safe(p.source)))));
 }
 // Keep visit, ticket, navigation and live camera actions on the card.
 if(!p.subject&&!p.record&&p.provider!=='tenerife'&&p.kind!=='webcam'&&p.kind!=='event'&&p.kind!=='market'&&safe(p.source)){
  card.append(sourceInfo('Staðargögn',entry=>entry.append(cameraLink('Heimild ↗',safe(p.source)))));
 }
}
function reviewedLinks(p,events=false){
 if(p.record&&p.provider===p.record.provider)return [];
 if(p.provider==='tenerife')return [];
 if(events&&!p.subject){
  const links=[['Opinberir miðar ↗',p.tickets]];
  if(p.alternateSource)links.push([p.kind==='market'?'Markaðsskrá Parísarborgar ↗':'Upplýsingar um viðburð ↗ · Á ensku',p.alternateSource]);
  if(p.kind==='market'&&p.provider==='geoapify_markets'&&/^https:\/\/www\.openstreetmap\.org\/(?:node|way|relation)\/[1-9]\d*$/.test(p.source)){
   links.push(['Færsla í OpenStreetMap ↗',p.source]);
  }
  if(p.kind!=='market'&&!brusselsMarket(p)&&safe(p.source)&&safe(p.source)!==safe(p.tickets)){
   const label=p.provider==='toulouse_events'?'Leit í viðburðaskrá Toulouse':
    'Upplýsingar um viðburð';
   const url=new URL(p.source);
   const language=({'www.paris.fr':'frönsku','www.toulouse-tourisme.com':'frönsku'})[url.hostname];
   const lang=({fr:'frönsku',en:'ensku',fi:'finnsku',is:'íslensku'})[url.pathname.split('/')[1]]||language;
   links.unshift([label+' ↗'+(lang?' · Á '+lang:''),p.source]);
  }
  return links;
 }
    const cameraName=cameraProviders[p.provider]?.[0];
    const publicLinks=[['Opinberir miðar ↗',p.tickets]];
    if(cameraName||p.kind==='webcam'||p.subject||p.record)publicLinks.unshift([cameraName?'Opna hjá '+cameraName+' ↗':'Heimild ↗',p.source]);
    if(p.provider==='vienna_water')publicLinks.push(['Vínarborg · CC BY 4.0','https://www.data.gv.at/katalog/datasets/2ed52078-7e55-40ea-8036-0d89118a06f4']);
    if(p.provider==='brest_trails')publicLinks.push(['Brest Métropole · opin landupplýsingagögn','https://www.data.gouv.fr/datasets/les-donnees-geographiques-publiques-de-brest-metropole']);
    if(p.provider==='swiss_trails')publicLinks.push(['SchweizMobil · geo.admin.ch','https://www.geo.admin.ch/']);
    if(p.provider==='tfl')publicLinks.push(['Kyrrmynd hjá TfL ↗',p.still]);
    if(p.provider==='digitraffic'){
     publicLinks.push(['Kyrrmynd hjá Fintraffic ↗',p.still]);
    }
    if(p.provider==='feratel' && p.source==='https://www.feratel.com/en/webcams/italy/veneto/bardolino-porto')publicLinks.push(['Bardolino hjá ZenitMap ↗','https://zenitmap.com/en/webcams/it/bardolino/']);
    if(p.provider==='windy'){
     if(p.hasStill)publicLinks.push(['Kyrrmynd hjá Windy ↗',p.source]);
     if(p.dayPlayer&&!/[?#]/.test(p.dayPlayer))publicLinks.push([p.dayPlayer===p.source?'24 klst. tímaruna á síðu Windy ↗':'24 klst. tímaruna ↗',p.dayPlayer]);
     if(p.livePlayer&&!/[?#]/.test(p.livePlayer))publicLinks.push([p.livePlayer===p.source?'Skráður LIVE-spilari á síðu Windy ↗':'LIVE-spilari hjá Windy ↗',p.livePlayer]);
    }
    if(p.provider==='opentripmap')publicLinks.push(['OpenTripMap','https://opentripmap.com/']);
 return publicLinks;
}
function isReference(p){
 // Older saved records may lack the flag. Only ODH supplies an explicit trailhead.
 return !!p.referenceOnly||p.record?.provider==='wmt'||['wmt','wiki_trails','swiss_trails','brest_trails'].includes(p.provider)||
  (['walking_trail','bicycle_trail'].includes(p.kind)&&p.record?.provider!=='odh'&&!p.record?.trail);
}
function directions(p,travelMode,center){
 if(isReference(p)||isMarketArea(p))return null;
 const url=new URL('https://www.google.com/maps/dir/');
 url.searchParams.set('api','1');url.searchParams.set('destination',p.latitude+','+p.longitude);
 if(center)url.searchParams.set('origin',center[1]+','+center[0]);
 url.searchParams.set('travelmode',travelMode);return url.href;
}
function mount({host,button,context,store,request,requestSupplement,showPoints,showArea,clearPoints}){
 let version=0,controller=null,gps=null,category=null,subtype='all',cuisines=[],opened=false,contextKey='',results=[],lastStopId=null,manualCenter=false,filterCategory=null,nextOffset=null,busy=false,retry=false;
 const photos=window.NearbyPhotos?.mount({host,addCredit,sourceInfo});
 const reviewed=window.NearbyReviewed;
 const availableFilters=reviewed?{...filters,events:[['all','Allt'],['event','Viðburðir'],['market','Markaðir']]}:filters;
 host.hidden=true;host.classList.add('nearby-discovery');
 const toolbar=node('div',null,'nearby-toolbar'),back=node('button','← Til baka','btn small'),close=node('button','Loka','btn small');back.type=close.type='button';back.hidden=true;toolbar.append(back,close);host.append(toolbar);
 const heading=node('h3','🧭 Uppgötva nágrennið');heading.tabIndex=-1;host.append(heading);
 const summary=node('p','', 'nearby-summary');summary.hidden=true;host.append(summary);
 const favorites=store&&window.NearbyFavorites?.mount({dateLine,readingCard:(...args)=>culture?.readingCard(...args),savedFood:(...args)=>culture?.savedFood?.(...args),reopen:(...args)=>culture?.reopen?.(...args),host,button,context,store,categories,showPoints,node,safe,point,isMarketArea,isReference,registryNote,sourceInfo,addPlaceSource,distanceMeters,reviewedLinks,eventSources,sourcesPanel,windyCredit,tflCredit,savedAreaCard,resultShell,eventSections,appendCameraActions:savedCameraActions,navigation:p=>directions(p,mode.value)});
 function addStar(parent,key,id,data){
  const stop=select.selectedOptions[0];
  favorites?.star(parent,key,id,{...data,destination:stop?.textContent||''});
 }
 // Context uses the public city centre, never the device location.
 function refreshLocal(){
  tenerifeIndex=null;
  window.NearbyOpen?.refresh?.();
  reviewed?.refreshEditions?.();
 }
 async function localContext(cat,position,code,page){
  if(!position||!code)return;
  const center=[position.longitude,position.latitude];
  const options={subtype:'all',cuisines:[],radiusKm:10};
  const section=node('div');
  if(code!=='IT'||!['sights','outdoors','food'].includes(cat))return;
  const sites=await window.NearbyOpen?.search(cat,center,code,options,distanceMeters);
  const records=sites?.filter(p=>p.provider==='hub');
  if(!records?.length)return;
  const counts=new Map();
  for(const {record} of records)counts.set(record.label,(counts.get(record.label)||0)+1);
  const items=[...counts].sort((a,b)=>b[1]-a[1]).map(([name,n])=>name+' ('+n+')');
  section.append(node('p','Úr opnum skrám innan 10 km frá miðju áfangastaðar · '+items.join(' · ')+'.','notice'));
  section.append(node('p','Fjöldi miðast við skráðar færslur. Opnun og aðgengi eru óstaðfest.','notice'));
  section.append(sourceInfo('Open Data Hub',dialog=>{
   dialog.append(cameraLink('Open Data Hub · CC0','https://creativecommons.org/publicdomain/zero/1.0/'),
    ' · ',cameraLink('Staðaskrá',new URL('./nearby-hub.json',location.href).href),dateLine(' · Sótt '+records[0].record.date,'notice'));
  }));
  const cycling=records.filter(p=>p.record.trail==='bicycle_trail');
  if(cycling.length){
   const summer=cycling.filter(p=>p.record.season==='summer').length;
   const nearest=Math.min(...cycling.map(p=>p.distance_m));
   const detail=node('p','Næsti skráði upphafspunktur hjólaleiðar er '+
    (nearest<1000?nearest+' m':(nearest/1000).toLocaleString('is-IS',{maximumFractionDigits:1})+' km')+
    ' frá miðju áfangastaðar. '+(summer?'Sumarleiðir innan 10 km eru '+summer+'. ':'')+
    'Athugaðu færð áður en þú leggur af stað. Leiðirnar eru í staðalistanum.');
   return {section,cycling:detail};
  }
  return {section};
 }
 const culture=window.NearbyCulture?.mount({dateLine,host,addStar,eventSections,localContext,refreshLocal});
 const radiusSlot=node('div',null,'nearby-category-radius');radiusSlot.hidden=true;host.append(radiusSlot);
 const filterBox=node('div',null,'nearby-filters');filterBox.hidden=true;filterBox.setAttribute('role','group');filterBox.setAttribute('aria-label','Flokkasíur');host.append(filterBox);
 const dates=node('div',null,'nearby-context nearby-dates');
 const startDay=node('input'),endDay=node('input');startDay.type=endDay.type='date';dates.hidden=true;
 for(const [title,input] of [['Frá degi',startDay],['Til dags',endDay]]){
  const label=node('label',title);label.append(input);dates.append(label);
 }
 host.append(dates);
 const cuisinePanel=node('details',null,'nearby-cuisines'),cuisineHeading=node('summary','Matargerðir'),cuisineChoices=node('div',null,'nearby-cuisine-choices');cuisinePanel.hidden=true;cuisinePanel.append(cuisineHeading,cuisineChoices);const cuisineInputs=[];
 for(const [key,title] of cuisineOptions){const l=node('label'),input=node('input');input.type='checkbox';input.value=key;l.append(input,document.createTextNode(title));cuisineInputs.push(input);cuisineChoices.append(l)}
 const applyCuisine=node('button','Nota síu','btn small');applyCuisine.type='button';cuisinePanel.append(applyCuisine);host.append(cuisinePanel);
 const form=node('div',null,'nearby-context'),label=node('label','Áfangastaður'),select=node('select');label.append(select);form.append(label);
 const radiusLabel=node('label',null,'nearby-radius'),radiusTitle=node('span',null,'nearby-radius-title'),radiusValue=node('output','5 km'),radius=node('input');radius.type='range';radius.min='1';radius.max='20';radius.step='1';radius.value='5';radius.setAttribute('aria-label','Fjarlægð');radiusTitle.append(node('span','Radíus'),radiusValue);const bounds=node('span',null,'nearby-radius-bounds');bounds.append(node('span','1 km'),node('span','20 km'));radiusLabel.append(radiusTitle,radius,bounds);form.append(radiusLabel);host.append(form);
 const modeLabel=node('label','Ferðamáti','nearby-mode'),mode=node('select');for(const [value,text] of [['walking','Gangandi'],['driving','Í bíl']]){const o=node('option',text);o.value=value;mode.append(o)}modeLabel.append(mode);modeLabel.hidden=true;host.append(modeLabel);
 const gpsButton=node('button','Nota núverandi staðsetningu','btn small');gpsButton.type='button';host.append(gpsButton);
 const grid=node('div',null,'nearby-grid');const buttons=[];
 for(const [key,icon,text] of categories){const b=node('button',null,'btn nearby-category');b.type='button';b.dataset.nearbyCategory=key;b.setAttribute('aria-pressed','false');b.append(node('span',icon,'nearby-emoji'),node('span',text));b.onclick=()=>search(key);buttons.push(b);grid.append(b)}host.append(grid);
 const resultBar=node('div',null,'nearby-result-bar');host.append(resultBar);
 const status=node('p','', 'notice');status.setAttribute('role','status');status.setAttribute('aria-live','polite');status.tabIndex=-1;resultBar.append(status);
 const refreshResults=node('button','Endurnýja leit','btn small');
 refreshResults.type='button';refreshResults.hidden=true;resultBar.append(refreshResults);
 let lastRefresh=-Infinity;
 refreshResults.onclick=()=>{
  if(!category||busy)return;
  if(Date.now()-lastRefresh<15000){status.textContent='Bíddu í smástund áður en þú endurnýjar aftur.';return}
  lastRefresh=Date.now();
  refreshLocal();
  search(category,false,true);
 };
 const moreTop=node('button','Sækja meira','btn small nearby-more');moreTop.type='button';moreTop.hidden=true;resultBar.append(moreTop);
 const credits=sourcesPanel();resultBar.append(credits);
 function addCredit(entry,card){eventCredits.addCredit(entry,card)}
 const list=node('div',null,'nearby-results');host.append(list);
 const more=node('button','Sækja meira','btn small nearby-more');more.type='button';more.hidden=true;host.append(more);
 const areaSources=node('div',null,'nearby-results');list.before(areaSources);
 // One control follows the first visible collection; the roots stay stable across refreshes.
 const roots=[areaSources,list];
 if(culture){
  roots.unshift(culture.body);
  culture.outer.addEventListener('toggle',()=>{
   if(culture.outer.open)culture.body.before(credits);
   else resultBar.append(credits);
  });
 }
 const eventCredits=eventSources(credits,roots);
 const cameraAreas=[
  {id:'pfaelzerhuette',routeLabel:'Pfälzerhütte',destination:'Pfälzerhütte, Liechtenstein',country:'LI',center:[9.602583,47.072833],title:'Pfälzerhütte · Foto-Webcam',osmNode:'9569387984',photoFrame:'https://www.foto-webcam.eu/webcam/pfaelzerhuette/?frame=1',links:[
   ['Opna hjá Foto-Webcam','https://www.foto-webcam.eu/webcam/pfaelzerhuette/'],
   ['Upplýsingar um skálann','https://www.alpenverein.li/huetten/pfaelzerhuette-2108m']]},
  {id:'budapest-earthcam',routeLabel:'Búdapest',destination:'Budapest, Hungary',country:'HU',center:[19.0402,47.4979],title:'Búdapest · EarthCam',links:[
   ['Opna hjá EarthCam','https://www.earthcam.com/cams/hungary/budapest/']]},
  {id:'trieste-piazza-unita',routeLabel:'Piazza Unità d’Italia',destination:'Piazza Unità d’Italia, Trieste, Italy',country:'IT',center:[13.7768,45.6495],title:'Trieste · Piazza Unità',provider:'skyline',links:[
   ['Opna hjá SkylineWebcams','https://www.skylinewebcams.com/en/webcam/italia/friuli-venezia-giulia/trieste/piazza-unita-italia.html']]},
  {id:'kilauea-v2cam',routeLabel:'Hawaiʻi Volcanoes National Park',destination:'Hawaiʻi Volcanoes National Park, Island of Hawaiʻi, USA',country:'US',center:[-155.287,19.421],title:'Kīlauea · V2cam',provider:'usgs',
   timelapse:'https://volcanoes.usgs.gov/cams/V2cam/images/V2cam.gif',links:[
   ['Myndavélar við Kīlauea','https://www.usgs.gov/volcanoes/kilauea/summit-webcams'],
   ['V2cam · myndir hjá USGS',cameraProviders.usgs[1]],
   ['V1cam · opna hjá YouTube','https://www.youtube.com/watch?v=HggWKlZv9yk'],
   ['V2cam · opna hjá YouTube','https://url.usgs.gov/v2cam']]}
 ];
 function areaOptions(links){
  const options=node('details',null,'nearby-camera-options');
  options.append(node('summary','Fleiri valkostir','btn small'));
  for(const [label,url] of links){
   const link=cameraLink(label+' ↗',url);link.className='btn small';options.append(link);
  }
  return options;
 }
 function osmCameraSearch([lon,lat],radiusKm){
  const query='[out:json][timeout:10];node(around:'+radiusKm*1000+','+lat.toFixed(2)+','+lon.toFixed(2)+')["surveillance:type"="camera"]["contact:webcam"];out 50;';
  const url=new URL('https://overpass-turbo.eu/');url.searchParams.set('Q',query);return url.href;
 }
 // Player URLs belong to the current search, never to the shared trip snapshot.
 function savedCameraActions(p,details,actions){
  if(p.provider==='windy'){
   const match=category==='webcams'&&p.source&&results.find(row=>row.provider==='windy'&&row.source===p.source);
   if(!match){
    const source=safe(p.source);
    if(source){const link=cameraLink('Opna hjá Windy ↗',source);link.className='btn small';actions.append(link)}
    return;
   }
   p=match;
  }
  appendActions(p,details,actions,true);
 }
 function savedAreaCard(p){
  const area=cameraAreas.find(entry=>entry.id===p.cameraAreaId);
  return area && areaCameraCard(area,osmCameraSearch(area.center,5),p);
 }
 function addSkylinePreview(actions,details,name,source){
  const preview=skylinePreviews.get(source);
  if(!preview)return;
  const caption='Forskoðun — opna lifandi mynd hjá Skyline ↗';
  const label='Skoða forskoðunarmynd',play=node('button',label,'btn small');play.type='button';
  play.onclick=()=>openCamera({play,details,name,mediaLabel:caption,
   still:'https://embed.skylinewebcams.com/img/'+preview[0]+'.jpg',imageAlt:preview[1],imageLink:source,
   footerItems:[cameraLink(caption,source)]});
  actions.append(play);
 }
 function areaCameraActions(area,osmUrl,details){
  const actions=node('div',null,'nearby-actions');
  const map=node('button','Sýna svæði á korti','btn small');map.type='button';
  map.onclick=()=>{details.closest('.nearby-saved')?.close();showArea(area.center)};
  const url=new URL('https://www.google.com/maps/dir/');
  url.search=new URLSearchParams({api:'1',destination:area.destination,travelmode:mode.value});
  const nav=cameraLink('Leiðsögn að '+area.routeLabel+' ↗',url.href);nav.className='btn small';
  actions.append(map,nav);
  if(area.provider)actions.append(cameraInfo(area.provider));
  if(area.provider==='skyline')addSkylinePreview(actions,details,area.title,area.links[0][1]);
  if(area.photoFrame){
   const label='Skoða mynd úr vél',play=node('button',label,'btn small');play.type='button';
   play.onclick=()=>openCamera({play,details,name:area.title,mediaLabel:label,player:area.photoFrame,photoFrame:true,
    footerItems:[cameraLink('Opna hjá Foto-Webcam ↗',area.links[0][1])]});
   actions.append(play);
  }
  if(area.timelapse){
   const label='24 klst. tímaruna',play=node('button',label,'btn small');play.type='button';
   play.onclick=()=>openCamera({play,details,name:area.title,mediaLabel:label,still:area.timelapse,
    imageError:'Myndin er ótiltæk. Veldu Fleiri valkostir til að opna heimildina.',
    footerItems:[areaOptions(area.links)]});
   actions.append(play);
  }
  actions.append(areaOptions([...area.links,['Leita að skráðum vélum í OSM',osmUrl]]));
  return actions;
 }
 function eventSections(card,details,overview,actions,p){
  card.classList.add('nearby-event-card');
  const cultureOnly=p.subject===true;
  if(!cultureOnly&&p.kind==='event'&&offeringText(p))details.append(node('p',offeringText(p),'nearby-offerings'));
  if(!cultureOnly&&p.kind!=='market')actions.eventBackground=entity=>culture?.eventBackground?.(entity,details);
  const title=cultureOnly?'Menningarfróðleikur':p.kind==='market'?'Um markaðinn':'Dagsetningar';
  overview.append(node('span',title,'nearby-event-heading'));
  const more=node('details',null,'nearby-event-more');
  more.append(node('summary',cultureOnly?'Heimild':'Staður og tenglar'),actions);
  details.after(more);
  if(!cultureOnly&&p.kind==='market'){
   const ctx=context(),stop=ctx.stops?.find(s=>s.id===(p.marketStop||ctx.stopId));
   const selected=eventStop&&(!p.marketStop||eventStop===p.marketStop);
   const first=selected?startDay.value:stop?.start_date||ctx.startDay;
   const last=selected?endDay.value:stop?.end_date||ctx.endDay||first;
   const range=p.range||window.NearbyReviewed?.marketRange?.(p);
   const state=window.NearbyReviewed?.marketStatus?.({...p,range},first,last)||'unknown';
   const notice=state==='outside'?'Utan valinna ferðadaga.':state==='unknown'?'Starfstímabil óstaðfest.':'';
   if(notice)overview.append(node('span',notice,'notice'));
   marketSections(details,more,actions,p,culture);
  }
 }
 function resultShell(name){
  const card=node('article',null,'nearby-result'),details=node('details');
  const overview=node('summary',null,'nearby-result-overview'),copy=node('span',null,'nearby-result-copy');
  const body=node('div',null,'nearby-result-details');
  card.dataset.creditName=name;copy.append(node('strong',name));overview.append(copy);details.append(overview,body);card.append(details);
  return {card,details,overview,copy,body};
 }
 function areaCameraCard(area,osmUrl,saved){
  const {card,details,copy,body}=resultShell(area.title);
  card.classList.add('nearby-area-camera','nearby-webcam-card');
  copy.append(node('span','Myndavélar á svæðinu','notice'));
  if(saved?.destination)body.append(node('p',saved.destination,'notice'));
  body.append(areaCameraActions(area,osmUrl,details));
  if(area.osmNode){
   const credit=node('p',null,'notice');
   credit.append(cameraLink('Staðarskráning','https://www.openstreetmap.org/node/'+area.osmNode),' · ',cameraLink('© OpenStreetMap contributors','https://www.openstreetmap.org/copyright'));
   body.append(credit);
  }
  if(!saved)addStar(card,'webcams','area:'+area.id,{name:area.title,description:'Myndavélar á svæðinu',kind:'webcam',cameraAreaId:area.id,source:area.links[0][1]});
  return card;
 }
 const windyAttr=windyCredit();windyAttr.hidden=true;list.before(windyAttr);
 const tflAttr=tflCredit();tflAttr.hidden=true;list.before(tflAttr);
 const attr=node('p',null,'notice nearby-attribution');for(const [text,url] of [['Powered by Geoapify','https://www.geoapify.com/'],['© OpenStreetMap contributors','https://www.openstreetmap.org/copyright']]){const a=node('a',text);a.href=url;a.target='_blank';a.rel='noopener noreferrer';attr.append(a,document.createTextNode(' '))}attr.hidden=true;host.append(attr);
 function syncMore(){refreshResults.disabled=busy;moreTop.hidden=more.hidden;moreTop.disabled=more.disabled;moreTop.textContent=more.textContent}
 function describe(){const stop=select.selectedOptions[0];summary.textContent=(stop?.textContent||'Áfangastaður óvalinn')+' · Radíus: '+radius.value+' km';radiusValue.value=radius.value+' km';radius.setAttribute('aria-valuetext',radius.value+' km')}
 function paintFilters(){
  if(filterCategory!==category){filterBox.replaceChildren();filterBox.classList.toggle('nearby-services',category==='practical');for(const [key,text,pending] of availableFilters[category]||[]){const b=node('button',null,'btn small');b.type='button';b.dataset.nearbyFilter=key;b.disabled=!!pending;if(category==='practical'&&key!=='all'){const at=text.indexOf(' ');b.append(node('span',text.slice(0,at),'nearby-service-icon'),node('span',text.slice(at+1).replace('Læknisþjónusta','Læknis\u00adþjónusta').replace('Matvöruverslanir','Matvöru\u00adverslanir').replace('Almenningssalerni','Almennings\u00adsalerni').replace('Farangursgeymsla','Farangurs\u00adgeymsla').replace('Hleðslustöðvar','Hleðslu\u00adstöðvar').replace('Hjólaviðgerðir','Hjóla\u00adviðgerðir')))}else b.append(node('span',text));if(pending)b.append(node('small','Ekki tengt'));b.onclick=()=>{subtype=key;if(!['all','restaurants'].includes(key)){cuisines=[];cuisineInputs.forEach(x=>x.checked=false)}search(category)};filterBox.append(b)}filterCategory=category}
  filterBox.hidden=!availableFilters[category];for(const b of filterBox.children)b.setAttribute('aria-pressed',String(b.dataset.nearbyFilter===subtype));
  cuisinePanel.hidden=category!=='food'||!['all','restaurants'].includes(subtype);cuisineHeading.textContent='Matargerðir'+(cuisines.length?' ('+cuisines.length+')':'');
 }
 function view(key){refreshResults.hidden=!key;const chosen=categories.find(c=>c[0]===key);heading.textContent=chosen?chosen[1]+' '+chosen[2]:'🧭 Uppgötva nágrennið';back.hidden=!chosen;summary.hidden=!chosen;form.hidden=!!chosen;radiusSlot.hidden=!chosen;const radiusParent=chosen?radiusSlot:form;if(radiusLabel.parentElement!==radiusParent)radiusParent.append(radiusLabel);grid.hidden=!!chosen;modeLabel.hidden=!chosen;dates.hidden=!reviewed||key!=='events';buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.nearbyCategory===key)));paintFilters();describe();syncCulture(key)}
 function syncCulture(key=category){const ctx=context(),stop=select.value==='gps'?null:(ctx.stops||[]).find(s=>s.id===select.value);culture?.show(key,stop,JSON.stringify([ctx.owner,ctx.tripId]))}
 function home(message){const previous=category;category=null;subtype='all';cuisines=[];cuisineInputs.forEach(x=>x.checked=false);cuisinePanel.open=false;invalidate();view(null);status.textContent=message||'Veldu flokk til að leita í nágrenninu.';return buttons.find(b=>b.dataset.nearbyCategory===previous)}
 let closeCamera=null;
 function invalidate(refresh=false){localQueue=[];openPlaces=[];localIndex=null;areaSources.replaceChildren();closeCamera?.();photos?.reset(refresh);eventCredits.reset();version++;controller?.abort();controller=null;busy=false;nextOffset=null;retry=false;more.hidden=true;more.disabled=false;more.textContent='Sækja meira';syncMore();results=[];list.replaceChildren();clearPoints();windyAttr.hidden=true;tflAttr.hidden=true;attr.hidden=true;host.removeAttribute('aria-busy')}
 function refresh(){const ctx=context();lastStopId=ctx.stopId;manualCenter=false;const stops=ctx.stops||[];select.replaceChildren();for(const s of stops){const o=node('option',s.label||s.name);o.value=s.id;o.disabled=!point(s);select.append(o)}
  if(gps){const o=node('option','Núverandi staðsetning');o.value='gps';select.append(o);select.value='gps'}else if(stops.some(s=>s.id===ctx.stopId))select.value=ctx.stopId;else{const first=stops.find(s=>point(s));if(first)select.value=first.id}
  contextKey=JSON.stringify([ctx.owner,ctx.tripId,stops.map(s=>[s.id,s.latitude,s.longitude])]);describe();status.textContent=stops.some(point)||gps?'Veldu flokk til að leita í nágrenninu.':'Veldu staðsetningu áfangastaðar eða notaðu núverandi staðsetningu.';
 }
 function change(){if(category)search(category);else invalidate()}
 function kind(p){if(category==='food'){if(hasCategory(p,'catering.cafe'))return 'Kaffihús';if(hasCategory(p,'catering.restaurant'))return 'Veitingastaður';if(hasCategory(p,'catering.bar')||hasCategory(p,'catering.pub'))return subtype==='wine'?'Vínbar':'Bar'}if(subtype!=='all')return filters[category]?.find(x=>x[0]===subtype)?.[1]||'';return ''}
 let localQueue=[],openPlaces=[],localIndex=null;
 function appendLocal(center){
  let first;
  for(const p of localQueue.splice(0,20)){
   results.push(p);
   const card=addResult(p,center,p.kind==='webcam');
   first??=card;
  }
  more.hidden=nextOffset===null&&!localQueue.length;
  return first;
 }
 function mergeLocal(key,incoming){
  // A later provider page may identify a place already displayed from the registry.
  const merged=new Set();
  for(const place of incoming){
   if(openPlaces.length){
    const match=window.NearbyOpen.matching(openPlaces,place,distanceMeters);
    if(match){
     place.record=match.record;
     if(match.referenceOnly)place.referenceOnly=true;
     merged.add(match.id);
    }
   }
   if(!localIndex)continue;
   const matches=registryRows(localIndex,key,place);
   if(matches.length&&matches[0][0]!==0)merged.add(registryId(matches[0]));
  }
  if(!merged.size)return;
  localQueue=localQueue.filter(p=>!merged.has(p.id));
  results=results.filter(p=>!merged.has(p.id));
  for(const card of [...list.children]){
   if(merged.has(card.dataset.nearbyResult))card.remove();
  }
 }
 let eventStop;
 async function search(key,append=false,refresh=false){
  const entering=category!==key;
  let usesReviewed=Boolean(reviewed&&['events','outdoors','webcams'].includes(key));
  if(append&&!busy&&key===category&&nextOffset===null&&localQueue.length){
   const center=point(select.value==='gps'?gps:context().stops?.find(s=>s.id===select.value));
   if(!center)return;
   const first=appendLocal(center);
   showPoints(results,false);syncMore();
   status.textContent=status.textContent.replace(/^(Sóttir staðir|Færslur með heimild): \d+/, '$1: '+results.length);
   if(more.hidden)status.textContent+=' Ekkert meira fannst í þessari leit.';
   first?.querySelector('summary')?.focus({preventScroll:true});
   return;
  }
  if(append&&(busy||nextOffset===null||key!==category))return;
  if(!append){
   invalidate(refresh);category=key;view(key);
   if(entering){
    heading.focus({preventScroll:true});
    // Position once after switching layouts. Network callbacks never reposition the panel.
    const scroll=window.scrollY;
    requestAnimationFrame(()=>{
     if(opened&&category===key&&window.scrollY===scroll)host.scrollIntoView({block:'start',behavior:'instant'});
    });
   }
  }
  if(!usesReviewed&&!active.has(key)){status.textContent='Gögn fyrir þennan flokk eru ekki enn tengd í þessari áfangaútgáfu.';return}
  const ctx=context(),stop=select.value==='gps'?gps:(ctx.stops||[]).find(s=>s.id===select.value),center=point(stop);
  if(!ctx.tripId||!center){status.textContent='Staðsetningu vantar. Veldu áfangastað með kortapunkti eða núverandi staðsetningu.';return}
  if(usesReviewed&&key==='events'){
   if(entering||eventStop!==select.value){
    eventStop=select.value;
    startDay.value=[stop.start_date,ctx.startDay].find(reviewed.isDay)||reviewed.today();
    endDay.value=[stop.end_date,ctx.endDay].find(reviewed.isDay)||startDay.value;
    if(endDay.value<startDay.value)endDay.value=startDay.value;
   }
   if(!reviewed.isDay(startDay.value)||!reviewed.isDay(endDay.value)||startDay.value>endDay.value){
    status.textContent='Veldu gilt dagabil fyrir viðburðaleitina.';return;
   }
  }
  const own=version;controller=new AbortController();const current=controller;let timedOut=false;const timer=setTimeout(()=>{timedOut=true;current.abort()},25000);status.textContent=append?'Sæki fleiri staði…':'Sæki staði…';host.setAttribute('aria-busy','true');busy=true;more.disabled=true;
  if(append)more.textContent='Sæki fleiri…';syncMore();
  const expected={subtype,radiusKm:Number(radius.value),cuisines:[...cuisines].sort(),offset:append?nextOffset:0};
  const publicQuery={category:key,subtype:expected.subtype,radiusKm:expected.radiusKm,
       start:startDay.value,end:endDay.value,country:String(stop.country_code||'').toUpperCase(),
       center:select.value==='gps'?null:center,distanceTo:target=>distanceMeters(center,target)};
  areaSources.replaceChildren();
  let hasAreaCamera=false;
  if(key==='webcams'){
   const osmUrl=osmCameraSearch(center,expected.radiusKm);
   for(const area of cameraAreas){
    if(publicQuery.country===area.country && publicQuery.distanceTo(area.center)<=expected.radiusKm*1000){
     areaSources.append(areaCameraCard(area,osmUrl));
     hasAreaCamera=true;
    }
   }
   if(!hasAreaCamera){
    const link=cameraLink('Leita að skráðum vélum í OSM ↗',osmUrl);
    link.className='btn small nearby-camera-search';areaSources.append(link);
   }
  }
  if(requestSupplement&&['events','outdoors','webcams'].includes(key)){
   publicQuery.supplementOwner=ctx.owner;
   publicQuery.supplementTrip=ctx.tripId;
   publicQuery.requestSupplement=requestSupplement;
  }
  try{
   let data;
   const eligible=!append&&registryArea(key,center,publicQuery.country,expected);
   const local=eligible?registryIndex():null;
   const extra=!append&&window.NearbyOpen?.search(key,center,publicQuery.country,expected,distanceMeters,
    key==='events'?publicQuery.start:stop.start_date||ctx.startDay,
    key==='events'?publicQuery.end:stop.end_date||ctx.endDay);

   try{
    if(usesReviewed) data=await reviewed.search(publicQuery,current.signal);
    else{
     let originalError;
     try{
      data=await request({trip_id:ctx.tripId,category:key,center,radius_km:expected.radiusKm,subtype:expected.subtype,offset:expected.offset,...(key==='food'?{cuisines:expected.cuisines}:{})},current.signal);
     }catch(error){originalError=error}
     const publicSubtype=expected.subtype==='all'||
       (key==='practical'&&expected.subtype==='water'&&publicQuery.country==='AT');
     if(reviewed&&publicQuery.center&&!append&&publicSubtype&&!expected.cuisines.length&&
        (originalError||data?.error||Array.isArray(data?.results)&&!data.results.length&&!data.page?.has_more)&&
        !current.signal.aborted){
      try{
       const alternate=await reviewed.search(publicQuery,current.signal);
       if(alternate.results.length){data=alternate;usesReviewed=true;originalError=null}
      }catch{}
     }
     if(originalError)throw originalError;
    }
   }catch(error){
    if((!eligible&&!extra)||current.signal.aborted&&!timedOut)throw error;
    data={error:'Ekki tókst að sækja staði. Prófaðu aftur síðar.'};
   }
   const [index,additional]=await Promise.all([local,extra]);
   if(own!==version||!opened)return;
   const candidates=index?[...(additional||[]),...registryCandidates(index,key,center,expected)]:additional||[];
   if(extra&&!additional&&data)data={...data,partial:true};
   if(candidates.length&&(data?.unavailable||data?.error||timedOut)){
    timedOut=false;
    data={results:[],partial:true};usesReviewed=true;
   }
   if(timedOut)throw Error('timeout');
   if(data?.unavailable){status.textContent=hasAreaCamera?'Sjálfvirk leit er ótiltæk. Svæðistengingar eru í boði.':'Gögn fyrir þennan flokk eru ekki enn tengd í þessari áfangaútgáfu.';return}
   if(typeof data?.error==='string'&&data.error)throw {userMessage:data.error};
   if(!usesReviewed&&(expected.subtype!=='all'||expected.cuisines.length)&&(data.filter?.subtype!==expected.subtype||JSON.stringify(data.filter?.cuisines)!==JSON.stringify(expected.cuisines)))throw {userMessage:'Þessi sía er ekki enn tengd við staðaleitina. Prófaðu Allt eða aftur síðar.'};
   if(!Array.isArray(data?.results))throw Error('shape');
   const page=data.page;
   if((append&&!page)||(page&&(page.offset!==expected.offset||typeof page.has_more!=='boolean'||typeof page.capped!=='boolean'||(page.has_more&&(page.capped||page.next_offset!==expected.offset+20||page.next_offset>480))||(!page.has_more&&page.next_offset!==null))))throw {userMessage:'Ekki tókst að staðfesta næsta skammt niðurstaðna. Prófaðu aftur.'};
   const incoming=[];
   const seen=new Set(results.map(p=>p.id));let firstNew=null,rejected=0;
   for(const place of data.results){
    const location=point(place);
    if(!location||typeof place.id!=='string'||!place.id.trim()||typeof place.name!=='string'||!place.name.trim()){rejected++;continue}
    const distance=distanceMeters(center,location);
    if(distance>expected.radiusKm*1000){rejected++;continue}
    const id=place.id.trim();
    if(seen.has(id))continue;
    const p={...place,id,name:place.name.trim(),distance_m:Math.round(distance)};
    seen.add(id);incoming.push(p);
   }
   if(index||additional){localIndex=index;openPlaces=additional||[];localQueue=candidates}
   if(localIndex||openPlaces.length)mergeLocal(key,incoming);
   for(const p of incoming){
    results.push(p);const card=addResult(p,center,usesReviewed);if(!firstNew)firstNew=card;
   }
   nextOffset=page?.has_more?page.next_offset:null;retry=false;more.hidden=nextOffset===null;
   if(localQueue.length){
    const firstLocal=appendLocal(center);
    firstNew??=firstLocal;
   }
   showPoints(results,false);attr.hidden=(!!usesReviewed||results.length>0&&results.every(p=>p.provider==='tenerife'||p.record?.provider===p.provider&&p.record))&&!results.some(p=>p.provider?.startsWith('geoapify_'));
   if(usesReviewed){
    tflAttr.hidden=!results.some(p=>p.provider==='tfl');
    windyAttr.hidden=!results.some(p=>p.provider==='windy');
    status.textContent=results.length?'Færslur með heimild: '+results.length+'. Listinn er ekki tæmandi.'
      :hasAreaCamera?'Myndavélar eru í boði undir svæðistengingum.'
      :data.expired?'Yfirferð gagna fyrir þessa leit er útrunnin.':'Engar yfirfarnar færslur fyrir þessa leit.';
    if((results.length||hasAreaCamera)&&data.expired)status.textContent+=' Eldri færslum var sleppt.';
    if(data.partial)status.textContent+=' Hluti gagna er óaðgengilegur.';
    if(data.quotaLimited)status.textContent+=' Veita hefur tímabundið takmarkað leit vegna kvóta.';
    if(key==='events'&&subtype!=='market'&&!data.calendarAvailable)status.textContent+=' Dagsett dagskrá er ekki tiltæk fyrir þessa leit.';
    if(key==='events'&&subtype!=='market'&&requestSupplement){
     const horizon=new Date();
     horizon.setUTCDate(horizon.getUTCDate()+30);
     if(publicQuery.end>horizon.toISOString().slice(0,10))status.textContent+=' Lifandi viðburðaleit nær mest 30 daga fram í tímann.';
    }
    if(results.some(p=>p.stale))status.textContent+=' Eldri færslur eru merktar.';
    if(results.length&&more.hidden&&!data.partial&&!data.quotaLimited)status.textContent+=' Ekkert meira fannst í þessari leit.';
    if(!results.length&&data.retryable&&!data.quotaLimited){retry=true;more.hidden=false}
    return;
   }
   status.textContent='Sóttir staðir: '+results.length+'. Heildarfjöldi óþekktur.';
   if(!results.length&&!append&&!page?.has_more)status.textContent=rejected?'Engir gildir staðir bárust úr leitinni.':'Engir staðir fundust í þessari leit.';
   if(results.length&&more.hidden&&!page?.capped)status.textContent+=' Ekkert meira fannst í þessari leit.';
   if(page?.capped)status.textContent+=' Hámarki þessarar leitar er náð. Minnkaðu radíus eða veldu undirflokk til að þrengja leitina.';
   if(extra&&!additional)status.textContent+=' Ekki tókst að lesa viðbótarskrá.';
   status.textContent+=' Listinn er ekki tæmandi.';
   if(key==='practical')status.textContent+=' Farangursgeymsla og hjólaviðgerðir bíða gagnatengingar.';
   if(append&&more.hidden)(firstNew?.querySelector('summary')||status).focus({preventScroll:true});
  }catch(e){if(own===version&&(timedOut||e?.name!=='AbortError')){status.textContent=e?.userMessage||(timedOut?'Svarfrestur rann út. Prófaðu aftur síðar.':'Ekki tókst að sækja staði. Prófaðu aftur síðar.');retry=true;more.hidden=false}}
  finally{clearTimeout(timer);if(own===version){
   busy=false;controller=null;host.removeAttribute('aria-busy');more.disabled=false;more.textContent=retry?'Reyna aftur':'Sækja meira';syncMore()}}
 }
 function openCamera({play,details,name,mediaLabel,still,player,footerItems,photoFrame=false,imageAlt=name,imageLink,imageError='Myndin er ótiltæk. Opnaðu ytri tengilinn.'}){
  closeCamera?.();
  const dialog=node('dialog',null,'nearby-camera-dialog');
  if(still||photoFrame)dialog.classList.add('nearby-image-dialog');
  dialog.setAttribute('aria-label',mediaLabel+' · '+name);
  const header=node('div',null,'nearby-camera-header'),title=node('strong',name);
  const close=node('button','×','btn small');close.type='button';close.setAttribute('aria-label',imageLink?'Loka forskoðun':'Loka spilara');
  const resize=node('button','Stækka','btn small nearby-camera-resize');resize.type='button';
  resize.onclick=()=>{
   const expanded=dialog.classList.toggle('nearby-camera-expanded');
   resize.textContent=expanded?'Minnka':'Stækka';
  };
  header.append(title,resize,close);
  const frame=document.createElement(still?'img':'iframe');
  if(still){
   frame.className='nearby-camera-still';frame.alt=imageAlt;
   frame.onerror=()=>{
    const message=node('p',imageError);
    (imageLink?frame.parentElement:frame)?.replaceWith(message);
   };
   frame.src=still;
  }else{
   frame.title=mediaLabel+' · '+name;
   frame.className=photoFrame?'nearby-hut-player':'nearby-windy-player';frame.allow='fullscreen; autoplay';frame.allowFullscreen=true;
   frame.referrerPolicy='strict-origin-when-cross-origin';
   frame.setAttribute('sandbox','allow-scripts allow-same-origin allow-forms allow-presentation');
   frame.src=player;
  }
  const stage=node('div',null,'nearby-camera-stage');
  if(imageLink){
   const link=cameraLink('',imageLink);link.className='nearby-camera-linked-image';link.setAttribute('aria-label',mediaLabel+' · '+name);link.append(frame);stage.append(link);
  }else stage.append(frame);
  const footer=node('div',null,'nearby-camera-footer');footer.append(...footerItems);
  for(const link of footer.querySelectorAll(':scope > a'))link.classList.add('btn','small');
  dialog.append(header,stage,footer);document.body.append(dialog);
  let stopped=false;
  const stop=()=>{
   if(stopped)return;stopped=true;closeCamera=null;
   if(!still)frame.src='about:blank';frame.remove();dialog.close();dialog.remove();
   details?.removeEventListener('toggle',onToggle);
   if(play.isConnected)play.focus({preventScroll:true});
  };
  const onToggle=()=>{if(!details.open)stop()};
  closeCamera=stop;details?.addEventListener('toggle',onToggle);
  close.onclick=stop;dialog.addEventListener('cancel',event=>{event.preventDefault();stop()});
  dialog.addEventListener('close',stop);
  dialog.addEventListener('click',event=>{if(event.target===dialog){
   const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)stop();
  }});
  dialog.showModal();close.focus();
 }
 function appendActions(p,details,actions,publicKind,events=false){
    function resultLinks(){
     const hasOptions=p.provider==='windy' || (p.provider==='digitraffic' && !!safe(p.still));
     const links=hasOptions?node('details',null,'nearby-camera-options'):document.createDocumentFragment();
     if(hasOptions)links.append(node('summary','Fleiri valkostir','btn small'));
     for(const [label,link] of publicKind?reviewedLinks(p,events):[['Vefsíða ↗',p.website]]){
      if(p.provider==='digitraffic' && link===p.source)continue;
      const href=safe(link);if(!href)continue;
      const a=node('a',label,'btn small');a.href=href;a.target='_blank';a.rel='noopener noreferrer';links.append(a);
     }
     return links;
    }
    if(p.kind==='webcam' && cameraProviders[p.provider]?.[1]) actions.append(cameraInfo(p.provider));
    if(p.provider==='skyline')addSkylinePreview(actions,details,p.name,p.source);
    if(p.provider==='digitraffic')actions.append(fintrafficCredit(p.source));
    const tflId=p.provider==='tfl' && /^https:\/\/api\.tfl\.gov\.uk\/Place\/JamCams_([0-9]{5}\.[0-9]{5})$/.exec(p.source);
    let still;
    if(tflId && p.still==='https://s3-eu-west-1.amazonaws.com/jamcams.tfl.gov.uk/'+tflId[1]+'.jpg')still=p.still;
    if(p.provider==='digitraffic' && /^https:\/\/weathercam\.digitraffic\.fi\/C[0-9]{7}\.jpg$/.test(p.still))still=p.still;
    if(still || p.provider==='windy' && p.dayPlayer && !/[?#]/.test(p.dayPlayer) && /^https:\/\/(?:player|webcams|embed)\.windy\.com\/(?:[^?#]*\/)?embed\//.test(p.dayPlayer)){
     const mediaLabel=still?'Skoða kyrrmynd':'24 klst. tímaruna';
     const play=node('button',mediaLabel,'btn small');play.type='button';
     play.onclick=()=>{
      const fintraffic=p.provider==='digitraffic';
      const credit=fintraffic?fintrafficCredit(p.source):p.provider==='tfl'?tflCredit():windyCredit();
      openCamera({play,details,name:p.name,mediaLabel,still,player:p.dayPlayer,footerItems:[credit,resultLinks()],
       imageAlt:fintraffic?p.name+' · Fintraffic':p.name,
       imageError:fintraffic?'Kyrrmyndin er ótiltæk. Opnaðu heimildina hjá Fintraffic.':undefined});
     };actions.append(play);
    }
    actions.append(resultLinks());
 }
 function addResult(p,center,usesReviewed){
    const {card,details,overview,copy,body}=resultShell(p.name);card.dataset.nearbyResult=p.id;
    if(p.facility)card.dataset.facility=p.facility;
    const publicKind=usesReviewed?(listingDetails[p.detailKind]||reviewedKinds[p.kind]):null;
    const area=isMarketArea(p);
    if(area)p.marketArea=true;
    const trailReference=isReference(p);
    const clock=d=>p.times?.[d]?.length?' kl. '+p.times[d].join(', '):'';
    const startClock=p.dates?.length===1?clock(p.dates[0]).trim():'';
    const km=Number.isFinite(p.distance_m)?(p.distance_m<1000?p.distance_m+' m':(p.distance_m/1000).toLocaleString('is-IS',{maximumFractionDigits:1})+' km'):'';const meta=[km?km+' frá leitarmiðju':'',p.facility||(p.provider===p.record?.provider&&p.record?.label)||(category==='events'&&p.kind==='market'?'':publicKind||kind(p)),startClock,p.view].filter(Boolean).join(' · ');if(meta||p.kind==='market')copy.append(node('span',meta,'notice'));
    const source=safe(p.source)||safe(p.website);
    const days=Array.isArray(p.dates)&&p.dates.length?[...p.dates].sort():p.range;
    const eventKey=category==='events'&&source&&Array.isArray(days)&&days.length?
     JSON.stringify([source,p.name,days]):p.id;
    const schedule=p.kind==='market'&&p.provider!=='geoapify_markets'?marketSummary(p).summary:'';
    addStar(card,category,eventKey,{name:p.name,facility:p.facility,record:p.record,description:[p.kind==='market'?'':p.address,days?.map(d=>d+clock(d)).join(p.dates?', ':' – '),schedule,category==='events'&&p.stale?'Eldri skráning.':''].filter(Boolean).join(' · '),
     latitude:p.latitude,longitude:p.longitude,source,...(p.kind==='market'?{marketStop:eventStop,marketHours:p.marketHours,stale:p.stale,range:p.range,marketDays:p.marketDays,address:p.address}:{}),marketClass:p.marketClass,marketNote:p.marketNote,calendarUntil:p.calendarUntil,editionDays:p.editionDays,alternateSource:p.alternateSource,citySchedule:p.citySchedule,offerings:p.offerings?.length?p.offerings:undefined,still:p.still,provider:p.provider,publisher:p.publisher,tickets:p.tickets,kind:p.kind,country:p.country,wikidata:p.wikidata,referenceOnly:area||trailReference||!!p.referenceOnly});
    if(p.address&&category!=='events')body.append(node('p',p.address,'notice'));
    if(publicKind){
     if(p.dates)body.append(dateLine(p.dates.map(d=>d+clock(d)).join(', '),'notice'));
     if(p.range)body.append(dateLine(p.range.join(' – '),'notice'));
     if(p.kind==='walking'&&p.lengthKm)body.append(node('p','Leiðarlengd: '+p.lengthKm.toLocaleString('is-IS')+' km.','notice'));
     if(p.stale)body.append(node('p','Eldri skráning. Ekki tókst að uppfæra hana.','notice'));
     if(p.kind==='webcam'&&p.listsLive)body.append(node('p','Veitan skráir lifandi spilara.','notice'));
     if(trailReference&&!p.record)body.append(node('p','Kortapunktur er tilvísun. Sjá nánar í heimildinni.','notice'));
    }
    const labels=(Array.isArray(p.cuisines)?p.cuisines:[]).map(c=>cuisineOptions.find(x=>x[0]===c)?.[1]).filter(Boolean);if(labels.length)body.append(node('p',labels.join(' · '),'notice'));
    const actions=node('div',null,'nearby-actions');const map=node('button',area?'Sýna markaðssvæði á korti':p.record?.lines?'Sýna leið á korti':'Sýna á korti','btn small');map.type='button';map.onclick=()=>showPoints([p],true);actions.append(map);
    const destination=!trailReference&&directions(p,mode.value,center);
    if(destination){const nav=node('a','Leiðsögn í Google Maps ↗','btn small');nav.href=destination;nav.target='_blank';nav.rel='noopener noreferrer';actions.append(nav)}
    if(category==='webcams')card.classList.add('nearby-webcam-card');
    appendActions(p,details,actions,publicKind,category==='events');body.append(actions);
    if(category==='events'){
     eventCredits.add(p);
     if(p.address&&p.kind!=='market')actions.prepend(node('p',p.address,'notice'));
     eventSections(card,details,overview,actions,p);
    }
    if(p.record)window.NearbyOpen?.render(category==='events'?details:body,p,node,sourceInfo,dateLine);
    addPlaceSource(card,p);
    registryNote(category==='events'?details:body,category,p);
    list.append(card);
    if(usesReviewed&&['webcams','outdoors','practical'].includes(category)&&p.source){
     window.NearbyCulture?.reviewedNotes?.(null,category,p.country,p)?.then(notes=>{
      if(!actions.isConnected||host.hidden)return;
      for(const note of notes){
       const line=node('p',note.text,'notice');line.lang='is';
       for(const source of note.sources){
        const item=node('a',source.label);item.href=source.url;item.target='_blank';item.rel='noopener noreferrer';
        line.append(sourceInfo('Textaheimild',entry=>entry.append(item)));
       }
       actions.before(line);
      }
     }).catch(()=>{});
    }
    if(!p.record?.lines&&p.record?.provider!=='mic'&&!['windy','tfl'].includes(p.provider))photos?.watch({...p,lookup:true,knowledgeCategory:category},overview,card,undefined,actions);return card;
 }
 function reset(){culture?.reset();opened=false;gps=null;home();host.hidden=true;button.setAttribute('aria-expanded','false')}
 function open(){favorites?.refresh();opened=true;host.hidden=false;button.setAttribute('aria-expanded','true');refresh();view(null);close.focus({preventScroll:true})}
 button.onclick=()=>opened?reset():open();close.onclick=()=>{reset();button.focus({preventScroll:true})};select.onchange=()=>{manualCenter=true;change()};radius.onchange=change;mode.onchange=()=>{for(const a of host.querySelectorAll('.nearby-actions a')){if(a.href.startsWith('https://www.google.com/maps/dir/')){const url=new URL(a.href);url.searchParams.set('travelmode',mode.value);a.href=url.href}}};
 back.onclick=()=>{home()?.focus({preventScroll:true})};radius.oninput=describe;
 startDay.onchange=endDay.onchange=change;
 more.onclick=moreTop.onclick=()=>search(category,nextOffset!==null||localQueue.length>0);
 applyCuisine.onclick=()=>{cuisines=cuisineInputs.filter(x=>x.checked).map(x=>x.value);cuisinePanel.open=false;search('food');cuisineHeading.focus({preventScroll:true})};
 gpsButton.onclick=()=>{if(!navigator.geolocation){status.textContent='Staðsetning er ekki tiltæk í þessum vafra.';return}invalidate();const own=version;status.textContent='Bíð eftir staðsetningarheimild…';navigator.geolocation.getCurrentPosition(pos=>{if(own!==version||!opened)return;gps={latitude:pos.coords.latitude,longitude:pos.coords.longitude};refresh();if(category)search(category)},()=>{if(own===version)status.textContent='Staðsetning fékkst ekki. Þú getur áfram leitað við áfangastað.'},{enableHighAccuracy:false,timeout:10000,maximumAge:60000})};
 return {reset(){reset();favorites?.reset()},selectResult(id){const card=[...list.children].find(c=>c.dataset.nearbyResult===String(id));if(!card||!opened)return;card.querySelector('details').open=true;card.querySelector('summary').focus({preventScroll:true});card.scrollIntoView({block:'nearest'})},contextChanged(){favorites?.contextChanged();if(!opened)return;const c=context(),key=JSON.stringify([c.owner,c.tripId,(c.stops||[]).map(s=>[s.id,s.latitude,s.longitude])]);if(key!==contextKey){home();gps=null;refresh()}else if(lastStopId!==c.stopId){lastStopId=c.stopId;if(!manualCenter&&!gps&&(c.stops||[]).some(s=>s.id===c.stopId)){select.value=c.stopId;home('Áfangastaður breyttist. Veldu flokk til að leita.')}}syncCulture()},destroy:reset};
}
window.NearbyDiscovery={mount};
})();

