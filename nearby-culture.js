/* Read-only destination background, loaded when its section is opened. */
(function(){'use strict';
const assetBase=new URL('.',document.currentScript?.src||document.baseURI);
const CONFIG={
 sights:{title:'📜 Kynntu þér áfangastaðinn',groups:[['Yfirlit og saga',/^(saga|history|historical overview|yfirlit)$/,true],['Vinsælir staðir',null],['Saga og menning',/^(culture|cultural heritage|menning|menningararfur|literature|bókmenntir|music|tónlist)$/],['Vissir þú að?',/^(etymology|toponymy|name(?: and symbol)?|orðsif|nafn(?: og tákn)?)$/]]},
 events:{title:'🎉 Upplifðu menninguna',groups:[['Viðburðir og hátíðir',/(?:^|\s)(?:festivals?|events?|hátíð\p{L}*|viðburð\p{L}*)(?:$|\s)/u],['Íþróttir og leikir',/sports?|íþrótt/],['Markaðir og messur',/markets?|fairs?|markað|messur/]]},
 food:{title:'🍽️ Smakkaðu áfangastaðinn',groups:[['Dæmigerðir réttir',/cuisine|gastronomy|matargerð|dishes|réttir/],['Dæmigerðir drykkir',/drinks?|wine|coffee|beer|drykk|vín|kaffi|bjór/]]},
 outdoors:{title:'🌿 Upplifðu áfangastaðinn',groups:[['Náttúra og upplifanir',/parks?|gardens?|nature|landscape|náttúr|landslag|garðar/],['Hjólaferðir (allar)',/cycling|biking|hjóla/],['Leiðsagðar ferðir',/guided tours?|leiðsög/]]}
};
const LANDMARK_SECTION=/architecture|landmarks?|(?:^|\s)sights|attractions?|museums?|parks and gardens|kennileiti|byggingar|áhugaverðir staðir|söfn/u;
const TOURISM_SECTION=/tourism|ferðaþjónusta|ferðamennska|ferðamannastaðir/u;
const LANDMARK_TYPES={
 Q7362268:'Hringleikahús',Q483453:'Gosbrunnur',Q867143:'Musteri',Q839954:'Fornleifasvæði',
 Q174782:'Torg',Q23413:'Kastali',Q207694:'Listasafn',Q33506:'Safn',Q16970:'Kirkja',
 Q16560:'Höll',Q12280:'Brú',Q22698:'Almenningsgarður',Q1440300:'Útsýnisturn',
 Q5393308:'Búddahof',Q7138926:'Þinghús',Q483110:'Íþróttaleikvangur',Q4989906:'Minnismerki',
 Q53536964:'Konungshöll',Q1081138:'Sögustaður',Q22746:'Borgargarður',Q25550691:'Ráðhús',
};
const AGENT='FerdakerfidMitt/155 (https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt)';
const qid=q=>typeof q==='string'&&/^Q[1-9][0-9]{0,14}$/.test(q);
const clean=s=>String(s||'').replace(/\s+/g,' ').trim();
const sentences=text=>text?.match(/[^.!?]+(?:[.!?]+(?=\s|$)|$)/g)?.map(clean)||[];
const fold=s=>clean(s).normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
const name=s=>fold(s).replace(/[^\p{L}\p{N}]/gu,'');
const words=s=>fold(s).replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const values=(e,p)=>{const a=(e?.claims||{})[p]||[],live=a.filter(x=>x.rank!=='deprecated'&&x.mainsnak?.snaktype==='value');return (live.some(x=>x.rank==='preferred')?live.filter(x=>x.rank==='preferred'):live).map(x=>x.mainsnak.datavalue?.value)};
const coords=e=>values(e,'P625').filter(c=>c?.globe==='http://www.wikidata.org/entity/Q2'&&Number.isFinite(c.latitude)&&Number.isFinite(c.longitude)&&Math.abs(c.latitude)<=90&&Math.abs(c.longitude)<=180);
const distance=(a,b)=>{const r=x=>x*Math.PI/180,h=Math.sin(r(a.latitude-b.latitude)/2)**2+Math.cos(r(a.latitude))*Math.cos(r(b.latitude))*Math.sin(r(a.longitude-b.longitude)/2)**2;return 12742000*Math.asin(Math.sqrt(Math.min(1,h)))};
const limited=s=>{const words=clean(s).split(' ');if(words.length<=120)return words.join(' ');const text=words.slice(0,120).join(' '),end=Math.max(text.lastIndexOf('. '),text.lastIndexOf('! '),text.lastIndexOf('? '));return end>text.length/2?text.slice(0,end+1):text+'…'};
function articleText(html){
 const t=document.createElement('template');t.innerHTML=html;
 t.content.querySelectorAll('script,style,iframe,object,table,.infobox,.navbox,.hatnote,.ambox,.reflist,.reference,sup,.mw-editsection,.geo').forEach(e=>e.remove());
 const intro=[],entries=[],landmarks=new Map();let headings=[],anchor='';
 for(const el of t.content.querySelectorAll('h2,h3,h4,p,figcaption,.thumbcaption')){
  if(/^H[234]$/.test(el.tagName)){const level=Number(el.tagName[1])-2;headings=headings.slice(0,level);headings[level]=clean(el.textContent).toLowerCase();anchor=el.id||el.querySelector('[id]')?.id||'';continue}
  const imageCaption=el.matches('figcaption,.thumbcaption');
  const weight=headings.some(heading=>TOURISM_SECTION.test(heading))?5:
   headings.some(heading=>LANDMARK_SECTION.test(heading))?3:imageCaption?2:!headings.length?1:0;
  if(weight)for(const a of el.querySelectorAll('a[href^="/wiki/"]')){
   let title;try{title=decodeURIComponent(a.getAttribute('href').slice(6).split('#')[0]).replace(/_/g,' ')}catch{continue}
   if(title.length<2||title.length>140||/[:|\/\u0000-\u001f]/.test(title))continue;
   landmarks.set(title,(landmarks.get(title)||0)+weight);
  }
  if(imageCaption||el.closest('figure,.thumb,.gallery'))continue;
  const text=clean(el.textContent);if(text.length<40||text.length>12000)continue;
  if(!headings.length)intro.push(text);else entries.push({heading:headings[headings.length-1],text,anchor});
 }
 return {intro,entries,landmarks:[...landmarks].sort((a,b)=>b[1]-a[1]).slice(0,38).map(([title])=>title)};
}
function mount({host}){
 const outer=document.createElement('details');outer.className='nearby-culture';outer.hidden=true;
 const title=document.createElement('summary'),body=document.createElement('div');body.className='nearby-culture-body';outer.append(title,body);host.append(outer);
 const photos=window.NearbyPhotos?.mount({host:body,thumbnailWidth:960});
 const cardPhotos=window.NearbyPhotos?.mount({host:body,allowSecondaryImage:true});
 let category=null,stop=null,stamp='',epoch=0,controller=null,loaded=false,lastCall=0;
 const identities=new Map(),articles=new Map(),countries=new Map(),items=new Map(),cooldowns=new Map(),translations=new Map(),landmarks=new Map();
 let translationUnavailable=false;
 const node=(tag,text,cls)=>{const e=document.createElement(tag);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e};
 const link=(text,url)=>{const e=node('a',text);e.href=url;e.target='_blank';e.rel='noopener noreferrer';return e};
 function cache(map,key,value){map.set(key,{value,until:Date.now()+3600000});if(map.size>40)map.delete(map.keys().next().value);return value}
 function get(map,key){const c=map.get(key);return c?.until>Date.now()?c.value:undefined}
 async function read(url,signal){
  const site=url.hostname;
  if([site,site+url.pathname].some(key=>Date.now()<(cooldowns.get(key)||0)))throw Error('cooldown');
  const delay=Math.max(0,300-(Date.now()-lastCall));if(delay)await new Promise(r=>setTimeout(r,delay));
  if(signal.aborted)throw new DOMException('Aborted','AbortError');lastCall=Date.now();
  const request=new AbortController(),cancel=()=>request.abort();
  signal.addEventListener('abort',cancel,{once:true});
  const timer=setTimeout(cancel,8000);
  const headers=url.pathname==='/w/api.php'?{'Api-User-Agent':AGENT}:undefined;
  try{const r=await fetch(url,{credentials:'omit',referrerPolicy:'no-referrer',headers,signal:request.signal});if(r.status===429||r.status===503){const raw=r.headers.get('Retry-After'),s=Number(raw),d=Date.parse(raw);cooldowns.set(site,Date.now()+Math.min(3600000,Math.max(60000,s>0?s*1000:Number.isFinite(d)?d-Date.now():60000)));throw Error('cooldown')}if(!r.ok)throw Error('provider');
   const reader=r.body?.getReader();if(!reader)throw Error('empty');let size=0;const parts=[];try{for(;;){const {value,done}=await reader.read();if(done)break;size+=value.byteLength;if(size>2500000)throw Error('large');parts.push(value)}}finally{await reader.cancel().catch(()=>{})}
   const bytes=new Uint8Array(size);let at=0;for(const p of parts){bytes.set(p,at);at+=p.byteLength}const d=JSON.parse(new TextDecoder().decode(bytes));if(d.error){
    if(d.error.code==='maxlag')cooldowns.set(site+url.pathname,Date.now()+60000);
    if(d.error.code==='ratelimited')cooldowns.set(site,Date.now()+60000);
    throw Error('provider')
   }return d;
  }finally{clearTimeout(timer);signal.removeEventListener('abort',cancel)}
 }
 function api(site,params,signal){
  const url=new URL('https://'+site+'/w/api.php');
  url.search=new URLSearchParams({...params,format:'json',formatversion:'2',origin:'*',maxlag:'5'});
  return read(url,signal);
 }
 async function entity(id,signal){
  const saved=get(items,id);if(saved)return saved;
  const url=new URL('https://www.wikidata.org/wiki/Special:EntityData/'+id+'.json');
  const value=(await read(url,signal)).entities?.[id];
  if(value?.id!==id||value.type!=='item')throw Error('invalid item');
  return cache(items,id,value);
 }
 async function countryMatches(entity,code,signal){
  const ids=values(entity,'P17').map(x=>x?.id).filter(qid);if(!ids.length||ids.length>5)return false;
  for(const id of new Set(ids))if(get(countries,id)===undefined){
   const record=await entityRecord(id,signal);
   cache(countries,id,values(record,'P297').filter(v=>typeof v==='string'));
  }
  const codes=ids.flatMap(id=>get(countries,id)||[]);return codes.includes(code)&&codes.every(c=>c===code);
 }
 async function entityRecord(id,signal){
  try{return await entity(id,signal)}catch(error){
   if(signal.aborted||Date.now()<(cooldowns.get('www.wikidata.org')||0))throw error;
   const response=await api('www.wikidata.org',{action:'wbgetentities',ids:id,props:'labels|aliases|descriptions|claims|sitelinks'},signal);
   const value=response.entities?.[id];
   if(value?.id!==id||value.type!=='item')throw error;
   return cache(items,id,value);
  }
 }
 function matches(entity,s,title,qualifier){
  const names=[...Object.values(entity.labels||{}),...Object.values(entity.aliases||{}).flat()].map(x=>name(x?.value));
  const points=coords(entity);
  if(!names.includes(name(title))||!points.length||points.length!==values(entity,'P625').length)return false;
  if(qualifier&&!Object.values(entity.descriptions||{}).some(d=>(' '+words(d?.value)+' ').includes(' '+qualifier+' ')))return false;
  return points.every(p=>distance(p,s)<=(qualifier?2000:15000));
 }
 async function page(lang,title,signal){
  if(typeof title!=='string'||title.length>250||/[|\u0000-\u001f]/.test(title))return null;
  const d=await api(lang+'.wikipedia.org',{action:'query',titles:title,redirects:'1',prop:'pageprops',meta:'siteinfo',siprop:'rightsinfo'},signal),p=d.query?.pages?.[0];
  if(!p||p.missing||p.ns!==0||p.pageprops?.disambiguation!==undefined||!qid(p.pageprops?.wikibase_item)||!Number.isInteger(p.pageid))return null;
  return {...p,rights:d.query.rightsinfo};
 }
 async function identify(s,signal){
  const key=JSON.stringify([s.name,s.latitude,s.longitude,s.country_code]),saved=get(identities,key);if(saved!==undefined)return saved;
  const code=String(s.country_code||'').toUpperCase(),title=clean(s.name);
  if(!/^[A-Z]{2}$/.test(code)||name(title).length<2||title.length>200||/[|\u0000-\u001f]/.test(title)||
     !Number.isFinite(s.latitude)||!Number.isFinite(s.longitude)||Math.abs(s.latitude)>90||Math.abs(s.longitude)>180)return null;
  let failure;
  async function attempt(run){
   try{return await run()}catch(error){if(signal.aborted)throw error;failure=error;return null}
  }
  const languages=['is','en'];
  const parts=title.split(',').map(clean);
  const candidates=[{title,qualifier:''}];
  if(parts.length===2&&name(parts[0]).length>1&&words(parts[1]).length>=3){
   candidates.push({title:parts[0],qualifier:words(parts[1])});
  }
  const checks=candidates.map(candidate=>{
   const checked=new Map();
   const check={title:candidate.title,unavailable:false,verify(id){
    if(!checked.has(id))checked.set(id,(async()=>{
     try{
      const record=await entityRecord(id,signal);
      return matches(record,s,candidate.title,candidate.qualifier)&&await countryMatches(record,code,signal)?record:null;
     }catch(error){if(signal.aborted)throw error;failure=error;check.unavailable=true;return null}
    })());
    return checked.get(id);
   }};
   return check;
  });
  for(const check of checks){
   for(const lang of languages){
    const p=await attempt(()=>page(lang,check.title,signal));
    const match=p&&await check.verify(p.pageprops.wikibase_item);
    if(match)return cache(identities,key,{entity:match,title:check.title});
   }
  }
  for(const check of checks){
   const ids=new Set();
   for(const lang of languages){
    const result=await attempt(()=>api('www.wikidata.org',{action:'wbsearchentities',search:check.title,language:lang,uselang:lang,type:'item',limit:'5'},signal));
    for(const row of (result?.search||[]).slice(0,5))if(qid(row?.id))ids.add(row.id);
   }
   const verified=[];
   for(const id of ids){
    const match=await check.verify(id);
    if(match)verified.push(match);
    if(verified.length>1)return cache(identities,key,null);
   }
   // Article search is independent of the Wikidata search index.
   if(!verified.length){
    const result=await attempt(()=>api('en.wikipedia.org',{action:'query',generator:'search',gsrsearch:check.title,gsrnamespace:'0',gsrlimit:'5',prop:'pageprops'},signal));
    for(const p of (result?.query?.pages||[]).slice(0,5)){
     const id=p.pageprops?.wikibase_item;
     if(p.ns!==0||p.pageprops?.disambiguation!==undefined||!qid(id)||ids.has(id))continue;
     ids.add(id);
     const match=await check.verify(id);
     if(match)verified.push(match);
     if(verified.length>1)return cache(identities,key,null);
    }
   }
   if(verified.length===1&&!check.unavailable)return cache(identities,key,{entity:verified[0],title:check.title});
  }
  if(failure)throw failure;
  return cache(identities,key,null);
 }
 async function article(entity,lang,signal){
  const title=entity.sitelinks?.[lang+'wiki']?.title;if(!title)return null;const key=entity.id+'|'+lang,saved=get(articles,key);if(saved!==undefined)return saved;
  const p=await page(lang,title,signal);if(!p||p.pageprops.wikibase_item!==entity.id)return cache(articles,key,null);
  let rights;try{rights=new URL(p.rights?.url)}catch{return null}
  if(rights.username||rights.password||rights.port||rights.protocol!=='https:'||rights.hostname!=='creativecommons.org'||!/^\/licenses\/by-sa\/(4\.0|3\.0)\//.test(rights.pathname))return null;
  const d=await api(lang+'.wikipedia.org',{action:'parse',pageid:String(p.pageid),prop:'text|revid',disableeditsection:'1'},signal),parse=d.parse;
  if(!parse||parse.pageid!==p.pageid||!Number.isInteger(parse.revid)||typeof parse.text!=='string')return null;
  return cache(articles,key,{...articleText(parse.text),lang,title:p.title,url:'https://'+lang+'.wikipedia.org/wiki/'+encodeURIComponent(p.title.replaceAll(' ','_')),revision:'https://'+lang+'.wikipedia.org/w/index.php?oldid='+parse.revid,license:rights.href});
 }
 function pick(a,group){
  if(!a||!group[1])return [];
  let rows=a.entries.filter(p=>group[1].test(p.heading));
  if(group[0]==='Dæmigerðir réttir')rows=rows.filter(p=>!CONFIG.food.groups[1][1].test(p.heading));
  if(group[2]&&!rows.length)rows=a.intro.map(text=>({text,anchor:''}));
  return rows;
 }
 function sourceCredit(source,anchor,translated){
  const attribution=node('p',null,'notice nearby-culture-source');
  attribution.append(link('Texti: höfundar Wikipedia',source.revision+(anchor?'#'+encodeURIComponent(anchor):'')),
   document.createTextNode(translated?' · Vélþýtt úr ensku · ':' · Styttur úrdráttur · '),link('CC BY-SA',source.license));
  return attribution;
 }
 function translationEndpoint(){
  const url=new URL('./nearby-translate',assetBase);
  try{
   const remote=new URL(document.querySelector('meta[name="nearby-live-endpoint"]')?.content);
   if(remote.protocol==='https:'&&!remote.port&&!remote.username&&!remote.password&&!remote.search&&!remote.hash&&
      remote.pathname.endsWith('/nearby-live'))return new URL('nearby-translate',remote);
  }catch{}
  return url;
 }
 async function translate(texts,signal){
  const missing=[...new Set(texts.filter(text=>get(translations,text)===undefined))];
  if(missing.length&&!translationUnavailable){
   const request=new AbortController(),cancel=()=>request.abort();
   if(signal.aborted)cancel();
   signal.addEventListener('abort',cancel,{once:true});
   const timer=setTimeout(cancel,6500);
   try{
    const response=await fetch(translationEndpoint(),{method:'POST',credentials:'omit',redirect:'error',
     referrerPolicy:'no-referrer',headers:{'Content-Type':'text/plain;charset=UTF-8'},body:JSON.stringify({texts:missing}),signal:request.signal});
    if([404,405,501].includes(response.status))translationUnavailable=true;
    if(response.ok){
     const data=await response.json();
     if(data?.language==='is'&&Array.isArray(data.texts)&&data.texts.length===missing.length){
      data.texts.forEach((text,i)=>{
       if(typeof text==='string'&&text.length<=1500&&words(text)&&words(text)!==words(missing[i]))cache(translations,missing[i],text);
      });
     }
    }
   }catch(error){if(signal.aborted)throw error}
   finally{clearTimeout(timer);signal.removeEventListener('abort',cancel)}
  }
  return texts.map(text=>get(translations,text)||null);
 }
 function excerpt(value){
  const text=limited(value);
  if(text.length<=750)return text;
  const end=text.slice(0,750).lastIndexOf('. ');
  return end>80?text.slice(0,end+1):text.slice(0,749).replace(/\s+\S*$/,'')+'…';
 }
 function textKeys(text){
  return [words(text).split(' ').slice(0,24).join(' '),...sentences(text).map(words).filter(key=>key.length>=40)];
 }
 function selectRows(source,groups,seen){
  return groups.map(group=>{
   for(const row of pick(source,group)){
    const text=excerpt(row.text);
    const keys=textKeys(text);
    if(keys.some(key=>seen.has(key)))continue;
    for(const key of keys)seen.add(key);
    return {...row,text,source};
   }
   return null;
  });
 }
 async function localized(groups,is,en,signal){
  const local=selectRows(is,groups,new Set());
  const foreign=selectRows(en,groups.map((group,i)=>local[i]?[]:group),new Set());
  const input=foreign.filter(Boolean).map(row=>row.text);
  const texts=await translate(input,signal);
  let offset=0;
  const seen=new Set(local.filter(Boolean).flatMap(row=>textKeys(row.text)));
  return local.map((row,i)=>{
   if(row||!foreign[i])return row;
   const text=texts[offset++],keys=text?textKeys(text):[];
   if(keys.length&&!keys.some(key=>seen.has(key))){
    for(const key of keys)seen.add(key);
    return {...foreign[i],text,translated:true};
   }
   return {...foreign[i],text:null};
  });
 }
 async function landmarkPages(lang,query,center,signal){
  const response=await api(lang+'.wikipedia.org',{action:'query',...query,
   prop:'pageprops|coordinates|pageviews',coprimary:'primary',pvipdays:'7'},signal);
  return (response.query?.pages||[]).flatMap(page=>{
   const id=page.pageprops?.wikibase_item,coordinate=page.coordinates?.[0];
   if(page.ns!==0||page.pageprops?.disambiguation!==undefined||!qid(id)||coordinate?.globe!=='earth'||
      !Number.isFinite(coordinate.lat)||!Number.isFinite(coordinate.lon))return [];
   const point={latitude:coordinate.lat,longitude:coordinate.lon};
   if(distance(point,center)>15000)return [];
   return [{id,point,views:Object.values(page.pageviews||{}).reduce((sum,count)=>sum+(Number(count)||0),0)}];
  });
 }
 async function landmarkCards(entity,is,en,signal){
  const saved=get(landmarks,entity.id);
  if(saved)return saved;
  const center=coords(entity)[0],country=String(stop.country_code).toUpperCase(),series=[];
  if(!center)return series;
  for(const source of [is,en].filter(source=>source?.landmarks.length)){
   try{series.push(...await landmarkPages(source.lang,{titles:source.landmarks.join('|'),redirects:'1'},center,signal))}
   catch(error){if(signal.aborted)throw error}
  }
  const cards=[];
  const checked=new Set([entity.id]);
  function ranked(rows){
   return [...new Map(rows.sort((a,b)=>a.views-b.views).map(row=>[row.id,row])).values()]
    .filter(row=>!checked.has(row.id)).sort((a,b)=>b.views-a.views);
  }
  async function addCards(candidates){
   for(const candidate of candidates){
    checked.add(candidate.id);
    try{
     const place=await entityRecord(candidate.id,signal),points=coords(place);
     const type=values(place,'P31').map(item=>LANDMARK_TYPES[item?.id]).find(Boolean);
     const title=place.labels?.is?.value||place.labels?.en?.value;
     if(!type||!title||!points.length||points.length!==values(place,'P625').length||
        !points.every(point=>distance(point,candidate.point)<=250&&distance(point,center)<=15000)||
        !await countryMatches(place,country,signal))continue;
     const facts=window.NearbyPhotos?.historicalFacts(place)||[];
     let native=null;
     try{native=await article(place,'is',signal)}catch(error){if(signal.aborted)throw error}
     const intro=native?.intro.find(text=>name(text).includes(name(title)))||native?.intro[0];
     const lines=sentences(intro);
     const history=native?.entries.find(row=>/^(saga|bygging|uppruni)$/.test(row.heading));
     const dated=lines.find(sentence=>/\d/.test(sentence)&&/bygg[ðt]|stofnu?[ðt]|opnu?[ðt]|árið|árunum/.test(sentence.toLowerCase()))||
      lines.find(sentence=>/til forna|áður fyrr/.test(sentence.toLowerCase()));
     const summary=lines.find(sentence=>sentence!==dated)||(!dated&&intro);
     let description=summary?{text:excerpt(summary),source:native,anchor:''}:null;
     let story=history?{...history,text:excerpt(history.text),source:native}:
      dated?{text:excerpt(dated),source:native,anchor:''}:null;
     if(!translationUnavailable&&(!description||(!story&&!facts.length))){
      let english=null;
      try{english=await article(place,'en',signal)}catch(error){if(signal.aborted)throw error}
      if(english){
       const sections=[['Lýsing',null],['Saga',/^(history|construction|origins?)$/]];
       const intro=english.intro[0]?{text:excerpt(english.intro[0]),anchor:'',source:english}:null;
       const selected=selectRows(english,sections,new Set())[1];
       const needed=[!description&&intro,!story&&!facts.length&&selected];
       const output=await translate(needed.filter(Boolean).map(row=>row.text),signal);
       let at=0;
       const translations=needed.map(row=>row?{...row,text:output[at++],translated:true}:null);
       if(translations[0]?.text)description=translations[0];
       if(translations[1]?.text)story=translations[1];
      }
     }
     if(story?.text&&words(story.text)===words(description?.text))story=null;
     cards.push({place,point:points[0],type,title,description,story,facts,native});
     if(cards.filter(card=>card.story||card.facts.length).length===3)return;
    }catch(error){if(signal.aborted)throw error}
   }
  }
  await addCards(ranked(series).slice(0,9));
  if(cards.length<3){
   // Query around the public Wikidata entity, never the coordinates saved in the user's trip.
   try{
    const nearby=await landmarkPages('en',{generator:'geosearch',ggscoord:center.latitude+'|'+center.longitude,
     ggsradius:'10000',ggsnamespace:'0',ggslimit:'50'},center,signal);
    await addCards(ranked(nearby).slice(0,6));
   }catch(error){if(signal.aborted)throw error}
  }
  const selected=cards.sort((a,b)=>Number(Boolean(b.story||b.facts.length))-Number(Boolean(a.story||a.facts.length))).slice(0,3);
  if(selected.length)cache(landmarks,entity.id,selected);
  return selected;
 }
 function mountLandmarks(section,entity,is,en,signal,own){
  const content=node('div');
  section.append(content);
  let pending=false,ready=false;
  section.addEventListener('toggle',async()=>{
   if(!section.open||pending||ready)return;
   pending=true;content.replaceChildren(node('p','Sæki áhugaverða staði…','notice'));
   try{
    const cards=await landmarkCards(entity,is,en,signal);
    if(own!==epoch||!section.isConnected)return;
    const list=node('div',null,'nearby-food-list');
    for(const {place,point,type,title,description,story,facts,native} of cards){
     const card=node('article',null,'nearby-food-item nearby-landmark-item'),copy=node('div',null,'nearby-food-copy');
     const itemUrl='https://www.wikidata.org/wiki/'+place.id;
     const heading=node('h5');heading.append(native?link(title,native.url):document.createTextNode(title));
     const localDescription=clean(place.descriptions?.is?.value);
     copy.append(heading,node('p',description?.text||localDescription||type+' · '+stop.name));
     if(description)copy.append(sourceCredit(description.source,description.anchor,description.translated));
     const dates=node('details',null,'nearby-food-detail');dates.append(node('summary','Saga'));
     if(story)dates.append(node('p',story.text),sourceCredit(story.source,story.anchor,story.translated));
     for(const fact of facts){const p=node('p');p.append(link(fact.label,fact.url));dates.append(p)}
     if(!story&&!facts.length)dates.append(node('p','Heimildastaðfest saga á íslensku fannst ekki.','notice'));
     copy.append(dates,link('Staðarheimild',itemUrl));card.append(copy);list.append(card);
     cardPhotos?.watch({wikidata:place.id,name:title,...point},card,card,place);
    }
    content.replaceChildren(cards.length?list:node('p','Staðfestir áhugaverðir staðir fundust ekki í heimildunum.','notice'));
    ready=cards.length>0;
   }catch(error){
    if(own===epoch&&!signal.aborted)content.replaceChildren(node('p','Ekki tókst að sækja staðarheimildir.','notice'));
   }finally{pending=false}
  });
 }
 function reviewedFood(entity){
  const data=window.NearbyFoodData,profiles=data?.profiles;
  if(!profiles||!Object.hasOwn(profiles,entity.id))return null;
  const p=profiles[entity.id];
  if(p?.qid!==entity.id||p.country!==String(stop.country_code||'').toUpperCase()||typeof p.heading!=='string'||typeof p.intro!=='string'||!Array.isArray(p.sections)||p.sections.length!==2)return null;
  const [dishes,drinks]=p.sections.map(s=>s?.items);
  if(!Array.isArray(dishes)||dishes.length<3||dishes.length>5||!Array.isArray(drinks)||drinks.length<1||drinks.length>3)return null;
  if(p.sections.some(s=>typeof s.title!=='string'||s.items.some(i=>typeof i?.title!=='string'||typeof i?.text!=='string'||!sourceUrl(i.source?.url))))return null;
  return p;
 }
 function sourceUrl(value){try{const u=new URL(value);return u.protocol==='https:'&&!u.username&&!u.password&&!u.port?u.href:null}catch{return null}}
 const field=(s,max=1200)=>typeof s==='string'&&clean(s).length>0&&s.length<=max;
 function checkedDate(value){try{return typeof value==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(value)&&new Date(value+'T00:00:00Z').toISOString().slice(0,10)===value&&value<=new Date().toISOString().slice(0,10)}catch{return false}}
 function reviewLine(value){const p=node('p',null,'notice nearby-food-reviewed'),time=node('time',value.split('-').reverse().join('-'));time.dateTime=value;p.append(document.createTextNode('Heimild skoðuð '),time);return p}
 function renderHistory(detail,data){
  if(!data||!checkedDate(data.reviewed)||!Array.isArray(data.paragraphs)||!data.paragraphs.length||data.paragraphs.length>4||data.paragraphs.some(p=>!field(p?.text,2000)||!['fact','tradition'].includes(p.kind))||!Array.isArray(data.sources)||!data.sources.length||data.sources.length>4||data.sources.some(s=>!field(s?.label,250)||!sourceUrl(s.url)))return false;
  for(const paragraph of data.paragraphs){const p=node('p');if(paragraph.kind==='tradition')p.append(node('strong','Upprunasaga / munnmæli: '));p.append(document.createTextNode(paragraph.text));detail.append(p)}
  const sources=node('p',null,'notice nearby-food-history-sources');data.sources.forEach((s,i)=>{if(i)sources.append(document.createTextNode(' · '));sources.append(link(s.label+' ↗',sourceUrl(s.url)))});detail.append(sources,reviewLine(data.reviewed));return true;
 }
 function renderAvailability(detail,data,profile){
  if(!data||data.status!=='listed'||!checkedDate(data.reviewed)||!Array.isArray(data.venues)||!data.venues.length||data.venues.length>5)return false;
  let shown=0;
  for(const v of data.venues){
   if(!v||v.cityQid!==profile.qid||v.country!==profile.country||!['venue','chain'].includes(v.scope)||!field(v.name,250)||!field(v.offering,500)||!field(v.menu?.label,250)||!sourceUrl(v.menu.url)||!sourceUrl(v.website)||v.note!=null&&!field(v.note))continue;
   const official=new URL(v.website).hostname.replace(/^www\./,'');if(new URL(v.menu.url).hostname.replace(/^www\./,'')!==official)continue;
   if(v.scope==='chain'&&!field(v.note))continue;
   const place=node('div',null,'nearby-food-venue');place.append(node('strong',v.name),node('p','Skráð á netseðli: '+v.offering));
   const location=v.scope==='venue'&&v.location,hasAddress=location&&field(location.address,500)&&sourceUrl(location.source)&&new URL(location.source).hostname.replace(/^www\./,'')===official;
   if(hasAddress)place.append(node('p',location.address,'nearby-food-address'));
   if(v.note)place.append(node('p',v.note,'notice'));
   const actions=node('div',null,'nearby-food-links');for(const [label,url] of [[v.menu.label+' ↗',sourceUrl(v.menu.url)],['Heimasíða ↗',sourceUrl(v.website)]]){const a=link(label,url);a.className='btn small';actions.append(a)}
   if(hasAddress){const url=new URL('https://www.google.com/maps/search/');url.search=new URLSearchParams({api:'1',query:v.name+', '+location.address});const a=link('Leita að stað í Google Maps ↗',url.href);a.className='btn small';actions.append(a)}
   place.append(actions);detail.append(place);shown++;
  }
  if(!shown)return false;detail.append(reviewLine(data.reviewed),node('p','Skráning á netseðli tryggir ekki framboð á komudegi. Staðfestið við staðinn.','notice'));return true;
 }
 function foodImage(image){
  if(!image||!/^nearby-food-images\/[a-z0-9-]+\.(jpg|png|webp)$/.test(image.src)||typeof image.author!=='string'||!clean(image.author))return null;
  const source=sourceUrl(image.source),license=sourceUrl(image.licenseUrl);
  if(!source||new URL(source).hostname!=='commons.wikimedia.org'||!new URL(source).pathname.startsWith('/wiki/File:')||!license||new URL(license).hostname!=='creativecommons.org')return null;
  const m=new URL(license).pathname.match(/^\/licenses\/(by|by-sa)\/(2\.0|3\.0|4\.0)\/?$/);
  if(!m||image.license!=='CC '+m[1].toUpperCase()+' '+m[2])return null;
  const assets=window.NearbyFoodData?.assets,asset=assets&&Object.hasOwn(assets,image.src)?assets[image.src]:null;
  const bundled=asset&&/^[a-f0-9]{64}$/.test(image.sha256)&&asset.sha256===image.sha256&&typeof asset.data==='string'&&asset.data.length<=1500000&&/^data:image\/jpeg;base64,\/9j\/[A-Za-z0-9+/]*={0,2}$/.test(asset.data);
  return {...image,source,licenseUrl:license,local:bundled?asset.data:new URL(image.src,assetBase).href};
 }
 function renderFood(profile){
  body.replaceChildren();body.classList.add('nearby-food-body');const credits=new Map(),own=epoch;
  function picture(raw,hero=false){
   const image=foodImage(raw);if(!image)return null;credits.set(image.src,image);
   const frame=link('',image.source);frame.className='nearby-photo-frame nearby-food-picture';frame.setAttribute('aria-label','Mynd: '+(image.alt||profile.name)+' · '+image.author+' · '+image.license);
   const img=node('img');img.className='nearby-place-photo';img.alt=image.alt||'';img.width=hero?960:104;img.height=hero?540:78;img.decoding='async';img.loading=hero?'eager':'lazy';img.referrerPolicy='no-referrer';
   img.addEventListener('error',()=>{if(own!==epoch||!frame.isConnected)return;frame.remove();if(hero)body.classList.add('nearby-food-no-hero')},{once:true});frame.append(img);img.src=image.local;return frame;
  }
  const hero=node('figure',null,'nearby-culture-hero nearby-food-hero'),cover=picture(profile.hero,true);
  if(cover)hero.append(cover);else body.classList.add('nearby-food-no-hero');
  hero.append(node('figcaption',String.fromCodePoint(...Array.from(profile.country,c=>127397+c.charCodeAt(0)))+' '+profile.name,'nearby-food-heading'));body.append(hero);
  for(const group of profile.sections){
   const section=node('details',null,'nearby-culture-section nearby-food-section');section.open=true;section.append(node('summary',group.title));
   const list=node('div',null,'nearby-food-list');
   for(const item of group.items){const row=node('article',null,'nearby-food-item'),photo=picture(item.image);if(photo)row.append(photo);
    const copy=node('div',null,'nearby-food-copy'),heading=node('h5'),source=link(item.title,sourceUrl(item.source.url));source.title='Heimild: '+item.source.label;source.setAttribute('aria-label',item.title+' — heimild: '+item.source.label);heading.append(source);copy.append(heading,node('p',item.text));row.append(copy);
    const more=node('div',null,'nearby-food-more');
    for(const [key,label,message] of [['history','Saga og uppruni','Saga og uppruni hafa ekki enn verið staðfest.'],['availability','Hvar fæst þetta?','Ekki liggja enn fyrir staðfestir sölustaðir fyrir þetta atriði.']]){
     const detail=node('details',null,'nearby-food-detail');detail.dataset.foodDetail=key;const summary=node('summary',label);summary.setAttribute('aria-label',label+' — '+item.title);detail.append(summary);const filled=key==='history'?renderHistory(detail,item.history):renderAvailability(detail,item.availability,profile);if(!filled)detail.append(node('p',message,'notice'));more.append(detail);
    }
    row.append(more);list.append(row);
   }
   section.append(list);body.append(section);
  }
  const sources=node('details',null,'nearby-culture-section nearby-food-sources');sources.append(node('summary','Heimildir og myndaleyfi'));
  sources.append(node('p',profile.heading),node('p',profile.intro));
  sources.append(node('p','Íslenskar samantektir byggðar á tengdum heimildum. Heiti réttar eða drykkjar opnar heimildina. Myndir sýna viðkomandi mat eða drykk; þær staðfesta ekki framboð veitingastaða.','notice'));
  const list=node('ul');for(const image of credits.values()){const li=node('li');li.append(link(typeof image.title==='string'?image.title.replace(/^File:/,''):(image.alt||'Mynd'),image.source),document.createTextNode(' · '+image.author+' · '),link(image.license,image.licenseUrl));if(image.credit&&image.credit!=='Own work')li.append(document.createTextNode(' · '+image.credit));list.append(li)}sources.append(list);body.append(sources);
 }
 function render(entity,matchedTitle,is,en,rows,signal,own){
  const config=CONFIG[category];body.replaceChildren();const hero=node('div',null,'nearby-culture-hero'),picture=node('div');hero.append(picture);body.append(hero);
  body.append(node('h4',stop.label||stop.name));
  if(category==='food')body.append(node('p','Hér birtist tiltækur fróðleikur um staðbundinn mat og drykk. Upplýsingar um sölustaði þurfa staðfesta matseðilsheimild.','notice'));
  if(category==='events')body.append(node('p','Fróðleikur um hefðir og menningu, ekki staðfest dagskrá á ferðadögum.','notice'));
  for(let index=0;index<config.groups.length;index++){
   const group=config.groups[index],row=rows[index];
   const section=node('details',null,'nearby-culture-section'),heading=node('summary',group[0]);section.open=index===0;section.append(heading);
   if(!group[1])mountLandmarks(section,entity,is,en,signal,own);
   else if(row?.text){
    const text=node('p',row.text);text.lang='is';section.append(text,sourceCredit(row.source,row.anchor,row.translated));
   }else{
    section.append(node('p',row?'Íslensk þýðing á þessum kafla er ekki tiltæk.':'Viðeigandi fróðleikur á íslensku fannst ekki.','notice'));
    if(row)section.append(link('Skoða frumheimild ↗',row.source.revision+(row.anchor?'#'+encodeURIComponent(row.anchor):'')));
   }
   body.append(section);
  }
  const primary=is||en;if(primary)body.append(link('Lesa meira á Wikipedia ↗',primary.url));
  const p=coords(entity)[0];if(p&&own===epoch)photos?.watch({wikidata:entity.id,name:matchedTitle,latitude:p.latitude,longitude:p.longitude},picture,hero,entity);
 }
 async function load(){
  if(!outer.open||loaded||!CONFIG[category])return;const own=epoch;controller=new AbortController();const current=controller;body.replaceChildren(node('p','Sæki fróðleik um áfangastaðinn…','notice'));body.setAttribute('aria-busy','true');
  try{
   if(!stop?.name){body.replaceChildren(node('p','Veldu skráðan áfangastað til að lesa um hann.','notice'));return}
   const identity=await identify(stop,current.signal);if(own!==epoch||!outer.open)return;
   if(!identity){body.replaceChildren(node('p','Ekki tókst að tengja áfangastaðinn örugglega við heimild. Þú getur áfram notað staðaleitina.','notice'));return}
   const {entity:e,title:matchedTitle}=identity;
   const food=category==='food'?reviewedFood(e):null;if(food){renderFood(food);loaded=true;return}
   let is=null,en=null,localError;
   try{is=await article(e,'is',current.signal)}catch(error){if(current.signal.aborted)throw error;localError=error}
   if(own!==epoch||!outer.open)return;
   const groups=CONFIG[category].groups;
   if(category==='sights'||selectRows(is,groups,new Set()).some(row=>!row)){
    try{en=await article(e,'en',current.signal)}catch(error){if(!is||current.signal.aborted)throw error}
   }
   if(!is&&!en&&localError)throw localError;
   if(own!==epoch||!outer.open)return;if(!is&&!en){body.replaceChildren(node('p','Fróðleikur fannst ekki í tiltækum heimildum fyrir þennan áfangastað.','notice'));return}
   const rows=await localized(groups,is,en,current.signal);
   if(own!==epoch||!outer.open)return;
   render(e,matchedTitle,is,en,rows,current.signal,own);loaded=true;
  }catch(e){if(own===epoch&&outer.open)body.replaceChildren(node('p',[...cooldowns.values()].some(until=>until>Date.now())?'Heimildaveitan takmarkar sókn tímabundið. Prófaðu aftur síðar.':'Ekki tókst að sækja fróðleik. Lokaðu kaflanum og opnaðu aftur til að reyna á ný.','notice'))}
  finally{if(own===epoch)body.removeAttribute('aria-busy')}
 }
 function clear(){epoch++;controller?.abort();controller=null;photos?.reset();cardPhotos?.reset();loaded=false;body.replaceChildren();body.classList.remove('nearby-food-body','nearby-food-no-hero');body.removeAttribute('aria-busy')}
 outer.addEventListener('toggle',()=>{if(outer.open)load();else clear()});
 return {show(key,s,scope){const next=JSON.stringify([key,s?.id,s?.name,s?.latitude,s?.longitude,s?.country_code,scope]);if(next===stamp)return;stamp=next;clear();outer.open=false;category=CONFIG[key]?key:null;stop=s;outer.hidden=!category;title.replaceChildren();if(category){const [icon,...words]=CONFIG[key].title.split(' ');title.append(node('span',icon+' ','nearby-culture-icon'),node('span',words.join(' '),'nearby-culture-label'))}},reset(){stamp='';clear();outer.open=false;outer.hidden=true;category=null;stop=null}};
}
window.NearbyCulture={mount};
})();
