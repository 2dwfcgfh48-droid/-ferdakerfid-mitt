(() => {
  'use strict';

  const scenario = document.getElementById('scenario');
  const current = location.pathname.split('/')[1];
  const liveSources = current === 'sources';
  document.getElementById('source-note').hidden = !liveSources;
  if ([...scenario.options].some(option => option.value === current)) scenario.value = current;
  scenario.addEventListener('change', () => {
    location.href = new URL('../' + scenario.value + '/', location.href).href;
  });

  const stops = [
    ['naples','Napólí',40.8518,14.2681,'IT'],
    ['rome','Róm',41.9028,12.4964,'IT'],
    ['tenerife','Costa Adeje, Tenerife',28.089,-16.736,'ES'],
    ['garda','Garda',45.577,10.707,'IT'],
    ['copenhagen','Kaupmannahöfn',55.6761,12.5683,'DK'],
    ['paris','París',48.8566,2.3522,'FR'],
    ...(liveSources ? [
      ['trieste','Trieste',45.6495,13.7768,'IT'],
      ['budapest','Búdapest',47.4979,19.0402,'HU'],
      ['madrid','Madríd',40.4168,-3.7038,'ES'],
      ['tokyo','Tókýó',35.6762,139.6503,'JP'],
      ['montevideo','Montevideo',-34.9011,-56.1645,'UY'],
    ] : []),
  ].map(([id,name,latitude,longitude,country_code]) =>
    ({id,name,latitude,longitude,country_code,label:name+' · prufustaður'}));
  const demoCities = {
    Q2634: {stop:stops[0], country:'Q38'},
    Q1748: {stop:stops[4], country:'Q35'},
  };
  const wikiFetch = window.fetch.bind(window);
  const wikiClaim = value => [{rank:'normal',mainsnak:{snaktype:'value',datavalue:{value}}}];
  const jsonResponse = data => new Response(JSON.stringify(data), {
    headers: {'Content-Type':'application/json'},
  });
  if (!liveSources) window.fetch = (target, options) => {
    const url = new URL(target, location.href);
    const args = url.searchParams;
    if (['is.wikipedia.org', 'en.wikipedia.org'].includes(url.hostname)) {
      const match = Object.entries(demoCities).find(([, entry]) => entry.stop.name === args.get('titles'));
      const pages = match ? [{ns:0, pageid:Number(match[0].slice(1)), pageprops:{wikibase_item:match[0]}}] : [];
      return Promise.resolve(jsonResponse({query:{pages}}));
    }
    const entityId = url.pathname.match(/^\/wiki\/Special:EntityData\/(Q\d+)\.json$/)?.[1];
    if (url.hostname === 'www.wikidata.org' && (entityId || args.get('action') === 'wbgetentities')) {
      const entities = {};
      for (const id of (entityId || args.get('ids') || '').split('|')) {
        const location = demoCities[id];
        if (location) {
          const {name,latitude,longitude} = location.stop;
          entities[id] = {id,type:'item',labels:{is:{value:name}},
            claims:{P31:wikiClaim({id:"Q515"}),P17:wikiClaim({id:location.country}),
              P625:wikiClaim({latitude,longitude,globe:'http://www.wikidata.org/entity/Q2'})}};
        } else if (['Q38','Q35'].includes(id)) {
          entities[id] = {id,type:'item',claims:{P297:wikiClaim(id==='Q38'?'IT':'DK')}};
        }
      }
      return Promise.resolve(jsonResponse({entities}));
    }
    if (url.origin !== location.origin) return Promise.resolve(jsonResponse({search:[]}));
    return wikiFetch(target, options);
  };
  const points = document.getElementById('points');
  const panel = document.getElementById('panel');
  const updateMap = (rows, focus) => {
    points.value = rows.length
      ? (focus ? 'Valinn kortapunktur: ' : 'Kortapunktar: ') + rows.length + ' · ' + rows[0].name
      : 'Engir kortapunktar.';
  };
  window.NearbyDiscovery.mount({
    host:panel,
    button:document.getElementById('open'),
    context:() => ({owner:'device-fixture', tripId:'device-fixture', stopId:current==='windy'?'rome':'naples', stops}),
    request:async () => ({error:'Hermt svar fyrri staðaleitar.'}),
    ...(current==='windy' ? {requestSupplement:async()=>{
      const day=new Date().toISOString().slice(0,10);
      return jsonResponse({version:1,reviewedOn:day,feeds:{windy:'ok'},items:[{
        id:'rome-windy-test',provider:'windy',kind:'webcam',country:'IT',name:'Róm · Windy-próf',
        latitude:41.9028,longitude:12.4964,validUntil:day,
        source:'https://www.windy.com/webcams/1673269970',
        dayPlayer:'https://webcams.windy.com/webcams/public/embed/player/1673269970/day'
      }]});
    }} : {}),
    showArea:center=>{document.getElementById('points').textContent='Svæði: '+center.join(',')},
    showPoints:updateMap,
    clearPoints:() => updateMap([], false),
  });
  // Test that an action appears without navigating off the isolated page.
  panel.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (current === 'windy' || !link || link.origin === location.origin) return;
    event.preventDefault();
    points.value = 'Ytri aðgerð prófuð: ' + link.textContent.trim();
  });
  const routeOutput = document.getElementById('route-output');
  document.getElementById('walk-example').onclick = () => {
    routeOutput.value = 'Hermd reiknuð gönguleið frá A til B · 1,8 km.';
  };
  document.getElementById('bike-example').onclick = () => {
    routeOutput.value = 'Hermd reiknuð hjólaleið frá A til B · 2,2 km.';
  };
})();
