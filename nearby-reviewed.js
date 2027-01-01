/* Reviewed public sources for the temporary Nearby Discovery panel. */
(function () {
  'use strict';

  const dataUrl = new URL('./nearby-reviewed.json?v=1', document.currentScript.src);
  const generatedUrl = new URL('./nearby-generated.json', document.currentScript.src);
  const localLiveUrl = new URL('./nearby-live', document.currentScript.src);
  const liveUrl = configuredLiveUrl(document.querySelector('meta[name="nearby-live-endpoint"]')?.content);
  let liveUnavailable = false;
  const supplementCache = new Map();
  let supplementCooldown = 0;
  let supplementUnavailable = 0;
  const cameraUrl = new URL('./nearby-cameras.json', document.currentScript.src);
  const authorities = {
    FR: ['www.paris.fr'],
    FI: ['www.hel.fi', 'palvelukartta.hel.fi'],
  };
  const outdoorKinds = ['walking', 'walking_trail', 'bicycle_trail', 'bicycle_rental', 'boat_rental', 'nature_reserve'];

  const detailKinds = {
    geoapify_food: ['restaurant', 'cafe', 'bar', 'pub', 'fast_food'],
    geoapify_practical: ['pharmacy', 'supermarket', 'atm', 'toilet'],
    vienna_water: ['drinking_water'],
  };

  function configuredLiveUrl(value) {
    if (!value) return localLiveUrl;
    try {
      const url = new URL(value);
      if (url.protocol === 'https:' && !url.port && !url.username && !url.password &&
          !url.search && !url.hash && url.pathname.endsWith('/nearby-live')) return url;
    } catch {}
    return localLiveUrl;
  }

  function isDay(value) {
    if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
    const date = new Date(value + 'T00:00:00Z');
    return Number.isFinite(date.valueOf()) && date.toISOString().slice(0, 10) === value;
  }

  // One published edition only. Never roll the dates forward or use validUntil.
  // https://kbhjulemarked.dk/ and https://www.cirkus-dk.dk/htm/dk/nyheder2026.htm (13 Nov)
  function marketRange(row) {
    if (row.start || row.end) return [row.start, row.end];
    if (row.provider === 'geoapify_markets' && row.country === 'DK' &&
        row.name === 'Højbro Plads Julemarked' && row.source === 'https://www.openstreetmap.org/node/8124949022')
      return ['2026-11-13', '2026-12-20'];
  }

  function marketStatus({range, marketDays = []}, start, end) {
    if (!isDay(start) || !isDay(end) || start > end) return 'unknown';
    if (range) {
      if (!Array.isArray(range) || range.length !== 2 || !range.every(isDay) || range[0] > range[1]) return 'unknown';
      if (range[0] > end || range[1] < start) return 'outside';
      if (range[0] > start) start = range[0];
      if (range[1] < end) end = range[1];
    }
    if (!Array.isArray(marketDays) || !marketDays.length) return range ? 'inside' : 'unknown';
    const weekday = new Date(start).getUTCDay() || 7;
    const span = (Date.parse(end) - Date.parse(start)) / 86400000;
    return marketDays.some(d => (d - weekday + 7) % 7 <= span) ? 'inside' : 'outside';
  }

  function today() {
    const date = new Date();
    return [date.getFullYear(), date.getMonth() + 1, date.getDate()]
      .map(value => String(value).padStart(2, '0')).join('-');
  }

  function sourceUrl(value, hosts) {
    try {
      const url = new URL(value);
      return url.protocol === 'https:' && !url.username && !url.password && !url.port &&
        hosts.includes(url.hostname) ? url.href : null;
    } catch {
      return null;
    }
  }

  const parisUrl = new URL('./nearby-paris.json?v=1', document.currentScript.src);
  function generatedSource(row) {
    if (row.provider === 'paris_markets' && row.kind === 'market' && row.country === 'FR' &&
        /^paris-market-\d+$/.test(row.id) &&
        row.source === 'https://opendata.paris.fr/explore/dataset/marches-decouverts/table/?refine.id_marche='+row.id.slice(13))
      return row.source;
    if (row.provider === 'odh_events' && row.country === 'IT' && row.kind === 'event' &&
        /^odh-[a-f0-9]{32}$/.test(row.id) && row.source === 'https://tourism.api.opendatahub.com/v1/Event/'+row.id.slice(4).toUpperCase()) return row.source;
    if (row.provider === 'openagenda' && row.kind === 'event' && typeof row.publisher === 'string' &&
        row.publisher.trim() && row.publisher.length <= 160) {
      return sourceUrl(row.source, ['openagenda.com', 'www.openagenda.com']);
    }
    if ((row.provider === 'wiki_trails' && ['walking_trail', 'bicycle_trail'].includes(row.kind)) ||
        (row.provider === 'wiki_sights' && row.kind === 'sight' && /^[A-Z]{2}$/.test(row.country) &&
         /^Q[1-9]\d{0,14}$/.test(row.wikidata))) {
      const source = sourceUrl(row.source, ['en.wikipedia.org']);
      if (!source) return null;
      const url = new URL(source);
      return url.pathname === '/' && /^\?curid=[1-9]\d*$/.test(url.search) ? source : null;
    }
    if (row.provider === 'vienna_water' && row.country === 'AT' && row.kind === 'practical') {
      const source = sourceUrl(row.source, ['data.wien.gv.at']);
      if (!source) return null;
      const url = new URL(source);
      const query = /^\?service=WFS&version=2\.0\.0&request=GetFeature&typeNames=ogdwien%3ATRINKBRUNNENOGD&outputFormat=application%2Fjson&srsName=EPSG%3A4326&CQL_FILTER=OBJECTID%3D[1-9][0-9]*$/;
      return url.pathname === '/daten/geo' && query.test(url.search) && !url.hash ? source : null;
    }
    if (row.provider === 'brest_trails' && row.country === 'FR' && row.kind === 'walking_trail') {
      const source = sourceUrl(row.source, ['geo.brest-metropole.fr']);
      if (!source) return null;
      const url = new URL(source);
      return url.pathname === '/arcgis/rest/services/public/GPB_PTL/MapServer/2011006/query' &&
        /^\?objectIds=[1-9][0-9]*&returnGeometry=false&f=pjson$/.test(url.search) && !url.hash ? source : null;
    }
    if (row.provider === 'swiss_trails' && row.country === 'CH') {
      const source = sourceUrl(row.source, ['api3.geo.admin.ch']);
      if (!source) return null;
      const url = new URL(source);
      const match = /^\/rest\/services\/api\/MapServer\/ch\.astra\.(wanderland|veloland)\/[1-9][0-9]{0,3}\.[0-9]{1,3}$/.exec(url.pathname);
      const kind = row.kind === 'walking_trail' ? 'wanderland' : row.kind === 'bicycle_trail' ? 'veloland' : null;
      return match?.[1] === kind && url.search === '?lang=de' && !url.hash ? source : null;
    }
    if (row.provider === 'toulouse_events' && row.kind === 'event' && row.country === 'FR') {
      const source = sourceUrl(row.source, ['data.toulouse-metropole.fr']);
      if (!source) return null;
      const url = new URL(source);
      return url.pathname === '/explore/dataset/agenda-des-manifestations-culturelles-so-toulouse/table/' &&
        /^\?refine\.identifiant=[A-Z0-9]{8,32}$/.test(url.search) && !url.hash ? source : null;
    }
    if (row.provider === 'brussels_markets' && row.kind === 'market' && row.country === 'BE') {
      const source = sourceUrl(row.source, ['marches.bruxelles.be', 'markten.brussel.be', 'opendata.brussels.be']);
      if (!source) return null;
      const url = new URL(source);
      if (url.hash) return null;
      if (url.hostname === 'opendata.brussels.be') {
        const keys = [...url.searchParams.keys()];
        return url.pathname === '/explore/dataset/marches-alimentaires-region-bruxelloise/table/' &&
          keys.length === 1 && keys[0] === 'refine.name_fr' && url.searchParams.get(keys[0]).length > 0 ? source : null;
      }
      return !url.search && (url.hostname === 'marches.bruxelles.be' ? /^\/marches\/[a-z0-9-]+\/?$/ :
        /^\/markten\/[a-z0-9-]+\/?$/).test(url.pathname) ? source : null;
    }
    if (row.kind === 'webcam') {
      if (row.provider === 'tfl' && row.country === 'GB' && /^https:\/\/api\.tfl\.gov\.uk\/Place\/JamCams_[0-9]{5}\.[0-9]{5}$/.test(row.source)) return row.source;
      if (row.provider === 'digitraffic' && /^https:\/\/tie\.digitraffic\.fi\/api\/weathercam\/v1\/stations\/C[0-9]{5}$/.test(row.source)) return row.source;
      const domains = {skyline:'www.skylinewebcams.com',feratel:'www.feratel.com',livecamcroatia:'www.livecamcroatia.com'};
      if (Object.hasOwn(domains,row.provider)) return sourceUrl(row.source,[domains[row.provider]]);
    }
    if (row.provider === 'windy' && row.kind === 'webcam') {
      return sourceUrl(row.source, ['www.windy.com', 'windy.com']);
    }
    if (row.provider === 'paris_events' && row.kind === 'event' && row.country === 'FR') {
      return sourceUrl(row.source, ['www.paris.fr']);
    }
    if (row.provider === 'helsinki_events' && row.kind === 'event' && row.country === 'FI') {
      return sourceUrl(row.source, ['tapahtumat.hel.fi']);
    }
    const osm = sourceUrl(row.source, ['www.openstreetmap.org']);
    const kinds = {
      geoapify_markets: ['market'],
      geoapify_rentals: ['bicycle_rental', 'boat_rental'],
      geoapify_bicycles: ['bicycle_rental'],
      geoapify_boats: ['boat_rental'],
      geoapify_nature: ['nature_reserve'],
      geoapify_sights: ['sight'],
      geoapify_food: ['food'],
      geoapify_practical: ['practical'],
    };
    if (row.provider === 'opentripmap' && row.kind === 'sight') {
      return sourceUrl(row.source, ['opentripmap.com']);
    }
    if (!osm || !Object.hasOwn(kinds, row.provider) || !kinds[row.provider].includes(row.kind) ||
        !/^\/(node|way|relation)\/[1-9][0-9]*$/.test(new URL(osm).pathname)) return null;
    return osm;
  }

  function select(data, query, day, generated = false) {
    if (data?.version !== 1 || !isDay(data.reviewedOn) || !Array.isArray(data.items)) {
      throw new Error('Invalid reviewed discovery data');
    }
    const {category, subtype, country, start, end} = query;
    if (category === 'events' && (!isDay(start) || !isDay(end) || start > end)) {
      throw new Error('Invalid event dates');
    }
    const results = [];
    const seen = new Set();
    let expired = false;
    for (const row of data.items) {
      const countryOptional = generated && ['windy', 'opentripmap', 'wiki_trails'].includes(row?.provider);
      if (!row || (country && row.country !== country && !(countryOptional && row.country === '')) ||
          typeof row.country !== 'string' || (!/^[A-Z]{2}$/.test(row.country) && !countryOptional) ||
          typeof row.id !== 'string' || !/^[a-z0-9-]+$/.test(row.id) || seen.has(row.id) ||
          typeof row.name !== 'string' || !row.name.trim() ||
          !Number.isFinite(row.latitude) || Math.abs(row.latitude) > 90 ||
          !Number.isFinite(row.longitude) || Math.abs(row.longitude) > 180 ||
          !isDay(row.validUntil)) continue;
      const source = generated ? generatedSource(row) : sourceUrl(row.source, authorities[row.country] || []);
      if (!source) continue;
      const isEvent = row.kind === 'event';
      const isMarket = row.kind === 'market';
      if (category === 'events') {
        if ((!isEvent && !isMarket) || (subtype !== 'all' && row.kind !== subtype)) continue;
      } else if (category === 'outdoors' ? !outdoorKinds.includes(row.kind)
        : row.kind !== ({webcams:'webcam', sights:'sight', food:'food', practical:'practical'})[category]) {
        continue;
      }
      if (category === 'practical' && subtype === 'water' &&
          (row.provider !== 'vienna_water' || row.detailKind !== 'drinking_water')) continue;
      const distance = query.distanceTo([row.longitude, row.latitude]);
      if (!Number.isFinite(distance) || distance > query.radiusKm * 1000) continue;
      if (day < data.reviewedOn || day > row.validUntil) {
        expired = true;
        continue;
      }
      let dates;
      let range;
      if (isEvent) {
        if (!Array.isArray(row.dates)) continue;
        dates = [...new Set(row.dates.filter(date => isDay(date) && date >= start && date <= end))].sort();
        if (!dates.length) continue;
      }
      if (isMarket) {
        range = marketRange(row);
        if (range && (!range.every(isDay) || range[0] > range[1])) range = undefined;
      }
      const tickets = isEvent ? sourceUrl(row.tickets, ['www.billetterie-parismusees.paris.fr']) : null;
      const marketDays = (!generated || ['brussels_markets','paris_markets'].includes(row.provider)) && isMarket && Array.isArray(row.marketDays) &&
        row.marketDays.every(day => Number.isInteger(day) && day >= 1 && day <= 7)
        ? [...new Set(row.marketDays)].sort() : [];
      const outsideSchedule = isMarket && marketStatus({range, marketDays}, start, end) === 'outside';
      seen.add(row.id);
      results.push({
        id: 'reviewed-' + row.id, name: row.name.trim(), address: row.address,
        latitude: row.latitude, longitude: row.longitude, kind: row.kind, country: row.country, source, tickets,
        ...(isEvent && [villageFR,villageEN].includes(source) ? {editionDays:row.dates} : {}),
        ...(row.provider==='odh_events'&&row.times?{times:Object.fromEntries(dates.map(day=>[day,
          Array.isArray(row.times[day])?row.times[day].filter(t=>/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(t)):[]]))}:{}),
        dates, range, marketDays, outsideSchedule, lengthKm: Number.isFinite(row.lengthKm) && row.lengthKm > 0 ? row.lengthKm : null,
        distance, provider: generated ? row.provider : null, stale: row.stale === true,
        still: row.provider === 'digitraffic' && /^https:\/\/weathercam\.digitraffic\.fi\/C[0-9]{7}\.jpg$/.test(row.still) ? row.still :
          row.provider === 'tfl' && row.still === 'https://s3-eu-west-1.amazonaws.com/jamcams.tfl.gov.uk/'+source.split('_').pop()+'.jpg' ? row.still : null,
        listsLive: row.listsLive === true,
        ...(row.provider === 'windy' ? {
          view: ['Gamli bær','Kennileiti','Vatn / höfn','Náttúra','Borgaryfirlit'].includes(row.view) ? row.view : 'Önnur sýn',
          hasStill: row.hasStill === true,
          dayPlayer: row.dayPlayer === source ? source : sourceUrl(row.dayPlayer,['player.windy.com','embed.windy.com','webcams.windy.com']),
          livePlayer: row.livePlayer === source ? source : sourceUrl(row.livePlayer,['player.windy.com','embed.windy.com','webcams.windy.com']),
        } : {}),
        detailKind: generated && Object.hasOwn(detailKinds, row.provider) &&
          detailKinds[row.provider].includes(row.detailKind) ? row.detailKind : null,
        publisher: row.provider === 'openagenda' ? row.publisher : null,
        ...(generated && row.provider === 'paris_markets' ? {marketClass:row.marketClass, schedule:row.schedule} : {}),
        ...(generated && isMarket && row.provider === 'geoapify_markets' ? {
          marketClass: row.marketClass,
          marketHours: row.marketHours,
          marketNote: row.marketNote,
        } : {}),
        offerings: generated && (isEvent || isMarket) && Array.isArray(row.offerings)
          ? row.offerings.filter(code => typeof code === 'string' && /^[a-z]{2,16}$/.test(code)).slice(0,6) : [],
        wikidata: generated && typeof row.wikidata === 'string' && /^Q[1-9][0-9]{0,14}$/.test(row.wikidata)
          ? row.wikidata : null,
      });
    }
    results.sort((a, b) => a.distance - b.distance || a.id.localeCompare(b.id));
    return {results, expired};
  }

  async function load(url, signal) {
    const response = await fetch(url, {signal, credentials: 'omit', redirect: 'error', cache: 'no-cache'});
    if (!response.ok) throw new Error('Reviewed discovery data is unavailable');
    return response.json();
  }

  const feedAvailableOrInactive = status => ['ok', 'empty', 'free_key_unconfirmed'].includes(status);

  async function queryLive(query, signal) {
    const useEdge = typeof query.requestSupplement === 'function';
    if (!query.center || (!useEdge && liveUnavailable)) return null;
    const [lon, lat] = query.center;
    const country = /^[A-Z]{2}$/.test(query.country) ? query.country : '';
    const body = {trip_id:query.supplementTrip, category:query.category, subtype:query.subtype,
      center:[Number(lon.toFixed(2)), Number(lat.toFixed(2))], radius_km:query.radiusKm, country,
      ...(query.category === 'events' ? {start:query.start, end:query.end} : {})};
    const key = useEdge ? JSON.stringify([query.supplementOwner, body]) : null;
    const cached = supplementCache.get(key);
    if (cached?.until > Date.now()) return cached.value;
    const edgeStatus = status => ({version:1,reviewedOn:new Date().toISOString().slice(0,10),items:[],feeds:{edge:status}});
    if (useEdge && supplementCooldown > Date.now()) return edgeStatus('http_429');
    if (useEdge && supplementUnavailable > Date.now()) return edgeStatus('network_error');
    const url = new URL(liveUrl);
    url.search = new URLSearchParams({
      category:query.category, lat:lat.toFixed(2), lon:lon.toFixed(2), radius:String(query.radiusKm),
      country,
    });
    const controller = new AbortController();
    const cancel = () => controller.abort();
    if (signal?.aborted) cancel();
    signal?.addEventListener('abort', cancel, {once:true});
    const timeout = setTimeout(cancel, useEdge ? 18000 : 8000);
    try {
      const response = useEdge ? await query.requestSupplement(body, controller.signal) :
        await fetch(url, {signal:controller.signal, credentials:'omit', redirect:'error',
          cache:'no-store', referrerPolicy:'no-referrer'});
      if (useEdge && response.status === 429) {
        supplementCooldown = Date.now() + 60000;
        return edgeStatus('http_429');
      }
      if (response.status === 404) {
        if (useEdge) {
          supplementUnavailable = Date.now() + 60000;
          return edgeStatus('network_error');
        }
        liveUnavailable = true;
        return null;
      }
      if (response.status!==200) throw new Error('Live discovery is unavailable');
      const value = await response.json();
      if (useEdge && value?.version === 1 && isDay(value.reviewedOn) && Array.isArray(value.items) &&
          value.feeds && Object.values(value.feeds).every(feedAvailableOrInactive)) {
        if (supplementCache.size >= 24) supplementCache.delete(supplementCache.keys().next().value);
        supplementCache.set(key, {category:query.category,value, until:Date.now() + 60000});
      }
      return value;
    } finally {
      clearTimeout(timeout);
      signal?.removeEventListener('abort', cancel);
    }
  }

  // Reviewed pairs only: complex/building at Esquilino and two stretches of
  // Tuscolano I on Via Orvieto. Never join distinct OSM objects on name alone.
  // MagicBelt is tagged as a seller, not a separate market. The Los Cristianos
  // pair has the same operator, survey date and hours. Never join Fañabé to it.
  const reviewedPairs = new Map([
    ['ES/node/11032795817',['magic-lc','MagicBelt',28.04791,-16.71114]],
    ['ES/node/11032773447',['magic-lc','MagicBelt',28.04737,-16.71063]],
    ['IT/way/97833535', ['esquilino','Nuovo Mercato Esquilino',41.89575,12.50620]],
    ['IT/way/97833537', ['esquilino','Mercato Esquilino',41.89544,12.50674]],
    ['IT/way/124873519',['orvieto','Mercato di Via Orvieto',41.88576,12.51730]],
    ['IT/way/124873522',['orvieto','Mercato di Via Orvieto',41.88466,12.51721]],
  ]);
  function reviewedMarket(row) {
    if (row.provider !== 'geoapify_markets' || row.range) return;
    const id = /^https:\/\/www\.openstreetmap\.org\/((?:node|way)\/\d+)$/.exec(row.source)?.[1];
    const match = reviewedPairs.get(row.country+'/'+id);
    if (match && row.name === match[1] && Math.abs(row.latitude-match[2]) < 0.0004 &&
        Math.abs(row.longitude-match[3]) < 0.0004) return match[0];
  }

  // Reviewed source pairs only. Paris 127485 links to 128772 as "Read in english".
  // Both published the same 31 slots. Never infer identity from a translated title.
  const flowersOSM = 'https://www.openstreetmap.org/way/152843972';
  const flowersCity = 'https://opendata.paris.fr/explore/dataset/marches-decouverts/table/?refine.id_marche=73';
  const villageFR = 'https://www.paris.fr/evenements/venez-visiter-le-village-de-noel-sur-le-parvis-de-l-hotel-de-ville-127485';
  const villageEN = 'https://www.paris.fr/evenements/come-visit-the-christmas-village-on-the-plaza-in-front-of-city-hall-128772';
  const parisSources = new Set([flowersOSM, flowersCity, villageFR, villageEN]);
  function parisKey(p, savedKey) {
    if (p.country !== 'FR' || p.subject || p.range || !parisSources.has(p.source)) return;
    const near = (lat,lon) => Number.isFinite(p.latitude) && Number.isFinite(p.longitude) &&
      Math.abs(p.latitude-lat)<0.00001 && Math.abs(p.longitude-lon)<0.00001;
    if (p.kind === 'market') {
      if (p.wikidata && p.wikidata !== 'Q3289836') return;
      if (p.source === flowersOSM && p.provider === 'geoapify_markets' && near(48.8554293,2.3476533) &&
          p.name === 'Marché aux fleurs Reine-Elizabeth-II') return 'flowers-73';
      if (p.source === flowersCity && p.provider === 'paris_markets' && near(48.8554794,2.3476583) &&
          p.name === 'Marché Aux Fleurs Reine Élizabeth II') return 'flowers-73';
      return;
    }
    if (p.kind !== 'event' || p.provider !== 'paris_events' || ![villageFR,villageEN].includes(p.source) ||
        !near(48.856687,2.351572)) return;
    let dates = p.dates;
    if (savedKey) {
      try {
        const [source,name,days] = JSON.parse(savedKey);
        if (source !== p.source || name !== p.name) return;
        dates = days;
      } catch { return; }
    }
    const valid = d => isDay(d) && d >= '2026-12-04' && d <= '2027-01-03';
    if (!Array.isArray(dates) || !dates.length || !dates.every(valid)) return;
    const edition = p.editionDays || dates;
    if (!Array.isArray(edition) || !edition.length || !edition.every(valid)) return;
    return 'village-127485/'+[...dates].sort().join(',')+'/'+[...edition].sort().join(',');
  }

  function combineParis(a,b) {
    const primary = [flowersOSM,villageFR].includes(a.source) ? a : b;
    const other = primary === a ? b : a;
    return {...primary, alternateSource:other.source,
      wikidata:primary.wikidata || other.wikidata, still:primary.still || other.still,
      address:primary.address || other.address, tickets:primary.tickets || other.tickets,
      offerings:[...new Set([primary.offerings,other.offerings].filter(Array.isArray).flat())],
      description:[...new Set([primary.description,other.description].filter(Boolean))].join(' · '),
      ...(primary.kind === 'market' ? {citySchedule:other.schedule || other.description || primary.citySchedule,
        marketDays:other.marketDays, outsideSchedule:other.outsideSchedule} : {})};
  }

  function sameListing(first, second) {
    if (parisSources.has(first.source) || parisSources.has(second.source)) {
      return first.source === second.source && first.latitude === second.latitude &&
        first.longitude === second.longitude && first.kind === second.kind &&
        JSON.stringify(first.range) === JSON.stringify(second.range) &&
        JSON.stringify(first.dates) === JSON.stringify(second.dates);
    }
    if (first.kind !== second.kind) return false;
    if (first.dates || second.dates) {
      return first.source === second.source && first.name === second.name &&
        first.latitude === second.latitude && first.longitude === second.longitude;
    }
    // A publisher can reuse a market page for several seasons.
    if (first.kind === 'market' && first.range && second.range &&
        (first.range[0] !== second.range[0] || first.range[1] !== second.range[1])) return false;
    if (first.source === second.source) return true;
    if (first.kind === 'market' && first.provider === 'geoapify_markets' && second.provider === first.provider) {
      const group = reviewedMarket(first);
      return group && group === reviewedMarket(second) &&
        (!first.wikidata || !second.wikidata || first.wikidata === second.wikidata) &&
        JSON.stringify(first.marketHours) === JSON.stringify(second.marketHours);
    }
    if (first.kind === 'market' && Boolean(first.range) !== Boolean(second.range)) {
      return first.name === second.name && first.latitude === second.latitude && first.longitude === second.longitude;
    }
    if (!['market', 'sight', 'food', 'practical'].includes(first.kind) || first.range || second.range) return false;
    const name = row => row.name.normalize('NFC').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
    const tolerance = first.kind === 'market' ? 0.001 : 0.0005;
    return name(first) === name(second) && Math.abs(first.latitude - second.latitude) < tolerance &&
      Math.abs(first.longitude - second.longitude) < tolerance;
  }

  const regionalBase=new URL('.',document.currentScript.src);
  const editions=new Map(),lastGood=new Map();
  // A confirmed city reply supersedes the local edition only for this search.
  const municipalChecks=new Map();
  function checkedEdition(file,data){
    const [provider,country,days,w,s,e,n]={
      paris:['paris_events','FR',2,1.9,48.5,2.8,49.2],helsinki:['helsinki_events','FI',1,24.5,59.9,25.4,60.5],
      hub:['odh_events','IT',1,10.3,46.2,12.6,47.2],bretagne:['openagenda','FR',1,-5.7,46.8,-0.8,49.1]
    }[file];
    const day=data?.reviewedOn, ids=new Set(),links=new Set();
    if(data?.version!==1||!isDay(day)||day>today()||!Array.isArray(data.items)||
       data.partial||data.complete===false||data.error||
       (data.count!==undefined&&data.count!==data.items.length)||
       (!data.items.length&&(data.complete!==true||data.count!==0))||
       day<lastGood.get(file)?.reviewedOn)throw Error('Invalid calendar edition');
    const previous=lastGood.get(file);
    if(data.items.length&&previous&&data.items.length*2<previous.items.filter(r=>r.dates.some(d=>d>=day)).length)
      throw Error('Incomplete calendar coverage');
    for(const row of data.items){
      if(row?.kind!=='event'||row.country!==country||row.provider!==provider||
         typeof row.name!=='string'||!row.name.trim()||!isDay(row.validUntil)||
         Date.parse(row.validUntil)-Date.parse(day)!==days*86400000||
         !Array.isArray(row.dates)||!row.dates.length||
         row.dates.some(d=>!isDay(d)||d<day||Date.parse(d)-Date.parse(day)>30*86400000)||
         !Number.isFinite(row.latitude)||!Number.isFinite(row.longitude)||
         row.latitude<=s||row.latitude>=n||row.longitude<=w||row.longitude>=e||
         row.cancelled||row.canceled||row.stale||
         (row.times!==undefined&&(!row.times||typeof row.times!=='object'||Array.isArray(row.times)||
          Object.entries(row.times).some(([d,t])=>!row.dates.includes(d)||!Array.isArray(t)||
           t.some(v=>typeof v!=='string'||!/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(v)))))||
         !/^[a-z0-9-]+$/.test(row.id||'')||ids.has(row.id)||links.has(row.source)||!generatedSource(row)||
         (file==='bretagne'&&row.source!=='https://openagenda.com/agendas/5038375/events/'+row.id.slice(11))||
         (file==='helsinki'&&row.source!=='https://tapahtumat.hel.fi/fi/tapahtumat/'+row.id.replace('-',':'))||
         (file==='paris'&&!/^https:\/\/www\.paris\.fr\/evenements\/[a-z0-9-]+$/.test(row.source)))
        throw Error('Invalid calendar record');
      ids.add(row.id);links.add(row.source);
    }
    return {...data,expiry:Date.parse(day)+days*86400000};
  }
  function regional(query) {
    if(query.category!=='events'||query.subtype==='market'||!query.center)return null;
    const [x,y]=query.center;
    const file=query.country==='FR'&&x>1.9&&x<2.8&&y>48.5&&y<49.2?'paris':
      query.country==='FI'&&x>24.5&&x<25.4&&y>59.9&&y<60.5?'helsinki':
      query.country==='FR'&&x>-5.7&&x<-0.8&&y>46.8&&y<49.1?'bretagne':
      query.country==='IT'&&x>10&&x<12.9&&y>46&&y<47.4?'hub':null;
    if(!file)return null;
    const now=Date.now();
    if(!(editions.get(file)?.until>now)){
      const url=new URL('nearby-'+file+'-events.json?v=20270101.2',regionalBase);
      const entry={until:now+3600000};
      entry.job=fetch(url,{signal:AbortSignal.timeout(8000),credentials:'omit',redirect:'error',cache:'no-cache'}).then(async response=>{
        if(!response.ok)throw Error('Calendar service unavailable');
        let data;
        try{
          if(response.status!==200)throw Error('Incomplete HTTP response');
          data=checkedEdition(file,await response.json());
        }catch{
          // A successful but incomplete document is not a service outage or a cancellation.
          entry.until=Date.now()+60000;
          return {invalid:true};
        }
        if(editions.get(file)===entry)lastGood.set(file,data);
        return {data};
      }).catch(error=>{
        entry.until=Date.now()+60000;
        const data=lastGood.get(file);
        if(!data)throw error;
        return {data,failed:true};
      });
      editions.set(file,entry);
    }
    return editions.get(file).job.then(({data,failed,invalid})=>{
      if(invalid)return {results:[],partial:true,retryable:true,invalid:true};
      // Always recheck today's date, including cache hits after midnight.
      const result=select(data,query,today(),true);
      result.expired=Date.parse(today())>data.expiry;
      result.calendarAvailable=!failed&&!result.expired;
      result.editionDay=data.reviewedOn;
      const expiry=new Map(data.items.map(row=>[row.source,row.validUntil]));
      for(const row of result.results)row.calendarUntil=expiry.get(row.source);
      if(failed){
        result.partial=true;
        result.retryable=true;
        for(const row of result.results)row.stale=true;
      }
      return result;
    });
  }

  async function search(query, signal) {
    const day = today();
    const hasSnapshots = ['events', 'outdoors'].includes(query.category);
    const jobs = [];
    const calendar=regional(query);
    if(calendar)jobs.push(calendar);
    if (query.category === 'webcams') jobs.push(load(cameraUrl, signal).then(data => select(data, query, day, true)));
    if (query.category === 'events' && ['all','market'].includes(query.subtype) &&
        (!query.country || query.country === 'FR') && query.center &&
        query.distanceTo([2.3522,48.8566]) <= 13000 + query.radiusKm*1000) {
      jobs.push(load(parisUrl, signal).then(data => select(data, query, day, true)));
    }
    if (hasSnapshots) jobs.push(load(dataUrl, signal).then(data => select(data, query, day)));
    jobs.push((async () => {
      const live = await queryLive(query, signal);
      if (!live) return null;
      const statuses = Object.values(live.feeds || {});
      const partial = statuses.some(status => !feedAvailableOrInactive(status));
      const quotaLimited = statuses.some(status => ['http_429', 'cooldown', 'budget'].includes(status));
      const retryable = statuses.some(status => ['pending', 'network_error', 'invalid_response', 'invalid_items'].includes(status) ||
        /^http_5\d\d$/.test(status));
      const utcDay = new Date().toISOString().slice(0, 10);
      const municipal=query.country==='FI'?'helsinki_events':'paris_events';
      const state=live.feeds?.[municipal];
      const rows=live.items.filter(row=>row?.provider===municipal);
      const confirmed=live.version===1&&live.reviewedOn===utcDay&&!live.partial&&!live.error&&live.complete!==false&&
        (state==='empty'&&!rows.length||state==='ok'&&rows.length>0&&rows.every(row=>
         row.kind==='event'&&row.country===query.country&&!row.cancelled&&!row.canceled&&
         Number.isFinite(row.latitude)&&Number.isFinite(row.longitude)&&row.name?.trim()&&generatedSource(row)&&isDay(row.validUntil)&&row.validUntil>=utcDay&&
         Array.isArray(row.dates)&&row.dates.length&&row.dates.every(isDay)&&!row.stale));
      if(calendar&&!confirmed&&(rows.length||['ok','empty'].includes(state)))
        return {results:[],partial:true,retryable:true};
      return {...select(live, query, utcDay, true), unavailable:query.category==='webcams' && Object.values(live.feeds || {}).every(status => status==='free_key_unconfirmed'), partial, quotaLimited, retryable,
        liveMunicipal: confirmed,
        calendarAvailable: confirmed || live.calendarAvailable === true};
    })());
    if (hasSnapshots) jobs.push(load(generatedUrl, signal).then(data => select(data, query, day, true)));
    const catalogs = await Promise.allSettled(jobs);
    if (signal?.aborted) throw signal.reason;
    const available = catalogs.flatMap(result => result.status === 'fulfilled' && result.value ? [result.value] : []);
    if (!available.length && catalogs.every(result => result.status === 'fulfilled')) {
      return {results:[], unavailable:true};
    }
    if (!available.length) throw new Error('Discovery catalogues are unavailable');
    // A working live calendar supersedes yesterday's fallback, including cancellations.
    const results = [];
    const municipalKey=calendar&&JSON.stringify([query.country,query.center,query.radiusKm,query.subtype,query.start,query.end]);
    if(municipalKey&&available.some(c=>c.liveMunicipal)){
      if(municipalChecks.size>=64)municipalChecks.delete(municipalChecks.keys().next().value);
      municipalChecks.set(municipalKey,day);
    }
    for (const catalog of available) {
      if(calendar&&catalog===catalogs[0].value&&
         ['helsinki_events','paris_events'].includes(catalog.results[0]?.provider)&&
         municipalChecks.get(municipalKey)>=catalog.editionDay)continue;
      for (const row of catalog.results) {
        const pair = parisKey(row);
        const match = !pair ? -1 : results.findIndex(existing => existing.source !== row.source &&
          !existing.alternateSource && parisKey(existing) === pair);
        if (match >= 0) {
          results[match] = combineParis(results[match],row);
          continue;
        }
        if (pair && results.some(p => p.alternateSource === row.source && parisKey(p) === pair)) continue;
        const duplicate = results.findIndex(existing => sameListing(existing, row));
        if (duplicate === -1) results.push(row);
        else if (row.kind === 'market' && reviewedMarket(row) && reviewedMarket(results[duplicate]) &&
          row.source !== results[duplicate].source) {
          const old = results[duplicate];
          const preferred = reviewedMarket(row) === 'esquilino'
            ? row.name === 'Nuovo Mercato Esquilino' : row.distance < old.distance;
          if (old.stale !== row.stale ? old.stale : preferred) results[duplicate] = row;
        }
        else if (row.kind === 'market' && row.source === results[duplicate].source &&
          row.stale === results[duplicate].stale && Boolean(row.range) === Boolean(results[duplicate].range) &&
          row.marketDays.length && results[duplicate].marketDays.length) {
          const existing = results[duplicate];
          existing.marketDays = [...new Set([...existing.marketDays, ...row.marketDays])].sort();
          existing.outsideSchedule &&= row.outsideSchedule;
        }
        else if (row.dates && results[duplicate].stale === row.stale) {
          const existing = results[duplicate];
          existing.dates = [...new Set([...existing.dates, ...row.dates])].sort();
          existing.tickets ||= row.tickets;
        }
        else if (!row.stale && (results[duplicate].stale ||
          (row.kind === 'market' && (row.range || row.marketDays.length) &&
            !results[duplicate].range && !results[duplicate].marketDays.length))) {
          results[duplicate] = row;
        }
      }
    }
    // Filter after merging so an undated place cannot reintroduce an excluded market.
    for (let i = results.length - 1; i >= 0; i--) {
      if (results[i].outsideSchedule) results.splice(i, 1);
    }
    const categoryRank = row => Number(query.category === 'webcams' && row.view === 'Önnur sýn');
    results.sort((a, b) => (categoryRank(a)-categoryRank(b)) || a.distance - b.distance || a.id.localeCompare(b.id));
    const missing = catalogs.some(result => result.status === 'rejected');
    return {results, unavailable:!results.length && available.every(catalog=>catalog.unavailable), expired: available.some(catalog => catalog.expired),
      calendarAvailable: available.some(catalog => catalog.calendarAvailable) ||
        results.some(row => row.kind === 'event'),
      partial: missing || available.some(catalog => catalog.partial),
      quotaLimited: available.some(catalog => catalog.quotaLimited),
      retryable: missing || available.some(catalog => catalog.retryable)};
  }

  function refreshEditions(){
    editions.clear();
    for(const [key,entry] of supplementCache)if(entry.category==='events')supplementCache.delete(key);
  }
  window.NearbyReviewed = {refreshEditions,regional,search, isDay, today, marketStatus, marketRange, parisKey, combineParis};
})();
