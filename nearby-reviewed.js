/* Reviewed public sources for the temporary Nearby Discovery panel. */
(function () {
  'use strict';

  const dataUrl = new URL('./nearby-reviewed.json?v=1', document.currentScript.src);
  const authorities = {
    FR: ['www.paris.fr'],
    FI: ['www.hel.fi', 'palvelukartta.hel.fi'],
  };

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

  function select(data, query, day) {
    if (data?.version !== 1 || !isDay(data.reviewedOn) || !Array.isArray(data.items)) {
      throw new Error('Invalid reviewed discovery data');
    }
    const {category, subtype, country, start, end} = query;
    const results = [];
    const seen = new Set();
    let expired = false;
    for (const row of data.items) {
      if (!row || (country && row.country !== country) ||
          !Object.hasOwn(authorities, row.country) ||
          typeof row.id !== 'string' || !/^[a-z0-9-]+$/.test(row.id) || seen.has(row.id) ||
          typeof row.name !== 'string' || !row.name.trim() ||
          !Number.isFinite(row.latitude) || Math.abs(row.latitude) > 90 ||
          !Number.isFinite(row.longitude) || Math.abs(row.longitude) > 180 ||
          !isDay(row.validUntil)) continue;
      const source = sourceUrl(row.source, authorities[row.country]);
      if (!source) continue;
      const isEvent = row.kind === 'event';
      const isMarket = row.kind === 'market';
      const isWalk = row.kind === 'walking';
      if (category === 'events') {
        if ((!isEvent && !isMarket) || (subtype !== 'all' && row.kind !== subtype)) continue;
      } else if (category !== 'outdoors' || !isWalk) {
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
        distance,
      });
    }
    results.sort((a, b) => a.distance - b.distance || a.id.localeCompare(b.id));
    return {results, expired};
  }

  async function search(query, signal) {
    const response = await fetch(dataUrl, {signal, credentials: 'omit', redirect: 'error'});
    if (!response.ok) throw new Error('Reviewed discovery data is unavailable');
    return select(await response.json(), query, today());
  }

  window.NearbyReviewed = {search, isDay, today};
})();
