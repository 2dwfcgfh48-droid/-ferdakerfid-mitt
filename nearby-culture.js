/* Read-only destination background, loaded when its section is opened. */
(function(){'use strict';
const assetBase=new URL('.',document.currentScript?.src||document.baseURI);
const selectionVersion=4;
const CONFIG={
 practical:{groups:[]}, // Previously saved guides remain readable.
 sights:{title:'📜 Kynntu þér áfangastaðinn',groups:[['Yfirlit og saga',/^(saga|history|historical overview|yfirlit)$/],['Vinsælir staðir',null],['Saga og menning',/^(culture|cultural heritage|menning|menningararfur|arts|listir|literature|bókmenntir|music|tónlist|architecture|byggingarlist)$/],['Vissir þú að?',/^(etymology|toponymy|name(?: and symbol)?|orðsif|nafngiftir|nafn(?: og tákn)?)$/]]},
 events:{title:'🎉 Upplifðu menninguna',groups:[['Viðburðir og hátíðir',/(?:^|\s)(?:festivals?|events?|hátíð\p{L}*|viðburð\p{L}*)(?:$|\s)/u],['Íþróttir og leikir',/(?:^|[^\p{L}])(?:sports?|íþrótt\p{L}*)(?!\p{L})/u],['Markaðir og messur',/markets?|fairs?|markað|messur/]]},
 food:{title:'🍽️ Smakkaðu áfangastaðinn',groups:[['Dæmigerðir réttir',/^food$|cuisine|gastronomy|matargerð|dishes|réttir/],['Dæmigerðir drykkir',/(?:^|[^\p{L}])(?:drinks?|wines?|coffee|beers?|drykk\p{L}*|vín(?:ið|in|s|a|um|gerð\p{L}*|rækt\p{L}*|framleiðsl\p{L}*|menning\p{L}*|hefð\p{L}*)?|kaffi(?:ð|s|hús\p{L}*|menning\p{L}*|hefð\p{L}*)?|bjór\p{L}*)(?!\p{L})/u]]},
 outdoors:{title:'🌿 Upplifðu áfangastaðinn',groups:[['Náttúra og upplifanir',/parks?|gardens?|nature|landscape|náttúr|landslag|garðar/],['Hjólaferðir (allar)',/cycling|biking|hjóla/],['Leiðsagðar ferðir',/guided tours?|leiðsög/]]}
};
const LANDMARK_SECTION=/architecture|landmarks?|(?:^|\s)sights|attractions?|museums?|parks and gardens|kennileiti|byggingar|áhugaverðir staðir|söfn/u;
// Reviewed municipality-to-capital-region pairs. Recheck the relationship before using one.
const CAPITAL_REGIONS=new Map([['Q239','Q240']]);
const PHYSICAL_MARKET=/\b(?:(?:flea|street|food|farmers['’]?|produce|fish|flower|outdoor|open[- ]air|weekly|sunday|saturday|christmas|covered|antique|old|traditional|public) markets?|market (?:stalls?|vendors?))\b/i;
const TOURISM_SECTION=/tourism|ferðaþjónusta|ferðamennska|ferðamannastaðir/u;
const HISTORY_SECTION=/^(history|construction|origins?|saga|bygging(?:arsaga)?|uppruni)$/;
const OLYMPIC_EDITION=/^(?:(?:19|20)\d{2} (?:summer|winter) olympics|(?:sumar|vetrar)ólympíuleikarnir (?:19|20)\d{2})$/i;
const OLYMPIC_TYPES=new Set(['Q135976384','Q137592217']);
const NATURE_TITLE=/(?:^|\s)(?:mount|mountain|volcano|national park|nature reserve)(?:$|\s)|(?:fjall|jökull|þjóðgarður|eldfjall)$/i;
const NATURE_TYPES=new Set(['Q8072','Q8502','Q1330974','Q46169']);
const NATURE_CARD_TYPES={
 Q22698:'Almenningsgarður',Q22746:'Borgargarður',Q1107656:'Garður',Q167346:'Grasagarður',Q46169:'Þjóðgarður',
 Q473972:'Friðlýst svæði',Q179049:'Friðland',Q8502:'Hæð eða fjall',Q54050:'Hæð',Q8072:'Eldfjall',Q1330974:'Eldfjall',
 Q23397:'Stöðuvatn',Q11157301:'Lón',
};
const NATURE_CARD_HINT=/\b(?:parks?|gardens?|mount(?:ain)?|volcano|hills?|lake|lagoon|nature reserve|protected area|wildlife preserve|greenspace)\b|(?:garður|garðinum|fjall|vatn|þjóðgarður|friðland)\b/iu;
const NATURE_CARD_RADIUS=15000;
const FOOD_HEADING=/^(?:food(?: and drink(?:s)?)?|cuisine|gastronomy|culinary traditions?|matargerð|matarmenning|matur(?: og drykkur)?|matarhefðir)$/i;
const DISH_TYPES=new Set(['Q746549','Q19861951','Q1391582','Q1968435','Q100320371']);
const DRINK_TYPES=new Set(['Q40050','Q154','Q44','Q281','Q1142986','Q140937730','Q26343751']);
// The Icelandic sushi article defines all sushi as fish-based.
const FOOD_ARTICLE_EXCLUSIONS=new Set(['Q46383']);
const FOOD_HISTORY=/upprun|upphaflega|áður fyrr|á \d{1,2}\. öld|\b(?:17|18|19)\d{2}\b/iu;
const FOOD_SERVING=/\b(?:borðað|borðuð|borðaður|borinn|borið|borin|drukkinn|drukkið|drukkin|neytt|sopið|framreiddur|framreidd|framreitt)(?=\s)|hefð er fyrir/iu;
const SOURCE_LANG={IT:'it',ES:'es',FR:'fr',DE:'de',AT:'de',PT:'pt',BR:'pt',DK:'da',HU:'hu',JP:'ja',NL:'nl',SE:'sv'};
const LANG_LABELS={en:'ensku',it:'ítölsku',es:'spænsku',fr:'frönsku',de:'þýsku',pt:'portúgölsku',da:'dönsku',hu:'ungversku',ja:'japönsku',nl:'hollensku',sv:'sænsku'};
const SECTION_ALIASES={
 'Yfirlit og saga':/^(storia|historia|histoire|geschichte|historia|história|historie|történelem|歴史|geschiedenis|historia)$/i,
 'Saga':/^(storia|historia|histoire|geschichte|história|historie|történelem|歴史|geschiedenis|costruzione|construcción|construction|baugeschichte)$/i,
 'Saga og menning':/^(cultura|culture|kultur|cultura|kultúra|文化|cultuur|patrimonio(?: cultural)?|patrimoine culturel|architettura|arquitectura|architektur)$/i,
 'Vissir þú að?':/^(etimologia|etimología|étymologie|etymologie|toponimia|toponímia|origine du nom|namensherkunft|名称)$/i,
 'Viðburðir og hátíðir':/festivit|festival|feste|fiestas|événements|veranstaltungen|festas|festivál|祭り/i,
 'Íþróttir og leikir':/^(sports?|deportes?|esportes?|スポーツ|idrott)$/i,
 'Markaðir og messur':/mercati|mercados|marchés|märkte|mercados|markeder|piac/i,
 'Dæmigerðir réttir':/cucina|gastronomía|gastronomie|cuisine|küche|culinária|konyha|料理/i,
 'Dæmigerðir drykkir':/bevande|bebidas|boissons|getränke|drikke|italok|飲料/i,
 'Náttúra og upplifanir':/natura|naturaleza|nature|landschaft|^flora$|^fauna$|^espacios protegidos$|^orografía$|^beaches$|^natural environment$|^protected areas$|naturaleza|paisagem|természet|自然/i,
 'Hjólaferðir (allar)':/ciclismo|cicloturismo|cyclisme|radfahren|ciclismo|cykling|kerékpár|自転車/i,
 'Leiðsagðar ferðir':/visite guidate|visitas guiadas|visites guidées|führungen|guiadas|ガイド/i,
};
const REGISTRIES={
 Q9259:{label:'Heimsminjaskrá UNESCO',text:'Staðurinn er á heimsminjaskrá UNESCO.'},
 Q26971668:{label:'Ítalska menningarminjaskráin',text:'Staðurinn er skráður meðal menningarminja á Ítalíu.'},
 Q23712:{label:'Stjórnartíðindi Spánar',text:'Staðurinn hefur verið friðlýstur sem menningarverðmæti á Spáni.'},
 Q11579194:{label:'Menningarminjaskrá Japans',text:'Staðurinn hefur verið skráður sem áþreifanlegt menningarverðmæti í Japan.'},
};
const INSTITUTIONS=[
 ['whc.unesco.org',/^\/(?:en|fr)\/list\/[1-9]\d*\/?$/,'Heimsminjaskrá UNESCO'],
 ['dati.beniculturali.it',/^\/iccd\/schede\/resource\/CulturalInstituteOrSite\/S[0-9]+_[\w%.-]+$/,'Ítalska menningarminjaskráin'],
 ['www.boe.es',/^\/boe\/dias\/\d{4}\/\d\d\/\d\d\/pdfs\/[A-Z0-9-]+\.pdf$/,'Stjórnartíðindi Spánar'],
 ['kunishitei.bunka.go.jp',/^\/heritage\/detail\/\d+\/\d+$/,'Menningarminjaskrá Japans'],
];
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
const sentences=text=>clean(text).match(/.+?(?:[.!?]+(?=\s|$)|$)/g)?.map(clean).filter(Boolean)||[];
const fold=s=>clean(s).normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
const name=s=>fold(s).replace(/[^\p{L}\p{N}]/gu,'');
const words=s=>fold(s).replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const claims=(e,p)=>{const live=((e?.claims||{})[p]||[]).filter(x=>x.rank!=='deprecated'&&x.mainsnak?.snaktype==='value');return live.some(x=>x.rank==='preferred')?live.filter(x=>x.rank==='preferred'):live};
const values=(e,p)=>claims(e,p).map(x=>x.mainsnak.datavalue?.value);
// Destination scope is independent of the search radius for individual attractions.
function destinationKind(e){
 const types=values(e,'P31').map(t=>t?.id);
 const has=(...ids)=>ids.some(id=>types.includes(id));
 if(has('Q79007','Q34442','Q83620','Q22698','Q41176','Q33506','Q3918','Q4022','Q55488','Q4167410'))return null;
 if(has('Q23442','Q1161185','Q1402592'))return 'island';
 if(has('Q123705','Q2983893','Q149621'))return 'district';
 if(has('Q18511725','Q515','Q15253706','Q12813115','Q3957','Q532','Q486972','Q1549591','Q5119','Q200250','Q1637706','Q51929311'))return 'town';
 if(has('Q15284','Q2074737','Q747074','Q484170','Q262166'))return 'municipality';
 const description=words(e.descriptions?.en?.value);
 if(!types.length||!description)return null;
 return /^(?:capital city|city|town|village|municipality|island|neighbou?rhood|district) (?:in|of|on) /.test(description)?
  (/^(?:district|neighbou?rhood)/.test(description)?'district':description.split(' ')[0]):null;
}
const distinctLinks=links=>[...new Map(links.filter(Boolean).map(item=>[item.url,item])).values()];
function institutionalSource(value){
 try{
  const url=new URL(value);
  if(url.username||url.password||url.port||url.search||url.hash)return null;
  const entry=INSTITUTIONS.find(([host,path])=>host===url.hostname&&path.test(url.pathname));
  if(!entry)return null;
  // The Italian linked-data identifiers use an older HTTP URI. Link to its HTTPS equivalent.
  if(url.protocol==='http:'&&url.hostname==='dati.beniculturali.it')url.protocol='https:';
  return url.protocol==='https:'?{url:url.href,label:entry[2]}:null;
 }catch{return null}
}
function heritageNotes(entity){
 const notes=[];
 for(const claim of claims(entity,'P1435')){
  const id=claim.mainsnak.datavalue?.value?.id,registry=REGISTRIES[id];
  if(!registry||claim.qualifiers?.P582?.length)continue;
  const references=(claim.references||[]).flatMap(ref=>ref.snaks?.P854||[])
   .map(snak=>institutionalSource(snak.datavalue?.value)).filter(source=>source?.label===registry.label);
  if(id==='Q26971668'&&(claim.references||[]).some(ref=>ref.snaks?.P248?.some(snak=>snak.datavalue?.value?.id==='Q52897564'))){
   references.push(...claims(entity,'P973').filter(item=>(item.references||[]).some(ref=>
    ref.snaks?.P248?.some(snak=>snak.datavalue?.value?.id==='Q52897564')))
    .map(item=>institutionalSource(item.mainsnak.datavalue?.value)).filter(source=>source?.label===registry.label));
   references.push({label:'Skráning í Wikidata',url:'https://www.wikidata.org/wiki/'+entity.id+'#P1435'});
  }
  const identifiers=values(entity,'P757');
  if(id==='Q9259'&&identifiers.length===1&&typeof identifiers[0]==='string'&&/^[1-9]\d{0,4}$/.test(identifiers[0])){
   references.push({label:registry.label,url:'https://whc.unesco.org/en/list/'+identifiers[0]+'/'});
  }
  if(references.length&&!notes.some(item=>item.text===registry.text))notes.push({text:registry.text,sources:distinctLinks(references).slice(0,2)});
 }
 return notes.slice(0,2);
}
function contextScore(text,requireHistory=false){
 const value=clean(text).toLowerCase();
 const change=/bygg[ðt]|byggingu|stofn|samein|eyðilag|endurreis|herstjór|veldi|miðald|upprun|til forna|constructed|found(?:ed|ing)|unif(?:ied|ication)|restor|destroy|rebuild|empire|medieval|centur|origin|reign|costrui|constru|fondat|fondad|fond[ée]|fondou|gründ|erbaut|impero|imperio|secolo|siglo|siècle|jahrhundert|建立|建設/u.test(value);
 const role=/mikilvæg|þýðing|miðpunkt|miðstöð|höfuðstað|höfuðborg|verslun|menningar|arfleif|gegndi|nýtt sem|starfaði|leiddi til|significan|major|important|influenc|emblem|heritage|trading|centr|capital|served as|became|led to|patrimon|importan|simbolo|symbole|simból|bedeut|文化/u.test(value);
 const specific=/\b(?:[1-9]\d{2,3})\b|[1-9]\d?\.\s*öld|(?:fyrir|eftir) krist|bc\b|bce\b/u.test(value);
 return requireHistory&&!change?0:Number(change)*3+Number(role)*2+Number(specific)*2;
}
const coords=e=>values(e,'P625').filter(c=>c?.globe==='http://www.wikidata.org/entity/Q2'&&Number.isFinite(c.latitude)&&Number.isFinite(c.longitude)&&Math.abs(c.latitude)<=90&&Math.abs(c.longitude)<=180);
const distance=(a,b)=>{const r=x=>x*Math.PI/180,h=Math.sin(r(a.latitude-b.latitude)/2)**2+Math.cos(r(a.latitude))*Math.cos(r(b.latitude))*Math.sin(r(a.longitude-b.longitude)/2)**2;return 12742000*Math.asin(Math.sqrt(Math.min(1,h)))};
const limited=s=>{const words=clean(s).split(' ');if(words.length<=120)return words.join(' ');const text=words.slice(0,120).join(' '),end=Math.max(text.lastIndexOf('. '),text.lastIndexOf('! '),text.lastIndexOf('? '));return end>text.length/2?text.slice(0,end+1):text+'…'};
function articleText(html){
 const t=document.createElement('template');t.innerHTML=html;
 const citations=new Map([...t.content.querySelectorAll('li[id^="cite_note"]')].map(li=>[
  '#'+li.id,distinctLinks([...li.querySelectorAll('a[href]')].map(a=>institutionalSource(a.getAttribute('href')))),
 ]));
 t.content.querySelectorAll('script,style,iframe,object,table,.infobox,.navbox,.hatnote,.ambox,.reflist,.mw-editsection,.geo').forEach(e=>e.remove());
 const intro=[],entries=[],landmarks=new Map(),related=new Map(),foodLinks=new Set(),natureLinks=new Set();let headings=[],anchor='';
 const illustrations=new Map();
 for(const el of t.content.querySelectorAll('h2,h3,h4,p,figcaption,.thumbcaption,ul>li')){
  if(/^H[234]$/.test(el.tagName)){const level=Number(el.tagName[1])-2;headings=headings.slice(0,level);headings[level]=clean(el.textContent).toLowerCase();anchor=el.id||el.querySelector('[id]')?.id||'';continue}
  const listing=el.matches('li');
  const section=headings.at(-1)||'';
  if(listing&&(el.querySelector('ul,ol,p')||el.closest('nav,aside,figure,.toc,.gallery')||
    !CONFIG.events.groups.some(group=>group[1].test(section)||SECTION_ALIASES[group[0]].test(section))))continue;
  const imageCaption=el.matches('figcaption,.thumbcaption');
  if(imageCaption&&anchor){
   const href=el.closest('figure,.thumb')?.querySelector('a.mw-file-description')?.getAttribute('href');
   if(href?.startsWith('/wiki/')&&href.includes(':')){
    try{
     const file=decodeURIComponent(href.split(':').slice(1).join(':')).replaceAll('_',' ');
     illustrations.set(anchor,{file,caption:words(el.textContent)});
    }catch{}
   }
  }
  const prose=!imageCaption&&!el.closest('figure,.thumb,.gallery');
  const food=prose&&headings.some(heading=>FOOD_HEADING.test(heading)||CONFIG.food.groups[1][1].test(heading));
  const weight=headings.some(heading=>TOURISM_SECTION.test(heading))?5:
   headings.some(heading=>LANDMARK_SECTION.test(heading))?3:imageCaption?2:!headings.length?1:0;
  for(const a of el.querySelectorAll('a[href^="/wiki/"]')){
   let title;try{title=decodeURIComponent(a.getAttribute('href').slice(6).split('#')[0]).replace(/_/g,' ')}catch{continue}
   if(title.length<2||title.length>140||/[:|\/\u0000-\u001f]/.test(title))continue;
   if(weight)landmarks.set(title,(landmarks.get(title)||0)+weight);
   if(food&&foodLinks.size<40)foodLinks.add(title);
   if(prose&&natureLinks.size<24&&(NATURE_CARD_HINT.test(title)||NATURE_TITLE.test(title)||headings.some(h=>/parks|gardens|garðar/.test(h))))natureLinks.add(title);
   if(prose&&(OLYMPIC_EDITION.test(title)||NATURE_TITLE.test(title))){
    related.set(title,(related.get(title)||0)+1);
   }
  }
  if(!prose)continue;
  const sources=distinctLinks([...el.querySelectorAll('a[href^="#cite_note"]')].flatMap(a=>citations.get(a.getAttribute('href'))||[])).slice(0,2);
  const names=[...new Set([...el.querySelectorAll('a[href^="/wiki/"]')].map(a=>clean(a.textContent))
   .filter(label=>label.length<=80&&/^\p{Lu}[\p{L}’'-]+(?:\s+\p{Lu}[\p{L}’'-]+)+$/u.test(label)))].slice(0,8);
  const cited=!!el.querySelector('a[href*="cite_note"]');
  el.querySelectorAll('.reference,sup').forEach(e=>e.remove());
  const text=clean(el.textContent).replace(/[\u200B\uFEFF]/g,'');if(text.length<40||text.length>12000)continue;
  // A caption, a linked subject in this paragraph and the Commons file must agree.
  const figure=illustrations.get(anchor);
  let illustration;
  if(figure)for(const a of el.querySelectorAll('a[href^="/wiki/"]:not(.mw-disambig)')){
   const label=words(a.textContent);
   if(label.length<9||!label.includes(' ')||!figure.caption.startsWith(label)||
      !words(figure.file).includes(label)||!words(text).startsWith(label))continue;
   try{
    const article=decodeURIComponent(a.getAttribute('href').slice(6)).replaceAll('_',' ');
    if(!/[:|#]/.test(article))illustration={file:figure.file,article,label};
   }catch{}
   break;
  }
  if(!headings.length)intro.push(text);else entries.push({illustration,cited,listing,caption:listing?text.split(/[,.:;–]/)[0].trim():'',heading:headings[headings.length-1],parents:headings.slice(0,-1),text,anchor,sources,names});
 }
 return {intro,entries,foodLinks:[...foodLinks],natureLinks:[...natureLinks],related:[...related].sort((a,b)=>b[1]-a[1]).map(([title])=>title),
  landmarks:[...landmarks].sort((a,b)=>b[1]-a[1]).slice(0,38).map(([title])=>title)};
}
let reviewedCatalogue,catalogueRetry=0;
async function reviewedNotes(id,category,country,place){
 const key=place?.source||id;
 if((!place&&!qid(id))||typeof key!=='string'||!category||Date.now()<catalogueRetry)return [];
 if(!reviewedCatalogue){
  reviewedCatalogue=(async()=>{
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),2500);
   try{
    const response=await fetch(new URL('./nearby-knowledge.json?v=1',assetBase),{
     credentials:'omit',cache:'no-cache',redirect:'error',referrerPolicy:'no-referrer',signal:controller.signal,
    });
    if(!response.ok)return null;
    const data=await response.json();
    if(data?.version!==1||!Array.isArray(data.items))return null;
    const byId=new Map();
    for(const item of data.items){
     const id=qid(item?.qid)?item.qid:item?.listing?.url;
     if(typeof id!=='string')continue;
     const items=byId.get(id)||[];
     items.push(item);byId.set(id,items);
    }
    return byId;
   }catch{return null}
   finally{clearTimeout(timer)}
  })();
 }
 const rows=await reviewedCatalogue;
 if(!rows){reviewedCatalogue=null;catalogueRetry=Date.now()+60000;return []}
 const today=new Date().toISOString().slice(0,10);
 return (rows.get(key)||[]).filter(row=>row.category===category&&
  (!place||(row.qid===null&&!row.section&&row.listing?.url===key&&
   Number.isFinite(row.listing.latitude)&&Number.isFinite(row.listing.longitude)&&distance(row.listing,place)<=250))&&
  (!country||row.country===country)&&/^[A-Z]{2}$/.test(row.country)&&
  /^\d{4}-\d{2}-\d{2}$/.test(row.reviewedOn)&&row.reviewedOn<=today&&
  typeof row.text==='string'&&row.text.length>=35&&row.text.length<=750&&
  typeof row.section==='string'&&Array.isArray(row.sources)&&row.sources.length>0&&
  row.sources.length<=4&&row.sources.every(item=>typeof item?.label==='string'&&item.label.length<=90&&
   (institutionalSource(item.url)?.url===item.url||/^https:\/\/www\.wikidata\.org\/wiki\/Q[1-9][0-9]{0,14}(?:#P[1-9][0-9]*)?$/.test(item.url)||
    /^https:\/\/[a-z]{2,3}\.wikipedia\.org\/w\/index\.php\?oldid=[1-9]\d{0,15}$/.test(item.url)||
    /^https:\/\/ich\.unesco\.org\/en\/RL\/[a-z0-9-]+-[0-9]{5}$/.test(item.url)||
    /^https:\/\/schweizmobil\.ch\/en\/cycling-in-switzerland\/route-[1-9][0-9]*\/stage-[1-9][0-9]*$/.test(item.url)||
    [
     'https://kyoto-honnouji.jp/en/pages/about',
     'https://www.wien.info/en/dine-drink/viennese-cuisine/recipes/meat-fish/schnitzel-357484',
     'https://www.wien.info/en/livable-vienna/water-in-vienna/viennese-water-364316',
     'https://www.wien.info/en/see-do/sights-from-a-to-z/city-hall-343230',
     'https://www.wien.gv.at/en/content/webcam-city-hall','https://www.wien.gv.at/en/leisure/rathauspark',
     'https://www.wien.gv.at/en/environment/watersupply',
     'https://www.wien.gv.at/freizeit/prater',
     'https://www.historicenvironment.scot/visit/all/holyrood-park/history-and-stories/',
     'https://blog.visitvalencia.com/curiosidades-barrios-de-valencia-para-contar-ninos',
     'https://www.myswitzerland.com/en-us/experiences/route/aare-route-8_03/',
    ].includes(item.url)))).slice(0,12);
}
function sourceUrl(value){try{const u=new URL(value);return u.protocol==='https:'&&!u.username&&!u.password&&!u.port?u.href:null}catch{return null}}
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
 const node=(tag,text,cls)=>{const e=document.createElement(tag);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e};
 const link=(text,url)=>{const e=node('a',text);e.href=url;e.target='_blank';e.rel='noopener noreferrer';return e};
function foodFrame(img,source,title){
 const frame=link('',source);frame.className='nearby-photo-frame nearby-food-picture';
 frame.setAttribute('aria-label','Opna mynd: '+title);frame.append(img);return frame;
}
function reference(text,url,label=text.replace(' ↗','')){
 const a=link(text,url);
 a.dataset.sourceLabel=label;
 return a;
}
function photoList(label='Myndheimildir'){
 // Inert records stay with their owner and never introduce another control.
 const list=node('template');
 list.dataset.credit=label;list.content.append(node('ul'));return list;
}
function foodCredit(list,item,image){
 const entry=node('li');entry.append(link(image.title||image.alt||item.title,image.source),document.createTextNode(' · '+image.author+' · '),link(image.license,image.licenseUrl));
 if(image.credit)entry.append(document.createTextNode(' · '+image.credit));
 entry.append(document.createTextNode(' · Smámynd.'));list.content.querySelector('ul').append(entry);
}
function savedFoodPicture(p,card){
 const profile=window.NearbyFoodData?.profiles?.[p.foodProfile];
 const item=profile?.sections?.flatMap(s=>s.items).find(i=>i.title===p.name&&i.source.url===p.source);
 const photo=foodImage(item?.image);if(!photo)return false;
 const frame=node('span',null,'nearby-photo-frame'),img=node('img');img.onerror=()=>frame.remove();img.src=photo.local;img.alt=photo.alt||p.name;frame.append(img);card.prepend(frame);
 const list=photoList();foodCredit(list,item,photo);card.append(list);return true;
}
// Reviewed destination context only. Never attach a city tradition to a venue.
const traditionSection={events:0,sights:2};
let traditionFile;
async function traditions(category,city,country){
 if(!Object.hasOwn(traditionSection,category)||!city||!country)return [];
 try{
  // A shared local read must survive a different panel being closed.
  traditionFile??=fetch(new URL('./nearby-unesco.json?v=1',assetBase),{
   credentials:'omit',cache:'no-cache',redirect:'error',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(3000)
  }).then(async response=>{
   if(!response.ok)throw Error('ICH001');
   const rows=await response.json();
   if(!Array.isArray(rows))throw Error('ICH001');
   return rows;
  }).catch(error=>{traditionFile=null;throw error});
  return (await traditionFile).filter(row=>row?.city===city&&row.country===country&&
   typeof row.ref==='string'&&/^\d{5}$/.test(row.ref)&&typeof row.text==='string'&&row.text.trim());
 }catch{return []}
}
function traditionNote(rows,entry){
 return rows.find(note=>note.sources.length===1&&
  note.sources[0].url.startsWith('https://ich.unesco.org/en/RL/')&&
  note.sources[0].url.endsWith('-'+entry.ref));
}
function renderTraditions(section,local,notes){
 section.append(node('p','Handvalið og yfirfarið efni','notice'));
 const credits=photoList('UNESCO · Menningarhefðir');
 const item=node('li');
 item.append(link('UNESCO · ICH001','https://data.unesco.org/explore/dataset/ich001/'),
  document.createTextNode(' · Handvaldar færslur með yfirfarinni borgartengingu · Heiti þýdd og stytt · '),link('CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/'));
 credits.content.querySelector('ul').append(item);
 for(const row of local){
  const note=traditionNote(notes,row);
  const p=node('p',(note?.text||row.text)+' ');
  p.append(reference('Nánar á ensku ↗',note?.sources[0].url||'https://ich.unesco.org/en/RL/'+row.ref,'UNESCO · '+row.text));
  section.append(p);
 }
 section.append(credits);
}
// Verified level-two anchors from action=parse (tocdata + properties + revid).
// Link to that revision only. No copied prose, live schedules or venue claims.
const guideCities={
 'Q239:BE':5473714, 'Q1741:AT':5450282, 'Q78:CH':5471619, 'Q8818:ES':5471250
};
const guideSections={
 sights:{See:'Áhugaverðir staðir',Get_around:'Samgöngur',Cope:'Hagnýtar upplýsingar'},events:{Buy:'Verslun'},
 outdoors:{Do:'Afþreying'},food:{Eat:'Matur',Drink:'Drykkir'},
 practical:{Get_around:'Samgöngur',Cope:'Hagnýtar upplýsingar'}
};
function renderGuide(parent,category,key,save){
 const revision=guideCities[key],sections=guideSections[category];
 if(!Number.isSafeInteger(revision)||!Object.hasOwn(guideSections,category))return false;
 const article=node('article',null,'nearby-destination-context');
 article.dataset.creditName=parent.closest('[data-credit-name]')?.dataset.creditName||'Wikivoyage';
 article.append(node('p','Wikivoyage · Á ensku','notice'));
 for(const [anchor,label] of Object.entries(sections)){
  const url='https://en.wikivoyage.org/w/index.php?oldid='+revision+'#'+anchor;
  article.append(reference(label+' ↗',url),document.createTextNode(' '));
 }
 save?.(article);
 parent.append(article);
 return true;
}
function savedContext(details,category,key){
 if(typeof key!=='string')return false;
 if(key.startsWith('voyage:')){
  if(!renderGuide(details,category,key.slice(7)))details.append(node('p','Ferðafróðleikur er ekki tiltækur.','notice'));
  return true;
 }
 const match=/^ich:(Q[1-9]\d*):([A-Z]{2})$/.exec(key);
 if(!match||!Object.hasOwn(traditionSection,category))return false;
 details.addEventListener('toggle',async function showSaved(){
  if(!details.open)return;
  details.removeEventListener('toggle',showSaved);
  const local=await traditions(category,match[1],match[2]);
  if(local.length){
   const notes=await reviewedNotes(match[1],category,match[2]);
   renderTraditions(details,local,notes.filter(note=>note.section===CONFIG[category].groups[traditionSection[category]][0]));
  }
  else details.append(node('p','Menningarhefðir eru ekki tiltækar.','notice'));
 });
 return true;
}
function mount({host,addStar,eventSections,localContext,refreshLocal}){
 const outer=document.createElement('details');outer.className='nearby-culture';outer.hidden=true;
 const title=document.createElement('summary'),body=document.createElement('div');body.className='nearby-culture-body';outer.append(title,body);host.append(outer);
 body.classList.add('nearby-section-credits');
 const photos=window.NearbyPhotos?.mount({host:body,thumbnailWidth:960,addCredit:addCardCredit});
 // Remember only topic choices for this opening, never nested card details.
 const choices=new Map();
 function configure(section,state){
  const key=section.dataset.guide||section.firstElementChild.textContent;
  section.open=state.get(key)??!section.dataset.guide;
  section.addEventListener('toggle',()=>{
   if(section.isConnected)state.set(key,section.open);
  });
 }
 function appendSection(section){
  configure(section,choices);
  body.append(section);
 }
 function contextCard(card,title){
  const copy=card.querySelector(':scope > .nearby-food-copy')||card;
  const heading=copy.querySelector('h5,h4');
  const details=node('details'),summary=node('summary',null,'nearby-result-overview');
  card.dataset.creditName=title;
  summary.append(node('strong',title));
  const lead=copy.querySelector('p[lang],p:not(.notice)');
  if(lead&&category!=='food'){
   const preview=clean(lead.textContent);
   const brief=node('span',preview.length>96?preview.slice(0,94).replace(/\s+\S*$/,'')+'…':preview,'notice');
   brief.lang=lead.lang||'is';
   if(LANG_LABELS[brief.lang])summary.append(node('span','Á '+LANG_LABELS[brief.lang],'notice'));
   summary.append(brief);
  }
  const source=heading?.querySelector('a');
  if(source){source.textContent='Lesa meira ↗';copy.append(source)}
  heading?.remove();
  details.append(summary,...Array.from(copy.children).filter(el=>!el.matches('.nearby-star')));
  if(copy!==card)copy.remove();
  card.classList.add('nearby-result','nearby-context-card');
  card.prepend(details);
 }
 // Use the same image frame, copy column, disclosure and star as the food rows.
 function articleLayout(card,title,detail){
  card.classList.add('nearby-food-item','nearby-naples-food','nearby-reading-card');
  card.dataset.creditName=title;
  const copy=node('div',null,'nearby-food-copy');
  copy.append(node('h5',title));
  const translation=detail.querySelector(':scope > .nearby-translated');
  if(translation)copy.append(translation);
  const lead=detail.querySelector('p[lang],p:not(.notice)');
  if(lead){
   const text=clean(lead.textContent);
   if(LANG_LABELS[lead.lang])copy.append(node('p','Á '+LANG_LABELS[lead.lang],'notice'));
   const parts=sentences(text);
   const split=parts.length>1&&!/\b(?:St|Mt|Dr|Mr|Mrs|Prof)\.$/.test(parts[0])&&parts[0].length<=135&&parts[0].length>=35&&!lead.querySelector('a');
   if(split)lead.textContent=parts.slice(1).join(' ');
   const brief=node('p',split?parts[0]:text.length>100?text.slice(0,98).replace(/\s+\S*$/,'').replace(/[.,;:]+$/,'')+'…':text);
   if(!split&&text.length>100)brief.className='nearby-reading-preview';
   brief.lang=lead.lang||'is';
   copy.append(brief);
  }
  // A short lead needs no second copy in the disclosure.
  if(lead&&!lead.querySelector('a')&&lead.textContent===copy.querySelector('p[lang]')?.textContent){
   const block=lead.closest('.nearby-culture-original');
   if(block)block.querySelector('strong')?.remove();
   lead.remove();
  }
  const more=node('div',null,'nearby-food-more'),details=node('details',null,'nearby-food-detail');
  const summary=node('summary','Nánar');
  summary.setAttribute('aria-label','Nánar · '+title);
  details.append(summary,...detail.childNodes);
  if(!details.querySelector('p:not(.nearby-culture-source),details,a:not(.nearby-culture-source a)')){
   copy.append(...details.querySelectorAll('.nearby-culture-source,template[data-credit]'));
   card.append(copy);
  }else{more.append(details);card.append(copy,more)}
  return card;
 }
 function readingCard(snapshot,photos){
  if(!snapshot.readingSection||!sourceUrl(snapshot.source)||!sourceUrl(snapshot.license)||!snapshot.description)return;
  const detail=node('div');
  if(!snapshot.translated&&!['is','en'].includes(snapshot.readingLanguage)){
   const card=node('article',null,'nearby-food-item nearby-naples-food nearby-reading-card');
   card.dataset.creditName=snapshot.readingSection;
   const copy=node('div',null,'nearby-food-copy');
   copy.append(node('h5',snapshot.readingSection),node('p','Vistuð lýsing er ekki tiltæk á íslensku eða ensku.'),
    sourceCredit({revision:snapshot.source,license:snapshot.license}));
   card.append(copy);
   return card;
  }
  const source={revision:snapshot.source,license:snapshot.license,lang:snapshot.readingLanguage};
  if(snapshot.origin){
   const line=node('p',snapshot.description);line.lang='is';
   const info=node('template');
   info.dataset.credit='Framkvæmdastjórn ESB · eAmbrosia';
   info.content.append(link('Skrá ESB ↗',source.revision),' · Úrval · ',
    link('Endurnotkun ↗','https://commission.europa.eu/legal-notice_en'),' · ',link('CC BY 4.0',source.license));
   detail.append(line,info);
  }else if(snapshot.unesco||snapshot.voyage){
   const line=node('p',snapshot.description);line.lang='en';
   detail.append(line);
   credit(detail,snapshot.unesco?'UNESCO · stytt úrval':'Wikivoyage · stytt úrval',source.revision);
  }else detail.append(...prose({source,text:snapshot.description,original:!!snapshot.original,translated:!!snapshot.translated,
   sources:Array.isArray(snapshot.references)?snapshot.references.filter(r=>sourceUrl(r?.url)):[]}));
  const card=articleLayout(node('article'),snapshot.name,detail);

  if(snapshot.wikidata&&qid(snapshot.wikidata)){
   (card.querySelector('details')||card.querySelector('.nearby-food-copy')).append(reference('Staðarheimild ↗','https://www.wikidata.org/wiki/'+snapshot.wikidata));
   photos?.watch(snapshot,card,card);
  }
  else if(snapshot.illustration)photos?.watchIllustration?.(snapshot,card);
  return card;
 }
 function appendReading(section,entry,entity,label){
  const lang=entry.source.lang;
  const subject=entry.names?.find(n=>n!==entry.source.title&&n.length<=60&&entry.text.includes(n)&&
   words(entry.text).replace(/^the /,'').startsWith(words(n)+' '));
  const title=clean(entry.namedTopic||subject||entry.illustration?.article||
   (entry.caption&&entry.caption.length<=72&&!entry.translated?entry.caption:'')||
   [entry.regionalName||entry.source.title||entity.labels?.en?.value||stop?.name,label].join(' · '));
  let name=title.charAt(0).toUpperCase()+title.slice(1);
  const titles=Array.from(section.querySelectorAll('[data-credit-name]'),e=>e.dataset.creditName);
  if(titles.includes(name)){
   const date=entry.text.match(/(?:^|\s)([1-2]\d{3}|\d{1,2}\. öld)\b/)?.[1];
   const qualifier=date||entry.names?.find(n=>!name.includes(n)&&entry.text.includes(n));
   if(qualifier&&!titles.includes(name+' · '+qualifier))name+=' · '+qualifier;
   else name+=' · '+(titles.length+1);
  }
  const topic=entry.topicId?{wikidata:entry.topicId,subject:true,knowledgeCategory:category,
   hostAreas:[entity.id,...claims(entity,'P131').filter(c=>!c.qualifiers?.P582).map(c=>c.mainsnak.datavalue?.value?.id).filter(qid)],
   leadFile:entry.leadFile}:{};
  const snapshot={name,...topic,voyage:entry.voyage,illustration:entry.illustration,
   readingSection:label,readingLanguage:entry.structured?'is':lang,description:entry.text,
   source:entry.source.revision+(entry.anchor?'#'+encodeURIComponent(entry.anchor):''),
   license:entry.source.license,original:!!entry.original,translated:!!entry.translated,references:entry.sources};
  const card=readingCard(snapshot,cardPhotos);
  if(!card)return;
  section.append(card);
  const id=['reading',entity.id,label,lang,entry.anchor||'',textKeys(entry.text)[0]];
  addStar?.(card,entry.category||category,JSON.stringify(id),snapshot);
 }
 function addCardCredit(entry,card){
  const list=photoList();
  const title=entry.querySelector(':scope > strong');
  if(title&&title.textContent===card.dataset.creditName)title.remove();
  if(card.matches('.nearby-food-hero,.nearby-food-item')){
   const file=entry.querySelector('a[href^="https://commons.wikimedia.org/wiki/File:"]')?.href;
   // A cover and its dish share one named attribution even after paging.
   const hero=card.matches('.nearby-food-hero');
   const other=hero?'.nearby-food-item':'.nearby-food-hero';
   const match=file&&Array.from(body.querySelectorAll(other+' > template[data-credit]')).find(el=>el.dataset.foodFile===file);
   if(match){
    if(hero){match.dataset.credit='Forsíðumynd og smámynd';return}
    match.remove();
   }
   if(file)list.dataset.foodFile=file;
   if(match||hero)list.dataset.credit=match?'Forsíðumynd og smámynd':'Forsíðumynd';
  }
  list.content.querySelector('ul').append(entry);
  card.append(list);
 }
 const cardPhotos=window.NearbyPhotos?.mount({host:body,allowSecondaryImage:true,addCredit:addCardCredit});
 let category=null,stop=null,stamp='',epoch=0,controller=null,loaded=false,lastCall=0;
 const identities=new Map(),articles=new Map(),countries=new Map(),items=new Map(),cooldowns=new Map(),translations=new Map(),landmarks=new Map(),natureCards=new Map();
 const landmarkJobs=new WeakMap();
 let translationUnavailable=false;

 function cache(map,key,value){map.set(key,{version:selectionVersion,value,until:Date.now()+3600000});if(map.size>40)map.delete(map.keys().next().value);return value}
 function get(map,key){const c=map.get(key);return c?.version===selectionVersion&&c.until>Date.now()?c.value:undefined}
 async function read(url,signal){
  const site=url.hostname;
  if([site,site+url.pathname].some(key=>Date.now()<(cooldowns.get(key)||0)))throw Error('cooldown');
  const delay=Math.max(0,300-(Date.now()-lastCall));if(delay)await new Promise(r=>setTimeout(r,delay));
  if(signal.aborted)throw new DOMException('Aborted','AbortError');lastCall=Date.now();
  const request=new AbortController(),cancel=()=>request.abort();
  signal.addEventListener('abort',cancel,{once:true});
  const timer=setTimeout(cancel,8000);
  const headers=url.pathname==='/w/api.php'?{'Api-User-Agent':AGENT}:undefined;
  try{const r=await fetch(url,{cache:'no-cache',credentials:'omit',referrerPolicy:'no-referrer',headers,signal:request.signal});if(r.status===429||r.status===503){const raw=r.headers.get('Retry-After'),s=Number(raw),d=Date.parse(raw);cooldowns.set(site,Date.now()+Math.min(3600000,Math.max(60000,s>0?s*1000:Number.isFinite(d)?d-Date.now():60000)));throw Error('cooldown')}if(!r.ok)throw Error('provider');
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
  const ids=values(entity,'P17').map(x=>x?.id);if(!ids.length||ids.length>5||!ids.every(qid))return false;
  for(const id of new Set(ids))if(get(countries,id)===undefined){
   const record=await entityRecord(id,signal);
   cache(countries,id,values(record,'P297').filter(v=>typeof v==='string'));
  }
  return ids.every(id=>{const codes=get(countries,id);return codes?.length&&codes.every(c=>c===code)});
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
  const kind=destinationKind(entity);
  if(!kind||(s.wikidata&&s.wikidata!==entity.id))return false;
  const names=[...Object.values(entity.labels||{}),...Object.values(entity.aliases||{}).flat()].map(x=>name(x?.value));
  const points=coords(entity);
  if(!names.includes(name(title))||!points.length||points.length!==values(entity,'P625').length)return false;
  if(qualifier&&!Object.values(entity.descriptions||{}).some(d=>(' '+words(d?.value)+' ').includes(' '+qualifier+' ')))return false;
  return points.every(p=>distance(p,s)<=(qualifier||kind==='district'?2000:15000));
 }
 async function page(lang,title,signal){
  if(typeof title!=='string'||title.length>250||/[|\u0000-\u001f]/.test(title))return null;
  const d=await api(lang+'.wikipedia.org',{action:'query',titles:title,redirects:'1',prop:'pageprops',meta:'siteinfo',siprop:'rightsinfo'},signal),p=d.query?.pages?.[0];
  if(!p||p.missing||p.ns!==0||p.pageprops?.disambiguation!==undefined||!qid(p.pageprops?.wikibase_item)||!Number.isInteger(p.pageid))return null;
  return {...p,rights:d.query.rightsinfo};
 }
 async function identify(s,signal){
  const key=JSON.stringify([s.wikidata,s.name,s.latitude,s.longitude,s.country_code]),saved=get(identities,key);if(saved!==undefined)return saved;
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
  const history=group[0]==='Yfirlit og saga'||group[0]==='Saga';
  const cultural=group[0]==='Saga og menning';
  const matches=heading=>group[1].test(heading)||SECTION_ALIASES[group[0]]?.test(heading);
  const accepts=p=>matches(p.heading)||((history||cultural)&&
   p.parents?.some(matches)&&
   !/^(economy|population|transport|tourism|atvinnulíf|íbúar|samgöngur)$/.test(p.heading));
  let rows=a.entries.filter(p=>accepts(p)&&(!p.listing||CONFIG.events.groups.some(g=>g[0]===group[0]))&&!p.text.endsWith(':'));
  if(cultural)rows=rows.filter(p=>!CONFIG.events.groups.some(g=>g[1].test(p.heading)||SECTION_ALIASES[g[0]].test(p.heading))&&!/^(?:diet|food|cuisine|gastronomía)$/.test(p.heading));
  if(group[0]==='Náttúra og upplifanir'){
   rows=rows.filter(p=>!/^\s*(?:transport|parking|car parks?|business parks?)/i.test(p.heading));
   if(!rows.length){
    const natural=/\b(?:beaches|bays?|coastline|peninsula|mountains?|nature reserves?|forests?|playas?|bahía|costa|península|montañas?|bosques?|parques? naturales?)\b/iu;
    for(const p of a.entries.filter(p=>/^(?:geography|tourism and sights|geografía|entorno natural|litoral|playas|relieve|medio natural|parques y jardines)$/i.test(p.heading))){
     const text=sentences(p.text).filter(t=>natural.test(t)).join(' ');
     if(text.length>=40)rows.push({...p,text});
    }
   }
   if(!rows.length&&a.lang==='en'){
    const landscape=/\b(?:river|bay|coast|mountains?|lakes?|beaches?|peninsula|estuary|valley|seaside)\b/i;
    for(const paragraph of a.intro){
     const text=sentences(paragraph).filter(t=>landscape.test(t)&&!/\b(airport|population|motorway|administrative|district|railway)\b/i.test(t)).join(' ');
     if(text.length>=60)rows.push({text,anchor:'',sources:[]});
    }
   }
  }
  if(!rows.length&&['Hjólaferðir (allar)','Leiðsagðar ferðir','Markaðir og messur'].includes(group[0])){
   const terms={
    'Hjólaferðir (allar)':/\b(?:cycling routes?|bike trails?|cycle paths?|bike paths?|carril(?:es)? bici|rutas? ciclistas?|cicloturismo|pistes? cyclables?)\b/i,
    'Leiðsagðar ferðir':/\b(?:guided (?:tours?|walks?|hikes?)|visitas? guiadas?|rutas? guiadas?|visites? guidées?)\b/i,
    'Markaðir og messur':/\b(?:farmers[’']? markets?|street markets?|flea markets?|mercadillos?|mercados? (?:municipales?|de abastos|al aire libre)|ferias? (?:anuales?|agrícolas?))\b/i
   }[group[0]];
   for(const p of a.entries.filter(p=>!p.listing)){
    const text=sentences(p.text).filter(t=>terms.test(t)).join(' ');
    if(text.length>=40)rows.push({...p,text});
   }
  }
  if(group[0]==='Markaðir og messur'&&a.lang==='en'){
   for(const paragraph of a.entries){
    if(paragraph.heading!=='shopping')continue;
    const text=sentences(paragraph.text).filter(sentence=>PHYSICAL_MARKET.test(sentence)).join(' ');
    if(text.length>=40)rows.push({...paragraph,text});
   }
  }
  if(group[0]==='Dæmigerðir réttir')rows=rows.filter(p=>!CONFIG.food.groups[1][1].test(p.heading));
  if(history||cultural){
   if(history)rows=[...rows,...a.intro.flatMap(text=>sentences(text))
    .filter(text=>text.length>=45&&contextScore(text,true)>=3).map(text=>({text,anchor:'',sources:[]}))];
   rows=rows.filter(p=>contextScore(p.text,history)>=3&&!/^(?:see|more information|sjá einnig)\b/i.test(p.text))
    .sort((x,y)=>contextScore(y.text)+Number(Boolean(y.anchor))+Math.min(y.sources?.length||0,1)-
     contextScore(x.text)-Number(Boolean(x.anchor))-Math.min(x.sources?.length||0,1));
  }
  if(group[0]==='Vissir þú að?'&&!rows.length){
   rows=a.entries.filter(row=>/þjóðsögn|munnmæli|skjaldarmerki|kjörorð|orðsif|var nefnd eftir|according to legend|coat of arms|motto|named after|según la leyenda|secondo la leggenda|selon la légende/u.test(row.text.toLowerCase()));
  }
  if(CONFIG.events.groups.some(g=>g[0]===group[0])){
   const relevant={
    'Viðburðir og hátíðir':/festival|carnival|hátíð|kjötkveðju/i,
    'Íþróttir og leikir':/marathon|spectator|public swimming|open to the public|áhorfend|maraþon/i,
    'Markaðir og messur':/market|fair|markað|messa/i
   }[group[0]];
   rows=rows.map(row=>({...row,text:sentences(row.text).filter(t=>relevant.test(t)&&
    /\b(annual\w*|each|every|weekly|monthly|regularly|takes place|is held|open to the public)\b|árleg|ár hvert|vikuleg|haldin|opið/i.test(t)&&
    !pastEvent(t)).join(' ')})).filter(r=>r.text.length>=40);
  }
  if(category==='food'||!group[1])return rows;
  // Combine consecutive paragraphs of the same topic, retaining their citations.
  const combined=[],seen=new Set();
  for(const row of rows){
   const fresh=sentences(row.text).filter(t=>{
    const k=words(t);
    if(seen.has(k))return false;
    seen.add(k);return true;
   }).join(' ');
   if(!fresh)continue;
   const last=combined.at(-1);
   if(last&&last.anchor===row.anchor&&!row.listing&&!last.listing&&!row.illustration&&last.text.length+fresh.length<750){
    last.text+=' '+fresh;
    last.sources=distinctLinks([...(last.sources||[]),...(row.sources||[])]);
    last.names=[...new Set([...(last.names||[]),...(row.names||[])])];
   }else combined.push({...row,text:fresh});
  }
  return combined;
 }
 function sourceCredit(source,anchor,translated,sources=[]){
  const attribution=node('p',null,'notice nearby-culture-source');
  attribution.append(link('Texti: höfundar Wikipedia',source.revision+(anchor?'#'+encodeURIComponent(anchor):'')),
   document.createTextNode(translated?' · Vélþýtt úr '+LANG_LABELS[source.lang]+' · ':' · Styttur úrdráttur · '),link('CC BY-SA',source.license));
  for(const record of sources)attribution.append(document.createTextNode(' · '),link(record.label,record.url));
  return attribution;
 }
 function prose(row){
  const text=node('p',row.text);text.lang=row.original?row.source?.lang||'en':'is';
  const credit=row.entityCredit||sourceCredit(row.source,row.anchor,row.translated,row.sources);
  const scope=row.regionalName?[node('p','Svæðisfróðleikur · '+row.regionalName,'notice')]:[];
  if(row.translated)scope.push(node('p','Vélþýtt á íslensku','notice nearby-translated'));
  if(!row.original)return [...scope,text,credit];
  const block=node('div',null,'nearby-culture-original');
  const label=node('strong','Á '+(LANG_LABELS[row.source?.lang]||'ensku')),button=node('button','Afrita texta','btn small');
  const status=node('span',null,'notice');status.setAttribute('role','status');button.type='button';
  button.addEventListener('click',async()=>{
   try{
    await navigator.clipboard.writeText(row.text);
    status.textContent=' Texti afritaður.';
   }catch{
    const selection=window.getSelection();
    if(selection){
     const range=document.createRange();range.selectNodeContents(text);selection.removeAllRanges();selection.addRange(range);
    }
    status.textContent=selection?' Texti valinn. Notaðu afritun í tækinu.':' Veldu textann til að afrita hann.';
   }
  });
  block.append(label,text,credit,button,status);return [...scope,block];
 }
 function factLine(note){
  const p=node('p',note.text);p.lang='is';
  for(const source of note.sources){
   const a=link(source.label,source.url);a.classList.add('nearby-culture-source');p.append(' ',a);
  }
  return p;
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
 async function translate(rows,signal){
  if(!rows.length)return [];
  const source=rows[0].source.lang,texts=rows.map(row=>row.text);
  const names=[...new Set(rows.flatMap(row=>row.names||[]))].slice(0,12);
  const key=text=>JSON.stringify([source,names,text]);
  const missing=[...new Set(texts.filter(text=>get(translations,key(text))===undefined))];
  // Only an already installed browser model. No downloads or third-party service.
  if(missing.length&&globalThis.Translator?.availability){
   const pair={sourceLanguage:source,targetLanguage:'is'};
   let model;
   try{
    if(await Translator.availability(pair)==='available'){
     model=await Translator.create({...pair,signal});
     for(const original of missing){
      const text=await model.translate(original,{signal});
      if(text&&text.length<=1500&&words(text)!==words(original)&&
       names.every(n=>!original.includes(n)||text.includes(n)))cache(translations,key(original),text);
     }
    }
   }catch(error){if(signal.aborted)throw error}
   finally{model?.destroy()}
  }
  if(missing.length&&!translationUnavailable&&missing.every(t=>!get(translations,key(t)))){
   const request=new AbortController(),cancel=()=>request.abort();
   if(signal.aborted)cancel();
   signal.addEventListener('abort',cancel,{once:true});
   const timer=setTimeout(cancel,6500);
   try{
    const response=await fetch(translationEndpoint(),{method:'POST',credentials:'omit',redirect:'error',
     referrerPolicy:'no-referrer',headers:{'Content-Type':'text/plain;charset=UTF-8'},body:JSON.stringify({texts:missing,source,names}),signal:request.signal});
    if([404,405,501].includes(response.status))translationUnavailable=true;
    if(response.ok){
     const data=await response.json();
     if(data?.language==='is'&&Array.isArray(data.texts)&&data.texts.length===missing.length){
      data.texts.forEach((text,i)=>{
       if(typeof text==='string'&&text.length<=1500&&words(text)&&words(text)!==words(missing[i])&&names.every(n=>!missing[i].includes(n)||text.includes(n)))cache(translations,key(missing[i]),text);
      });
     }
    }
   }catch(error){if(signal.aborted)throw error}
   finally{clearTimeout(timer);signal.removeEventListener('abort',cancel)}
  }
  return texts.map(text=>get(translations,key(text))||null);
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
 function introduction(source,seen){
  const paragraph=source?.intro.find(text=>(text.match(/\p{L}{2,}/gu)?.length||0)>=6);
  const text=excerpt(paragraph);
  if(text.length<40||textKeys(text).some(key=>seen.has(key)))return null;
  return {text,anchor:'',source};
 }
 async function relatedIntroduction(destination,sources,section,signal,seen){
  const historical=section==='Saga og menning',pattern=historical?OLYMPIC_EDITION:NATURE_TITLE;
  const country=String(stop.country_code).toUpperCase(),center=coords(destination)[0];
  const today=new Date().toISOString().slice(0,10);
  const checked=new Set([destination.id]);
  for(const source of sources.filter(Boolean)){
   const titles=source.related.filter(title=>pattern.test(title)).slice(0,4);
   if(!titles.length)continue;
   try{
    const result=await api(source.lang+'.wikipedia.org',{action:'query',titles:titles.join('|'),redirects:'1',prop:'pageprops'},signal);
    const pages=result.query?.pages||[];
    if(historical){
     const year=page=>Number(page.title?.match(/\b(?:19|20)\d{2}\b/)?.[0])||0;
     pages.sort((a,b)=>year(b)-year(a));
    }
    const ids=pages.flatMap(page=>{
     const id=page.pageprops?.wikibase_item;
     if(page.ns!==0||page.pageprops?.disambiguation!==undefined||!qid(id)||checked.has(id))return [];
     checked.add(id);return [id];
    });
    for(const id of ids){
     try{
      const subject=await entityRecord(id,signal);
      if(!subject.sitelinks?.iswiki&&!(historical&&subject.sitelinks?.enwiki))continue;
      const types=values(subject,'P31').map(type=>type?.id);
      const points=coords(subject),ends=values(subject,'P582').map(end=>end?.time?.slice(1,11));
      const relevant=historical?
       types.some(type=>OLYMPIC_TYPES.has(type))&&values(subject,'P276').some(place=>place?.id===destination.id)&&
        ends.length&&ends.every(end=>/^\d{4}-\d{2}-\d{2}$/.test(end)&&end<today):
       types.some(type=>NATURE_TYPES.has(type))&&center&&points.length&&points.every(point=>distance(point,center)<=20000);
      if(!relevant||!await countryMatches(subject,country,signal))continue;
      let row=introduction(await article(subject,'is',signal),seen);
      if(!row&&historical)row=introduction(await article(subject,'en',signal),seen);
      if(row)return {...row,original:row.source.lang==='en',subject,heading:(historical?'Sögulegt dæmi · ':'')+row.source.title};
     }catch(error){if(signal.aborted)throw error}
    }
   }catch(error){if(signal.aborted)throw error}
  }
  return null;
 }
 function foodExcerpt(source){
  const intro=introduction(source,new Set());
  const lead=intro&&sentences(intro.text).find(text=>text.length>=40&&text.length<=300);
  if(!lead)return null;
  const passages=[...source.intro.map(text=>({text,anchor:''})),...source.entries];
  const find=pattern=>{
   for(const passage of passages){
    const text=sentences(passage.text).find(text=>text.length>=25&&text.length<=340&&pattern.test(text));
    if(text)return {...passage,text,source};
   }
   return null;
  };
  const serving=find(FOOD_SERVING);

  return {text:lead,source,anchor:'',history:find(FOOD_HISTORY),serving};
 }
 // Search is only discovery. Require a specific article, an explicit geographic
 // connection in its lead, a definition, a stable revision and a reusable licence.
 const foodSearches=new Map();
 const definitions=[
  /\b(?:dish|dessert|baked goods|pastry|pastries|stew|soup|cake|biscuits?|cookies?|bread|sandwich|dumplings?|confection|pie|pudding|salad|ice cream|sausage)\b/i,
  /\b(?:drink|beverage|liqueur|cocktail|wine|beer|rum|brandy|soda|cider|digestif|aperitif|spirit|ale)\b/i
 ];
 function foodLead(p,region,index){
  const id=p.pageprops?.wikibase_item;
  if(!qid(id)||FOOD_ARTICLE_EXCLUSIONS.has(id)||p.ns!==0||p.pageprops.disambiguation!==undefined||
     !Number.isSafeInteger(p.lastrevid)||!p.title||/^(?:list |history |cuisine |outline )/i.test(p.title))return;
  const text=clean(p.extract);
  if(!text||text.length>550||!/[.!?]$/.test(text))return;
  const definition=text.replace(/\([^()]*\)/g,'').split(/[.!?] /)[0].match(/\b(?:is|are) (.{1,125})/i)?.[1];
  if(!definition)return;
  const head=definition.split(/[,;]|\b(?:made|served|prepared|produced|containing|consisting|from|using|with|that|which)\b/i)[0];
  if(/\b(?:grape|region|winery|producer|brand|company|restaurant|brewery|festival|varietal|district|establishment|vineyard|distillery|designation|appellation|ingredient|culture|cuisine|chain|bar|manufacturer)\b/i.test(head))return;
  if(!definitions[index].test(head)||definitions[1-index].test(head))return;
  const area=words(region.labels.en.value);
  const demonym=values(region,'P1549').some(v=>v?.language==='en'&&words(v.text).length>=4&&
   (' '+words(head)+' ').includes(' '+words(v.text)+' '));
  const lead=' '+words(text)+' ';
  const pos=lead.indexOf(' '+area+' ');
  const before=pos<0?'':lead.slice(Math.max(0,pos-85),pos);
  const regional=/\b(?:province|county|district|region|metropolitan city) of$/.test(before);
  if(!demonym&&(!/\b(?:from|in|of|on|around|throughout|across)(?: the)?(?: [\p{L}]+){0,3}$/u.test(before)||
     /\b(?:not|unlike|except|outside|excluding|confused|named after)\b/.test(before)))return;
  const direct=demonym||/\b(?:from|originating in|typical of|native to)(?: the)?$/.test(before);
  const first=text.match(/^.*?[.!?](?= [A-Z]|$)/)?.[0];
  const short=first&&(demonym||(' '+words(first)+' ').includes(' '+area+' '))?first:text;
  if(short.length>340)return;
  return {id,heading:p.title,text:short,detail:text,direct,regional,leadFile:p.pageprops.page_image_free||null};
 }
 function pastEvent(text){
  return /\b(was|were|defunct|discontinued|cancelled|last held|ceased|betting|prize money|won|ended|formerly)\b|var haldi|voru hald|síðast haldi/i.test(text);
 }
 // Extract only referenced names and fixed dates. Never use the listing as translated prose.
 function calendarFacts(source){
  if(source?.lang!=='es')return [];
  const months='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(' ');
  const names='janúar febrúar mars apríl maí júní júlí ágúst september október nóvember desember'.split(' ');
  const facts=[];
  for(const row of source.entries){
   if(!row.cited||!row.listing||!SECTION_ALIASES['Viðburðir og hátíðir'].test(row.heading))continue;
   const m=row.text.match(/^(\p{Lu}[\p{L}’' -]{2,78}),\s*(?:(\d{1,2}) de |mes de )([a-z]+)\.\s+(.+)/u);
   if(!m||!m[1].split(' ').every(w=>/^(?:\p{Lu}[\p{L}’'-]*|de|del|la|las|los|el|y)$/u.test(w)))continue;
   const month=months.indexOf(m[3]),day=Number(m[2]);
   if(month<0||(m[2]&&(!day||day>[31,29,31,30,31,30,31,31,30,31,30,31][month])))continue;
   const date=(day?day+'. ':'')+names[month];
   const detail=/\b(?:rogativa|procesión)\b/i.test(m[4])?'Hátíðinni fylgir skrúðganga.':
    /actos religiosos y populares/i.test(m[4])?'Hátíðin sameinar trúarathafnir og almenn hátíðarhöld.':'';
   if(!detail||facts.some(t=>words(t.namedTopic)===words(m[1])))continue;
   facts.push({index:0,namedTopic:m[1],structured:true,anchor:row.anchor,sources:row.sources,
    source:{lang:source.lang,title:source.title,revision:source.revision,license:source.license},
    text:'Hefðbundinn hátíðartími er '+date+'. '+detail});
  }
  return facts;
 }
 // Named listings from the destination article can lack a standalone article.
 function festivalListings(source,topics){
  if(!source||source.lang!=='en')return [];
  const found=[];
  for(const row of source.entries){
   if(!CONFIG.events.groups[0][1].test(row.heading))continue;
   const match=row.text.match(/^(?:The )?((?:\p{Lu}[\p{L}’'-]+ ){1,7}(?:Festival|Carnival|(?:\p{Lu}\p{L}*)?fest|Fest)) (?:takes place|is held|runs|occurs)\b/u);
   if(!match||pastEvent(row.text)||!/(?:weekend|annually|every|each|january|february|march|april|may|june|july|august|september|october|november|december)\b/i.test(row.text))continue;
   if([...topics,...found].some(t=>words(t.namedTopic)===words(match[1])))continue;
   const text=excerpt(row.text.split(/\. (?:Since|In) \d{4}\b/)[0].replace(/([^.!?])$/,'$1.'));
   found.push({index:0,namedTopic:match[1],original:true,text,anchor:row.anchor,sources:row.sources,
    source:{lang:source.lang,title:source.title,revision:source.revision,license:source.license}});
  }
  return found;
 }
 // A link to the exact city article and an explicit location in the lead are both required.
 async function cultureTopics(destination,signal){
  const title=destination.sitelinks?.enwiki?.title,name=title?.split(/,| \(/)[0];
  if(!name||!/^[-\p{L}\p{M} .'’]{3,80}$/u.test(name))return [];
  const key='culture:'+destination.id,cached=get(articles,key);
  if(cached)return cached;
  const {query}=await api('en.wikipedia.org',{action:'query',generator:'search',
   gsrsearch:'"'+name+'" (festival OR carnival OR "annual event" OR "farmers market")',gsrlimit:'15',gsrnamespace:'0',
   prop:'links|pageprops|extracts|info',pltitles:title,pllimit:'max',exintro:'1',explaintext:'1',
   exsentences:'4',exlimit:'15',meta:'siteinfo',siprop:'rightsinfo'},signal);
  const license=query?.rightsinfo?.url;
  if(!/^https:\/\/creativecommons\.org\/licenses\/by-sa\/(3|4)\.0\/(deed\.en)?$/.test(license))throw Error('rights');
  const topics=[];
  for(const p of (query.pages||[]).sort((a,b)=>a.index-b.index)){
   const id=p.pageprops?.wikibase_item,text=excerpt(p.extract||'');
   if(!qid(id)||id===destination.id||p.ns!==0||p.pageprops.disambiguation!==undefined||
      !Number.isInteger(p.lastrevid)||!p.links?.some(l=>l.ns===0&&l.title===title)||text.length<60)continue;
   const lead=' '+words(sentences(text).slice(0,2).join(' '))+' ';
   if(![' in ',' at ',' based in '].some(prefix=>lead.includes(prefix+words(name)+' ')))continue;
   if(pastEvent(sentences(text)[0])||/\b(19|20)\d\d\b/.test(p.title)||/\b(defunct|discontinued|last held|ceased)\b/i.test(text))continue;
   const index=/\b(horse race|horse racing|marathon|triathlon|cycling race)\b/.test(lead)?1:
    /\b(festival|carnival)\b/.test(lead)?0:/\b(farmers market|street market)\b/.test(lead)?2:-1;
   if(index<0||topics.some(t=>t.topicId===id)||!/(annual|each year|every year|weekly|monthly|takes place|is held)/i.test(text))continue;
   topics.push({index,text,namedTopic:p.title,topicId:id,leadFile:p.pageprops.page_image_free,original:true,
    source:{lang:'en',title:p.title,license,revision:'https://en.wikipedia.org/w/index.php?oldid='+p.lastrevid}});
  }
  return cache(articles,key,topics);
 }
 async function specialties(region,index,signal){
  const title=clean(region.labels?.en?.value);
  if(!/^[\p{L}\p{M} ,.'’()-]{3,90}$/u.test(title))return [];
  const key=region.id+':'+index,saved=get(foodSearches,key);
  if(saved)return saved;
  const terms=index?'drink OR beverage OR liqueur OR cocktail OR wine':'dish OR dessert OR soup OR pastry';
  const {query}=await api('en.wikipedia.org',{action:'query',generator:'search',gsrsearch:'"'+title+'" ('+terms+')',
   gsrlimit:'15',gsrnamespace:'0',prop:'pageprops|extracts|info',exintro:'1',explaintext:'1',exsentences:'2',exlimit:'15',
   redirects:'1',meta:'siteinfo',siprop:'rightsinfo'},signal);
  const license=query?.rightsinfo?.url;
  if(!/^https:\/\/creativecommons\.org\/licenses\/by-sa\/(?:3|4)\.0\/(?:deed\.en)?$/.test(license))throw Error('food licence');
  const rows=[];
  for(const p of (query.pages||[]).sort((a,b)=>a.index-b.index)){
   const row=foodLead(p,region,index);
   if(row)rows.push({...row,source:{lang:'en',title:p.title,license,revision:'https://en.wikipedia.org/w/index.php?oldid='+p.lastrevid}});
  }
  return cache(foodSearches,key,rows.sort((a,b)=>Number(b.direct)-Number(a.direct)));
 }
 const firstFoodCount=3;
 async function regionalFood(destination,profile,rows,signal,page){
  const groups=[[],[]],failed=[false,false],seen=new Set([destination.id]),titles=new Set();
  function accept(id,title){
   const key=words(title.split(/ · | – /)[0]);
   if((id&&seen.has(id))||titles.has(key))return false;
   if(id)seen.add(id);
   titles.add(key);
   return true;
  }
  for(const i of [0,1]){
   for(const item of profile?.sections[i]?.items||[]){
    if(accept(item.qid,item.title))groups[i].push({reviewedItem:item});
   }
   const example=rows[i]?.foodExample;
   if(example&&accept(example.id,example.heading))groups[i].push(example);
  }
  const code=String(stop.country_code).toUpperCase();
  const needed=i=>groups[i].length<firstFoodCount;
  let region=destination;
  for(let depth=0;depth<=2&&code!=='RU'&&[0,1].some(needed);depth++){
   if(depth){
    const parents=claims(region,'P131').filter(c=>!c.qualifiers?.P582).map(c=>c.mainsnak.datavalue?.value?.id);
    const ids=[...new Set(parents.filter(id=>qid(id)&&!seen.has(id)&&!values(destination,'P17').some(c=>c.id===id)))];
    if(ids.length!==1)break;
    try{
     region=await entityRecord(ids[0],signal);
     if(!await countryMatches(region,code,signal))break;
    }catch(error){
     if(signal.aborted)throw error;
     for(const i of [0,1])if(needed(i))failed[i]=true;
     break;
    }
    seen.add(region.id);
   }
   for(const i of [0,1]){
    if(!needed(i))continue;
    try{
     const label=clean(region.labels?.is?.value||region.labels?.en?.value);
     for(const row of await specialties(region,i,signal)){
      if(!accept(row.id,row.heading))continue;
      const scope=(depth||row.regional?'Svæði':'Áfangastaður')+' · '+label;
      groups[i].push({...row,scope,region:region.id});
     }
    }catch(error){if(signal.aborted)throw error;failed[i]=true}
   }
  }
  if(failed.some(Boolean))page.partial=true;
  return {groups,failed};
 }
 async function foodExamples(destination,citySources,profile,signal){
  const examples=[null,null],checked=new Set(profile?.sections.flatMap(section=>section.items.map(item=>item.qid)));
  const countryCode=String(stop.country_code).toUpperCase();
  if(countryCode==='RU')return examples;
  const ids=(record,property)=>values(record,property).map(value=>value?.id).filter(qid);
  const countryIds=ids(destination,'P17'),regions=ids(destination,'P131').filter(id=>!countryIds.includes(id));
  const scopes=[{label:'Borgarhefð',ids:[destination.id]},{label:'Héraðshefð',ids:regions},{label:'Landshefð',ids:countryIds}];
  async function from(source){
   if(!source?.foodLinks.length||examples.every(Boolean))return;
   const response=await api(source.lang+'.wikipedia.org',{action:'query',titles:source.foodLinks.join('|'),redirects:'1',
    prop:source.lang==='is'?'pageprops':'pageprops|langlinks',lllang:'is',lllimit:'50'},signal);
   const pages=(response.query?.pages||[]).filter(page=>page.ns===0&&page.pageprops?.disambiguation===undefined&&
    qid(page.pageprops?.wikibase_item)&&(source.lang==='is'||page.langlinks?.some(link=>link.lang==='is')));
   for(const page of pages.slice(0,6)){
    const id=page.pageprops.wikibase_item;
    if(checked.has(id)||FOOD_ARTICLE_EXCLUSIONS.has(id))continue;
    checked.add(id);
    try{
     const subject=await entityRecord(id,signal),types=[...ids(subject,'P31'),...ids(subject,'P279')];
     const drink=types.some(type=>DRINK_TYPES.has(type)),dish=types.some(type=>DISH_TYPES.has(type));
     if(drink===dish||examples[Number(drink)]||!subject.sitelinks?.iswiki)continue;
     const origins=[...ids(subject,'P1071'),...ids(subject,'P495')];
     const scope=scopes.find(scope=>origins.some(id=>scope.ids.includes(id)));
     if(!scope||scope.ids===countryIds||!origins.every(id=>scopes.some(scope=>scope.ids.includes(id))))continue;
     const row=foodExcerpt(await article(subject,'is',signal));
     if(row){
      const originId=origins.find(id=>scope.ids.includes(id));
      const origin=originId===destination.id?destination:await entityRecord(originId,signal);
      if(scope.ids===regions&&!await countryMatches(origin,countryCode,signal))continue;
      const label=clean(origin.labels?.is?.value||origin.labels?.en?.value);
      examples[Number(drink)]={...row,subject,heading:row.source.title,scope:label?scope.label+' · '+label:scope.label,id};
     }
    }catch(error){if(signal.aborted)throw error}
   }
  }
  for(const source of citySources){
   try{await from(source)}catch(error){if(signal.aborted)throw error}
  }
  return examples;
 }
 async function localized(groups,is,foreignSources,signal,reviewed,destination,profile){
  const seen=new Set();
  const notes=groups.map(([section])=>{
   const note=reviewed.find(item=>item.section===section&&!textKeys(item.text).some(key=>seen.has(key)));
   if(!note)return null;
   for(const key of textKeys(note.text))seen.add(key);
   return {...note,reviewed:true};
  });
  const local=selectRows(is,groups.map((group,i)=>notes[i]?[]:group),seen);
  const rows=notes.map((note,i)=>note||local[i]);
  const add=async(index,getRow,supplement=false)=>{
   if(index<0||rows[index]?.reviewed||(!supplement&&rows[index]?.text))return;
   const row=await getRow();
   if(!row)return;
   for(const key of textKeys(row.text))seen.add(key);
   rows[index]=rows[index]?{...rows[index],related:row}:row;
  };
  const indexOf=section=>groups.findIndex(([name])=>name===section);
  await add(indexOf('Yfirlit og saga'),()=>introduction(is,seen));
  const sources=[is,foreignSources.find(source=>source?.lang==='en')];
  for(const section of ['Náttúra og upplifanir','Saga og menning']){
   await add(indexOf(section),()=>relatedIntroduction(destination,sources,section,signal,seen),section==='Saga og menning');
  }
  if(category==='food'){
   const examples=await foodExamples(destination,sources,profile,signal);
   for(const [i,example] of examples.entries()){
    if(example)rows[i]={...rows[i],foodExample:example};
   }
  }
  const filled=(row,i)=>row?.text||row?.foodExample||profile?.sections[i]?.items.length;
  for(const source of foreignSources.filter(Boolean)){
   const foreign=selectRows(source,groups.map((group,i)=>filled(rows[i],i)?[]:group),new Set());
   const texts=category==='food'?[]:await translate(foreign.filter(Boolean),signal);
   let offset=0;
   for(const [i,row] of foreign.entries()){
    if(!row)continue;
    const text=texts[offset++],keys=text?textKeys(text):[];
    if(keys.length&&!keys.some(key=>seen.has(key))){
     for(const key of keys)seen.add(key);
     rows[i]={...row,text,translated:true};
    }else if(!rows[i])rows[i]={...row,text:null};
   }
  }
  const english=foreignSources.find(source=>source?.lang==='en');
  const originals=selectRows(english,groups.map((group,i)=>filled(rows[i],i)?[]:group),seen);
  originals.forEach((row,i)=>{if(row?.text)rows[i]={...row,original:true}});
  const overview=indexOf('Yfirlit og saga');
  if(overview>=0&&!rows[overview]?.text){
   const intro=introduction(english,seen);
   if(intro)rows[overview]={...intro,original:true};
  }
  return rows;
 }
 async function fillRegionalBackground(regionId,destination,groups,rows,signal){
  if(rows.every(row=>row?.text))return;
  let region;
  try{
   region=await entityRecord(regionId,signal);
   const points=coords(region);
   const isCapital=claims(region,'P36').some(claim=>!claim.qualifiers?.P582?.length&&
    claim.mainsnak.datavalue?.value?.id===destination.id);
   if(!isCapital||!points.length||points.length!==values(region,'P625').length||
      !points.every(point=>distance(point,stop)<=15000)||
      !await countryMatches(region,String(stop.country_code).toUpperCase(),signal))return;
  }catch(error){if(signal.aborted)throw error;return}
  const seen=new Set(rows.flatMap(row=>[row?.text,row?.related?.text].filter(Boolean).flatMap(textKeys)));
  for(const lang of ['is','en']){
   let source;
   try{source=await article(region,lang,signal)}catch(error){if(signal.aborted)throw error;continue}
   if(!source)continue;
   const regionalName=clean(region.labels?.is?.value||region.labels?.en?.value||source.title);
   const candidates=selectRows(source,groups.map((group,i)=>rows[i]?.text?[]:group),seen);
   candidates.forEach((row,i)=>{if(row)rows[i]={...row,regionalName,original:lang==='en'}});
   if(rows.every(row=>row?.text))return;
  }
 }
 async function landmarkPages(lang,query,center,signal,nature=false){
  const response=await api(lang+'.wikipedia.org',{action:'query',...query,
   prop:'pageprops|coordinates|pageviews',coprimary:'primary',pvipdays:'7'},signal);
  return (response.query?.pages||[]).flatMap(page=>{
   const id=page.pageprops?.wikibase_item,coordinate=page.coordinates?.[0];
   if(page.ns!==0||page.pageprops?.disambiguation!==undefined||!qid(id))return [];
   if((!nature||coordinate)&&(coordinate?.globe!=='earth'||!Number.isFinite(coordinate.lat)||!Number.isFinite(coordinate.lon)))return [];
   const point=coordinate?{latitude:coordinate.lat,longitude:coordinate.lon}:null;
   if(point&&distance(point,center)>(nature?NATURE_CARD_RADIUS:15000))return [];
   if(nature&&!NATURE_CARD_HINT.test(page.title||'')&&!NATURE_CARD_HINT.test(page.pageprops['wikibase-shortdesc']||'')&&!NATURE_TITLE.test(page.title||''))return [];
   return [{id,point,views:Object.values(page.pageviews||{}).reduce((sum,count)=>sum+(Number(count)||0),0)}];
  });
 }
 async function nearbyNature(entity,is,en,signal){
  const saved=get(natureCards,entity.id);
  if(saved)return saved;
  const center=coords(entity)[0],country=String(stop.country_code).toUpperCase();
  if(!center)return [];
  const candidates=[],checked=new Set([entity.id]),cards=[];
  let failed=false;
  async function collect(lang,query){
   try{candidates.push(...await landmarkPages(lang,query,center,signal,true))}
   catch(error){if(signal.aborted)throw error;failed=true}
  }
  async function add(){
   // Ranking is only a discovery hint. Wikidata supplies the type and authoritative item.
   candidates.sort((a,b)=>b.views-a.views);
   for(const candidate of candidates){
    if(cards.length===3||checked.size>9)break;
    if(checked.has(candidate.id))continue;
    checked.add(candidate.id);
    try{
     const place=await entityRecord(candidate.id,signal),points=coords(place);
     const type=values(place,'P31').map(value=>NATURE_CARD_TYPES[value?.id]).find(Boolean);
     const title=clean(place.labels?.is?.value||place.labels?.en?.value);
     // Large sites can use different points in their Wikipedia and Wikidata records.
     if(!type||!title||!points.length||points.length!==values(place,'P625').length||
       !points.every(point=>distance(point,center)<=NATURE_CARD_RADIUS&&(!candidate.point||distance(point,candidate.point)<=1000))||
       !await countryMatches(place,country,signal))continue;
     const reviewed=(await reviewedNotes(place.id,'outdoors',country)).find(row=>!row.section);
     let description=reviewed?{...reviewed,reviewed:true}:null;
     if(!description){
      try{description=introduction(await article(place,'is',signal),new Set())}catch(error){if(signal.aborted)throw error;failed=true}
     }
     if(!description){
      const english=introduction(await article(place,'en',signal),new Set());
      if(english)description={...english,original:true};
     }
     if(description)cards.push({place,point:points[0],type,title,description});
    }catch(error){if(signal.aborted)throw error;failed=true}
   }
  }
  for(const source of [is,en]){
   if(source?.natureLinks.length)await collect(source.lang,{titles:source.natureLinks.join('|'),redirects:'1'});
  }
  await add();
  if(cards.length<3&&checked.size<=9){
   await collect('en',{generator:'search',gsrsearch:'nearcoord:15km,'+center.latitude+','+center.longitude+' park OR garden OR mountain OR lake',
    gsrnamespace:'0',gsrlimit:'18'});
   await add();
  }
  if(!cards.length&&failed)throw Error('nature sources unavailable');
  if(cards.length&&!failed)cache(natureCards,entity.id,cards);
  return cards;
 }
 function mountNature(section,entity,is,en,signal,own){
  const content=node('div');
  section.append(content);
  let pending=false,ready=false;
  section.addEventListener('toggle',async()=>{
   if(!section.open||pending||ready)return;
   pending=true;
   content.replaceChildren(node('p','Sæki náttúrustaði…','notice'));
   content.setAttribute('aria-busy','true');
   try{
    const cards=await nearbyNature(entity,is,en,signal);
    if(own!==epoch||signal.aborted)return;
    if(!cards.length){
     content.remove();ready=true;
     return;
    }
    const list=node('div',null,'nearby-food-list');
    for(const {place,point,type,title,description} of cards){
     const card=node('article',null,'nearby-landmark-item');
     const copy=node('div');
     copy.append(node('p',type,'notice'));
     if(description.reviewed)copy.append(node('p','Fyrirfram yfirfarið','notice'),factLine(description));
     else copy.append(...prose(description));
     copy.append(reference('Staðarheimild ↗','https://www.wikidata.org/wiki/'+place.id));
     articleLayout(card,title,copy);list.append(card);
     addStar?.(card,category,place.id,{name:title,...point,wikidata:place.id,source:description?.source?.revision||'https://www.wikidata.org/wiki/'+place.id,description:description?.text,
      ...(description?.source?.license?{readingSection:type,readingLanguage:description.source.lang,translated:!!description.translated,original:!!description.original,license:description.source.license}:{} )});
     cardPhotos?.watch({wikidata:place.id,name:title,...point},card,card,place);
    }
    content.replaceChildren(node('p','Fróðleikur um staði innan 15 km frá miðju áfangastaðar.','notice'),list);
    ready=true;
   }catch(error){
    if(own===epoch&&!signal.aborted)content.replaceChildren(node('p','Ekki tókst að sækja náttúruheimildir. Lokaðu kaflanum og opnaðu aftur til að reyna á ný.','notice'));
   }finally{
    pending=false;content.removeAttribute('aria-busy');
   }
  });
 }
 async function landmarkCards(entity,is,en,signal){
  const saved=get(landmarks,entity.id);
  if(saved)return saved;
  const center=coords(entity)[0],country=String(stop.country_code).toUpperCase(),series=[];
  if(!center)return series;
  let failed=false;
  for(const source of [is,en].filter(source=>source?.landmarks.length)){
   try{series.push(...await landmarkPages(source.lang,{titles:source.landmarks.join('|'),redirects:'1'},center,signal))}
   catch(error){if(signal.aborted)throw error;failed=true}
  }
  const cards=[];
  const checked=new Set([entity.id]);
  function ranked(rows){
   return [...new Map(rows.sort((a,b)=>a.views-b.views).map(row=>[row.id,row])).values()]
    .filter(row=>!checked.has(row.id)).sort((a,b)=>b.views-a.views);
  }
  const hasIcelandicEvidence=card=>Boolean((card.story&&!card.story.original)||card.facts.length);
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
     try{native=await article(place,'is',signal)}catch(error){if(signal.aborted)throw error;failed=true}
     const intro=native?.intro.find(text=>name(text).includes(name(title)))||native?.intro[0];
     const lines=sentences(intro);
     const history=pick(native,['Saga',HISTORY_SECTION]).find(row=>row.heading&&contextScore(row.text)>=3);
     const dated=lines.find(sentence=>/\d/.test(sentence)&&/bygg[ðt]|stofnu?[ðt]|opnu?[ðt]|árið|árunum/.test(sentence.toLowerCase()))||
      lines.find(sentence=>contextScore(sentence)>=3);
     const summary=lines.find(sentence=>sentence!==dated)||(!dated&&intro);
     let description=summary?{text:excerpt(summary),source:native,anchor:''}:null;
     let story=history?{...history,text:excerpt(history.text),source:native}:
      dated?{text:excerpt(dated),source:native,anchor:''}:null;
     const notes=await reviewedNotes(place.id,'sights',country);
     const note=notes.find(row=>!row.section);
     if(note)story={...note,reviewed:true};
     for(const lang of [SOURCE_LANG[country],'en'].filter(Boolean)){
      if((description&&story)||(lang!=='en'&&translationUnavailable&&!globalThis.Translator))continue;
      let foreign=null;
      try{foreign=await article(place,lang,signal)}catch(error){if(signal.aborted)throw error;failed=true}
      if(!foreign)continue;
      const intro=foreign.intro[0]?{text:excerpt(foreign.intro[0]),anchor:'',source:foreign}:null;
      const selected=selectRows(foreign,[['Saga',HISTORY_SECTION]],new Set())[0];
      const needed=[!description&&intro,!story&&selected];
      const output=await translate(needed.filter(Boolean),signal);
      let at=0;
      const candidates=needed.map(row=>{
       if(!row?.text)return null;
       const translated=output[at++];
       return translated?{...row,text:translated,translated:true}:lang==='en'?{...row,original:true}:null;
      });
      if(candidates[0])description=candidates[0];
      if(candidates[1])story=candidates[1];
     }
     if(story?.text&&words(story.text)===words(description?.text))story=null;
     cards.push({place,point:points[0],type,title,description,story,facts,native,heritage:heritageNotes(place)});
     if(cards.filter(hasIcelandicEvidence).length===3)return;
    }catch(error){if(signal.aborted)throw error;failed=true}
   }
  }
  await addCards(ranked(series).slice(0,9));
  if(cards.length<3){
   // Query around the public Wikidata entity, never the coordinates saved in the user's trip.
   try{
    const nearby=await landmarkPages('en',{generator:'geosearch',ggscoord:center.latitude+'|'+center.longitude,
     ggsradius:'10000',ggsnamespace:'0',ggslimit:'50'},center,signal);
    await addCards(ranked(nearby).slice(0,6));
   }catch(error){if(signal.aborted)throw error;failed=true}
  }
  const selected=cards.sort((a,b)=>Number(hasIcelandicEvidence(b))-Number(hasIcelandicEvidence(a))).slice(0,3);
  if(!selected.length&&failed)throw Error('landmark sources unavailable');
  if(selected.length)cache(landmarks,entity.id,selected);
  return selected;
 }
 function mountLandmarks(section,entity,is,en,signal,own){
  const content=node('div');
  section.append(content);
  let pending=false,ready=false;
  section.addEventListener('toggle',async()=>{
   if(!section.open||pending||ready)return;
   pending=true;content.setAttribute('aria-busy','true');content.replaceChildren(node('p','Sæki áhugaverða staði…','notice'));
   try{
    const cards=await sharedLandmarks(entity,is,en,signal);
    if(own!==epoch||!section.isConnected)return;
    const list=node('div',null,'nearby-food-list');
    for(const {place,point,type,title,description,story,facts,native,heritage} of cards){
     const card=node('article',null,'nearby-landmark-item'),copy=node('div');
     const itemUrl='https://www.wikidata.org/wiki/'+place.id;
     const localDescription=clean(place.descriptions?.is?.value);
     if(description){
      if(description.original&&localDescription)copy.append(node('p',localDescription));
      copy.append(...prose(description));
     }else copy.append(node('p',localDescription||type+' · '+stop.name));
     const dates=node('details',null,'nearby-food-detail');dates.append(node('summary','Saga'));
     if(story?.reviewed)dates.append(factLine(story));
     else if(story)dates.append(...prose(story));
     for(const fact of facts){const p=node('p');p.append(reference(fact.label,fact.url));dates.append(p)}
     for(const note of heritage)dates.append(factLine(note));

     if(native)copy.append(reference('Lesa meira ↗',native.url));
     if(dates.childElementCount>1)copy.append(dates);
     copy.append(reference('Staðarheimild',itemUrl));articleLayout(card,title,copy);list.append(card);
     addStar?.(card,category,place.id,{name:title,...point,wikidata:place.id,source:description?.source?.revision||'https://www.wikidata.org/wiki/'+place.id,description:description?.text,
      ...(description?.source?.license?{readingSection:type,readingLanguage:description.source.lang,translated:!!description.translated,original:!!description.original,license:description.source.license}:{} )});
     cardPhotos?.watch({wikidata:place.id,name:title,...point},card,card,place);
    }
    if(cards.length)content.replaceChildren(list);else content.remove();
    ready=true;
   }catch(error){
    if(own===epoch&&!signal.aborted)content.replaceChildren(node('p','Ekki tókst að sækja staðarheimildir.','notice'));
   }finally{pending=false;content.removeAttribute('aria-busy')}
  });
 }
 function sharedLandmarks(entity,is,en,signal){
  if(!landmarkJobs.has(signal))landmarkJobs.set(signal,landmarkCards(entity,is,en,signal).then(cards=>{
   if(!cards.length)landmarkJobs.delete(signal);
   return cards;
  },error=>{landmarkJobs.delete(signal);throw error}));
  return landmarkJobs.get(signal);
 }
 function mountCultureExample(section,entity,is,en,rows,signal,own){
  let started=false;
  section.addEventListener('toggle',async()=>{
   if(!section.open||started)return;
   started=true;
   try{
    const cards=await sharedLandmarks(entity,is,en,signal);
    if(own!==epoch||!section.isConnected||signal.aborted)return;
    const used=new Set(rows.filter(row=>row?.text).flatMap(row=>textKeys(row.text)));
    for(const card of cards){
     if(!card.native)continue;
     for(const row of [card.story,card.description].filter(Boolean))for(const key of textKeys(row.text))used.add(key);
     const examples=card.native.intro.flatMap(sentences);
     const example=examples.find(text=>text.length>=45&&text.length<=750&&
      /skylming|verslun|menning|bænahús|leiksýning|sýningar|samkomu|trúariðkun|listmun|stjórnsýslu|notað[au]?\s+(?:sem|fyrir)/iu.test(text)&&
      !textKeys(text).some(key=>used.has(key)));
     if(!example)continue;
     const text=node('p',example);text.lang='is';
     section.querySelector('.nearby-topic-empty')?.remove();
     const heading=node('h4',card.title);
     const item=node('article');item.append(heading,text,sourceCredit(card.native,'',false));
     contextCard(item,card.title);
     section.firstElementChild.after(item);
     addStar?.(item,category,card.place.id,{name:card.title,...card.point,wikidata:card.place.id,description:example,source:card.native.url});
     return;
    }
   }catch(error){if(!signal.aborted)started=false}
  });
 }
 function reviewedFood(entity){
  const data=window.NearbyFoodData,profiles=data?.profiles;
  if(!profiles||!Object.hasOwn(profiles,entity.id))return null;
  const p=profiles[entity.id];
  if(p?.qid!==entity.id||p.country!==String(stop.country_code||'').toUpperCase()||typeof p.heading!=='string'||typeof p.intro!=='string'||!Array.isArray(p.sections)||p.sections.length!==2)return null;
  const [dishes,drinks]=p.sections.map(s=>s?.items);
  if(!Array.isArray(dishes)||dishes.length<(p.partial?1:3)||dishes.length>5||!Array.isArray(drinks)||drinks.length<1||drinks.length>3)return null;
  if(p.sections.some(s=>typeof s.title!=='string'||s.items.some(i=>typeof i?.title!=='string'||typeof i?.text!=='string'||!sourceUrl(i.source?.url))))return null;
  return p;
 }

 const field=(s,max=1200)=>typeof s==='string'&&clean(s).length>0&&s.length<=max;
 function checkedDate(value){try{return typeof value==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(value)&&new Date(value+'T00:00:00Z').toISOString().slice(0,10)===value&&value<=new Date().toISOString().slice(0,10)}catch{return false}}
 function reviewLine(value){const p=node('p',null,'notice nearby-food-reviewed'),time=node('time',value.split('-').reverse().join('-'));time.dateTime=value;p.append(document.createTextNode('Heimild skoðuð '),time);return p}
 function renderHistory(detail,data){
  if(!data||!checkedDate(data.reviewed)||!Array.isArray(data.paragraphs)||!data.paragraphs.length||data.paragraphs.length>4||data.paragraphs.some(p=>!field(p?.text,2000)||!['fact','tradition'].includes(p.kind))||!Array.isArray(data.sources)||!data.sources.length||data.sources.length>4||data.sources.some(s=>!field(s?.label,250)||!sourceUrl(s.url)))return false;
  for(const paragraph of data.paragraphs){const p=node('p');if(paragraph.kind==='tradition')p.append(node('strong','Upprunasaga / munnmæli: '));p.append(document.createTextNode(paragraph.text));detail.append(p)}
  const sources=node('p',null,'notice nearby-food-history-sources');data.sources.forEach((s,i)=>{if(i)sources.append(document.createTextNode(' · '));sources.append(link(s.label+' ↗',sourceUrl(s.url)))});detail.append(sources,reviewLine(data.reviewed));return true;
 }
 function renderAvailability(detail,data,profile,venueStar){
  if(!data||data.status!=='listed'||!checkedDate(data.reviewed)||!Array.isArray(data.venues)||!data.venues.length||data.venues.length>5)return false;
  let shown=0;
  for(const v of data.venues){
   if(!v||v.cityQid!==profile.qid||v.country!==profile.country||!['venue','chain'].includes(v.scope)||!field(v.name,250)||!field(v.offering,500)||!field(v.menu?.label,250)||!sourceUrl(v.menu.url)||!sourceUrl(v.website)||v.note!=null&&!field(v.note))continue;
   const official=new URL(v.website).hostname.replace(/^www\./,'');if(new URL(v.menu.url).hostname.replace(/^www\./,'')!==official)continue;
   if(v.scope==='chain'&&!field(v.note))continue;
   const place=node('div',null,'nearby-food-venue');place.append(node('p','Skráð á netseðli: '+v.offering));
   const location=v.scope==='venue'&&v.location,hasAddress=location&&field(location.address,500)&&sourceUrl(location.source)&&new URL(location.source).hostname.replace(/^www\./,'')===official;
   if(hasAddress)place.append(node('p',location.address,'nearby-food-address'));
   if(v.note)place.append(node('p',v.note,'notice'));
   const actions=node('div',null,'nearby-food-links');for(const [label,url] of [[v.menu.label+' ↗',sourceUrl(v.menu.url)],['Heimasíða ↗',sourceUrl(v.website)]]){const a=link(label,url);a.className='btn small';if(url===sourceUrl(v.menu.url))a.dataset.sourceLabel='Matseðill';actions.append(a)}
   if(hasAddress){const url=new URL('https://www.google.com/maps/search/');url.search=new URLSearchParams({api:'1',query:v.name+', '+location.address});const a=link('Leita að stað í Google Maps ↗',url.href);a.className='btn small';actions.append(a)}
   place.append(actions);
   contextCard(place,v.name);
   venueStar?.(place,'food',JSON.stringify([profile.qid,v.name,v.website]),{name:v.name,description:[v.offering,hasAddress&&location.address].filter(Boolean).join(' · '),source:v.menu.url});
   detail.append(place);shown++;
  }
  if(!shown)return false;detail.append(reviewLine(data.reviewed),node('p','Skráning á netseðli tryggir ekki framboð á komudegi. Staðfestið við staðinn.','notice'));return true;
 }
 // Both sources use the same row, disclosures, star and image frame.
 function renderFoodItem(item,profile,photo,savedStar){
  const reading=item.reading;
  const row=node('article',null,'nearby-food-item nearby-naples-food');
  row.dataset.creditName=item.title;
  if(photo){
   const credits=photoList();
   foodCredit(credits,item,foodImage(item.image));
   row.append(photo,credits);
  }
  const copy=node('div',null,'nearby-food-copy'),heading=node('h5'),source=link(item.title,sourceUrl(item.source.url));
  source.title='Heimild: '+item.source.label;source.setAttribute('aria-label',item.title+' — heimild: '+item.source.label);
  if(!reading)source.dataset.sourceLabel=item.source.label;
  const preview=node('p',item.text);
  heading.append(source);copy.append(heading);
  if(reading){
   row.dataset.foodSubject=reading.id;
   preview.lang=reading.lang;
   const status=node('small','Sæki mynd…','notice');
   status.dataset.foodPhoto='pending';
   if(reading.scope)copy.append(node('p',reading.scope.replace('Á ensku','Á\u00a0ensku'),'notice'));
   copy.append(preview,status);
  }else copy.append(preview);
  row.append(copy);
  const more=node('div',null,'nearby-food-more');
  for(const [key,label,message] of [['history','Saga og uppruni','Saga og uppruni hafa ekki enn verið staðfest.'],['availability','Hvar fæst þetta?','Ekki liggja enn fyrir staðfestir sölustaðir fyrir þetta atriði.']]){
   const detail=node('details',null,'nearby-food-detail');detail.dataset.foodDetail=key;const summary=node('summary');
   summary.append(node('span',label));
   summary.setAttribute('aria-label',label+' — '+item.title);detail.append(summary);
   if(reading&&key==='history'){
    const text=node('p',reading.text);text.lang=reading.lang;
    detail.append(text);
    const related=[{label:reading.region?'Svæði · Wikidata':'Upprunatengsl í Wikidata',url:'https://www.wikidata.org/wiki/'+(reading.region||reading.id)}];
    if(reading.license)detail.append(sourceCredit({revision:item.source.url,license:reading.license},'',false,related));
    else source.dataset.sourceLabel=item.source.label;
    more.append(detail);
    continue;
   }
   const filled=key==='history'?renderHistory(detail,item.history):renderAvailability(detail,item.availability,profile,savedStar||addStar);
   if(!filled)detail.append(node('p',reading?
    'Enginn sölustaður fannst með staðfesta matseðilsheimild fyrir þennan rétt eða drykk.':message,'notice'));
   more.append(detail);
  }
  row.append(more);
  if(!savedStar&&reading)addStar?.(row,'food',reading.id,item.snapshot);
  else if(!savedStar)addStar?.(row,'food',JSON.stringify([profile.qid,item.title]),{name:item.title,description:item.text,source:item.source.url,foodProfile:profile.qid});
  return row;
 }
 // Store the full excerpt, not a clipped preview. Existing saves already
 // contain the scope and original language in the description.
 function foodSnapshot(entry){
  const english=entry.source.lang==='en';
  const text=[...new Set([entry.detail||entry.text,entry.history?.text,entry.serving?.text].filter(Boolean))].join(' ');
  const scope=entry.scope+(english?' · Á ensku':'');
  return {name:entry.heading,description:text,foodScope:scope,foodRegion:entry.region,
   subject:true,wikidata:entry.id,source:entry.source.revision,original:english,license:entry.source.license};
 }
 function foodPreview(text,english){
  const plain=clean(text.replace(/\([^()]*\)/g,''));
  const definition=english&&plain.match(/\b(?:is|are) (?:an? )?([^,;.]+)/i)?.[1];
  const lead=definition||plain;
  const brief=lead.length>72?lead.slice(0,70).replace(/\s+\S*$/,'')+'…':lead;
  return brief.charAt(0).toUpperCase()+brief.slice(1);
 }
 function automaticFood(snapshot,photos,star,entry){
  const {name:title,wikidata:id,source,description,original,license}=snapshot;
  if(!qid(id)||!sourceUrl(source)||typeof description!=='string'||!description.trim())return;
  const legacy=!snapshot.foodScope&&description.match(/^(.+? · Á ensku) · (.+)$/);
  const scope=snapshot.foodScope||legacy?.[1]||'';
  const text=legacy?.[2]||description;
  const reading={id,text,scope,region:qid(snapshot.foodRegion)?snapshot.foodRegion:null,license:sourceUrl(license),lang:original?'en':'is'};
  const item={title,text:foodPreview(text,original),source:{url:source,label:reading.license?'Wikipedia':'Wikidata'},
   reading,snapshot,availability:entry?.availability};
  const card=renderFoodItem(item,{qid:stop?.wikidata,country:stop?.country_code},null,star);
  if(photos)photos.watch({wikidata:id,name:title,subject:true,knowledgeCategory:'food',leadFile:entry?.leadFile},card,card,entry?.subject);
  else card.querySelector('[data-food-photo]').textContent='Myndasókn er ekki tiltæk.';
  return card;
 }
 // Measure only the permanent content. Opening a section must not resize its siblings.
 let naplesSizes;
 function alignNaplesCards(){
  naplesSizes?.disconnect();
  const cards=Array.from(body.querySelectorAll('.nearby-naples-food'),card=>({
   card,parts:card.querySelectorAll('.nearby-food-copy,.nearby-food-detail>summary')
  }));
  if(!cards.length||!window.ResizeObserver)return;
  naplesSizes=new ResizeObserver(()=>{
   const visible=cards.filter(({card})=>card.getClientRects().length);
   const sizes=visible.map(({card,parts})=>{
    const style=getComputedStyle(card);
    const [copy,history=0,places=0]=Array.from(parts,part=>part.getBoundingClientRect().height);
    const top=parseFloat(style.paddingTop)+copy+history;
    return {card,top,places,border:parseFloat(style.borderTopWidth),
            height:top+places+parseFloat(style.paddingBottom)};
   });
   const height=Math.ceil(Math.max(0,...sizes.map(s=>s.height+s.border)));
   for(const {card,top,places,border} of sizes){
    // Only the first expanded section needs to clear the fixed photo column.
    card.style.minHeight=height+'px';
    card.style.setProperty('--naples-height',(height-border)+'px');
    card.style.setProperty('--after-history',(height-border-top)+'px');
    card.style.setProperty('--after-places',(height-border-top-places)+'px');
   }
  });
  for(const {parts} of cards)for(const part of parts)naplesSizes.observe(part);
 }
 function savedFood(snapshot,key,star,photos){
  if(snapshot.subject&&key===snapshot.wikidata)return automaticFood(snapshot,photos,star);
  const profile=window.NearbyFoodData?.profiles?.[snapshot.foodProfile];
  const item=profile?.sections?.flatMap(s=>s.items).find(i=>
   JSON.stringify([profile.qid,i.title])===key&&i.source.url===snapshot.source);
  if(!item)return;
  const frame=picture(item.image,profile);
  const card=renderFoodItem({...item,title:snapshot.name,text:snapshot.description??item.text},profile,frame,star);
  card.dataset.creditName=snapshot.name;
  return card;
 }
 function picture(raw,profile,hero=false){
   const own=epoch;
   const image=foodImage(raw);if(!image)return null;
   const img=node('img'),frame=foodFrame(img,image.source,image.alt||profile.name);
   img.className='nearby-place-photo';img.alt=image.alt||'';img.width=hero?960:104;img.height=hero?540:78;img.decoding='async';img.loading=hero||image.local.startsWith('data:')?'eager':'lazy';img.referrerPolicy='no-referrer';
   img.addEventListener('error',()=>{if(!frame.isConnected)return;frame.remove();if(hero&&own===epoch)body.classList.add('nearby-food-no-hero')},{once:true});img.src=image.local;return frame;
  }
 function foodHero(country,name,cover){
  const hero=node('figure',null,'nearby-culture-hero nearby-food-hero');
  if(cover)hero.append(cover);else body.classList.add('nearby-food-no-hero');
  const flag=/^[A-Z]{2}$/.test(country)?String.fromCodePoint(...Array.from(country,c=>127397+c.charCodeAt(0)))+' ':'';
  hero.append(node('figcaption',flag+name,'nearby-food-heading'));
  hero.dataset.creditName=name;
  body.append(hero);
  return hero;
 }
 function foodList(section,profile,index,page){
  const entries=page.food.groups[index];
  if(entries.length){
   if(profile?.partial&&entries[0].reviewedItem){
    const titles=entries.filter(entry=>entry.reviewedItem).map(entry=>entry.reviewedItem.title);
    section.append(node('p','Fyrirfram yfirfarið · '+titles.join(', '),'notice'));
   }
   const list=node('div',null,'nearby-food-list');
   section.append(list);
   entries.forEach((entry,n)=>{
    const item=entry.reviewedItem;
    page.offer(['specialty:'+(item?.qid||item?.title||entry.id)],n<firstFoodCount,()=>{
     list.append(item?renderFoodItem(item,profile,picture(item.image,profile)):
      automaticFood(foodSnapshot(entry),cardPhotos,null,entry));
    },n);
   });
  }
  if(entries.length>=firstFoodCount)return;
  const label=index?'drykkja':'rétta';
  const count='Fjöldi '+label+' með heimild: '+entries.length+' af '+firstFoodCount+'. ';
  const status=page.food.failed[index]?'Ekki tókst að sækja allar matarheimildir. Prófaðu að endurnýja fróðleik.':
   'Fleiri fundust ekki fyrir staðinn eða svæðið.';
  section.append(node('p',count+status,'notice'+(entries.length?'':' nearby-topic-empty')));
 }
 function renderFood(profile,page){
  body.replaceChildren();body.classList.add('nearby-food-body');
  const cover=picture(profile.hero,profile,true),hero=foodHero(profile.country,profile.name,cover);
  for(const [index,group] of profile.sections.entries()){
   const section=node('details',null,'nearby-culture-section nearby-food-section');section.append(node('summary',group.title));
   foodList(section,profile,index,page);
   appendSection(section);
  }
  alignNaplesCards();
  const sources=node('template');
  sources.dataset.credit='Um fróðleikinn';
  sources.content.append(node('p',profile.heading),node('p',profile.intro),
   node('p','Íslenskar samantektir byggðar á tengdum heimildum. Heiti réttar eða drykkjar opnar heimildina. Myndir sýna viðkomandi mat eða drykk; þær staðfesta ekki framboð veitingastaða.','notice'));
  hero.append(sources);
  if(cover){
   const credits=photoList();
   foodCredit(credits,{title:profile.name},foodImage(profile.hero));
   hero.append(credits);
  }
 }
 function render(entity,matchedTitle,is,en,rows,signal,own,food,local=[],page){
  if(category==='food')body.classList.add('nearby-food-body');
  const used=new Set(rows.flatMap(r=>[r?.text,r?.related?.text].filter(Boolean).flatMap(textKeys)));
  const config=CONFIG[category];body.replaceChildren();
  const heroSlot=node('div');
  let hero;
  if(category==='food'){
   hero=foodHero(String(stop.country_code||'').toUpperCase(),stop.name);
   const [dishes,drinks]=(page?.food?.groups||[[],[]]).map(group=>group.filter(entry=>!entry.reviewedItem));
   const candidates=page?.food?[...dishes.slice(1),dishes[0],drinks[0]].filter(Boolean):rows.map(row=>row?.foodExample).filter(Boolean);
   cardPhotos?.foodCover(hero,candidates);
  }else{
   hero=node('div',null,'nearby-culture-hero');hero.dataset.creditName=stop.name;hero.append(heroSlot);
   body.append(hero,node('h4',stop.label||stop.name));
  }
  if(category==='events')body.append(node('p','Fróðleikur um hefðir og menningu, ekki staðfest dagskrá á ferðadögum.','notice'));
  const heritage=heritageNotes(entity);
  const showSubjectPhoto=(section,row)=>{
   if(!row.subject)return;
   addStar?.(section,category,row.subject.id,{name:row.heading||row.source.title,wikidata:row.subject.id,subject:true,kind:category==='events'?'event':undefined,description:row.text,...(category==='events'?{original:!!row.original,license:row.source.license}:{}),source:row.source.revision});
   if(category==='events'&&eventSections){
    const details=node('details'),summary=node('summary',row.heading||row.source.title,'nearby-result-overview');
    const links=node('div',null,'nearby-actions');
    const credit=section.querySelector('.nearby-culture-source');
    if(credit)links.append(credit);
    links.append(link('Lesa frumtexta ↗',row.source.revision));
    section.querySelector('h5')?.remove();
    details.append(summary,...Array.from(section.children).filter(el=>!el.classList.contains('nearby-star')));
    section.prepend(details);
    section.classList.add('nearby-result');
    eventSections(section,details,summary,links,{subject:true});
    cardPhotos?.watchSubject(row.subject,row.source.title,section,'event');
    return;
   }
   contextCard(section,row.heading||row.source.title);
   cardPhotos?.watchSubject(row.subject,row.source.title,section);
  };
  for(let index=0;index<config.groups.length;index++){
   const group=config.groups[index],row=rows[index],items=food?.sections[index]?.items;
   const section=node('details',null,'nearby-culture-section'),heading=node('summary',group[0]);section.append(heading);
   section.classList.add('nearby-food-section');
   if(!group[1])mountLandmarks(section,entity,is,en,signal,own);
   else if(page?.food){
    if(row?.reviewed&&row.text)section.append(node('p','Fyrirfram yfirfarið','notice'),factLine(row));
    foodList(section,food,index,page);
   }else if(row?.text){
    if(row.reviewed)section.append(node('p','Fyrirfram yfirfarið','notice'),factLine(row));
    else{
     for(const entry of [row,row.related].filter(Boolean)){
      if(!entry.subject&&entry.source?.license&&category!=='food'){
       appendReading(section,entry,entity,group[0]);
       continue;
      }
      const content=entry.subject?node('article'):section;
      if(content!==section)section.append(content);
      if(entry.heading)content.append(node('h5',entry.heading));
      content.append(...prose(entry));showSubjectPhoto(content,entry);
     }
     const source=row.source;
     if(page&&!row.subject&&!row.translated&&source?.entries){
      let n=1;
      for(const candidate of pick(source,group)){
       const text=excerpt(candidate.text),keys=textKeys(text);
       if(text.length<40||keys.some(k=>used.has(k)))continue;
       keys.forEach(k=>used.add(k));
       page.offer(['text:'+words(text)],n<3,()=>{
        appendReading(section,{...candidate,text,source,original:source.lang!=='is'},entity,group[0]);
       },n++);
      }
     }
    }
   }else if(category==='food'&&!row?.foodExample&&!items?.length){
    if(group[0]!=='Vissir þú að?'||!heritage.length){
     section.append(node('p',row?'Íslensk þýðing á þessum kafla er ekki tiltæk.':'Enginn viðbótartexti fannst fyrir þennan lið.',row?'notice':'notice nearby-topic-empty'));
    }
    if(row)section.append(link('Skoða frumheimild ↗',row.source.revision+(row.anchor?'#'+encodeURIComponent(row.anchor):'')));
   }
   if(!page?.food&&row?.foodExample){
    const list=node('div',null,'nearby-food-list');
    list.append(automaticFood(foodSnapshot(row.foodExample),cardPhotos,null,row.foodExample));
    section.append(list);
   }
   if(!page?.food&&items?.length){
    section.append(node('p','Fyrirfram yfirfarið','notice'));
    const list=node('div',null,'nearby-food-list');
    for(const item of items)list.append(renderFoodItem(item,food,picture(item.image,food)));
    section.append(list);
   }
   for(const topic of page?.topics||[]){
    if(topic.index!==index||textKeys(topic.text).some(k=>used.has(k)))continue;
    textKeys(topic.text).forEach(k=>used.add(k));
    page.offer(['text:'+words(topic.text),'title:'+words(topic.namedTopic)],section.querySelectorAll('article').length<2,()=>appendReading(section,topic,entity,group[0]));
   }
   if(group[0]==='Vissir þú að?')for(const note of heritage)section.append(factLine(note));
   if(index===0&&category==='outdoors'&&String(stop.country_code).toUpperCase()!=='RU')mountNature(section,entity,is,en,signal,own);
   if(group[0]==='Saga og menning'&&(!row?.text||row.original))mountCultureExample(section,entity,is,en,rows,signal,own);
   appendSection(section);
  }
  if(category==='food')alignNaplesCards();
  const primary=is||en;
  if(primary){
   const more=reference('Lesa meira á Wikipedia ↗',primary.url,'Wikipedia');
   more.dataset.creditName=stop.name;
   body.append(more);
  }

  const p=coords(entity)[0];if(category==='sights'&&p&&own===epoch)photos?.watch({wikidata:entity.id,name:matchedTitle,latitude:p.latitude,longitude:p.longitude,overview:true},heroSlot,hero,entity);
 }
 // One verified city article serves all four entries and legacy saves. Never attach live HTML.
 const journeys=new Map();
 let rightsUntil=0;
 async function verifyRights(signal){
  if(rightsUntil>Date.now())return;
  const {query}=await api('en.wikivoyage.org',{action:'query',meta:'siteinfo',siprop:'rightsinfo'},signal);
  const license=query?.rightsinfo?.url;
  if(!['https://creativecommons.org/licenses/by-sa/4.0/','https://creativecommons.org/licenses/by-sa/4.0/deed.en'].includes(license)){
   journeys.clear();
   throw Error('guide rights');
  }
  rightsUntil=Date.now()+3600000;
 }
 let heritageFile;
 function registry(){
  if(!heritageFile)heritageFile=fetch(new URL('nearby-heritage.json?v='+selectionVersion,assetBase),
   {credentials:'omit',cache:'no-cache',signal:AbortSignal.timeout(8000)}).then(r=>{
    if(!r.ok)throw Error('heritage');
    return r.json();
   }).catch(error=>{heritageFile=null;throw error});
  return heritageFile;
 }
 function extractJourney(page,id){
  if(page?.properties?.wikibase_item!==id||!Number.isSafeInteger(page.revid)||page.revid<1||
     typeof page.text!=='string')throw Error('guide identity');
  const template=node('template');
  template.innerHTML=page.text;
  const root=template.content;
  root.querySelectorAll('script,style,sup,table,figure,.mw-editsection,.listing-metadata,.geo,.noprint').forEach(el=>el.remove());
  const clean=el=>el?.textContent.replace(/\s+/g,' ').trim()||'';
  const entries=[];
  let section='',sub='';
  for(const el of root.querySelectorAll('h2,h3,p,.vcard')){
   if(el.matches('h2')){section=clean(el);sub='';continue}
   if(el.matches('h3')){sub=clean(el);continue}
   if(!/^(Understand|See|Do|Eat|Drink|Get in|Talk|Respect|Get around|Cope|Stay safe|Connect|Buy)$/.test(section))continue;
   const listing=el.matches('.vcard');
   if(!listing&&el.closest('.vcard,li,aside,.thumb'))continue;
   const name=listing?clean(el.querySelector('.listing-name')):'';
   const text=clean(listing?el.querySelector('.listing-content'):el);
   if(text.length<(listing?35:70)||listing&&!name||/https?:|@|\b(?:19|20)\d\d\b.*\b(?:closed until|reopen)/i.test(text))continue;
   entries.push({section,sub,name,text:text.length>550?text.slice(0,550).replace(/\s+\S*$/,'')+'…':text});
  }
  return {entries,revision:page.revid,checked:new Date().toISOString().slice(0,10)};
 }
 async function journey(e,signal){
  const page=e.sitelinks?.enwikivoyage?.title;
  if(!page)return;
  const saved=get(journeys,e.id);
  if(saved)return saved;
  if(guideRequests>=10)throw Error('guide budget');
  guideRequests++;
  let result;
  try{
   await verifyRights(signal);
   result=await api('en.wikivoyage.org',{action:'parse',page,prop:'text|properties|revid'},signal);
  }catch(error){
   const old=journeys.get(e.id);
   if(!signal.aborted&&old?.version===selectionVersion&&Date.now()-old.until<86400000)return {...old.value,stale:true};
   throw error;
  }
  // A response for another city invalidates the old entry, even during an outage later.
  journeys.delete(e.id);
  return cache(journeys,e.id,extractJourney(result.parse,e.id));
 }
 function credit(parent,name,url){
  const info=node('template');
  info.dataset.credit=name;
  info.content.append(link('Heimild og höfundar ↗',url),document.createTextNode(' · Stytt úrval · '),
   link('CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/'));
  parent.append(info);
 }
 const overviewText={
  food:'Matarhefðir geta átt við heilt land eða hérað. Skráning bakarís eða veitingastaðar segir ekki hvaða rétti eða drykki þar er hægt að fá.',
  sights:'Greint er á milli staða í nágrenninu og menningararfs landsins. Skráning á landsvísu staðfestir ekki tengsl við áfangastaðinn.',
  events:'Hefðir og hátíðir lýsa menningu svæðis eða lands. Athugaðu dagskrá á ferðadögum hjá skipuleggjanda.',
  outdoors:'Vegalengdir miðast við miðju áfangastaðarins. Athugaðu aðgengi og staðhætti áður en þú leggur af stað.',
  practical:'Upplýsingar um samgöngur og þjónustu geta breyst. Athugaðu opnunartíma og ferðatíma áður en þú leggur af stað.'
 };
 function topic(parent,label){
  let section=Array.from(parent.children).find(el=>el.dataset.topic===label);
  if(!section){
   section=node('details',null,'nearby-culture-section');
   section.dataset.topic=label;
   section.append(node('summary',label));
   parent.append(section);
  }
  return section;
 }
 function guideTopic(cat,row,label){
  if(cat==='sights'&&!['See','Understand'].includes(row.section))return row.name?'Þjónustustaðir':label;
  if(row.name)return {food:'Veitingastaðir og verslanir',outdoors:'Útivistarstaðir',events:'Menningarstaðir og viðburðir',sights:'Staðir í ferðahandbók',practical:'Þjónustustaðir'}[cat];
  const text=row.sub+' '+row.text;
  if(cat==='practical')return label;
  if(cat==='food'&&/\b(?:culinary traditions?|food customs?|dining etiquette)\b/i.test(text))return 'Matarhefðir';
  if(cat==='events'){
   if(row.section==='Buy')return 'Markaðir og messur';
   if(/\b(?:festivals?|carnival|concerts?)\b/i.test(row.sub))return 'Viðburðir og hátíðir';
  }
  if(cat==='outdoors'){
   if(/\b(?:cycling|biking)\b/i.test(row.sub+' '+row.text))return 'Hjólaferðir (allar)';
   if(/\bguided tours?\b/i.test(row.sub+' '+row.text))return 'Leiðsagðar ferðir';
  }
  // An unnamed See paragraph is context, not a verified landmark.
  return 'Ferðafróðleikur';
 }
 function journeyText(parent,cat,data,page,entity){
  if(!data)return;
  const labels={Understand:'Staðareinkenni',See:'Áhugaverðir staðir',Do:'Upplifanir',Eat:'Matur',Drink:'Drykkir',
   'Get in':'Komið á staðinn',Talk:'Tungumál',Respect:'Staðarvenjur','Get around':'Samgöngur',Cope:'Þjónusta','Stay safe':'Öryggi',Connect:'Fjarskipti',Buy:'Markaðir'};
  const sections={sights:['Understand','See','Get around','Get in','Talk','Respect','Cope','Stay safe','Connect'],events:['Do','See','Buy'],outdoors:['Do','See'],
   food:['Eat','Drink'],practical:['Get around','Get in','Talk','Respect','Cope','Stay safe','Connect']}[cat];
  const selected=[],available=[];
  for(const section of sections){
   // Listings belong to the place search. Never turn a vCard into guide prose.
   const rows=data.entries.filter(r=>r.section===section&&!r.name);
   const match=r=>/\b(festivals?|museums?|theatres?|opera|carnival|concerts?|traditional markets?)\b/i.test(r.sub+' '+r.name+' '+r.text);
   const specialty=r=>/\b(local|traditional|specialit(?:y|ies)|specialt(?:y|ies)|typical|famous|originated|regional|signature)\b/i.test(r.text);
   const nature=r=>/\b(park|forest|hiking|walk|gardens?|lake|beach|mountain|cycling|trail)\b/i.test(r.name+' '+r.text);
   const prioritize=cat==='food'?specialty:cat==='outdoors'?nature:()=>false;
   const relevant=r=>{
    if(section==='Get in')return !r.name&&/\b(trains?|airport|ferr(?:y|ies)|buses|bus|rail|flights?|station|motorway)\b/i.test(r.text);
    if(cat==='outdoors')return !/\b(concerts?|nightclub|theatres?|puppets?|bands?|djsets?|car park|parking lot)\b/i.test(r.name+' '+r.text)&&
     (nature(r)||/\b(swim(?:ming)?|hikes?|kayak(?:ing)?|surfing|skiing|tours?|diving|bike|climbing|sailing|waterfalls?|volcano)\b/i.test(r.sub+' '+r.name+' '+r.text));
    if(section==='Buy')return PHYSICAL_MARKET.test(r.name+' '+r.text);
    if(section==='Cope'&&r.name&&!/hospital|medical|clinic|tourist|pharmacy/i.test(r.name))return false;
    if(cat==='events')return match(r)&&!(r.name&&/^(?:rue|street|calle|avenida|via|montée|boulevard|avenue|road|place de) /i.test(r.name));
    if(cat==='food')return section==='Eat'?
     /\b(food|dishes|restaurants?|dish|soup|bread|meat|pork|cheese|stew|fish|cake|pastries|serves?|cuisine)\b/i.test(r.text):
     /\b(drinks?|beers?|wines?|coffee|tea|brewery|cocktails?|cider|port wine)\b/i.test(r.text);
    return true;
   };
   const historical=r=>/\b(history|originally|founded|dates back|originated|century|invented|built in)\b/i.test(r.text);
   const rank=r=>Number(prioritize(r))*2+Number(historical(r));
   const candidates=rows.filter(relevant).sort((a,b)=>rank(b)-rank(a));
   available.push(...candidates);
   const intro=candidates[0];
   const history=candidates.find(r=>!r.name&&r!==intro&&historical(r));
   selected.push(...[intro,cat!=='practical'&&history].filter(Boolean));
  }
  if(!available.length)return;
  const url='https://en.wikivoyage.org/w/index.php?oldid='+data.revision;
  parent.append(node('p','Wikivoyage · Á ensku · '+(data.stale?'Eldri gögn · ':'')+'Sótt '+data.checked,'notice'));
  if(['events','food','practical','sights'].includes(cat))parent.append(node('p','Lýsing úr ferðahandbók. Staðfestu dagsetningar, verð og framboð fyrir ferð.','notice'));
  if(cat==='food')parent.append(node('p','Frásagnir af uppruna rétta og drykkja eru óstaðfestar. Ferðahandbókin staðfestir ekki matseðil eða núverandi framboð.','notice'));
  const first=new Set(selected),topics=new Set();
  for(const r of new Set([...selected,...available])){
   const label=labels[r.section];
   const target=guideTopic(cat,r,label);
   const section=topic(parent,target);
   if(section.childElementCount===1){
    section.append(node('div'));
    section.hidden=true;
   }
   const group=section.lastElementChild;
   const initial=first.has(r)||!topics.has(target);
   topics.add(target);
   page.offer(['text:'+words(r.text),r.name&&'title:'+words(r.name)],initial,()=>{
    section.hidden=false;
    const source={lang:'en',revision:url,license:'https://creativecommons.org/licenses/by-sa/4.0/'};
    appendReading(group,{category:cat,namedTopic:label,text:r.text,source,original:true,voyage:true},entity,target);

   });
  }

 }
 function heritageText(parent,cat,e,code,data,reviewed,page){
  if(!data)return;
  const center=coords(e)[0];
  const world=['outdoors','sights','events'].includes(cat)&&center?data.whc001.rows.filter(r=>
   r.codes.includes(code)&&!(cat==='events'&&r.kind==='Natural')&&
   r.points.some(([longitude,latitude])=>distance(center,{longitude,latitude})<=15000)):[];
  // Country membership alone says nothing about a tradition's local scope.
  const city=words(e.labels?.en?.value);
  // Require the full place name at a phrase boundary (not a prefix of a longer name).
  const linked=r=>city.length>=4&&r.title.split(/[,;:()–—]/).some(phrase=>
   ['in','of','from','around','throughout'].some(prep=>words(phrase).endsWith(' '+prep+' '+city)));
  const customs=data.ich001.rows.filter(r=>!reviewed.some(entry=>entry.ref===r.id)&&r.codes.includes(code)&&linked(r)&&
   (cat!=='food'||/\b(food|cooking|bread|beer|wine|coffee|tea|diet|cuisine|culinary|cheese|dish|meal|soup|gastronomic|baking)\b/i.test(r.title)&&
    /\b(cook(?:ing)?|food|bread|beer|wine(?:making)?|coffee|tea|diet|cuisine|culinary|cheese|dish|meals?|soup|gastronomic|baking|brewing|harvesting)\b/i.test(r.text)&&
    !/\b(equestrian|horse racing)\b/i.test(r.text)));
  const traditions=['sights','events','food'].includes(cat)?
   customs.sort((a,b)=>a.codes.length-b.codes.length):[];
  for(const [rows,key,title] of [[world,'whc001','Heimsminjar · skráður punktur innan 15 km frá miðju áfangastaðar'],
    [traditions,'ich001','Óáþreifanlegur menningararfur · '+e.labels?.en?.value+' ('+code+')']]){
   if(!rows.length)continue;
   const section=topic(parent,key==='whc001'?'Heimsminjar':cat==='food'?'Matarhefðir':'Menningarhefðir');
   const date=data[key].modified.slice(0,10);
   section.append(node('p','UNESCO · '+title+' · Á ensku · '+(Date.now()-Date.parse(date)>90*86400000?'Eldri gögn · ':'')+date,'notice'));
   const group=node('div');section.append(group);
   rows.forEach((r,i)=>page.offer([key+':'+r.id,r.text&&'text:'+words(r.text)],i<(key==='whc001'?3:2),()=>{
    const source=key==='whc001'?'https://whc.unesco.org/en/list/'+r.id+'/':'https://ich.unesco.org/en/'+r.kind+'/'+r.id;
    const snapshot={name:r.title+' · skráð '+r.year,description:r.text,readingLanguage:'en',original:true,
     readingSection:section.dataset.topic,unesco:true,source,license:'https://creativecommons.org/licenses/by-sa/4.0/'};
    const card=readingCard(snapshot);
    if(!card)return;
    group.append(card);
    addStar?.(card,cat,key+':'+r.id,snapshot);
   }));
  }
 }
 let originFile;
 async function origins(parent,e,code,page){
  const label=words(e.labels?.en?.value);
  if(label.length<4)return;
  originFile??=fetch(new URL('nearby-origins.json?v='+selectionVersion,assetBase),
   {credentials:'omit',cache:'no-cache',signal:AbortSignal.timeout(8000)}).then(r=>{
    if(!r.ok)throw Error('origins');
    return r.json();
   }).catch(error=>{originFile=null;throw error});
  const {rows,checked}=await originFile;
  const types={Food:'Matvæli',Wine:'Vín','Spirit drink':'Sterkur drykkur'};
  const matches=rows.filter(([id,c,type,kind,names])=>c===code&&Object.hasOwn(types,type)&&
   /^EUGI[0-9]+$/.test(id)&&names.some(n=>(' '+words(n)+' ').includes(' '+label+' ')));
  if(!matches.length)return;
  parent=topic(parent,'Skráð upprunaheiti');
  parent.append(node('p','Skráð heiti í '+code+' sem innihalda „'+e.labels.en.value+'“. Nákvæm svæðismörk, matseðlar og sölustaðir óstaðfest.','notice'));
  const group=node('div');parent.append(group);
  matches.forEach(([id,,type,kind,names],i)=>page.offer([id],i<4,()=>{
   const snapshot={origin:true,name:names.join(' / '),readingSection:parent.dataset.topic,readingLanguage:'is',
    description:types[type]+' · '+kind,license:'https://creativecommons.org/licenses/by/4.0/',
    source:'https://webgate.ec.europa.eu/eambrosia-api/api/v2/geographical-indications/'+id};
   const card=readingCard(snapshot);
   if(!card)return;
   group.append(card);
   addStar?.(card,'food',id,snapshot);
  }));
  parent.append(node('p',(Date.now()-Date.parse(checked)>90*86400000?'Eldri gögn · ':'')+'eAmbrosia · Sótt '+checked,'notice'));
 }
 async function automatic(cat,e,code,signal,page){
  const article=node('article',null,'nearby-destination-context');
  article.dataset.creditName=e.labels?.is?.value||e.labels?.en?.value||CONFIG[cat].title||'Ferðafróðleikur';
  const [guide,heritage,local,products]=await Promise.allSettled([journey(e,signal),cat==='practical'?null:registry(),
   cat==='practical'?localContext?.(cat,coords(e)[0],code,page):null,cat==='food'?origins(article,e,code,page):null]);
  if(local.value?.childElementCount){
   topic(article,'Hagnýt þjónusta').append(local.value);
  }
  journeyText(article,cat,guide.value,page,e);
  const verified=await traditions(cat,e.id,code);
  if(verified.length){
   const notes=await reviewedNotes(e.id,cat,code);
   const card=node('article');
   renderTraditions(card,verified,notes);
   contextCard(card,'Menningarhefðir · '+article.dataset.creditName);
   topic(article,'Menningarhefðir').append(card);
   addStar?.(card,cat,'ich:'+e.id+':'+code,{name:card.dataset.creditName});
  }
  heritageText(article,cat,e,code,heritage.value,verified,page);
  page.limited=guide.reason?.message==='guide budget'||[...cooldowns.values()].some(until=>until>Date.now());
  page.partial=page.partial||[guide,heritage,local,products].some(r=>r.status==='rejected');

  if(article.querySelector('[data-topic]')){
   // The destination disclosure owns the overview. Never nest a second overview.
   const overview=Array.from(article.children).find(el=>el.dataset.topic==='Ferðafróðleikur');
   if(overview){
    overview.replaceWith(...Array.from(overview.children).slice(1));
   }else article.prepend(node('p',overviewText[cat],'notice'));
  }
  if(!article.querySelector('template[data-credit],[data-topic]')){
   const info=node('template');info.dataset.credit='Áfangastaður';
   info.content.append(link('Wikidata · '+article.dataset.creditName,'https://www.wikidata.org/wiki/'+e.id));
   article.append(info);
  }
  return article;
 }
 function prepareGuide(article,state){
  for(const section of article.querySelectorAll(':scope > [data-topic]'))configure(section,state);
 }
 function guideName(stop){
  const country=String(stop.country_code||'').toUpperCase();
  const flag=/^[A-Z]{2}$/.test(country)?String.fromCodePoint(...Array.from(country,c=>127397+c.charCodeAt(0)))+' ':'';
  return 'Ferðafróðleikur · '+flag+stop.name;
 }
 function reopen(details,cat,key){
  const m=/^(?:guide|voyage):(Q[1-9]\d*):([A-Z]{2})$/.exec(key);
  if(!m||!Object.hasOwn(CONFIG,cat))return savedContext(details,cat,key);
  details.classList.add('nearby-culture-section');
  const content=node('div');
  const fixed=key.startsWith('voyage:');
  if(fixed)savedContext(details,cat,key);
  const state=new Map();
  const saved=controls(()=>readSaved(true));
  async function readSaved(refresh=false){
   if(!details.isConnected)return;
   if(refresh)invalidateContent();
   const page=saved.start(),signal=new AbortController().signal;
   try{
    const e=await entityRecord(m[1],signal);
    if(!destinationKind(e)||!coords(e).length||!await countryMatches(e,m[2],signal))throw Error('country');
    if(!details.isConnected)return;
    const result=await automatic(cat,e,m[2],signal,page);
    if(!details.isConnected)return;
    if(!fixed&&!result.querySelector('template[data-credit^="Wikivoyage"]')){
     const fallback=renderGuide(result,cat,key.slice(6));
     if(!fallback&&!result.querySelector(':scope > :not(template)'))result.append(node('p',overviewText[cat]));
    }
    result.dataset.creditName=details.closest('[data-credit-name]')?.dataset.creditName||result.dataset.creditName;
    prepareGuide(result,state);
    content.replaceChildren(result);
    saved.finish(page,true);
   }catch{
    content.replaceChildren(node('p','Ekki tókst að endurhlaða ferðafróðleik.','notice'));
    if(!fixed)renderGuide(content,cat,key.slice(6));
    saved.finish(page,false);
   }
  }
  details.addEventListener('toggle',function first(){
   if(!details.open)return;
   details.removeEventListener('toggle',first);
   details.append(saved.bar,content);
   readSaved();
  });
  return true;
 }
 // Retain eligible overflow from this read only. Paging never starts another provider call.
 function reading(){
  const pending=[],seen=new Set();
  const priority=[];
  function offer(keys,initial,append,rank){
   const ids=keys.filter(Boolean);
   if(!ids.length||ids.some(k=>seen.has(k)))return;
   ids.forEach(k=>seen.add(k));
   if(initial)append();
   else if(rank!==undefined){
    // Alternate extra dishes and drinks before the general guide's overflow.
    const at=priority.filter(n=>n<=rank).length;
    priority.splice(at,0,rank);pending.splice(at,0,append);
   }
   else pending.push(append);
  }
  return {offer,pending,partial:false};
 }
 function controls(refresh){
  const bar=node('div',null,'nearby-reading-actions');
  const update=node('button','Endurnýja fróðleik','btn small');
  const more=node('button','Sækja meira','btn small');
  const message=node('span','','notice');
  message.setAttribute('role','status');
  update.type=more.type='button';
  bar.append(update,more,message);
  let page,busy=false,last=-Infinity;
  function show(text){
   more.disabled=busy||!page?.pending.length;
   update.disabled=busy;
   message.textContent=text;
  }
  function end(){
   if(page.limited)return 'Sókn takmörkuð vegna kvóta. Prófaðu aftur síðar.';
   return page.partial?'Ekki náðist í allar heimildir.':'Ekkert meira fannst í tiltækum heimildum.';
  }
  more.onclick=()=>{
   if(busy||!page?.pending.length)return;
   const batch=page.pending.splice(0,3);
   for(const append of batch)append();
   if(category==='food'&&bar.parentElement===outer)alignNaplesCards();
   show('Ný efnisatriði: '+batch.length+'. '+(page.pending.length?'':end()));
  };
  update.onclick=()=>{
   if(busy)return;
   if(Date.now()-last<15000){show('Bíddu í smástund áður en þú endurnýjar aftur.');return}
   last=Date.now();
   refresh();
  };
  return {bar,reset(){page=null;busy=false},start(){
   busy=true;show('Sæki fróðleik…');page=reading();return page;
  },finish(current,ok){
   if(current!==page)return;
   busy=false;
   if(!ok)page.pending.length=0;
   show(!ok?'Ekki tókst að endurnýja fróðleik.':page.pending.length?
    (page.partial?end():'Meira efni er tiltækt.'):end());
  }};
 }
 function invalidateContent(){
  // Do not reset rate limits, translation settings, cooldowns or the guide budget.
  for(const store of [identities,items,countries,articles,foodSearches,translations,landmarks,natureCards,journeys,guides])store.clear();
  rightsUntil=0;
  heritageFile=originFile=traditionFile=reviewedCatalogue=null;
  refreshLocal?.();
 }
 const actions=controls(()=>{
  clear(true);
  invalidateContent();
  load();
 });
 body.before(actions.bar);
 async function load(){
  if(!outer.open||loaded||!CONFIG[category])return;
  const page=actions.start();
  const own=epoch;controller=new AbortController();const current=controller;body.replaceChildren(node('p','Sæki fróðleik um áfangastaðinn…','notice'));body.setAttribute('aria-busy','true');
  try{
   if(!stop?.name){body.replaceChildren(node('p','Veldu skráðan áfangastað til að lesa um hann.','notice'));return}
   const identity=await identify(stop,current.signal);if(own!==epoch||!outer.open)return;
   if(!identity){body.replaceChildren(node('p','Ekki tókst að tengja áfangastaðinn örugglega við heimild. Þú getur áfram notað staðaleitina.','notice'));return}
   const {entity:e,title:matchedTitle}=identity;
   const city=e.id+':'+String(stop.country_code||'').toUpperCase();
   const pending=automatic(category,e,String(stop.country_code).toUpperCase(),current.signal,page).catch(()=>{page.partial=true;return node('article')});
   let extra;
   const food=category==='food'?reviewedFood(e):null;
   const guide=()=>{
    const name=guideName(stop);
    extra.dataset.creditName=name;
    const hasContent=!!extra.querySelector('template[data-credit]:not([data-credit="Áfangastaður"]),[data-topic]');
    const card=node('article',null,'nearby-destination-context nearby-guide-card');
    const disclosure=node('details',null,'nearby-culture-section');
    disclosure.dataset.guide=city;
    disclosure.append(node('summary',name));
    configure(disclosure,choices);
    card.dataset.creditName=name;
    card.append(disclosure);
    // Only existing, specific sections can receive supplemental text.
    for(const primary of body.querySelectorAll(':scope > .nearby-culture-section')){
     const label=primary.firstElementChild.textContent;
     const supplement=Array.from(extra.children).find(el=>el.dataset.topic===label);
     if(!supplement||supplement.hidden)continue;
     primary.querySelector(':scope > .nearby-topic-empty')?.remove();
     primary.append(...Array.from(supplement.children).slice(1));
     supplement.remove();
    }
    if(category!=='food'){
     const status=node('p',null,'notice nearby-reading-status');
     body.append(status);
     const sections=[...body.querySelectorAll(':scope > .nearby-culture-section')];
     const describe=()=>{
      const missing=sections.filter(section=>section.childElementCount===1).map(section=>section.firstElementChild.textContent);
      status.hidden=!missing.length;
      status.textContent=missing.length?(page.partial?'Sókn mistókst að hluta · ':'Ekkert viðeigandi efni fannst · ')+missing.join(' · '):'';
     };
     describe();
     const observer=new MutationObserver(describe);
     for(const section of sections)observer.observe(section,{childList:true});
     current.signal.addEventListener('abort',()=>observer.disconnect(),{once:true});
    }
    prepareGuide(extra,choices);
    disclosure.append(extra);
    // A national heritage record is not a substitute for a missing city guide.
    const fallback=!extra.querySelector('template[data-credit^="Wikivoyage"]')&&renderGuide(disclosure,category,city);
    if(!hasContent&&!fallback)extra.prepend(node('p',food?.intro||overviewText[category]));
    addStar?.(card,category,(fallback&&!hasContent?'voyage:':'guide:')+city,{name});
    body.append(card);
   };
   if(food&&!food.partial){
    page.food=await regionalFood(e,food,[],current.signal,page);
    if(own!==epoch||!outer.open)return;
    renderFood(food,page);
    extra=await pending;
    if(own!==epoch||!outer.open)return;
    guide();loaded=true;return;
   }
   const reviewed=await reviewedNotes(e.id,category,String(stop.country_code||'').toUpperCase());
   if(own!==epoch||!outer.open)return;
   const groups=CONFIG[category].groups;
   const foundReview=food||reviewed.some(note=>groups.some(group=>group[1]&&group[0]===note.section));
   let is=null,en=null,foreign=null,sourceError;
   try{is=await article(e,'is',current.signal)}catch(error){if(current.signal.aborted)throw error;sourceError=error}
   if(own!==epoch||!outer.open)return;
   if(category==='sights'||selectRows(is,groups,new Set()).some(row=>!row)){
    try{en=await article(e,'en',current.signal)}catch(error){if(current.signal.aborted)throw error;sourceError=error}
   }
   const language=SOURCE_LANG[String(stop.country_code).toUpperCase()];
   if(category!=='food'&&language&&selectRows(is,groups,new Set()).some((row,i)=>!row&&groups[i][1])){
    try{foreign=await article(e,language,current.signal)}catch(error){if(current.signal.aborted)throw error;sourceError=error}
   }
   const canFindNature=category==='outdoors'&&String(stop.country_code).toUpperCase()!=='RU';
   const regionId=category==='events'?CAPITAL_REGIONS.get(e.id):null;
   const local=await traditions(category,e.id,String(stop.country_code||'').toUpperCase());
   const specific=reviewed.filter(note=>!local.some(entry=>traditionNote([note],entry)));
   const hasSource=local.length||is||en||foreign||foundReview||canFindNature;
   if(own!==epoch||!outer.open)return;
   const rows=hasSource||regionId?await localized(groups,is,[foreign,en],current.signal,specific,e,food):[];
   if(own!==epoch||!outer.open)return;
   if(category==='food'){
    page.food=await regionalFood(e,food,rows,current.signal,page);
   }
   if(category==='events'){
    page.topics=calendarFacts(foreign);
    if(en)try{page.topics.push(...await cultureTopics(e,current.signal))}
    catch(error){if(current.signal.aborted)throw error;sourceError=error}
    page.topics.push(...festivalListings(en,page.topics));
    for(const topic of page.topics){
     const old=rows[topic.index];
     if(!old?.text||old.original&&!old.namedTopic)rows[topic.index]=topic;
    }
   }
   if(sourceError)page.partial=true;
   if(regionId)await fillRegionalBackground(regionId,e,groups,rows,current.signal);
   if(own!==epoch||!outer.open)return;
   extra=await pending;
   if(own!==epoch||!outer.open)return;
   // A guide-only response still uses the category's approved primary sections.
   if(category==='food')for(const row of rows){
    if(row?.text&&!row.reviewed){
     topic(extra,'Matur og drykkur').append(...prose(row));
     delete row.text;
    }
   }

   render(e,matchedTitle,is,en||foreign,rows,current.signal,own,food,local,page);guide();loaded=true;
  }catch(e){if(own===epoch&&outer.open)body.replaceChildren(node('p',[...cooldowns.values()].some(until=>until>Date.now())?'Heimildaveitan takmarkar sókn tímabundið. Prófaðu aftur síðar.':'Ekki tókst að sækja fróðleik. Lokaðu kaflanum og opnaðu aftur til að reyna á ný.','notice'))}
  finally{if(own===epoch){body.removeAttribute('aria-busy');actions.finish(page,loaded)}}
 }
 function clear(refresh=false){if(!refresh)choices.clear();actions.reset();naplesSizes?.disconnect();naplesSizes=null;epoch++;controller?.abort();controller=null;photos?.reset(refresh);cardPhotos?.reset(refresh);loaded=false;body.replaceChildren();body.classList.remove('nearby-food-body','nearby-food-no-hero');body.removeAttribute('aria-busy')}
 outer.addEventListener('toggle',()=>{
  if(!outer.open){clear();return}
  outer.scrollIntoView({block:'start',behavior:'instant'});
  load();
 });
 function valuesForSummary(entity){
  const summaries={
   Q18658261:'Nánari upplýsingar um blómaúrval eru óstaðfestar.',
   Q1188480:'Nánari upplýsingar um fisktegundir eru óstaðfestar.',
   Q2080521:'Markaðshöll með sölubásum innandyra. Nánara vöruúrval er óstaðfest.',
   Q385870:'Flóamarkaður þar sem verslað er með notaða muni.'
  };
  const claims=(entity.claims?.P31||[]).filter(c=>c.rank!=='deprecated'&&c.mainsnak?.snaktype==='value');
  const active=claims.some(c=>c.rank==='preferred')?claims.filter(c=>c.rank==='preferred'):claims;
  return [...new Set(active.map(c=>summaries[c.mainsnak.datavalue?.value?.id]).filter(Boolean))];
 }
 // Read plain, explicitly identified listings only. No HTML, template expansion,
 // adjacent guide prose, prices or hours. Search terms come from the public item.
 const guides=new Map();
 let guideRequests=0;
 async function travelGuide(subject,market,signal){
  const name=market.name.normalize('NFC').trim();
  if(!qid(subject.id)||!/^\p{L}[\p{L}\p{M}\d ’'.,-]{2,99}$/u.test(name))return;
  const points=coords(subject);
  if(!Number.isFinite(market.latitude)||!Number.isFinite(market.longitude)||
     !points.length||!points.every(p=>distance(p,market)<=150)||
     !/^[A-Z]{2}$/.test(market.country)||!await countryMatches(subject,market.country,signal))return;
  const key=JSON.stringify([subject.id,name,market.country,market.latitude,market.longitude]);
  const saved=get(guides,key);
  if(saved!==undefined)return saved;
  // Additional local ceiling per mounted discovery panel, including failed calls.
  if(guideRequests>=10)throw Error('guide budget');
  guideRequests++;
  const {query}=await api('en.wikivoyage.org',{
   action:'query',meta:'siteinfo',siprop:'rightsinfo',generator:'search',
   gsrsearch:'"'+name+'"',gsrnamespace:'0',gsrlimit:'3',
   prop:'revisions',rvprop:'ids|content',rvslots:'main'
  },signal);
  const license=query?.rightsinfo?.url;
  if(!['https://creativecommons.org/licenses/by-sa/4.0/','https://creativecommons.org/licenses/by-sa/4.0/deed.en'].includes(license))return;
  const matches=[];
  for(const page of query.pages||[]){
   const revision=page.revisions?.[0],raw=revision?.slots?.main?.content;
   if(page.ns!==0||!Number.isSafeInteger(page.pageid)||page.pageid<1||!Number.isSafeInteger(revision?.revid)||revision.revid<1||
      typeof raw!=='string'||/<nowiki|<pre\b|<syntaxhighlight/i.test(raw))continue;
   for(const [,body] of raw.replace(/<!--[\s\S]*?-->/g,' ').matchAll(/\{\{\s*(?:buy|listing)\s*\|([^{}]+)\}\}/gi)){
    const fields=new Map();
    for(const field of body.split('|')){
     if(!field.trim())continue;
     const i=field.indexOf('='),k=field.slice(0,i).trim().toLowerCase();
     if(i<1||fields.has(k)){fields.clear();break}
     fields.set(k,field.slice(i+1).trim());
    }
    if(fields.get('wikidata')!==subject.id||fields.get('name')?.normalize('NFC')!==name)continue;
    const lat=fields.get('lat'),lon=fields.get('long');
    if(![lat,lon].every(v=>/^-?\d{1,3}\.\d{3,}$/.test(v)))continue;
    const location={latitude:+lat,longitude:+lon};
    if(Math.abs(+lat)>90||Math.abs(+lon)>180||distance(location,market)>100||
       points.some(p=>distance(location,p)>150))continue;
    const text=fields.get('content');
    if(!text||text.length<40||text.length>290||/[<>\[\]{}=#&\d€£$]|''|https?:|\b(?:open\w*|clos\w*|daily|hours?|week\w*|today|tomorrow|prices?|free|costs?|every|currently|(?:mon|tues|wednes|thurs|fri|satur|sun)days?)\b/i.test(text)||
       !/\b(?:markets?|stalls?|vendors?|traders?)\b/i.test(text))continue;
    matches.push({text,license,revision:revision.revid,page:page.pageid});
   }
  }
  return cache(guides,key,matches.length===1?matches[0]:null);
 }
 function eventBackground(entity,details,market){
  // Only entities already checked for identity, location and type reach this callback.
  const goods={Q3314483:'ávextir',Q11004:'grænmeti',Q10943:'ostar',Q7802:'brauð',Q10987:'hunang'};
  const products=market&&!market.hasGoods?[...new Set((entity.claims?.P1056||[])
   .filter(c=>c.rank!=='deprecated'&&c.mainsnak?.snaktype==='value'&&!c.qualifiers)
   .map(c=>goods[c.mainsnak.datavalue?.value?.id]).filter(Boolean))]:[];
  const short=market?.description||node('div',null,'nearby-event-background');
  const types=valuesForSummary(entity);
  const fallback=products.length?'Skráð vöruúrval: '+products.join(', ')+'.':types.length===1?types[0]:'';
  for(const lang of ['is','en']){
   if(market?.hasGoods)break;
   const value=entity.descriptions?.[lang]?.value?.trim();
   if(!fallback&&(!value||value.length>245||value.length<12||
      (market&&(value.toLowerCase().includes(market.name.toLowerCase())||/^building in /i.test(value)))))continue;
   const entityCredit=link('Wikidata ↗','https://www.wikidata.org/wiki/'+entity.id);
   const content=node('div',null,'nearby-event-background');
   content.append(...prose({text:fallback||value,original:!fallback&&lang==='en',entityCredit}));
   if(market){
    short.replaceWith(content);
    market.description=content;
   }else short.replaceChildren(content);
   if(!market)details.append(short);
   break;
  }
  let loaded=false;
  const loadText=async()=>{
   if(loaded||(!details.open&&!market?.more.open)||!details.isConnected)return;
   loaded=true;
   const request=new AbortController();
   let linked=false;
   for(const lang of ['is','en']){
    try{
     const source=await article(entity,lang,request.signal);
     if(market){
      if(!source||!details.isConnected||!source.intro.length)continue;
      market.classify(source);
      // The entity, coordinates and market type were checked in NearbyPhotos.
      // Keep the source wording, licence and revision. Omit a leading name and copula.
      const names=[market.name,source.title].map(name=>clean(name).toLowerCase());
      const stock=source.entries.filter(entry=>/^(products|goods|produce|stalls|vendors|market stalls|food stalls|traders|vörur|vöruúrval|sölubásar)$/i.test(entry.heading));
      const lines=[...source.intro,...stock.map(entry=>entry.text)].flatMap(sentences).map(line=>{
       const prefix=names.find(name=>line.toLowerCase().startsWith(name+' '));
       if(!prefix)return line;
       const rest=line.slice(prefix.length);
       return /^ (?:is |er )/i.test(rest)?rest.replace(/^ (?:is (?:an? |the )?|er )/i,''):line;
      });
      const relevant=line=>/\b(?:sells?|selling|offers?|produce|fruit|vegetables|seafood|meat|flowers|antiques|handicrafts|crafts|shellfish|groceries|baked goods|jewellery|textiles|pottery|spices|bread|flea market|farmers[’\x27]? market|clothes|cheese|food|fish)\b|seld|selur|selja|grænmeti|ávext|handverk|matvæl|fisk|blóm/i.test(line);
      if(!linked){market.showPage(source.url,lang);linked=true}
      // A product keyword in a history paragraph is not evidence of current stock.
      const present=line=>/\b(?:sells?|selling|offers?|features?|includes?|speciali[sz]es|are sold|can buy|can find)\b|selja|selur|fást|í boði|eru seld/iu.test(line);
      const past=line=>/\b(?:was|were|formerly|previously|prior|offered|used to|until|closed|destroyed|no longer|historically|once|will|[12]\d{3})\b|áður|var áður|seldi|selt var|ekki lengur/iu.test(line);
      if(market.hasGoods||products.length)return;
      if(lang==='en'&&entity.descriptions?.is?.value&&market.description!==short)return;
      const candidates=lines.filter(line=>line.length<=290&&relevant(line)&&present(line)&&!past(line)&&
       !names.some(name=>line.toLowerCase().includes(name)));
      // Introductory context is distinct from an inventory claim. Preserve
      // the full sentence, including qualifications about multiple sites.
      const intro=sentences(source.intro[0])[0];
      const context=intro&&intro.length<=290&&names.some(name=>intro.toLowerCase().replace(/^the /,'').startsWith(name+' '))&&
       /\b(?:is|are)\b.*\bmarkets?\b| er .*markað/iu.test(intro)&&!past(intro)?intro:'';
      const text=candidates.find(line=>/\b(?:sell|sells|selling|offers)\b|selja|selur|seld/i.test(line))||candidates[0]||context;
      if(!text)continue;
      const block=node('div',null,'nearby-event-background');
      block.append(...prose({text,source,anchor:'',original:lang==='en'}));
      market.description.replaceWith(block);
      return;
     }
     const row=introduction(source,new Set());
     if(!details.isConnected)return;
     if(!row)continue;
     const block=node('div',null,'nearby-event-background');
     block.append(node('strong','Fróðleikur · ekki dagskrá'),...prose({...row,original:lang==='en'}));
     short.remove();details.append(block);
     return;
    }catch{if(!details.isConnected)return}
   }
   if(!market||market.hasGoods||products.length||entity.descriptions?.is?.value||
      !details.isConnected||!(details.open||market.more.open))return;
   if(!/^[A-Z]{2}$/.test(market.country)||!market.sourceInfo||!qid(entity.id)||
      !Number.isFinite(market.latitude)||!Number.isFinite(market.longitude))return;
   const button=node('button','Leita í Wikivoyage · Á ensku','btn small');
   button.type='button';
   market.description.after(button);
   button.onclick=async()=>{
    button.disabled=true;
    const notice=node('p','Staðfest lýsing fannst ekki í Wikivoyage.','notice');
    try{
     const guide=await travelGuide(entity,market,request.signal);
     if(!details.isConnected)return;
     if(!guide){button.replaceWith(notice);return}
     const base='https://en.wikivoyage.org/w/index.php?';
     const credit=market.sourceInfo('Heimild ferðafróðleiks',dialog=>{
      dialog.append(link('Höfundar Wikivoyage · útgáfa',base+'oldid='+guide.revision),
       document.createTextNode(' · '),link('Breytingasaga',base+'curid='+guide.page+'&action=history'),
       document.createTextNode(' · Óbreyttur útdráttur · '),link('CC BY-SA 4.0',guide.license));
     });
     const block=node('div',null,'nearby-event-background');
     block.append(node('strong','Ferðafróðleikur · ekki staðfest framboð eða dagskrá'),
      ...prose({text:guide.text,original:true,entityCredit:credit}));
     market.description.replaceWith(block);
     button.remove();
    }catch{button.replaceWith(node('p','Ekki tókst að sækja Wikivoyage.','notice'))}
   };
  };
  details.addEventListener('toggle',loadText);
  market?.more.addEventListener('toggle',loadText);
  loadText();
 }
 return {outer,body,reopen,savedFood,readingCard,eventBackground,show(key,s,scope){const next=JSON.stringify([key,s?.id,s?.wikidata,s?.name,s?.latitude,s?.longitude,s?.country_code,scope]);if(next===stamp)return;stamp=next;clear();outer.open=false;category=CONFIG[key]?.title?key:null;stop=s;outer.hidden=!category;title.replaceChildren();if(category){const [icon,...words]=CONFIG[key].title.split(' ');title.append(node('span',icon+' ','nearby-culture-icon'),node('span',words.join(' '),'nearby-culture-label'))}},reset(){stamp='';clear();outer.open=false;outer.hidden=true;category=null;stop=null}};
}
window.NearbyCulture={mount,foodFrame,photoList,savedContext,savedFoodPicture,heritageNotes,reviewedNotes};
})();
