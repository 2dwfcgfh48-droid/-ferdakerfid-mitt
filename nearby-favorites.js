/* Shared trip collection. Search remains usable when the collection cannot be read. */
window.NearbyFavorites = { mount({host, button, context, store, categories, showPoints, node, safe, point, reviewedLinks, navigation}) {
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
 const photos=window.NearbyPhotos?.mount({host:dialog});
 let rows=new Map(), scope='', version=0, ready=false, loadId=0, error='';
 const pending=new Set(), stars=new WeakMap();
 const key=r=>JSON.stringify([r.category,r.item_key]);
 const identity=()=>JSON.stringify([context().owner,context().tripId]);
 function sync(){
  if(scope===identity())return;
  scope=identity();version++;loadId++;ready=false;rows.clear();pending.clear();error='';
  if(dialog.open)dialog.close();filter.value='';paint();
 }
 function paintStar(b,r){
  const saved=rows.has(key(r));b.textContent=saved?'★':'☆';
  b.setAttribute('aria-label',(saved?'Fjarlægja úr safni: ':'Geyma til seinna: ')+r.snapshot.name);
  b.setAttribute('aria-pressed',String(saved));b.disabled=!ready||pending.has(key(r));
 }
 function star(parent,category,id,snapshot){
  if(!id||!snapshot.name)return;
  const r={category,item_key:String(id),snapshot}, b=node('button','','btn small nearby-star');
  b.type='button';stars.set(b,r);paintStar(b,r);parent.append(b);
  const own=identity();b.onclick=()=>{if(own===identity())toggle(r)};
 }
 function paint(){
  for(const b of [outer,inner])b.textContent='⭐ Geymt til seinna ('+(ready?rows.size:'…')+')';
  for(const b of host.querySelectorAll('.nearby-star')){const r=stars.get(b);if(r)paintStar(b,r)}
  if(!dialog.open)return;
  photos?.reset();list.replaceChildren();message.textContent=error||(!ready?'Sæki safnið…':'');
  for(const r of rows.values()){
   if(filter.value&&filter.value!==r.category)continue;
   const p=r.snapshot,card=node('article'),details=node('details'),summary=node('summary',p.name);
   const meta=node('p',[p.destination,categories.find(c=>c[0]===r.category)?.[2]].filter(Boolean).join(' · '),'notice');
   details.append(summary);card.append(meta);
   if(p.description)details.append(node('p',p.description));
   function link(label,url){const href=safe(url);if(!href)return;const a=node('a',label,'btn small');a.href=href;a.target='_blank';a.rel='noopener noreferrer';details.append(a)}
   for(const [label,href] of reviewedLinks(p))link(label,href);
   if(point(p)){
    const map=node('button','Sýna á korti','btn small');map.onclick=()=>{dialog.close();showPoints([{...p,id:r.item_key}],true);(document.getElementById('map')||button).scrollIntoView({block:'center'})};details.append(map);
    if(!p.referenceOnly)link('Leiðsögn í Google Maps ↗',navigation(p));
   }
   card.prepend(details);star(card,r.category,r.item_key,p);list.append(card);
   if(!window.NearbyCulture?.savedFoodPicture?.(p,summary))photos?.watch({...p,lookup:true,knowledgeCategory:r.category},summary,card);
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
  sync();const k=key(r),trip=context().tripId,own=version;
  if(!ready||pending.has(k)||!trip)return;
  const previous=rows.get(k),remove=!!previous;
  pending.add(k);loadId++;
  if(remove)rows.delete(k);else rows.set(k,r);
  paint();
  try{await store.set(trip,r,remove);
   if(own!==version||scope!==identity())return;
   error='';
  }catch{if(own!==version||scope!==identity())return;
   if(previous)rows.set(k,previous);else rows.delete(k);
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
