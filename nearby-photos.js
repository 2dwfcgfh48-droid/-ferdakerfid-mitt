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
 if(['events','food'].includes(place.knowledgeCategory)&&
    values(e,'P31').some(t=>['Q79007','Q34442','Q83620','Q515','Q23442','Q2074737'].includes(t?.id)))return false;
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
 // Flickr imports sometimes link only the word “profile” after the actual byline.
 if(names.length===1&&/^(?:profile|user profile)$/i.test(names[0])){
  const byline=full.replace(/\s+(?:user )?profile$/i,'').trim();
  if(byline&&byline!==full&&byline.length<=88)return byline;
 }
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
// Recognize the standard Commons byline independently of placement.
function ordinaryCredit(raw,author,license,links){
 if(!raw)return true;
 const value=text(raw);
 if(!value)return false;
 if(/^Own work[.]?$/i.test(value))return true;
 if(/^Photograph by [\p{Lu}][\p{L}’-]*(?: [\p{Lu}][\p{L}’-]*){1,4} \((?:www\.)?[a-z0-9.-]+\.[a-z]{2,}\)$/u.test(value))return true;
 let rest=value.replace(/^Photograph by /i,'').replace(/^©\s*(?:\d{4}\s*)?/,'');
 if(!author||!rest.includes(author))return false;
 rest=rest.replace(author,'').replace(license,'').replace('Wikimedia Commons','');
 for(const [,label] of links)if(/^(?:www\.)?[a-z0-9.-]+\.[a-z]{2,}$/i.test(label))rest=rest.replace(label,'');
 return /^[\s(),./·–—-]*$/.test(rest);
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
 // Keep every supplied notice. A standard licence name is not a placement request.
 const usage=text(m.UsageTerms?.value);
 const expected=cc0?'CC0':'Creative Commons Attribution'+(match[1]==='by-sa'?'-Share Alike':'')+' '+match[2];
 const standard=!usage||usage===license||[expected,expected+' Generic',expected+' International',expected+' Unported'].includes(usage);
 if(!standard)fields.push(m.UsageTerms.value);
 fields.push(m.Permission?.value);
 const details=[...new Set([fullAuthor,...fields.slice(1)]
  .map(value=>value===fullAuthor?fullAuthor:text(value)).filter(value=>value&&value!==author))];
 const title=text(m.ObjectName?.value)||file;
 const links=creditLinks(fields);
 const ordinary=fields.slice(0,4).every(raw=>ordinaryCredit(raw,author,license,links));
 // This standard request specifies the byline, without requiring inline placement.
 const byline=author+' - commons.wikimedia.org';
 const requested=license==='CC BY-SA 3.0'&&author&&m.License?.value==='cc-by-sa-3.0'&&
  usage===expected&&ordinary&&
  text(m.Permission?.value)==='If this file is used outside of the Wikipedia projects, then please use the following: Attribution: '+byline+' - CC-BY-SA-3. or '+byline;
 // Attribution alone does not prescribe where to display it. Keep the original clause for review.
 const placement=/\b(?:beside|next to|adjacent to|alongside|below|underneath|under|above|on) (?:the |this |each )?(?:photo(?:graph)?|image|picture)\b/i;
 const inlineReason=fields.map(value=>text(value)).find(value=>
  value.split(/[.!?;]\s+/).some(sentence=>placement.test(sentence)&&
   /\b(?:credit|attribution|byline|names?|author|photographer)\b/i.test(sentence)&&
   /\b(?:must|shall|required|display|show|include|place|print|give|put)\b/i.test(sentence)&&
   !/\b(?:not|optional|may|needn't|preferably)\b/i.test(sentence)));
 const inline=!!inlineReason;
 return {file,inline,inlineReason,byline:requested?byline:null,bylineRequest:requested?text(m.Permission.value):null,
  width:i.thumbwidth,height:i.thumbheight,pageid:p.pageid,url:thumb.href,source:source.href,author,title,details,links,license,licenseUrl:url.href};
}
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
  try{const r=await fetch(u.href,{signal,cache:'no-cache',credentials:'omit',referrerPolicy:'no-referrer',headers});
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
   prop:'imageinfo',iiprop:'url|mime|extmetadata',iiurlwidth:(place.foodCover||thumbnailWidth===960)?'960':'240',
   iiextmetadatalanguage:'en'},signal);
  const photo=metadata(info,file);
  if(!photo)return null;
  const id='M'+photo.pageid;
  const media=await api('commons.wikimedia.org',{action:'wbgetentities',ids:id,props:'claims'},signal);
  const entity=media.entities?.[id];
  if(entity?.id!==id||entity.type!=='mediainfo')return null;
  const depicts=values(entity,'P180').map(value=>value?.id).filter(qid);
  if(place.overview&&/\b(street|road|lane|ave|avenue|blvd|calle|avenida|rue|stra(?:ss|ß)e|via)\b/i.test(file.replaceAll('_',' ')))return null;
  // A festival can be indexed as a planned event in a park in the host city or its administrative area.
  // Require the exact caption, primary P18, page image and place. Unknown subjects veto it.
  const hosts=Array.isArray(place.hostAreas)?place.hostAreas.filter(qid):[];
  if(!requireDepiction&&place.subject&&place.knowledgeCategory==='events'&&
     hosts.some(id=>depicts.includes(id))&&depicts.includes('Q1656682')&&
     depicts.every(id=>[...hosts,'Q1656682','Q22698'].includes(id))&&
     folded(text(info.query.pages[0].imageinfo[0].extmetadata.ImageDescription?.value))===folded(place.name))return photo;
  return depicts.includes(place.wikidata)||(!requireDepiction&&!place.overview&&!depicts.length)?photo:null;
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
  const key=JSON.stringify([2,place.country,place.wikidata,place.name,place.latitude,place.longitude,place.knowledgeCategory,place.kind,place.source,place.overview,place.subject,place.leadFile,place.hostAreas,Boolean(showReference)]),saved=cache.get(key);
  if(saved&&saved.until>Date.now()){if(saved.photoCandidate)place.photoCandidate=true;if(saved.reference)showReference?.(saved.reference);return saved.value}
  const props=showReference?{props:'labels|aliases|descriptions|claims|sitelinks',sitefilter:'iswiki|enwiki'}:{props:'labels|aliases|claims'};
  const discovered=!qid(place.wikidata);
  if(discovered&&identitySearches>=6)return null;
  const entity=knownEntity||(discovered?await resolvePlace(place,signal):await record(place.wikidata,props,signal));
  let photo=null,reference=null;
  if(discovered&&entity)place={...place,wikidata:entity.id};
  if(entity&&entity.id===place.wikidata&&(place.subject||matches(place,entity))){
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
   const specialty=place.subject&&place.knowledgeCategory==='food';
   const primary=multiple?files.slice(0,3):files.length===1?files:[];
   if(!multiple&&primary.length&&(allowSecondaryImage||place.knowledgeCategory==='events')&&normal.length===1&&normal[0]!==files[0])primary.push(normal[0]);
   if(specialty&&files.length)place.photoCandidate=true;
   for(const file of primary){
    // For a unique primary P18 require a matching subject name as well
    // when Commons has no P180. A contradictory depiction always vetoes it.
    const festivalLead=place.subject&&place.knowledgeCategory==='events'&&place.leadFile?.replaceAll('_',' ')===file.replaceAll('_',' ');
    const named=(specialty||festivalLead)&&files.length===1&&files[0]===file&&folded(place.name).length>=4&&
     folded(file).includes(folded(place.name));
    photo=await checkedPhoto(file,place,!named&&(multiple||discovered||Boolean(place.subject)||['food','events'].includes(place.knowledgeCategory)),signal);
    if(photo)break;
   }
   if(specialty&&!photo){
    // Use only the free lead file of this subject, never a regional scene.
    // Saved cards can recover it by verifying the article's Wikidata ID.
    let lead=place.leadFile;
    if(lead===undefined&&entity.sitelinks?.enwiki?.title){
     const result=await api('en.wikipedia.org',{action:'query',formatversion:'2',titles:entity.sitelinks.enwiki.title,prop:'pageprops'},signal);
     const page=result.query?.pages?.[0];
     if(page?.ns===0&&page.pageprops?.wikibase_item===entity.id)lead=page.pageprops.page_image_free;
    }
    const file=validFile(lead)&&lead.replaceAll('_',' ');
    if(file&&!primary.includes(file)){
     place.photoCandidate=true;
     const named=folded(place.name).length>=4&&folded(file).includes(folded(place.name));
     photo=await checkedPhoto(file,place,!named,signal);
    }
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
   if(!photo&&!place.foodCover&&depictionSearches<6&&!signal.aborted){
    depictionSearches++;
    const result=await api('commons.wikimedia.org',{action:'query',list:'search',srnamespace:'6',
     srlimit:'8',srprop:'',srsearch:'haswbstatement:P180='+place.wikidata},signal);
    let checks=0;
    for(const item of (result.query?.search||[]).slice(0,8)){
     const file=item.ns===6&&typeof item.title==='string'&&item.title.startsWith('File:')&&item.title.slice(5);
     if(!validFile(file)||primary.includes(file))continue;
     // Depiction searches can return maps and single buildings as well as views.
     if(place.overview){
      const labels=[place.name,entity.labels?.en?.value,entity.labels?.is?.value].map(folded);
      if(!labels.some(label=>label.length>=3&&folded(file).includes(label))||
       !/\b(?:pan|panorama|panoramic|panorámica|skyline|cityscape|aerial|overview|vista|view|útsýni)\b/i.test(file.replaceAll('_',' ')))continue;
     }
     if(++checks>3)break;
     if(specialty)place.photoCandidate=true;
     photo=await checkedPhoto(file,place,true,signal);
     if(photo)break;
    }
   }
  }
  if(signal.aborted)throw new DOMException('Aborted','AbortError');cache.set(key,{value:photo,reference,photoCandidate:place.photoCandidate,until:Date.now()+(photo?3600000:600000)});if(cache.size>200)cache.delete(cache.keys().next().value);return photo;
 }
 function foodPhoto(job,state){
  if(!job.card.hasAttribute('data-food-subject'))return false;
  const status=job.card.querySelector('[data-food-photo]');
  if(!status)return false;
  status.dataset.foodPhoto=state;
  status.hidden=state==='shown';
  status.textContent=state==='missing'?'Engin mynd fannst í heimildum færslunnar.':
   state==='rejected'?'Mynd sleppt. Ekki tókst að staðfesta bæði myndefni og leyfi.':
   state==='failed'?'Ekki tókst að sækja mynd eða myndheimildir.':'';
  return true;
 }
 function display(job,photo){
  const {overview,card,own,place}=job;if(own!==epoch||!overview.isConnected||host.hidden)return;
  const image=new Image();image.className='nearby-place-photo';image.width=104;image.height=78;image.alt='';image.decoding='async';image.referrerPolicy='no-referrer';
  image.onload=()=>{if(own!==epoch||!overview.isConnected||host.hidden)return;const frame=document.createElement('span');frame.className='nearby-photo-frame';frame.append(image);
   if(place.overview){const caption=document.createElement('small');caption.textContent='Yfirlitsmynd · '+place.name;overview.append(caption)}
   const result=card.classList.contains('nearby-result')||(host.classList.contains('nearby-saved')&&typeof place.referenceOnly==='boolean');
   const owner=card.closest('.nearby-star-card');
   const fill=result||!!owner;
   if(job.illustration)card.dataset.illustration='shown';
   if(place.foodCover){
    image.removeAttribute('width');image.removeAttribute('height');image.alt=place.name;
    card.dataset.creditName=place.name;
    card.prepend(window.NearbyCulture.foodFrame(image,photo.source,place.name));
    host.classList.remove('nearby-food-no-hero');
    card.dataset.cover='shown';
   }else if(card.classList.contains('nearby-naples-food')){
    card.prepend(window.NearbyCulture.foodFrame(image,photo.source,place.name));
   }else if(fill){const target=owner||card;target.classList.add('nearby-media-card');target.prepend(frame)}
   else{overview.prepend(frame);overview.classList.add('nearby-result-with-photo')}
   if(card.classList.contains('nearby-event-card')){
    for(const heading of card.querySelectorAll(':scope > details > summary'))eventSizes?.observe(heading);
   }
   const shared=!!addCredit;
   const credit=document.createElement(shared?'li':'details');credit.className='notice nearby-photo-credit';
   if(shared){const name=document.createElement('strong');name.textContent=place.name;credit.append(name);const preview=image.cloneNode();preview.className='nearby-credit-preview';credit.append(preview)}
   const attribution=document.createElement(shared?'p':'summary');
   const link=(label,url)=>{const a=document.createElement('a');a.href=url;a.textContent=label;a.target='_blank';a.rel='noopener noreferrer';return a};
   const label=place.overview?'Yfirlitsmynd af '+place.name+' · ':place.kind==='event'||place.kind==='webcam'?'Heimildarmynd · ':'';
   // Even mandatory adjacent credits retain the complete attribution in the dialog.
   if(shared&&photo.inline){
    const line=document.createElement('p');line.className='notice nearby-photo-credit';
    line.textContent=label+'Mynd: '+(photo.author||photo.details[0]);
    line.dataset.creditReason=photo.inlineReason;
    card.append(line);
   }
   attribution.append(label+'Mynd: '+(photo.byline||photo.author||photo.details[0])+' · ');
   attribution.append(link(photo.license,photo.licenseUrl),' · ',link(shared?photo.title:'Heimild',photo.source));
   credit.append(attribution);
   const notes=document.createElement('p');notes.textContent=(shared?'':photo.title+' · ')+'Smámynd.';
   credit.append(notes);
   for(const detail of photo.details){
    if(photo.byline&&detail===photo.bylineRequest||!photo.author&&detail===photo.details[0])continue;
    const p=document.createElement('p');p.textContent=(detail===photo.inlineReason?'Krafa um sýnilega myndmerkingu: ':'')+detail;credit.append(p)}
   const extras=photo.links.filter(([url])=>url!==photo.source&&url!==photo.licenseUrl);
   if(extras.length){
    const p=document.createElement('p');
    extras.forEach(([url,label],i)=>{if(i)p.append(document.createTextNode(' · '));p.append(link(label,url))});
    credit.append(p);
   }
   foodPhoto(job,'shown');
   if(shared)addCredit(credit,card);else card.append(credit);
   if(place.kind==='event'||place.kind==='webcam'){
    const note=document.createElement('p');note.className='notice';
    note.textContent=place.kind==='event'?'Myndin staðfestir ekki núverandi viðburð.':'Myndin staðfestir ekki virkan straum.';
    if(shared)card.append(note);else credit.before(note);
   }
  };
  image.onerror=()=>{
   if(own!==epoch||!overview.isConnected)return;
   if(job.illustration)card.dataset.illustration='failed';
   else if(place.foodCover)card.dataset.cover='failed';
   else if(!foodPhoto(job,'failed'))problem();
  };image.src=photo.url;
 }
 async function pump(){if(running)return;running=true;try{while(queue.length){const job=queue.shift();if(job.own!==epoch||!job.overview.isConnected)continue;const current=new AbortController();active=current;
   try{
    if(job.illustration){await illustrate(job,current.signal);continue}
    if(job.candidates){await cover(job,current.signal);continue}
    const r=job.place.record,picture=r?.picture;
    if(r?.provider==='hub'&&r.trail&&picture?.license==='CC0'&&picture.author&&picture.title&&
       r.name===job.place.name&&r.x===job.place.longitude&&r.y===job.place.latitude&&
       /^https:\/\/doc\.lts\.it\/image-server\/api\/render-images\?ID=[a-f0-9]{32}$/.test(picture.url)&&
       r.source==='https://tourism.api.opendatahub.com/v1/ODHActivityPoi/'+r.id.slice(4)){
     display(job,{...picture,source:r.source,licenseUrl:'https://creativecommons.org/publicdomain/zero/1.0/',
      links:[[picture.url,'LTS']],details:[]});
     continue;
    }
    const photo=await load(job.place,current.signal,job.entity,job.showReference);
    if(photo)display(job,photo);
    else foodPhoto(job,job.place.photoCandidate?'rejected':'missing');
   }catch(e){
    if(job.illustration)job.card.dataset.illustration='failed';
    else if(job.own===epoch&&!foodPhoto(job,'failed')&&!job.candidates)problem();
   }finally{if(active===current)active=null}
  }}finally{running=false}}
 // Use the same verified subject, licence checks, cache and cancellation as
 // the thumbnails. Prefer a landscape dish and bound the optional lookup.
 async function cover(job,signal){
  let best;
  for(const row of job.candidates){
   if(signal.aborted||job.own!==epoch||!job.card.isConnected)return;
   const place={name:row.heading,wikidata:row.id,foodCover:true,knowledgeCategory:'food',subject:true,leadFile:row.leadFile};
   try{
    const photo=await load(place,signal,row.subject);
    if(!photo)continue;
    const ratio=photo.width/photo.height||1;
    if(!best||ratio>best.ratio)best={place,photo,ratio};
    if(ratio>=1.2)break;
   }catch(error){if(signal.aborted)return}
  }
  if(best)display({...job,place:best.place},best.photo);
  else job.card.dataset.cover='missing';
 }
 // Check the linked figure, then only images explicitly depicting that same subject.
 async function illustrate(job,signal){
  const {file,article,label}=job.illustration,lang=job.place.readingLanguage;
  if(!/^[a-z]{2,3}$/.test(lang)||!validFile(file)||!validFile(article)||typeof label!=='string'||
     folded(label).length<7||!folded(file).includes(folded(label)))return job.card.dataset.illustration='rejected';
  const {query}=await api(lang+'.wikipedia.org',{action:'query',formatversion:'2',titles:article,prop:'pageprops'},signal);
  const page=query?.pages?.[0],id=page?.pageprops?.wikibase_item;
  if(!qid(id)||page.ns!==0||page.pageprops.disambiguation!==undefined||folded(page.title)!==folded(article))return job.card.dataset.illustration='rejected';
  const primary=page.pageprops.page_image_free?.replaceAll('_',' ')===file;
  const photo=await checkedPhoto(file,{wikidata:id},!primary,signal)||
   await load({name:article,wikidata:id,subject:true},signal);
  if(photo)display(job,photo);
  else job.card.dataset.illustration='rejected';
 }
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
  watchIllustration(place,card){
   card.dataset.illustration='pending';
   const job={place,overview:card,card,own:epoch,illustration:place.illustration};
   if(observer){jobs.set(card,job);observer.observe(card)}
   else queueMicrotask(()=>{if(job.own===epoch&&card.isConnected){queue.push(job);pump()}});
  },
  foodCover(card,rows){
   if(!rows.length)return;
   card.dataset.cover='pending';
   queue.push({own:epoch,overview:card,card,candidates:rows.slice(0,3)});
   pump();
  },
  watchSubject(entity,title,card,kind){
   if(entity?.type==='item'&&qid(entity.id))watch({wikidata:entity.id,name:title,subject:true,kind},card,card,entity);
  },
  reset(refresh=false){if(refresh)cache.clear();epoch++;active?.abort();queue=[];jobs=new WeakMap();observer?.disconnect();eventSizes?.disconnect();notice?.remove();notice=null;if(!refresh){identitySearches=0;depictionSearches=0}}
 };
}
window.NearbyPhotos={mount,historicalFacts};
})();
