// Offline public catalogues. Only the matching region/category is requested.
(function(){
 'use strict';
 const cache=new Map();
 const cc='https://creativecommons.org/licenses/by/4.0/';
 const catalogues=[
  ['teide-routes','wmt','ES',[-17,27.9,-16,28.7]],
  ['hub','hub','IT',[10.3,46.2,12.6,47.2]],
  ['roma','mic','IT',[12.2,41.65,12.8,42.1]],
  ['napoli','mic','IT',[14.1,40.77,14.4,40.95]],
  ['wmt','wmt','IT',[11.8,40.4,15,42.6]],
  ['odh','odh','IT',[10.3,46.2,12.6,47.2]],
  ['madrid','madrid','ES',[-3.9,40.3,-3.5,40.6]]
 ];
 function applies(provider,key,filter){
  if(provider==='hub')return ['food','practical','sights','outdoors','webcams'].includes(key);
  if(provider==='mic')return key==='sights'||(key==='practical'&&filter==='all');
  if(provider==='madrid')return (key==='events'&&['market','all'].includes(filter))||
   (key==='food'&&filter==='all')||(key==='practical'&&['all','groceries'].includes(filter));
  return key==='outdoors'&&filter==='all';
 }
 function load(file,provider){
  if(!cache.has(file))cache.set(file,fetch('./nearby-'+file+'.json?v='+(file==='hub'?'4':'3'),{cache:'no-cache',
   credentials:'omit',signal:AbortSignal.timeout(8000),redirect:'error'
  }).then(async response=>{
   if(!response.ok)throw Error('unavailable');
   const data=await response.json();
   if(data.provider!==provider||!Array.isArray(data.rows)||!data.credit||
      !/^\d{4}-\d{2}-\d{2}$/.test(data.date)||!Number.isFinite(Date.parse(data.date)))throw Error('catalogue');
   return data;
  }).catch(()=>{cache.delete(file);return null}));
  return cache.get(file);
 }
 function geometry(record){
  if(record?.provider!=='wmt'||!Array.isArray(record.lines))return [];
  return record.lines.map(encoded=>{
   let x=0,y=0,i=0;
   function delta(){
    let n=0,bits=0,b;
    do{
     b=encoded.charCodeAt(i++)-63;
     if(!(b>=0&&b<=63)||bits>25)throw Error('line');
     n|=(b&31)<<bits;bits+=5;
    }while(b>=32);
    return n&1?-(n+1)/2:n/2;
   }
   const points=[];
   while(i<encoded.length){
    x+=delta();y+=delta();
    if(!(x>=1180000&&x<=1500000&&y>=4040000&&y<=4260000)&&!(x>=-1700000&&x<=-1600000&&y>=2790000&&y<=2870000))throw Error('coordinate');
    points.push([x/1e5,y/1e5]);
   }
   if(points.length<2)throw Error('segment');
   return points;
  });
 }
 function nearest(record,center,distance){
  // Project onto individual segments only. Never bridge a gap or infer a trailhead.
  const scale=Math.cos(center[1]*Math.PI/180);
  let closest=null,min=Infinity;
  for(const line of geometry(record)){
   for(let i=1;i<line.length;i++){
    const [x,y]=line[i-1],dx=line[i][0]-x,dy=line[i][1]-y;
    const t=Math.max(0,Math.min(1,((center[0]-x)*dx*scale*scale+(center[1]-y)*dy)/(dx*dx*scale*scale+dy*dy||1)));
    const point=[x+t*dx,y+t*dy],d=distance(center,point);
    if(d<min){closest=point;min=d}
   }
  }
  return closest;
 }
 function source(row,provider){
  const id=encodeURIComponent(row.id.slice(provider.length+1));
  if(provider==='hub'&&row.camera)return 'https://tourism.api.opendatahub.com/v1/WebcamInfo/'+id;
  if(provider==='mic')return 'https://www.dati.gov.it/opendata/api/3/action/package_show?id=f43f148b-01fb-406d-8337-b92f8dbb6543';
  if(provider==='madrid')return 'https://datos.madrid.es/dataset/200967-0-mercados';
  if(provider==='odh'||provider==='hub')return 'https://tourism.api.opendatahub.com/v1/ODHActivityPoi/'+id;
  return 'https://www.openstreetmap.org/relation/'+id;
 }
 function seasonMatches(row,start,end){
  if(!row.season||!start)return true;
  // Exclude the opposite season, without assuming exact opening dates.
  const first=new Date(start+'T00:00:00Z'),last=new Date((end||start)+'T00:00:00Z');
  if(!Number.isFinite(+first)||!Number.isFinite(+last)||last<first)return true;
  const opposite=row.season==='summer'?[11,0,1]:[5,6,7];
  for(first.setUTCDate(1);first<=last;first.setUTCMonth(first.getUTCMonth()+1)){
   if(!opposite.includes(first.getUTCMonth()))return true;
  }
  return false;
 }
 function search(key,center,country,options,distance,start,end){
  if(options.cuisines.length)return null;
  const [x,y]=center;
  const datasets=catalogues.filter(([,provider,code,[w,s,e,n]])=>
   (!country||country===code)&&applies(provider,key,options.subtype)&&
   x>=w-.3&&x<=e+.3&&y>=s-.19&&y<=n+.19);
  if(!datasets.length)return null;
  if(datasets.length===1)return lookup(datasets[0]);
  return Promise.all(datasets.map(lookup)).then(groups=>groups.every(g=>!g)?null:
   groups.flatMap(g=>g||[]).filter((r,i,list)=>r.provider!=='odh'||!list.some(x=>x.provider==='hub'&&x.source===r.source)).sort((a,b)=>a.distance_m-b.distance_m));
  function lookup(dataset){
  const [file,provider,code,[w,s,e,n]]=dataset;
  return load(file,provider).then(data=>{
   if(!data)return null;
   const results=[],seen=new Set();
   for(const row of data.rows){
    if(!row?.name||!row.id?.startsWith(provider+'-')||seen.has(row.id))continue;
    if(provider==='hub'){
     if(!row.labels?.[key]||!/^hub-[A-Za-z0-9_-]{3,100}$/.test(row.id))continue;
     if(options.subtype!=='all'&&!row.filters?.[key]?.includes(options.subtype))continue;
     if(key==='webcams'&&(!/^https:\/\/www\.feratel\.com\/en\/webcams\/italy\/[a-z0-9/-]+-\d+$/.test(row.camera)||
        !row.id.endsWith('_'+row.camera.split('-').at(-1))))continue;
    }
    if(provider==='mic'&&key==='practical'&&row.filter!=='library')continue;
    if(provider==='madrid'){
     if(key!=='events'&&!row.products?.length)continue;
     if(window.NearbyReviewed?.marketStatus?.({marketDays:row.days},start,end||start)==='outside')continue;
    }
    if(provider!=='hub'&&key==='sights'&&options.subtype!=='all'&&row.filter!==options.subtype)continue;
    if(!seasonMatches(row,start,end))continue;
    const record={...row,provider,...(provider==='hub'?{label:row.labels[key]}:{}),credit:data.credit,date:data.date,retrieved:data.retrieved===true,source:source(row,provider),
     license:provider==='wmt'?'https://opendatacommons.org/licenses/odbl/1-0/':
      ['odh','hub'].includes(provider)?'https://creativecommons.org/publicdomain/zero/1.0/':cc};
    let position;
    try{position=provider==='wmt'?nearest(record,center,distance):[row.x,row.y]}catch{continue}
    if(!position)continue;
    const [longitude,latitude]=position;
    if(!Number.isFinite(longitude)||!Number.isFinite(latitude)||longitude<w||longitude>e||latitude<s||latitude>n)continue;
    const d=distance(center,position);
    if(d>options.radiusKm*1000)continue;
    seen.add(row.id);
    results.push({id:row.id,name:row.name,provider:row.camera?'feratel':provider,country:code,longitude,latitude,distance_m:Math.round(d),
     source:row.camera||record.source,record,marketDays:row.days,referenceOnly:provider==='wmt',
     kind:row.camera?'webcam':row.trail|| (provider==='hub'?(key==='sights'?'sight':key):key==='events'?'market':key==='outdoors'?(row.label==='Hjólaleið'?'bicycle_trail':'walking_trail'):'sight')});
   }
   return results.sort((a,b)=>a.distance_m-b.distance_m||a.id.localeCompare(b.id));
  });
 }
 }
 function matching(places,p,distance){
  const norm=v=>String(v||'').normalize('NFC').trim().toLowerCase().replace(/\s+/g,' ');
  const found=places.filter(r=>{
   if(p.country&&p.country.toUpperCase()!==r.country)return false;
   if(r.record.camera)return p.kind==='webcam'&&p.source===r.source;
   if(r.record.trail)return p.kind===r.kind&&p.source===r.source;
   if(r.provider==='wmt')return p.source===r.source&&p.kind===r.kind;
   if(r.provider==='odh'||(r.kind==='market'&&(p.kind!=='market'||p.range||p.dates)))return false;
   if(norm(r.name)!==norm(p.name)||distance([r.longitude,r.latitude],[p.longitude,p.latitude])>20)return false;
   const a=norm(r.record.address).split(' - ')[0],b=norm(p.address);
   return !a||!b||b===norm(r.record.address)||b===a||b.startsWith(a+',');
  });
  return found.length===1?found[0]:null;
 }
 function render(parent,p,node,info,dateLine){
  const r=p.record;
  if(!r||!['mic','madrid','wmt','odh','hub'].includes(r.provider))return;
  const link=(label,url)=>{
   const a=node('a',label);
   if(/^https:\/\//.test(url)){a.href=url;a.rel='noopener noreferrer';a.target='_blank'}
   return a;
  };
  const wrap=node('div',null,'nearby-open-record');
  const text=(value,cls='notice')=>{const line=node('p',value,cls);wrap.append(line);return line};
  if(r.provider!==p.provider)text(r.label);
  if(Date.now()-Date.parse(r.date)>90*86400000){
   text('Eldri skráning. Meira en 90 dagar eru frá dagsetningu gagnaskrár.');
  }
  if(r.address&&r.address!==p.address&&r.address!==p.description)text(r.address);
  if(r.products?.length)text('Vöruflokkar í lýsingu borgarinnar: '+r.products.join(', ')+'.');
  if(r.provider==='hub'){
   if(r.camera)text('Tengill hjá feratel. Virkni útsendingar er óstaðfest.');
   else if(r.trail)text('Skráður upphafspunktur'+(r.season==='summer'?' · sumarleið':r.season==='winter'?' · vetrarleið':'')+'. Færð og opnun óstaðfest.');
   else text('Skráning hjá Open Data Hub · heiti úr enskri skrá. Opnun og framboð óstaðfest.');
  }else if(r.provider==='wmt'){
   text('Leiðarlengd: '+(r.metres/1000).toLocaleString('is-IS',{maximumFractionDigits:2})+' km.');
   text('Punkturinn sýnir næsta hluta leiðarinnar. Upphaf og færð eru óstaðfest. Bil geta verið í línunni.');
  }else if(r.provider==='odh'){
   text('Skráður upphafspunktur · '+(r.season==='summer'?'sumarleið':'vetrarleið')+'. Færð og opnun óstaðfest.');
  }else{
   if(r.hours&&/^[0-9:., –-]+$/.test(r.hours))text('Skráðir tímar · '+r.hours);
   if(r.hours)text('Staðfestið opnun hjá staðnum fyrir heimsókn.');
  }
  if(r.text&&['is','en'].includes(r.language)){
    const details=node('details');
    const original=node('p',r.text);
    original.lang=r.language;
    details.append(node('summary',r.language==='en'?'Lýsing · Á ensku':'Lýsing'),original);
    wrap.append(details);
  }
  if(r.provider==='mic')text('Hnit menningarstaðar. Inngangur óstaðfestur.');
  if(r.provider==='wmt'){
   text('').append(link('© OpenStreetMap contributors','https://www.openstreetmap.org/copyright'),
    ' · ',link('Waymarked Trails · ODbL',r.source));
  }
  wrap.append(dateLine((r.updated||r.provider==='madrid'&&!r.retrieved?'Skrá uppfærð ':'Sótt ')+(r.updated||r.date),'notice'));
  wrap.append(info(r.text?'Gögn og texti':r.provider==='hub'?'Staðargögn':'Leiðargögn',dialog=>{
   if(r.provider!=='wmt')dialog.append(link(r.credit,r.source));
   if(r.provider==='hub')for(const id of r.aliases||[]){
    if(/^hub-[A-Za-z0-9_-]{3,100}$/.test(id))dialog.append(' · ',link('Tengd skrá ↗',source({id},'hub')));
   }
   const id=r.provider==='mic'?'DBUnico.'+r.id.slice(4):r.id;
   dialog.append(node('p',id+' · Útdráttur og staðfærð flokkun.'));
   dialog.append(link('Leyfi ↗',r.license));
   if(r.provider==='wmt')dialog.append(' · ',link('Leiðargögn',new URL(p.country==='ES'?'./nearby-teide-routes.json':'./nearby-wmt.json',location.href).href));
  }));
  wrap.style.overflowWrap='anywhere';
  parent.append(wrap);
 }
 function saved(parent,key,p,node,info,distance,dateLine,updateLabel){
  if(p.record&&p.record.provider!=='hub'){render(parent,p,node,info,dateLine);return}
  // Enrich older point snapshots in memory only, never write to a user's trip.
  if(!['sights','practical','food','events','outdoors','webcams'].includes(key)||p.subject||
     (key==='events'&&p.kind!=='market')||!Number.isFinite(p.longitude)||!Number.isFinite(p.latitude))return;
  const options={subtype:'all',radiusKm:1,cuisines:[]};
  const local=search(key,[p.longitude,p.latitude],p.country,options,distance);
  if(p.record?.provider==='hub'){
   // Read the current public facts into the view only. Keep the saved name, notes and key.
   Promise.resolve(local).then(rows=>{
    const fresh=rows?.find(r=>r.record.provider==='hub'&&
     (r.id===p.record.id||r.record.aliases?.includes(p.record.id))&&
     distance([r.longitude,r.latitude],[p.longitude,p.latitude])<=20);
    if(fresh&&p.provider==='hub')updateLabel?.(fresh.record.label);
    render(parent,{...p,record:fresh?.record||p.record},node,info,dateLine);
   }).catch(()=>render(parent,p,node,info,dateLine));
   return;
  }
  local?.then(rows=>{
   if(!rows||!parent.isConnected)return;
   const prior={...p,address:p.address||p.description};
   const match=matching(rows,prior,distance);
   if(match)render(parent,{...p,record:match.record},node,info,dateLine);
  }).catch(()=>{});
 }
 window.NearbyOpen={refresh(){cache.clear()},search,matching,render,saved,geometry};
})();
