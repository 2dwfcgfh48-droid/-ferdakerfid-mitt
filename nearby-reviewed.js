/* Reviewed public sources for the temporary Nearby Discovery panel. */
(function () {
  'use strict';

  const dataUrl = new URL('./nearby-reviewed.json?v=1', document.currentScript.src);
  const generatedUrl = new URL('./nearby-generated.json', document.currentScript.src);
  const authorities = {
    FR: ['www.paris.fr'],
    FI: ['www.hel.fi', 'palvelukartta.hel.fi'],
  };
  const outdoorKinds = ['walking', 'bicycle_rental', 'boat_rental', 'nature_reserve'];

  function isDay(value) {
    if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
    const date = new Date(value + 'T00:00:00Z');
    return Number.isFinite(date.valueOf()) && date.toISOString().slice(0, 10) === value;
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

  function generatedSource(row) {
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
    };
    if (!osm || !Object.hasOwn(kinds, row.provider) || !kinds[row.provider].includes(row.kind) ||
        !/^\/(node|way|relation)\/[1-9][0-9]*$/.test(new URL(osm).pathname)) return null;
    return osm;
  }

  function select(data, query, day, generated = false) {
    if (data?.version !== 1 || !isDay(data.reviewedOn) || !Array.isArray(data.items)) {
      throw new Error('Invalid reviewed discovery data');
    }
    const {category, subtype, country, start, end} = query;
    const results = [];
    const seen = new Set();
    let expired = false;
    for (const row of data.items) {
      if (!row || (country && row.country !== country) ||
          typeof row.country !== 'string' || !/^[A-Z]{2}$/.test(row.country) ||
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
      } else if (category !== 'outdoors' || !outdoorKinds.includes(row.kind)) {
        continue;
      }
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
      if (isMarket && (row.start || row.end)) {
        if (!isDay(row.start) || !isDay(row.end) || row.start > row.end ||
            row.start > end || row.end < start) continue;
        range = [row.start, row.end];
      }
      const tickets = isEvent ? sourceUrl(row.tickets, ['www.billetterie-parismusees.paris.fr']) : null;
      seen.add(row.id);
      results.push({
        id: 'reviewed-' + row.id, name: row.name.trim(), address: row.address,
        latitude: row.latitude, longitude: row.longitude, kind: row.kind, source, tickets,
        dates, range, lengthKm: Number.isFinite(row.lengthKm) && row.lengthKm > 0 ? row.lengthKm : null,
        distance, provider: generated ? row.provider : null,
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

  function sameListing(first, second) {
    if (first.kind !== second.kind) return false;
    if (first.dates || second.dates) {
      return first.source === second.source && second.dates?.every(day => first.dates?.includes(day));
    }
    if (first.source === second.source) return true;
    if (first.kind !== 'market' || first.range || second.range) return false;
    const name = row => row.name.normalize('NFC').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
    return name(first) === name(second) && Math.abs(first.latitude - second.latitude) < 0.001 &&
      Math.abs(first.longitude - second.longitude) < 0.001;
  }

  async function search(query, signal) {
    const day = today();
    const catalogs = await Promise.allSettled([dataUrl, generatedUrl].map(async (url, index) =>
      select(await load(url, signal), query, day, index === 1)));
    if (signal?.aborted) throw signal.reason;
    const available = catalogs.filter(result => result.status === 'fulfilled').map(result => result.value);
    if (!available.length) throw new Error('Discovery catalogues are unavailable');
    const results = [];
    for (const catalog of available) {
      for (const row of catalog.results) {
        if (!results.some(existing => sameListing(existing, row))) results.push(row);
      }
    }
    results.sort((a, b) => a.distance - b.distance || a.id.localeCompare(b.id));
    return {results, expired: available.some(catalog => catalog.expired), partial: available.length < catalogs.length};
  }

  window.NearbyReviewed = {search, isDay, today};
})();
