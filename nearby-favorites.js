/* Shared trip collection. Search remains usable when the collection cannot be read. */
window.NearbyFavorites = { mount({dateLine,readingCard,savedFood,reopen, host, button, context, store, categories, showPoints, node, safe, point, isMarketArea, isReference, registryNote, sourceInfo, addPlaceSource, distanceMeters, reviewedLinks, eventSources, sourcesPanel, windyCredit, tflCredit, appendCameraActions, savedAreaCard, resultShell, eventSections, navigation}) {
 const outer=node('button','','btn'), inner=node('button','','btn small');
 outer.type=inner.type='button';
 button.after(outer);host.querySelector('.nearby-toolbar').after(inner);
 const dialog=node('dialog',null,'nearby-saved'), title=node('h3','⭐ Geymt til seinna');
 dialog.setAttribute('aria-label','Geymt til seinna');
 const close=node('button','Loka','btn small'), filter=node('select'), list=node('div'), message=node('p','','notice');
 filter.setAttribute('aria-label','Sía eftir flokki');
 filter.add(new Option('Allir flokkar',''));
 for(const [key,,name] of categories)filter.add(new Option(name,key));
 message.setAttribute('role','status');dialog.append(title,close,filter,message,list);document.body.append(dialog);
 const webcamCredit=windyCredit();webcamCredit.hidden=true;list.before(webcamCredit);
 const tflNotice=tflCredit();tflNotice.hidden=true;list.before(tflNotice);
 const foodCredits=sourcesPanel();list.before(foodCredits);
 const eventCredits=eventSources(foodCredits,[list],true);
 const photos=window.NearbyPhotos?.mount({host:dialog,addCredit:eventCredits.addCredit,sourceInfo});
 let rows=new Map(), scope='', version=0, ready=false, loadId=0, error='';
 const pending=new Set(), stars=new WeakMap();
 const key=r=>JSON.stringify([r.category,r.item_key]);
 // Search cards have always stored a boolean referenceOnly. Culture cards do not:
 // a Wikidata subject in an article is not a saved place.
 const parisGroups=new Map();
 const legacyPlaces=new Map(), providerPlaces=new Map();
 function placeKey(category,p){
  if(category==='events'||category==='webcams'||p.referenceOnly!==false||!point(p)||
     typeof p.wikidata!=='string'||!/^Q[1-9][0-9]{0,14}$/.test(p.wikidata))return null;
  return JSON.stringify(['place',p.wikidata,p.latitude,p.longitude]);
 }
 function parisKey(r){
  return r.category==='events' && window.NearbyReviewed?.parisKey?.(r.snapshot,r.item_key);
 }
 function logicalKey(r){return parisKey(r)||key({category:r.category,item_key:placeKey(r.category,r.snapshot)||r.item_key})}
 function providerKey(r){
  const p=r.snapshot;
  return JSON.stringify([r.category,p.providerId||r.item_key,p.latitude,p.longitude]);
 }
 function savedRow(r){
  const group=parisGroups.get(parisKey(r));
  if(group)return group[0];
  const direct=rows.get(key(r))||legacyPlaces.get(key(r));
  if(direct||r.snapshot.referenceOnly!==false)return direct;
  // A regional record may replace a second provider's entry for the same site.
  // Keep the actual key and the user's original snapshot when toggling.
  if(r.snapshot.provider==='hub'&&Array.isArray(r.snapshot.record?.aliases)){
   for(const id of r.snapshot.record.aliases){
    const prior=rows.get(key({category:r.category,item_key:id}));
    if(prior?.snapshot.provider==='hub'&&prior.snapshot.record?.id===id)return prior;
   }
  }
  const byProvider=providerPlaces.get(providerKey(r));
  // A provider can add or omit a QID between searches for its existing listing.
  if(byProvider&&(!r.snapshot.wikidata||!byProvider.snapshot.wikidata))return byProvider;
 }
 const identity=()=>JSON.stringify([context().owner,context().tripId]);
 function sync(){
  if(scope===identity())return;
  scope=identity();version++;loadId++;ready=false;rows.clear();pending.clear();error='';
  if(dialog.open)dialog.close();filter.value='';paint();
 }
 function paintStar(b,r){
  const saved=!!savedRow(r);b.textContent=saved?'★':'☆';
  b.setAttribute('aria-label',(saved?'Fjarlægja úr safni: ':'Geyma til seinna: ')+r.snapshot.name);
  b.setAttribute('aria-pressed',String(saved));b.disabled=!ready||pending.has(logicalKey(r));
 }
 function star(parent,category,id,snapshot,stored=false){
  if(!id||!snapshot.name)return;
  const stable=stored?null:placeKey(category,snapshot);
  const r={category,item_key:stable||String(id),snapshot:stable?{...snapshot,providerId:String(id)}:snapshot};
  const b=node('button','','btn small nearby-star');
  parent.classList.add('nearby-star-card');b.type='button';stars.set(b,r);paintStar(b,r);parent.append(b);
  const own=identity();b.onclick=()=>{if(own===identity())toggle(r)};
 }
 function actionLink(actions,label,url){const href=safe(url);if(!href)return;const a=node('a',label,'btn small');a.href=href;a.target='_blank';a.rel='noopener noreferrer';actions.append(a)}
 function locationActions(actions,r){
  const p=r.snapshot;
  const area=isMarketArea?.(p),reference=isReference(p);
  if(reference&&!area&&!p.record?.lines)actions.append(node('p','Punkturinn er hvorki staðfestur upphafsstaður né leiðarlína.','notice'));
  const map=node('button',area?'Sýna markaðssvæði á korti':p.record?.lines?'Sýna leið á korti':reference?'Sýna tilvísunarpunkt á korti':'Sýna á korti','btn small');map.onclick=()=>{dialog.close();showPoints([{...p,marketArea:area,id:r.item_key}],true);(document.getElementById('map')||button).scrollIntoView({block:'center'})};actions.append(map);
  if(!area&&!reference)actionLink(actions,'Leiðsögn í Google Maps ↗',navigation(p));
 }
 function paint(){
  legacyPlaces.clear();providerPlaces.clear();parisGroups.clear();
  const visible=new Map();
  for(const row of rows.values()){
   const pair=parisKey(row);
   if(!pair){visible.set(key(row),row);continue}
   const group=parisGroups.get(pair)||[];
   group.push(row);parisGroups.set(pair,group);
   const first=visible.get(pair);
   if(!first)visible.set(pair,row);
   else if(first.snapshot.source!==row.snapshot.source){
    const snapshot=window.NearbyReviewed.combineParis(first.snapshot,row.snapshot);
    visible.set(pair,{...group.find(x=>x.snapshot.source===snapshot.source),snapshot});
   }
  }
  for(const row of rows.values()){
   if(row.snapshot.referenceOnly===false)providerPlaces.set(providerKey(row),row);
   const id=placeKey(row.category,row.snapshot);
   if(id&&id!==row.item_key)legacyPlaces.set(key({category:row.category,item_key:id}),row);
  }
  for(const b of [outer,inner])b.textContent='⭐ Geymt til seinna ('+(ready?visible.size:'…')+')';
  for(const b of host.querySelectorAll('.nearby-star')){const r=stars.get(b);if(r)paintStar(b,r)}
  if(!dialog.open)return;
  webcamCredit.hidden=true;tflNotice.hidden=true;photos?.reset();list.replaceChildren();eventCredits.reset();message.textContent=error||(!ready?'Sæki safnið…':'');
  for(const r of visible.values()){
   if(filter.value&&filter.value!==r.category)continue;
   if(r.snapshot.provider==='tfl')tflNotice.hidden=false;
   if(r.snapshot.provider==='windy')webcamCredit.hidden=false;
   const p=r.snapshot;
   if(p.readingSection){
    const article=readingCard?.(p,photos);
    if(article){
     article.append(node('p',[p.destination,p.readingSection].filter(Boolean).join(' · '),'notice'));
     if(['sights','outdoors'].includes(r.category)&&!p.subject&&point(p)){
      const actions=node('div',null,'nearby-actions');
      locationActions(actions,r);
      article.append(actions);
     }
     star(article,r.category,r.item_key,p,true);
     list.append(article);
     continue;
    }
   }
   if(r.category==='food'&&(p.foodProfile||p.subject)){
    const dish=savedFood?.(p,r.item_key,(parent,category,id,data)=>
     star(parent,category,id,{...data,destination:p.destination}),photos);
    if(dish){
     if(p.destination)dish.append(node('p',p.destination,'notice'));
     star(dish,r.category,r.item_key,p,true);
     list.append(dish);
     continue;
    }
   }
   if(r.category==='webcams' && p.cameraAreaId){
    const area=savedAreaCard?.(p);
    if(area){star(area,r.category,r.item_key,p,true);list.append(area);continue}
   }
   const camera=r.category==='webcams' && resultShell?.(p.name);
   const card=camera?camera.card:node('article'),details=camera?camera.details:node('details');
   card.dataset.creditName=p.name;
   if(p.facility)card.dataset.facility=p.facility;
   const summary=camera?camera.overview:node('summary',[p.name,p.facility].filter(Boolean).join(' · '));
   const metadata=label=>[label,p.destination,categories.find(c=>c[0]===r.category)?.[2]].filter(Boolean).join(' · ');
   const meta=node('p',metadata(p.record&&p.provider===p.record.provider?p.record.label:''),'notice');
   const events=r.category==='events'&&eventSections;
   const actions=camera||events?node('div',null,'nearby-actions'):details;
   if(camera){card.classList.add('nearby-webcam-card');camera.copy.append(meta)}
   else {details.append(summary);card.append(details,meta)}
   if((reopen||window.NearbyCulture?.savedContext)?.(details,r.category,r.item_key)){
    if(details.classList.contains('nearby-culture-section')){
     card.classList.add('nearby-guide-card');
     meta.textContent=categories.find(c=>c[0]===r.category)?.[2]||'';
    }
    if(events)details.append(node('p','Menningarfróðleikur · ekki dagskrá','notice'));
    star(card,r.category,r.item_key,p,true);list.append(card);
    continue;
   }
   if(r.category==='food'&&p.subject&&safe(p.license)&&safe(p.source)){
    details.append(sourceInfo('Styttur úrdráttur',entry=>{
     for(const [label,url] of [['Höfundar Wikipedia',p.source],['CC BY-SA',p.license]]){
      const a=node('a',label);a.href=safe(url);a.target='_blank';a.rel='noopener noreferrer';entry.append(a,' ');
     }
    }));
   }
   if(events&&p.subject){
    details.append(node('p','Menningarfróðleikur · ekki dagskrá','notice'));
    if(p.original)details.append(node('strong','Á ensku'));
    if(safe(p.license))details.append(sourceInfo('Textaheimild',entry=>{
     const a=node('a','Wikipedia · CC BY-SA');a.href=safe(p.license);a.target='_blank';a.rel='noopener noreferrer';entry.append(a);
    }));
   }
   if(p.description&&!(events&&p.kind==='market'&&!p.subject))(camera?camera.body:details).append(events&&!p.subject?dateLine(p.description):node('p',p.description));
   if(events&&p.kind==='event'&&window.NearbyReviewed?.isDay(p.calendarUntil)&&p.calendarUntil<window.NearbyReviewed.today()){
    details.append(node('p','Gildistími vistaðrar dagskrár er liðinn. Athugaðu dagsetningu hjá skipuleggjanda.','notice'));
   }
   if(events)eventCredits?.add(p);
   if(!camera)for(const [label,href] of reviewedLinks(p,!!events))actionLink(actions,label,href);
   if(point(p)&&!(camera&&p.cameraAreaId))locationActions(actions,r);
   if(events){
    summary.className='nearby-result-overview';
    summary.append(meta);
    card.classList.add('nearby-result');
    eventSections(card,details,summary,actions,p);
   }
   window.NearbyOpen?.saved(details,r.category,p,node,sourceInfo,distanceMeters,dateLine,label=>{meta.textContent=metadata(label)});
   addPlaceSource(card,p);
   registryNote?.(details,r.category,p);
   if(camera){appendCameraActions(p,details,actions);camera.body.append(actions)}
   star(card,r.category,r.item_key,p,true);list.append(card);
   if(!p.record?.lines&&p.record?.provider!=='mic'&&!p.cameraAreaId&&!['windy','tfl'].includes(p.provider)&&!window.NearbyCulture?.savedFoodPicture?.(p,card))photos?.watch({...p,lookup:true,knowledgeCategory:r.category},summary,card,undefined,events&&!p.subject?actions:undefined);
  }
  if(ready&&!list.children.length&&!error)message.textContent='Engin geymd atriði í þessu vali.';
 }
 async function refresh(){
  sync();const trip=context().tripId;if(!trip||!context().owner||pending.size)return;
  const own=version,seq=++loadId;
  try{const result=await store.list(trip);
   if(own!==version||seq!==loadId||scope!==identity())return;
   const next=new Map(result.map(r=>[key(r),r]));
   if(ready&&!error&&next.size===rows.size&&[...next].every(([k,r])=>JSON.stringify(rows.get(k)?.snapshot)===JSON.stringify(r.snapshot)))return;
   rows=next;ready=true;error='';
  }catch{if(own!==version||seq!==loadId)return;ready=false;rows.clear();error='Ekki tókst að sækja safnið. Opnaðu það aftur til að reyna á ný.'}
  paint();
 }
 async function toggle(r){
  sync();const k=logicalKey(r),trip=context().tripId,own=version;
  if(!ready||pending.has(k)||!trip)return;
  const previous=savedRow(r),remove=!!previous;
  pending.add(k);loadId++;
  // Keep original storage keys. Only an explicit unstar removes the underlying saves.
  const originals=remove?(parisGroups.get(parisKey(r))||[previous]):[];
  if(remove)for(const entry of originals)rows.delete(key(entry));
  else rows.set(key(r),r);
  paint();
  let removed=0;
  try{
   if(remove){
    for(const entry of originals){await store.set(trip,entry,true);removed++}
   }else await store.set(trip,r,false);
   if(own!==version||scope!==identity())return;
   error='';
  }catch{if(own!==version||scope!==identity())return;
   if(previous)for(const entry of originals.slice(removed))rows.set(key(entry),entry);
   else rows.delete(key(r));
   error='Ekki tókst að breyta safninu. Reyndu aftur.';if(!dialog.open)dialog.showModal()}
  finally{if(own===version){pending.delete(k);paint()}}
 }
 function reset(){version++;loadId++;scope='';rows.clear();pending.clear();ready=false;error='';if(dialog.open)dialog.close();paint()}
 function open(){sync();dialog.showModal();paint();refresh()}
 outer.onclick=inner.onclick=open;close.onclick=()=>dialog.close();filter.onchange=paint;
 dialog.onclose=()=>{if(dialog.open)return;photos?.reset();list.replaceChildren()};
 window.addEventListener('focus',refresh);
 // Refresh while the trip is visible, including changes from the other device.
 setInterval(()=>{if(!document.hidden&&outer.getClientRects().length)refresh()},30000);
 paint();return {star,refresh,reset,contextChanged(){if(scope!==identity())refresh()}};
}};
