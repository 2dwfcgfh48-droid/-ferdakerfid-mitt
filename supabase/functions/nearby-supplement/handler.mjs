import {
  day,
  daysAfter,
  endpoint,
  group,
  isDay,
  normalize,
  sources,
} from "./providers.mjs";

const appOrigin = "https://2dwfcgfh48-droid.github.io";
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const successful = (status) => status === "ok" || status === "empty";

async function boundedJson(message, max) {
  const reader = message.body?.getReader();
  if (!reader) throw new Error("Missing JSON body");
  const decoder = new TextDecoder("utf-8", { fatal: true });
  let size = 0, value = "";
  try {
    if (Number(message.headers.get("content-length")) > max) {
      throw new Error("Response too large");
    }
    for (;;) {
      const { done, value: chunk } = await reader.read();
      if (done) break;
      size += chunk.byteLength;
      if (size > max) throw new Error("Response too large");
      value += decoder.decode(chunk, { stream: true });
    }
    return JSON.parse(value + decoder.decode());
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}

function query(body, now) {
  const {
    trip_id,
    category,
    subtype,
    radius_km,
    center,
    country = "",
    start,
    end,
  } = body || {};
  if (
    typeof trip_id !== "string" || !uuid.test(trip_id) ||
    !["events", "outdoors", "webcams"].includes(category) ||
    !["all", ...(category === "events" ? ["event", "market"] : [])].includes(
      subtype,
    ) ||
    !Number.isInteger(radius_km) || radius_km < 1 || radius_km > 20 ||
    typeof country !== "string" || !/^(?:[A-Z]{2})?$/.test(country) ||
    !Array.isArray(center) || center.length !== 2 ||
    !center.every(Number.isFinite)
  ) return null;
  const [lon, lat] = center;
  if (Math.abs(lon) > 180 || Math.abs(lat) > 90 || (lon === 0 && lat === 0)) {
    return null;
  }
  if (category === "events" && (!isDay(start) || !isDay(end) || start > end)) {
    return null;
  }
  const today = day(now);
  const horizon = daysAfter(today, 30);
  return {
    trip_id,
    category,
    subtype,
    country,
    today,
    first: start > today ? start : today,
    last: end < horizon ? end : horizon,
    lat: Number(lat.toFixed(2)),
    lon: Number(lon.toFixed(2)),
    radius: Math.ceil(radius_km / 5) * 5000 + 1000,
  };
}

function retrySeconds(response, now) {
  const value = response.headers.get("retry-after");
  if (!value) return 120;
  const seconds = /^\d+$/.test(value)
    ? Number(value)
    : (Date.parse(value) - now) / 1000;
  return Number.isFinite(seconds)
    ? Math.round(Math.max(60, Math.min(seconds, 3600)))
    : 120;
}

export function createHandler({ env, fetcher = fetch, now = Date.now }) {
  const origin = env("NEARBY_APP_ORIGIN") || appOrigin;
  const base = env("SUPABASE_URL");
  const anon = env("SUPABASE_ANON_KEY");
  const service = env("SUPABASE_SERVICE_ROLE_KEY");
  const windyKey = env("NEARBY_WINDY_FREE_CONFIRMED") === "1" ? env("WINDY_API_KEY") : "";
  const geoKey = env("NEARBY_GEOAPIFY_FREE_CONFIRMED") === "1"
    ? env("GEOAPIFY_API_KEY")
    : "";
  const headers = {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers":
      "authorization, apikey, content-type, x-client-info",
    "Cache-Control": "no-store",
    "Content-Type": "application/json; charset=utf-8",
    Vary: "Origin",
  };
  const json = (value, status = 200) =>
    Response.json(value, { status, headers });

  async function db(path, headers, options = {}) {
    return await fetcher(base + path, {
      ...options,
      headers,
      redirect: "error",
      signal: AbortSignal.timeout(2900),
    });
  }

  async function rpc(action, args) {
    const result = await db("/rest/v1/rpc/nearby_supplement_" + action, {
      apikey: service,
      Authorization: "Bearer " + service,
      "Content-Type": "application/json",
    }, { method: "POST", body: JSON.stringify(args) });
    if (!result.ok) {
      await result.body?.cancel();
      throw new Error("Cache unavailable");
    }
    if (action === "claim") return await boundedJson(result, 200000);
    await result.body?.cancel();
  }

  async function lookup(provider, q) {
    const p_group = group(provider);
    // Limit this activation to the market feed. Other Geoapify feeds stay off.
    if ((p_group === "geoapify" && (provider !== "geoapify_markets" || !geoKey)) || (provider === "windy" && !windyKey)) {
      return { status: "free_key_unconfirmed", items: [] };
    }
    const isEvent = provider.endsWith("_events");
    const p_key = JSON.stringify([
      provider,
      q.today,
      q.country,
      q.lat,
      q.lon,
      q.radius,
      ...(isEvent ? [q.first, q.last] : []),
    ]);
    const args = { p_key, p_group, p_owner: crypto.randomUUID() };
    let claim;
    try {
      claim = await rpc("claim", args);
    } catch {
      return { status: "network_error", items: [] };
    }
    // Never return diagnostics, including on stale fallback.
    const cached = Array.isArray(claim?.items) ? claim.items.map(item => {
      if (!item?.marketProbe) return item;
      const { marketProbe, ...visible } = item;
      return visible;
    }) : [];
    const stale = () => cached.map((item) => ({ ...item, stale: true }));
    if (claim?.status !== "fetch") {
      return {
        status: claim?.status || "network_error",
        items: claim?.stale ? stale() : cached,
      };
    }

    let result = { status: "network_error", items: [] };
    let retry = 60;
    try {
      const url = endpoint(provider, q);
      if (p_group === "geoapify") url.searchParams.set("apiKey", geoKey);
      const response = await fetcher(url, {
        redirect: "error",
        signal: AbortSignal.timeout(3800),
        headers: { Accept: "application/json", ...(provider === "digitraffic" ? {"Digitraffic-User":"FerdakerfidMitt/1"} : {}), ...(provider === "windy" ? {"x-windy-api-key":windyKey} : {}) },
      });
      if (!response.ok) {
        result.status = "http_" + response.status;
        retry = retrySeconds(response, now());
        await response.body?.cancel();
      } else {
        result = await boundedJson(response, 1000000)
          .then((payload) => normalize(provider, payload, q))
          .catch(() => ({ status: "invalid_response", items: [] }));
      }
    } catch { /* Do not log credential-bearing URLs or provider bodies. */ }
    try {
      await rpc("finish", {
        ...args,
        p_status: result.status,
        p_items: result.items,
        p_fresh: provider === "windy" ? 300 : result.status === "empty" ? 600 : isEvent ? 1800 : 10800,
        p_expire: provider === "windy" ? 900 : isEvent ? 7200 : 14400,
        p_retry: retry,
      });
    } catch {
      return { status: "network_error", items: stale() };
    }
    return successful(result.status) ? result : { ...result, items: stale() };
  }

  return async (request) => {
    if (
      request.headers.get("origin") && request.headers.get("origin") !== origin
    ) {
      return new Response(null, { status: 403 });
    }
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers });
    }
    if (request.method !== "POST") return json({ error: "method" }, 405);
    if (!base || !anon || !service) return json({ error: "unavailable" }, 503);
    const authorization = request.headers.get("authorization");
    if (!authorization || !/^Bearer [^\s]+$/.test(authorization)) {
      return json({ error: "unauthorized" }, 401);
    }
    if (
      !/^application\/json(?:\s*;|$)/i.test(
        request.headers.get("content-type") || "",
      )
    ) {
      return json({ error: "bad_request" }, 400);
    }
    const q = await boundedJson(request, 2048).then((body) =>
      query(body, now())
    ).catch(() => null);
    if (!q) return json({ error: "bad_request" }, 400);

    try {
      const userHeaders = { Authorization: authorization, apikey: anon };
      const user = await db("/auth/v1/user", userHeaders);
      await user.body?.cancel();
      if (!user.ok) {
        return json(
          { error: "unauthorized" },
          user.status === 401 || user.status === 403 ? 401 : 503,
        );
      }
      const trip = await db(
        "/rest/v1/trips?select=id&id=eq." + q.trip_id + "&limit=1",
        userHeaders,
      );
      if (!trip.ok) {
        await trip.body?.cancel();
        return json({ error: "unavailable" }, 503);
      }
      const rows = await boundedJson(trip, 512);
      if (!Array.isArray(rows) || rows[0]?.id !== q.trip_id.toLowerCase()) {
        return json({ error: "forbidden" }, 403);
      }
    } catch {
      return json({ error: "unavailable" }, 503);
    }

    const searches = sources(q).flatMap(provider => {
      if (provider !== "paris_events") return [{provider, query:q, feed:provider}];
      const days = 1 + (Date.parse(q.last) - Date.parse(q.first)) / 86400000;
      const count = Math.min(3, days);
      return Array.from({length:count}, (_, i) => ({
        provider,
        feed: i === 0 ? provider : provider + "_" + (i + 1),
        query: {...q, first:daysAfter(q.first, Math.floor(i * days / count)),
          last:daysAfter(q.first, Math.floor((i + 1) * days / count) - 1)},
      }));
    });
    const results = await Promise.all(searches.map(s => lookup(s.provider, s.query)));
    const feeds = Object.fromEntries(searches.map((s,i) => [s.feed, results[i].status]));
    const paris = results.filter((_,i) => searches[i].provider === "paris_events");
    const items = results.flatMap((r,i) => searches[i].provider === "paris_events" ? [] : r.items);
    // Keep the nearest results within each date window, sharing 25 slots across windows.
    const picked = new Map();
    for (let rank = 0; rank < 25; rank++) {
      for (const window of paris) {
        const item = window.items[rank];
        if (!item) continue;
        // One series can appear in all three windows. Keep its later dates
        // even after filling the 25 slots, without mutating cached rows.
        const key = JSON.stringify([item.source,item.name,item.latitude,item.longitude,item.stale === true]);
        const prior = picked.get(key);
        if (prior) {
          prior.dates = [...new Set([...prior.dates, ...item.dates])].sort();
        } else if (picked.size < 25) {
          picked.set(key, {...item});
        }
      }
    }
    items.push(...picked.values());
    return json({
      version: 1,
      reviewedOn: q.today,
      feeds,
      items,
      calendarAvailable: searches.some(({provider, feed}) =>
        provider.endsWith("_events") && successful(feeds[feed])
      ),
    });
  };
}
