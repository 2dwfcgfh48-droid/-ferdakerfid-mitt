/* Optional discovery thumbnails only. No trip data, credentials or persistent writes. */
(function(){'use strict';
const AGENT='FerdakerfidMitt/155 (https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt)';
const qid=v=>typeof v==='string'&&/^Q[1-9][0-9]{0,14}$/.test(v);
const folded=v=>String(v||'').normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
const values=(e,p)=>{const a=(e?.claims||e?.statements||{})[p]||[];const live=a.filter(x=>x.rank!=='deprecated'&&x.mainsnak?.snaktype==='value');return (live.some(x=>x.rank==='preferred')?live.filter(x=>x.rank==='preferred'):live).map(x=>x.mainsnak.datavalue?.value)};
const https=(v,host)=>{try{const u=new URL(v);return u.protocol==='https:'&&u.hostname===host&&!u.port&&!u.username&&!u.password?u:null}catch{return null}};
const text=v=>{if(typeof v!=='string'||v.length>20000)return '';const d=document.createElement('template');d.innerHTML=v;d.content.querySelectorAll('script,style,iframe,object').forEach(x=>x.remove());return d.content.textContent.replace(/\s+/g,' ').trim()};
const point=c=>Number.isFinite(c?.latitude)&&Math.abs(c.latitude)<=90&&Number.isFinite(c.longitude)&&Math.abs(c.longitude)<=180;
function distance(a,b){
 const r=x=>x*Math.PI/180,h=Math.sin(r(a.latitude-b.latitude)/2)**2+Math.cos(r(a.latitude))*Math.cos(r(b.latitude))*Math.sin(r(a.longitude-b.longitude)/2)**2;
 return 12742000*Math.asin(Math.sqrt(Math.min(1,h)));
}
const nearby=(e,place,radius)=>{const coordinates=values(e,'P625');return point(place)&&coordinates.length>0&&
 coordinates.every(c=>c?.globe==='http://www.wikidata.org/entity/Q2'&&point(c)&&distance(c,place)<=radius)};
// Wikidata P31, after matching the label and coordinates.
const marketTypes=new Map([['Q18658261','Blómamarkaður'],['Q1188480','Fiskmarkaður'],['Q385870','Flóamarkaður'],['Q2080521','Markaðshöll']]);
const expectedTypes={market:['Q132510',...marketTypes.keys()],event:['Q1656682','Q132241','Q18608583'],webcam:['Q29576']};
function matches(place,e){
 if(!qid(place.wikidata)||e?.id!==place.wikidata||e.type!=='item')return false;
 const names=[...Object.values(e.labels||{}),...Object.values(e.aliases||{}).flat()].map(x=>folded(x?.value));
 if(folded(place.name).length<2||!names.includes(folded(place.name)))return false;
 return nearby(e,place,250);
}
function historicalFacts(entity){
 const facts=[];
 for(const [property,label] of [['P571','Upphafsár samkvæmt heimild'],['P1619','Ár opinberrar opnunar']]){
  const dates=values(entity,property);
  const years=dates.map(date=>{
   const match=typeof date?.time==='string'&&date.time.match(/^\+(\d{4})-/);
   return date?.precision>=9&&date.calendarmodel==='http://www.wikidata.org/entity/Q1985727'&&match
    ?Number(match[1]):null;
  });
  const year=years[0];
  if(!year||year>new Date().getFullYear()||!years.every(value=>value===year))continue;
  const valid=(entity.claims?.[property]||[]).filter(claim=>claim.rank!=='deprecated'&&claim.mainsnak?.snaktype==='value');
  const preferred=valid.some(claim=>claim.rank==='preferred')?valid.filter(claim=>claim.rank==='preferred'):valid;
  const cited=preferred.some(claim=>claim.references?.some(reference=>
   reference.snaks?.P248?.some(snak=>qid(snak.datavalue?.value?.id))||
   reference.snaks?.P854?.some(snak=>{
    try{const url=new URL(snak.datavalue?.value);return url.protocol==='https:'&&!url.username&&!url.password}
    catch{return false}
   })
  ));
  if(cited)facts.push({label:label+': '+year, url:'https://www.wikidata.org/wiki/'+entity.id+'#'+property});
 }
 return facts;
}
function creditName(raw,full){
 const template=document.createElement('template');template.innerHTML=raw;
 const names=[...new Set([...template.content.querySelectorAll('a[href]')].flatMap(a=>{
  const href=a.getAttribute('href');
  try{
   const url=new URL(href,'https://commons.wikimedia.org'),label=a.textContent.trim();
   const authorLink=a.relList.contains('author')||
    (url.hostname==='commons.wikimedia.org'&&url.pathname.startsWith('/wiki/User:'))||
    (['www.flickr.com','flickr.com'].includes(url.hostname)&&/^\/people\/[^/]+\/?$/.test(url.pathname));
   return authorLink&&href&&url.protocol==='https:'&&!url.username&&!url.password&&!url.port&&label.length>1&&label.length<=88?[label]:[];
  }catch{return []}
 }))];
 return names.length===1?names[0]:full.length<=88?full:'';
}
function creditLinks(fields){
 const links=new Map();
 for(const raw of fields){
  if(typeof raw!=='string'||raw.length>20000)continue;
  const frame=document.createElement('template');frame.innerHTML=raw;
  for(const a of frame.content.querySelectorAll('a[href]')){
   try{
    const url=new URL(a.getAttribute('href'),'https://commons.wikimedia.org'),label=a.textContent.replace(/\s+/g,' ').trim();
    if(url.protocol==='https:'&&!url.username&&!url.password&&!url.port&&label)links.set(url.href,label);
   }catch{}
  }
 }
 return [...links];
}
// Only move familiar credit forms. Unrecognized instructions keep their local disclosure.
function ordinaryCredit(raw,author,license,links){
 if(!raw)return true;
 const value=text(raw);
 if(!value)return false;
 if(value==='Own work')return true;
 if(/^Photograph by [\p{Lu}][\p{L}’-]*(?: [\p{Lu}][\p{L}’-]*){1,4} \((?:www\.)?[a-z0-9.-]+\.[a-z]{2,}\)$/u.test(value))return true;
 let rest=value.replace(/^Photograph by /i,'').replace(/^©\s*(?:\d{4}\s*)?/,'');
 if(!author||!rest.includes(author))return false;
 rest=rest.replace(author,'').replace(license,'').replace('Wikimedia Commons','');
 for(const [,label] of links)if(/^(?:www\.)?[a-z0-9.-]+\.[a-z]{2,}$/i.test(label))rest=rest.replace(label,'');
 return /^[\s(),./·–—-]*$/.test(rest);
}
function linkedCommonsAuthor(raw,author){
 const links=creditLinks([raw]);
 if(!author||text(raw)!==author||links.length!==1||links[0][1]!==author)return false;
 const url=new URL(links[0][0]);
 if(url.hostname!=='commons.wikimedia.org')return false;
 const user='User:'+author.replaceAll(' ','_');
 return url.pathname==='/wiki/'+user||
  (url.pathname==='/w/index.php'&&url.searchParams.get('title')===user);
}
function metadata(data,file){
 const pages=data?.query?.pages;if(!Array.isArray(pages)||pages.length!==1)return null;
 const p=pages[0],i=p.imageinfo?.[0],m=i?.extmetadata||{};
 if(p.missing||p.invalid||p.ns!==6||p.title?.replaceAll('_',' ')!=='File:'+file.replaceAll('_',' ')||!Number.isInteger(p.pageid)||!['image/jpeg','image/png','image/webp'].includes(i?.mime))return null;
 const source=https(i.descriptionurl,'commons.wikimedia.org'),thumb=https(i.thumburl,'upload.wikimedia.org')||https(i.thumburl,'thumb.wikimedia.org');
 if(!source||!thumb||!source.pathname.startsWith('/wiki/File:')||!thumb.pathname.startsWith('/wikipedia/commons/'))return null;
 let sourceFile;try{sourceFile=decodeURIComponent(source.pathname.slice('/wiki/File:'.length)).replaceAll('_',' ')}catch{return null}
 if(sourceFile!==file.replaceAll('_',' '))return null;
 const fullAuthor=text(m.Artist?.value),license=text(m.LicenseShortName?.value);
 const rawLicense=m.LicenseUrl?.value;
 const canonicalDedication=/^https?:\/\/creativecommons\.org\/publicdomain\/zero\/1\.0(?:\/deed(?:\.[a-zA-Z-]{2,18})?)?\/?$/;
 const url=license==='CC0'&&canonicalDedication.test(rawLicense)?
  new URL('https://creativecommons.org/publicdomain/zero/1.0/'):https(rawLicense,'creativecommons.org');
 const match=url?.pathname.match(/^\/licenses\/(by|by-sa)\/(1\.0|2\.0|2\.5|3\.0|4\.0)\/?$/);
 const cc0=license==='CC0'&&/^\/publicdomain\/zero\/1\.0\/?$/.test(url?.pathname||'')&&
  m.AttributionRequired?.value==='false';
 const attributionLicense=match&&license==='CC '+match[1].toUpperCase()+' '+match[2];
 if(!fullAuthor||(!attributionLicense&&!cc0)||url.search||url.hash||text(m.Restrictions?.value))return null;
 const author=creditName(m.Artist.value,fullAuthor);
 const fields=[m.Artist?.value,m.Attribution?.value,m.Credit?.value,m.CopyrightNotice?.value];
 const standardUsage='Creative Commons Attribution-Share Alike 3.0';
 if(license==='CC BY-SA 3.0'){
  if(m.UsageTerms?.value!==standardUsage)fields.push(m.UsageTerms?.value);
  fields.push(m.Permission?.value);
 }
 const details=[...new Set([fullAuthor,...fields.slice(1)]
  .map(value=>value===fullAuthor?fullAuthor:text(value)).filter(value=>value&&value!==author))];
 const title=text(m.ObjectName?.value)||file;
 const links=creditLinks(fields);
 const listCredit=fields.every(raw=>ordinaryCredit(raw,author,license,links));
 const unportedCredit=license==='CC BY-SA 3.0'&&
  (rawLicense==='https://creativecommons.org/licenses/by-sa/3.0'||rawLicense==='https://creativecommons.org/licenses/by-sa/3.0/')&&
  m.License?.value==='cc-by-sa-3.0'&&m.UsageTerms?.value===standardUsage&&m.AttributionRequired?.value==='true'&&
  !m.Permission?.value&&listCredit&&linkedCommonsAuthor(m.Artist.value,author);
 // This standard request specifies the byline, without requiring inline placement.
 const byline=author+' - commons.wikimedia.org';
 const requested=license==='CC BY-SA 3.0'&&author&&m.License?.value==='cc-by-sa-3.0'&&
  m.UsageTerms?.value===standardUsage&&fields.slice(0,4).every(raw=>ordinaryCredit(raw,author,license,links))&&
  text(m.Permission?.value)==='If this file is used outside of the Wikipedia projects, then please use the following: Attribution: '+byline+' - CC-BY-SA-3. or '+byline;
 const eventInfo=requested||unportedCredit||(listCredit&&!m.Permission?.value&&
  (cc0||(['CC BY-SA 4.0','CC BY 4.0'].includes(license)&&
   (!m.UsageTerms?.value||['Creative Commons Attribution 4.0','Creative Commons Attribution-Share Alike 4.0'].includes(m.UsageTerms.value)))));
 return {file,eventInfo,byline:requested?byline:null,bylineRequest:requested?text(m.Permission.value):null,listCredit,unportedCredit,pageid:p.pageid,url:thumb.href,source:source.href,author,title,details,links,license,licenseUrl:url.href};
}
let localCreditId=0;
function mount({host,addCredit,sourceInfo,thumbnailWidth=240,allowSecondaryImage=false}){
 const cache=new Map(),cooldowns=new Map();let queue=[],running=false,epoch=0,active=null,lastCall=0,notice=null,depictionSearches=0,identitySearches=0;
 const observer=typeof IntersectionObserver==='function'?new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){observer.unobserve(e.target);const job=jobs.get(e.target);if(job){jobs.delete(e.target);queue.push(job)}}pump()},{rootMargin:'120px'}):null;
 // Measure only the two closed headers. Expanded text must never resize a photo.
 const eventSizes=typeof ResizeObserver==='function'?new ResizeObserver(entries=>{
  const groups=new Set(entries.map(({target})=>target.closest('.nearby-event-card')?.parentElement));
  for(const group of groups){
   if(!group?.isConnected)continue;
   const sizes=[];
   for(const card of group.querySelectorAll(':scope > .nearby-event-card:has(> .nearby-photo-frame)')){
    const first=card.querySelector('.nearby-result-overview').getBoundingClientRect().height;
    const second=card.querySelector('.nearby-event-more>summary').getBoundingClientRect().height;
    if(first&&second)sizes.push({card,first,second});
   }
   const height=Math.ceil(Math.max(0,...sizes.map(s=>s.first+s.second)));
   for(const {card,first,second} of sizes){
    card.style.setProperty('--event-height',height+'px');
    card.style.setProperty('--event-first-gap',(height-first)+'px');
    card.style.setProperty('--event-last-gap',(height-first-second)+'px');
   }
  }
 }):null;
 let jobs=new WeakMap();
 function problem(){if(notice||host.hidden)return;notice=document.createElement('p');notice.className='notice nearby-photo-status';notice.textContent='Ekki tókst að sækja staðarmyndir. Staðalistinn er áfram aðgengilegur.';const anchor=host.querySelector('.nearby-results');if(anchor)anchor.after(notice);else host.append(notice)}
 function api(site,params,signal){
  const u=new URL('https://'+site+'/w/api.php');u.search=new URLSearchParams({...params,format:'json',origin:'*',maxlag:'5'});
  return read(u,signal);
 }
 async function read(u,signal){
  const wait=Math.max(0,300-(Date.now()-lastCall));if(wait)await new Promise(resolve=>setTimeout(resolve,wait));if(signal.aborted)throw new DOMException('Aborted','AbortError');
  const site=u.hostname,endpoint=site+u.pathname;
  if([site,endpoint].some(key=>Date.now()<(cooldowns.get(key)||0)))throw Error('cooldown');lastCall=Date.now();
  const headers=u.pathname==='/w/api.php'?{'Api-User-Agent':AGENT}:undefined;
  const timeout=setTimeout(()=>active?.abort(),25000);
  try{const r=await fetch(u.href,{signal,credentials:'omit',referrerPolicy:'no-referrer',headers});
   if(r.status===429||r.status===503){const raw=r.headers.get('Retry-After'),seconds=Number(raw),date=Date.parse(raw);cooldowns.set(site,Date.now()+Math.min(3600000,Math.max(60000,Number.isFinite(seconds)&&seconds>0?seconds*1000:Number.isFinite(date)?date-Date.now():60000)));throw Error('cooldown')}
   if(!r.ok)throw Error('provider');
   const reader=r.body?.getReader();if(!reader)throw Error('empty');let size=0;const parts=[];
   try{for(;;){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>2000000)throw Error('large');parts.push(value)}}finally{await reader.cancel().catch(()=>{})}
   const bytes=new Uint8Array(size);let offset=0;for(const p of parts){bytes.set(p,offset);offset+=p.byteLength}const d=JSON.parse(new TextDecoder().decode(bytes));if(d.error){if(d.error.code==='maxlag')cooldowns.set(endpoint,Date.now()+60000);if(d.error.code==='ratelimited')cooldowns.set(site,Date.now()+60000);throw Error('provider')}return d;
  }finally{clearTimeout(timeout)}
 }
 async function record(id,props,signal){
  try{
   const url=new URL('https://www.wikidata.org/wiki/Special:EntityData/'+id+'.json');
   const value=(await read(url,signal)).entities?.[id];
   if(value?.id===id&&value.type==='item')return value;
  }catch(error){if(signal.aborted||Date.now()<(cooldowns.get('www.wikidata.org')||0))throw error}
  return (await api('www.wikidata.org',{action:'wbgetentities',ids:id,...props},signal)).entities?.[id];
 }
 const validFile=f=>typeof f==='string'&&f.length>0&&f.length<=250&&!/[|#\u0000-\u001f]/.test(f);
 async function checkedPhoto(file,place,requireDepiction,signal){
  const info=await api('commons.wikimedia.org',{action:'query',formatversion:'2',titles:'File:'+file,
   prop:'imageinfo',iiprop:'url|mime|extmetadata',iiurlwidth:thumbnailWidth===960?'960':'240',
   iiextmetadatalanguage:'en'},signal);
  const photo=metadata(info,file);
  if(!photo)return null;
  const id='M'+photo.pageid;
  const media=await api('commons.wikimedia.org',{action:'wbgetentities',ids:id,props:'claims'},signal);
  const entity=media.entities?.[id];
  if(entity?.id!==id||entity.type!=='mediainfo')return null;
  const depicts=values(entity,'P180').map(value=>value?.id).filter(qid);
  if(depicts.includes(place.wikidata)||(!requireDepiction&&!depicts.length))return photo;
  // An overview may depict landmarks inside the verified city. Never use this on listing cards.
  if(!place.overview||requireDepiction||depicts.length!==1)return null;
  const landmark=await record(depicts[0],{props:'claims'},signal);
  return landmark?.id===depicts[0]&&landmark.type==='item'&&nearby(landmark,place,5000)&&
   values(landmark,'P131').some(value=>value?.id===place.wikidata)?photo:null;
 }
 async function resolvePlace(place,signal){
  identitySearches++;
  const language={DK:'da',IS:'is',SI:'sl',PT:'pt',SE:'sv',BE:'fr',FR:'fr',AT:'de',DE:'de',IT:'it',ES:'es',FI:'fi',NL:'nl',CH:'de'}[place.country]||'en';
  const ids=new Set();
  for(const lang of new Set([language,'en'])){
   try{
    const exact=await api(lang+'.wikipedia.org',{action:'query',formatversion:'2',titles:place.name,
     redirects:'1',prop:'pageprops'},signal);
    const article=exact.query?.pages?.[0],id=article?.pageprops?.wikibase_item;
    if(article?.ns===0&&article.pageprops?.disambiguation===undefined&&qid(id))ids.add(id);
   }catch(error){if(signal.aborted)throw error}
  }
  // Include local aliases even when a same-name Wikipedia title points elsewhere.
  if(!ids.size||place.knowledgeCategory==='events'){
   const found=await api('www.wikidata.org',{action:'wbsearchentities',search:place.name,language,type:'item',limit:'3'},signal);
   for(const candidate of (found.search||[]).slice(0,3))if(qid(candidate.id))ids.add(candidate.id);
  }
  let verified=null;
  const types=Object.hasOwn(expectedTypes,place.kind)?expectedTypes[place.kind]:null;
  for(const id of ids){
   const entity=await record(id,place.knowledgeCategory==='events'?
    {props:'labels|aliases|descriptions|claims|sitelinks',sitefilter:'iswiki|enwiki'}:{props:'labels|aliases|claims'},signal);
   if(!matches({...place,wikidata:id},entity)||types&&!values(entity,'P31').some(value=>types.includes(value?.id)))continue;
   if(verified)return null;
   verified=entity;
  }
  return verified;
 }
 async function load(place,signal,knownEntity,showReference){
  const key=JSON.stringify([place.wikidata,place.name,place.latitude,place.longitude,place.knowledgeCategory,place.kind,place.source,place.overview,place.subject,Boolean(showReference)]),saved=cache.get(key);
  if(saved&&saved.until>Date.now()){if(saved.reference)showReference?.(saved.reference);return saved.value}
  const props=showReference?{props:'labels|aliases|descriptions|claims|sitelinks',sitefilter:'iswiki|enwiki'}:{props:'labels|aliases|claims'};
  const discovered=!qid(place.wikidata);
  if(discovered&&identitySearches>=6)return null;
  const entity=knownEntity||(discovered?await resolvePlace(place,signal):await record(place.wikidata,props,signal));
  let photo=null,reference=null;
  if(discovered&&entity)place={...place,wikidata:entity.id};
  if(entity&&(place.subject||matches(place,entity))){
   if(place.knowledgeCategory==='events'&&!place.subject&&
      expectedTypes[place.kind]&&!values(entity,'P31').some(type=>expectedTypes[place.kind]?.includes(type?.id)))return null;
   if(showReference){
    const article=['iswiki','enwiki'].find(site=>typeof entity.sitelinks?.[site]?.title==='string'&&entity.sitelinks[site].title.trim());
    const notes=await window.NearbyCulture?.reviewedNotes(entity.id,place.knowledgeCategory,place.country)||[];
    reference={entity:place.knowledgeCategory==='events'?entity:null,article:null,facts:historicalFacts(entity),reviewed:notes.filter(note=>!note.section),
     heritage:window.NearbyCulture?.heritageNotes(entity)||[]};
    if(article){
     const title=encodeURIComponent(entity.sitelinks[article].title.trim().replaceAll(' ','_'));
     reference.article={url:'https://'+article.slice(0,2)+'.wikipedia.org/wiki/'+title,
      label:article==='iswiki'?'Fróðleikur á íslensku ↗':'Fróðleikur á ensku ↗'};
    }
    showReference(reference);
   }
   const files=values(entity,'P18').filter(validFile);
   const normal=(entity.claims?.P18||[]).filter(claim=>claim.rank==='normal'&&claim.mainsnak?.snaktype==='value')
    .map(claim=>claim.mainsnak.datavalue?.value).filter(validFile);
   // Ambiguous image statements need independent evidence of the subject.
   const multiple=files.length>1&&place.knowledgeCategory==='events'&&!place.subject;
   const primary=multiple?files.slice(0,3):files.length===1?files:[];
   if(!multiple&&primary.length&&(allowSecondaryImage||place.knowledgeCategory==='events')&&normal.length===1&&normal[0]!==files[0])primary.push(normal[0]);
   for(const file of primary){
    photo=await checkedPhoto(file,place,multiple||discovered||Boolean(place.subject),signal);
    if(photo)break;
   }
   // A free lead image on the exact linked article is another candidate.
   // Require Commons to confirm both the rights and the depicted market.
   if(!photo&&place.kind==='market'&&reference?.article){
    const site=entity.sitelinks.iswiki?.title?'is':'en';
    const title=entity.sitelinks[site+'wiki'].title;
    try{
     const result=await api(site+'.wikipedia.org',{action:'query',formatversion:'2',titles:title,prop:'pageprops'},signal);
     const article=result.query?.pages?.[0],file=article?.pageprops?.page_image_free?.replaceAll('_',' ');
     if(article?.ns===0&&article.pageprops?.wikibase_item===entity.id&&validFile(file)&&!primary.includes(file))
      photo=await checkedPhoto(file,place,true,signal);
    }catch(error){if(signal.aborted)throw error}
   }
   if(!photo&&depictionSearches<6&&!signal.aborted){
    depictionSearches++;
    const result=await api('commons.wikimedia.org',{action:'query',list:'search',srnamespace:'6',
     srlimit:'2',srprop:'',srsearch:'haswbstatement:P180='+place.wikidata},signal);
    for(const item of (result.query?.search||[]).slice(0,2)){
     const file=item.ns===6&&typeof item.title==='string'&&item.title.startsWith('File:')&&item.title.slice(5);
     if(!validFile(file)||primary.includes(file))continue;
     photo=await checkedPhoto(file,place,true,signal);
     if(photo)break;
    }
   }
  }
  if(signal.aborted)throw new DOMException('Aborted','AbortError');cache.set(key,{value:photo,reference,until:Date.now()+(photo?3600000:600000)});if(cache.size>200)cache.delete(cache.keys().next().value);return photo;
 }
 function display(job,photo){
  const {overview,card,own,place}=job;if(own!==epoch||!overview.isConnected||host.hidden)return;
  const image=new Image();image.className='nearby-place-photo';image.width=104;image.height=78;image.alt='';image.decoding='async';image.referrerPolicy='no-referrer';
  image.onload=()=>{if(own!==epoch||!overview.isConnected||host.hidden)return;const frame=document.createElement('span');frame.className='nearby-photo-frame';frame.append(image);
   const result=card.classList.contains('nearby-result')||(host.classList.contains('nearby-saved')&&typeof place.referenceOnly==='boolean');
   const sightPhoto=result&&place.knowledgeCategory==='sights';
   const owner=card.closest('.nearby-star-card');
   const fill=result||!!owner;
   if(fill){const target=owner||card;target.classList.add('nearby-media-card');target.prepend(frame)}
   else{overview.prepend(frame);overview.classList.add('nearby-result-with-photo')}
   if(card.classList.contains('nearby-event-card')){
    for(const heading of card.querySelectorAll(':scope > details > summary'))eventSizes?.observe(heading);
   }
   const event=card.classList.contains('nearby-event-card');
   const compact=photo.eventInfo;
   const shared=fill&&addCredit&&(photo.eventInfo||(!event&&(sightPhoto
    ? photo.unportedCredit||((photo.license==='CC BY-SA 4.0'||photo.license==='CC BY 4.0')&&photo.listCredit)
    : photo.license==='CC BY-SA 4.0'&&photo.details.length===0)));
   const credit=document.createElement(shared?'li':'details');credit.className='notice nearby-photo-credit';
   if(shared){const name=document.createElement('strong');name.textContent=place.name;credit.append(name);const preview=image.cloneNode();preview.className='nearby-credit-preview';credit.append(preview)}
   const attribution=document.createElement(shared?'p':'summary');
   const link=(label,url)=>{const a=document.createElement('a');a.href=url;a.textContent=label;a.target='_blank';a.rel='noopener noreferrer';return a};
   const label=place.overview?'Yfirlitsmynd af '+place.name+' · ':place.kind==='event'||place.kind==='webcam'?'Heimildarmynd · ':'';
   attribution.append(document.createTextNode(label+(photo.author?'Mynd: '+(compact&&photo.byline||photo.author):'Myndahöfundar')),
    document.createTextNode(' · '),link(photo.license,photo.licenseUrl),document.createTextNode(' · '),link(shared?photo.title:'Heimild',photo.source));
   credit.append(attribution);
   const notes=document.createElement('p');notes.textContent=(shared?'':photo.title+' · ')+(fill&&!card.classList.contains('nearby-event-card')?'Smámynd, skorin að ramma.':'Smámynd.');
   credit.append(notes);
   for(const detail of photo.details){
    if(compact&&photo.byline&&detail===photo.bylineRequest)continue;
    const p=document.createElement('p');p.textContent=detail;credit.append(p)}
   const extras=photo.links.filter(([url])=>url!==photo.source&&url!==photo.licenseUrl);
   if(extras.length){
    const p=document.createElement('p');
    extras.forEach(([url,label],i)=>{if(i)p.append(document.createTextNode(' · '));p.append(link(label,url))});
    credit.append(p);
   }
   if(shared)addCredit(credit,card);else card.append(credit);
   if(!shared&&fill&&(!owner||owner===card)){
    const panel=document.createElement('div');panel.className='nearby-local-credit-body';
    while(attribution.nextSibling)panel.append(attribution.nextSibling);
    panel.hidden=true;card.after(panel);
    // The expanded notes occupy their own row below the unchanged card.
    const notesId='nearby-credit-'+(++localCreditId);
    panel.id=notesId;panel.setAttribute('role','group');panel.setAttribute('aria-label','Myndheimild: '+place.name);attribution.setAttribute('aria-controls',notesId);
    credit.addEventListener('toggle',()=>{panel.hidden=!credit.open});
   }
   if(place.kind==='event'||place.kind==='webcam'){
    const note=document.createElement('p');note.className='notice';
    note.textContent=place.kind==='event'?'Myndin staðfestir ekki núverandi viðburð.':'Myndin staðfestir ekki virkan straum.';
    if(shared)card.append(note);else credit.before(note);
   }
  };
  image.onerror=()=>{if(own===epoch&&overview.isConnected)problem()};image.src=photo.url;
 }
 async function pump(){if(running)return;running=true;try{while(queue.length){const job=queue.shift();if(job.own!==epoch||!job.overview.isConnected)continue;const current=new AbortController();active=current;
   try{const photo=await load(job.place,current.signal,job.entity,job.showReference);if(photo)display(job,photo)}catch(e){if(job.own===epoch)problem()}finally{if(active===current)active=null}
  }}finally{running=false}}
 function watch(place,overview,card,entity,referenceTarget){
   if(!qid(place.wikidata)&&(!place.lookup||!point(place)||typeof place.name!=='string'||place.name.length>180||
      /[|\u0000-\u001f]/.test(place.name)||folded(place.name).length<2))return;
   const job={place,overview,card,entity,own:epoch};
   if(referenceTarget)job.showReference=reference=>{if(job.own!==epoch||!referenceTarget.isConnected||host.hidden)return;
    const add=(item,target)=>{
     const link=document.createElement('a');link.href=item.url;link.textContent=item.label;
     link.target='_blank';link.rel='noopener noreferrer';target.append(link);return link;
    };
    if(reference.entity&&place.kind==='market'){
     const labels=new Set(values(reference.entity,'P31').map(type=>marketTypes.get(type?.id)).filter(Boolean));
     if(labels.size===1)referenceTarget.marketType?.([...labels][0]);
    }
    if(reference.entity)referenceTarget.eventBackground?.(reference.entity);
    if(reference.article&&place.kind!=='market')add(reference.article,referenceTarget).className='btn small';
    for(const fact of reference.facts){
     const line=document.createElement('p');line.className='notice';
     if(sourceInfo){
      line.textContent=fact.label;
      line.append(sourceInfo('Wikidata',entry=>add(fact,entry)));
     }else add(fact,line);
     referenceTarget.before(line);
    }
    for(const note of [...reference.reviewed,...reference.heritage]){
     const line=document.createElement('p');line.className='notice';line.textContent=note.text;
     for(const source of note.sources){
      if(sourceInfo)line.append(sourceInfo('Textaheimild',entry=>add(source,entry)));
      else{line.append(document.createTextNode(' '));add(source,line)}
     }
     referenceTarget.before(line);
    }
   };
   if(observer){jobs.set(overview,job);observer.observe(overview)}
   else queueMicrotask(()=>{if(job.own===epoch&&overview.isConnected){queue.push(job);pump()}});
 }
 return {
  watch,
  watchSubject(entity,title,card,kind){
   if(entity?.type==='item'&&qid(entity.id))watch({wikidata:entity.id,name:title,subject:true,kind},card,card,entity);
  },
  reset(){epoch++;active?.abort();queue=[];jobs=new WeakMap();observer?.disconnect();eventSizes?.disconnect();notice?.remove();notice=null;identitySearches=0;depictionSearches=0}
 };
}
window.NearbyPhotos={mount,historicalFacts};
})();
