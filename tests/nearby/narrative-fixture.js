// Extend the offline Naples device fixture with two original sample articles.
({category, passage, hasPhoto})=>{
 const fallback=window.fetch;
 const nature=category==='outdoors', title=nature?'Fixture Garden':'Castel dell’Ovo · prufuspjald';
 const id=nature?'Q301':'Q201';
 const claim=value=>[{rank:'normal',mainsnak:{snaktype:'value',datavalue:{value}}}];
 const coords={latitude:40.852,longitude:14.268,globe:'http://www.wikidata.org/entity/Q2'};
 const rightsinfo={url:'https://creativecommons.org/licenses/by-sa/4.0/'};
 const file='Narrative fixture.png';
 window.fetch=async(input,opts)=>{
  const url=new URL(input,location.href),q=url.searchParams;
  if(url.hostname==='www.wikidata.org'){
   const key=url.pathname.match(/(Q\d+)\.json$/)?.[1]||q.get('ids');
   if(key===id)return Response.json({entities:{[id]:{id,type:'item',labels:{en:{value:title}},sitelinks:{enwiki:{title}},claims:{
    P17:claim({id:'Q38'}),P31:claim({id:nature?'Q22698':'Q7362268'}),P625:claim(coords),P18:hasPhoto?claim(file):[]}}}});
   if(key==='Q2634'){
    const original=await (await fallback(input,opts)).json();
    original.entities.Q2634.sitelinks={enwiki:{title:'Naples'}};return Response.json(original);
   }
  }
  if(url.hostname==='en.wikipedia.org'){
   const page=(name,key,pageid)=>({title:name,ns:0,pageid,pageprops:{wikibase_item:key}});
   if(q.get('prop')?.includes('coordinates'))return Response.json({query:{pages:[{...page(title,id,29),coordinates:[{globe:'earth',lat:coords.latitude,lon:coords.longitude}]}]}});
   if(q.get('action')==='parse')return Response.json({parse:{pageid:+q.get('pageid'),revid:903,text:q.get('pageid')==='29'?'<p>'+passage+'</p><h2>History</h2><p>'+('The sample building was founded in 1800. '.repeat(12))+'</p>':'<p>A sample city near the sea.</p>'}});
   if(['Naples',title].includes(q.get('titles')))return Response.json({query:{rightsinfo,pages:[q.get('titles')===title?page(title,id,29):page('Naples','Q2634',17)]}});
  }
  if(url.hostname==='commons.wikimedia.org'){
   if(q.get('action')==='wbgetentities')return Response.json({entities:{M42:{id:'M42',type:'mediainfo'}}});
   if(q.get('titles')==='File:'+file)return Response.json({query:{pages:[{ns:6,title:'File:'+file,pageid:42,imageinfo:[{mime:'image/png',descriptionurl:'https://commons.wikimedia.org/wiki/File:Narrative_fixture.png',thumburl:'https://upload.wikimedia.org/wikipedia/commons/a/aa/Narrative_fixture.png',extmetadata:{Artist:{value:'Prufuhöfundur'},LicenseShortName:{value:'CC BY-SA 4.0'},LicenseUrl:{value:rightsinfo.url}}}]}]}});
   return Response.json({query:{search:[]}});
  }
  return fallback(input,opts);
 };
}
