// Source policies and result contracts follow tests/nearby/live-discovery.py.
const geo = {
  geoapify_markets: ["commercial.marketplace", "market"],
  geoapify_nature: ["leisure.park.nature_reserve", "nature_reserve"],
  geoapify_bicycles: ["rental.bicycle", "bicycle_rental"],
  geoapify_boats: ["rental.boat", "boat_rental"],
};
const labels = [
  "lundi",
  "mardi",
  "mercredi",
  "jeudi",
  "vendredi",
  "samedi",
  "dimanche",
];
const osm = { n: "node", w: "way", r: "relation" };
const paris = "https://opendata.paris.fr";
const brussels = "https://opendata.brussels.be";
const toulouse = "https://data.toulouse-metropole.fr";
const markets = "marches-alimentaires-region-bruxelloise";
const agenda = "agenda-des-manifestations-culturelles-so-toulouse";
const brest =
  "https://geo.brest-metropole.fr/arcgis/rest/services/public/GPB_PTL/MapServer/2011006/query";
const swiss = "https://api3.geo.admin.ch/rest/services/api/MapServer/";
const walking = [
  "APIEDS",
  "APIEDS-Urbain",
  "Variante APIEDS",
  "Multi-usage - APIEDS",
  "Multi-usage - Variante APIEDS",
];

export const day = (time) => new Date(time).toISOString().slice(0, 10);
export const daysAfter = (date, days) =>
  day(Date.parse(date + "T00:00:00Z") + days * 86400000);
export function isDay(date) {
  return typeof date === "string" && /^\d{4}-\d{2}-\d{2}$/.test(date) &&
    Number.isFinite(Date.parse(date)) && day(Date.parse(date)) === date;
}
const inBounds = (lat, lon) =>
  Number.isFinite(lat) && Math.abs(lat) <= 90 &&
  Number.isFinite(lon) && Math.abs(lon) <= 180 && (lat !== 0 || lon !== 0);
function metres(lat, lon, toLat, toLon) {
  const r = Math.PI / 180;
  const a = Math.sin((toLat - lat) * r / 2) ** 2 +
    Math.cos(lat * r) * Math.cos(toLat * r) *
      Math.sin((toLon - lon) * r / 2) ** 2;
  return 12742000 * Math.asin(Math.sqrt(Math.min(1, a)));
}
function link(base, params) {
  return new URL(base + "?" + new URLSearchParams(params));
}
function ods(base, dataset, params) {
  return link(
    base + "/api/explore/v2.1/catalog/datasets/" + dataset + "/records",
    params,
  );
}
function extent(q, radius = q.radius) {
  const dy = radius / 110000;
  const dx = dy / Math.max(.01, Math.cos(q.lat * Math.PI / 180));
  return [
    Math.max(-180, q.lon - dx),
    Math.max(-90, q.lat - dy),
    Math.min(180, q.lon + dx),
    Math.min(90, q.lat + dy),
  ];
}

export function sources(q) {
  if (q.category === "webcams") {
    const providers = ["windy"];
    if (q.country === "FI") providers.push("digitraffic");
    if ((!q.country || q.country === "GB") && q.lat >= 51.2 && q.lat <= 51.75 && q.lon >= -0.6 && q.lon <= 0.35) providers.push("tfl");
    return providers;
  }
  const close = (country, lat, lon) =>
    q.country === country && metres(q.lat, q.lon, lat, lon) <= q.radius + 20000;
  if (q.category === "outdoors") {
    const providers = [
      "geoapify_nature",
      "geoapify_bicycles",
      "geoapify_boats",
    ];
    if (close("FR", 48.3904, -4.4861)) providers.push("brest_trails");
    if (
      q.country === "CH" && q.lon >= 5.8 && q.lon <= 10.6 && q.lat >= 45.7 &&
      q.lat <= 47.9
    ) {
      providers.push("wanderland", "veloland");
    }
    return providers;
  }
  const providers = [];
  if (q.subtype !== "event") {
    providers.push("geoapify_markets");
    if (close("BE", 50.8503, 4.3517)) providers.push("brussels_markets");
  }
  if (q.subtype !== "market" && q.first <= q.last) {
    if (close("FR", 48.8566, 2.3522)) providers.push("paris_events");
    if (close("FI", 60.1699, 24.9384)) providers.push("helsinki_events");
    if (close("FR", 43.6045, 1.4440)) providers.push("toulouse_events");
  }
  return providers;
}

export const group = (provider) =>
  geo[provider]
    ? "geoapify"
    : ["wanderland", "veloland"].includes(provider)
    ? "swiss_trails"
    : provider;

export function endpoint(provider, q) {
  if (provider === "tfl") return link("https://api.tfl.gov.uk/Place", {type:"JamCam", lat:q.lat, lon:q.lon, radius:q.radius});
  if (provider === "digitraffic") return new URL("https://tie.digitraffic.fi/api/weathercam/v1/stations");
  if (provider === "windy") return link("https://api.windy.com/webcams/api/v3/webcams", {
    nearby: [q.lat, q.lon, Math.ceil(q.radius / 1000)].join(","),
    limit: "50", include: "location,categories,images,urls,player", lang: "en",
  });
  const circle = [q.lon, q.lat, q.radius].join(",");
  if (geo[provider]) {
    return link("https://api.geoapify.com/v2/places", {
      categories: geo[provider][0],
      filter: "circle:" + circle,
      bias: "proximity:" + [q.lon, q.lat].join(","),
      limit: "20",
    });
  }
  if (provider === "helsinki_events") {
    return link("https://api.hel.fi/linkedevents/v1/event/", {
      start: q.first,
      end: q.last,
      include: "location",
      page_size: "50",
      bbox: extent(q).join(","),
      sort: "start_time",
      max_duration: "24h",
      data_source: "helsinki",
      super_event_type: "none",
    });
  }
  if (provider === "paris_events") {
    // Include dated performances of series that started before this window.
    // Bounds come from the handler (at most eleven days per Paris window).
    const slots = [];
    for (let date = q.first; date <= q.last; date = daysAfter(date, 1)) {
      slots.push(`occurrences like '${date}T*'`);
    }
    return ods(paris, "que-faire-a-paris-", {
      select: "url,title,lat_lon,address_name,address_street,date_start,date_end,occurrences,qfap_tags,universe_tags",
      limit: "100",
      order_by: "date_start desc,id",
      timezone: "Europe/Paris",
      where: `(date_start >= date'${q.first}' AND date_start < date'${
        daysAfter(q.last, 1)
      }') OR (date_start < date'${q.first}' AND date_end >= date'${q.first}' AND (${slots.join(" OR ")}))`,
    });
  }
  if (provider === "toulouse_events") {
    return ods(toulouse, agenda, {
      limit: "100",
      order_by: "date_debut asc",
      where: `date_debut >= date'${q.first}' and date_debut <= date'${q.last}'`,
      select:
        "identifiant,nom_de_la_manifestation,date_debut,date_fin,modification_derniere_minute,commune,code_postal,geo_point",
    });
  }
  if (provider === "brussels_markets") {
    return ods(brussels, markets, { limit: "100" });
  }
  if (provider === "brest_trails") {
    return link(brest, {
      f: "geojson",
      inSR: "4326",
      outSR: "4326",
      where: "DESIG IS NOT NULL AND DESIG <> 'Autre' AND TYPE IN (" +
        walking.map((x) => "'" + x + "'").join(",") + ")",
      geometryType: "esriGeometryEnvelope",
      geometry: extent(q, Math.min(q.radius, 10000)).join(","),
      spatialRel: "esriSpatialRelIntersects",
      resultRecordCount: "40",
      outFields: "OBJECTID_12,DESIG,TYPE",
    });
  }
  return link(swiss + "identify", {
    geometry: [q.lon, q.lat].join(","),
    geometryType: "esriGeometryPoint",
    sr: "4326",
    layers: "all:ch.astra." + provider,
    lang: "de",
    tolerance: "250",
    imageDisplay: "500,500,96",
    mapExtent: extent(q, Math.min(q.radius, 6000)).join(","),
    returnGeometry: "true",
    geometryFormat: "geojson",
  });
}

const dayFormats = new Map();
function localDay(value, zone) {
  if (typeof value !== "string" || !/(?:Z|[+-]\d\d:\d\d)$/.test(value)) {
    return "";
  }
  const d = new Date(value);
  if (!Number.isFinite(d.valueOf())) return "";
  if (!dayFormats.has(zone)) dayFormats.set(zone, new Intl.DateTimeFormat("en", {
    timeZone: zone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }));
  const parts = dayFormats.get(zone).formatToParts(d);
  return ["year", "month", "day"].map((k) =>
    parts.find((p) => p.type === k)?.value
  ).join("-");
}
function safeSource(value, host, path) {
  try {
    const url = new URL(value);
    if (
      url.protocol === "https:" && url.hostname === host && !url.username &&
      !url.password &&
      !url.port && path.test(url.pathname) && !url.search && !url.hash
    ) return url.href;
  } catch { /* Invalid source string. */ }
  return null;
}

// Keep only controlled facts. No HTML, prices, schedules or free-form upstream copy.
function offeringCodes(provider, row) {
  const yso = new Map([["p5121","exhibitions"],["p14710","story hours"],["p25338","walking tours"],
    ["p12697","ice hockey"],["p965","sports"],["p2739","fine arts"],["p8113","literature"],["p3670","food"]]);
  const tags = provider === "paris_events" ? [row.qfap_tags,row.universe_tags,row.tags].join(",").split(/[,;|]/)
    : provider === "helsinki_events" && Array.isArray(row.keywords)
    ? row.keywords.map(k => k?.name?.en || yso.get(String(k?.id || k?.["@id"]).match(/yso:(p\d+)\/?$/)?.[1])) : [];
  const codes = new Map([
    ["story hours","story"],["walking tours","walk"],["ice hockey","hockey"],["sports","sport"],
    ["fine arts","art"],["literature","literature"],["food","food"],["jazz","jazz"],
    ["concerts et musique","music"],["concert", "concert"], ["concerts", "concert"], ["musique", "music"],
    ["music", "music"], ["théâtre", "theatre"], ["theatre", "theatre"],
    ["exposition", "exhibition"], ["exhibitions", "exhibition"],
    ["atelier", "workshop"], ["workshops", "workshop"], ["danse", "dance"],
    ["cinéma", "film"], ["films", "film"], ["sport", "sport"],
    ["visite guidée", "tour"], ["conférence", "talk"], ["spectacle", "show"],
  ]);
  return [...new Set(tags.map(t => codes.get(String(t).trim().toLowerCase())).filter(Boolean))].slice(0, 4);
}

function event(provider, row, q) {
  let name, point, source, first, last, dates, venue;
  const address = (...parts) => [...new Set(parts.filter(v =>
    typeof v === "string" && v.length <= 150 && !/[<>]/.test(v)
  ).map(v => v.trim()).filter(Boolean))].join(", ");
  if (provider === "helsinki_events") {
    if (
      !/^helsinki:[a-z0-9]+$/.test(row.id) ||
      row.event_status !== "EventScheduled" ||
      row.deleted || row.super_event_type || row.location?.deleted ||
      // Linked Events geocodes this virtual venue to central Helsinki.
      row.location?.id === "helsinki:internet" ||
      !(Date.parse(row.start_time) < Date.parse(row.end_time)) ||
      row.location?.position?.type !== "Point"
    ) return null;
    name = row.name?.fi || row.name?.en || row.name?.sv;
    point = row.location.position.coordinates;
    const local = field => field?.fi || field?.en || field?.sv;
    venue = address(local(row.location.name), local(row.location.street_address));
    source = "https://tapahtumat.hel.fi/fi/tapahtumat/" + row.id;
    first = localDay(row.start_time, "Europe/Helsinki");
    last = localDay(row.end_time, "Europe/Helsinki");
  } else if (provider === "paris_events") {
    name = row.title;
    point = [row.lat_lon?.lon, row.lat_lon?.lat];
    source = safeSource(row.url, "www.paris.fr", /^\/evenements\/[a-z0-9-]+$/);
    if (row.cancelled || row.canceled) return null;
    first = localDay(row.date_start, "Europe/Paris");
    last = localDay(row.date_end, "Europe/Paris");
    venue = address(row.address_name, row.address_street);
    // A series is not a continuous daily event. Accept explicit same-day slots only.
    if (typeof row.occurrences === "string" && row.occurrences.trim()) {
      const slots = new Set();
      // The response is byte-bounded. A single long series can have thousands
      // of slots, so skip out-of-window dates before parsing timestamps.
      for (const raw of row.occurrences.split(";")) {
        const interval = raw.trim();
        const dateKey = interval.slice(0,10);
        if (dateKey < q.first || dateKey > q.last || slots.has(dateKey)) continue;
        const [a,b,...extra] = interval.split("_");
        if (!b || extra.length ||
            !isDay(a.slice(0,10)) || !isDay(b.slice(0,10)) ||
            !(Date.parse(a) < Date.parse(b))) continue;
        const date = localDay(a, "Europe/Paris");
        if (date === a.slice(0,10) && date === localDay(b, "Europe/Paris"))
          slots.add(date);
      }
      if (!slots.size) return null;
      dates = [...slots].sort();
    }
  } else {
    if (
      !/^[A-Z0-9]{8,32}$/.test(row.identifiant) ||
      row.modification_derniere_minute ||
      row.commune?.trim().toUpperCase() !== "TOULOUSE" ||
      !/^31\d{3}$/.test(row.code_postal)
    ) return null;
    name = row.nom_de_la_manifestation;
    point = [row.geo_point?.lon, row.geo_point?.lat];
    source = link(toulouse + "/explore/dataset/" + agenda + "/table/", {
      "refine.identifiant": row.identifiant,
    }).href;
    first = row.date_debut;
    last = row.date_fin;
  }
  if (
    !source || (!dates && (!isDay(first) || first !== last || first < q.first || first > q.last))
  ) return null;
  return {
    kind: "event",
    name,
    point,
    source,
    dates: dates || [first],
    ...(venue ? {address:venue} : {}),
    offerings: offeringCodes(provider, row),
    country: q.country,
  };
}

function market(row) {
  if (row.type_infrastructure_fr !== "Marché alimentaire") return null;
  const name = row.name_fr || row.name_nl;
  if (typeof name !== "string") return null;
  const source = safeSource(
    row.internet_link_fr,
    "marches.bruxelles.be",
    /^\/marches\/[a-z0-9-]+\/?$/,
  ) ||
    safeSource(
      row.internet_link_nl,
      "markten.brussel.be",
      /^\/markten\/[a-z0-9-]+\/?$/,
    ) ||
    link(brussels + "/explore/dataset/" + markets + "/table/", {
      "refine.name_fr": name,
    }).href;
  const days = String(row.openingdays_fr || "").toLowerCase().trim().split(
    /\s*[,;/]\s*|\s+et\s+/,
  )
    .map((d) => labels.indexOf(d) + 1);
  return {
    kind: "market",
    name,
    source,
    country: "BE",
    point: [
      row.coordonnees_geographiques?.lon,
      row.coordonnees_geographiques?.lat,
    ],
    marketDays: days.every(Boolean)
      ? [...new Set(days)].sort((a, b) => a - b)
      : [],
  };
}

// Only a single, explicitly dated opening_hours rule. Do not infer a
// recurring season from months, a founding date or the cache lifetime.
function marketSeason(hours) {
  if (typeof hours !== "string") return {};
  const match = hours.trim().match(/^(\d{4}) ([A-Z][a-z]{2}) (\d{1,2})\s*-\s*(\d{4}) ([A-Z][a-z]{2}) (\d{1,2})(?: open| ([01]\d|2[0-3]):([0-5]\d)-([01]\d|2[0-3]):([0-5]\d))?$/);
  if (!match || (match[7] && match[7] + match[8] >= match[9] + match[10])) return {};
  const months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
  const date = (year, month, day) =>
    [year, String(months.indexOf(month) + 1).padStart(2, "0"), day.padStart(2, "0")].join("-");
  const start = date(match[1], match[2], match[3]);
  const end = date(match[4], match[5], match[6]);
  return isDay(start) && isDay(end) && start <= end ? { start, end } : {};
}

// Accept complete weekly schedules only. Never infer a season or filter trip dates.
function weeklyHours(value) {
  if (typeof value !== "string" || value.length > 180) return;
  const days = ["Mo","Tu","We","Th","Fr","Sa","Su"];
  const used = new Set(), shifts = [];
  const rules = value.trim().split(/;\s*/);
  const holidaysClosed = rules.at(-1) === "PH off";
  if (holidaysClosed) rules.pop();
  for (const rule of rules) {
    const match = /^([A-Za-z]{2}(?:(?:,\s*|-)[A-Za-z]{2})*) ((?:[01]\d|2[0-3]):[0-5]\d)-((?:[01]\d|2[0-3]):[0-5]\d)$/.exec(rule);
    if (!match || match[2] >= match[3]) return;
    const weekdays = [];
    for (const part of match[1].split(/,\s*/)) {
      const range = part.split("-").map(d => days.indexOf(d));
      if (range.length > 2 || range.includes(-1) || range[0] > range.at(-1)) return;
      for (let i = range[0]; i <= range.at(-1); i++) {
        if (used.has(i)) return;
        used.add(i);
        weekdays.push(i+1);
      }
    }
    shifts.push({weekdays,from:match[2],to:match[3]});
  }
  if (shifts.length) return {shifts, holidaysClosed};
}

function marketFields(raw, name, hours) {
  const products = typeof raw.product === "string" ? raw.product.split(";") : [];
  const known = ["fish", "fruit", "vegetables", "cheese", "flowers", "bread", "meat", "honey", "eggs", "milk", "wine", "coffee", "tea", "seafood", "spices", "nuts", "mushrooms", "herbs", "jam", "potatoes", "apples", "berries", "crafts", "clothes", "books"];
  const offerings = [...new Set(products.map(v => v.trim().toLowerCase())
    .filter(v => known.includes(v)))].slice(0, 6);
  const fields = { offerings, ...marketSeason(hours) };
  const weekly = weeklyHours(hours);
  if (weekly) fields.marketHours = weekly;
  if (["flea", "farmers", "food", "fish", "christmas"].includes(raw.marketplace)) {
    fields.marketClass = raw.marketplace;
  }
  // Untagged descriptions have no reliable language. Never forward the raw record.
  for (const lang of ["is", "en"]) {
    const value = raw["description:" + lang];
    if (typeof value !== "string") continue;
    const text = value.trim();
    if (text.length < 12 || text.length > 245 || /[<>@\d\p{C}]|https?:|www\./iu.test(text) ||
        text.toLowerCase() === String(name).trim().toLowerCase()) continue;
    fields.marketNote = { lang, text };
    break;
  }
  return fields;
}

function place(provider, row, q) {
  const p = row.properties;
  const raw = p?.datasource?.raw;
  const country = typeof p?.country_code === "string"
    ? p.country_code.toUpperCase()
    : "";
  const type = osm[raw?.osm_type];
  if (
    row.geometry?.type !== "Point" || !/^[A-Z]{2}$/.test(country) ||
    (q.country && q.country !== country) ||
    !Array.isArray(p.categories) || !p.categories.includes(geo[provider][0]) ||
    !type || !Object.hasOwn(osm, raw.osm_type) ||
    !Number.isSafeInteger(raw.osm_id) || raw.osm_id < 1
  ) return null;
  return {
    ...(provider === "geoapify_markets" ? {
      ...marketFields(raw, p.name, raw.opening_hours ?? p.opening_hours),
    } : {}),
    kind: geo[provider][1],
    name: p.name,
    country,
    point: row.geometry.coordinates,
    source: "https://www.openstreetmap.org/" + type + "/" + raw.osm_id,
    wikidata: /^Q[1-9]\d{0,14}$/.test(raw.wikidata) ? raw.wikidata : undefined,
  };
}

function nearestVertex(geometry, q, radius, bounds) {
  const lines = geometry?.type === "LineString"
    ? [geometry.coordinates]
    : geometry?.type === "MultiLineString"
    ? geometry.coordinates
    : null;
  if (!Array.isArray(lines) || !lines.length) return null;
  let nearest = null, best = radius, count = 0;
  for (const line of lines) {
    if (!Array.isArray(line) || line.length < 2) return null;
    for (const point of line) {
      if (
        ++count > 10000 || !Array.isArray(point) || point.length !== 2 ||
        !inBounds(point[1], point[0]) ||
        point[0] < bounds[0] || point[0] > bounds[2] || point[1] < bounds[1] ||
        point[1] > bounds[3]
      ) return null;
      const distance = metres(q.lat, q.lon, point[1], point[0]);
      if (distance <= best) {
        nearest = point;
        best = distance;
      }
    }
  }
  return nearest;
}

function trail(provider, row, q) {
  const p = row.properties;
  if (row.type !== "Feature" || !p) return null;
  if (provider === "brest_trails") {
    const id = p.OBJECTID_12;
    const name = p.DESIG?.trim();
    if (
      !Number.isSafeInteger(id) || id < 1 || row.id !== id ||
      !walking.includes(p.TYPE) ||
      !name || name.length < 3 || name.length > 100 ||
      /^(?:autre$|piéton$|vélo\/vtt$|sans nom$|inconnu$|trace gps|liaison )/i
        .test(name)
    ) return null;
    return {
      name,
      kind: "walking_trail",
      country: "FR",
      provider,
      point: nearestVertex(row.geometry, q, Math.min(q.radius, 10000), [
        -4.76,
        48.24,
        -4.19,
        48.57,
      ]),
      source: link(brest, {
        objectIds: String(id),
        returnGeometry: "false",
        f: "pjson",
      }).href,
    };
  }
  const id = row.featureId, layer = "ch.astra." + provider;
  if (
    row.layerBodId !== layer || row.id !== id || typeof id !== "string" ||
    !/^[1-9]\d{0,3}\.\d{1,3}$/.test(id) ||
    !Number.isInteger(p.chmobil_route_number) ||
    String(p.chmobil_route_number) !== id.split(".")[0]
  ) return null;
  return {
    name: p.chmobil_title,
    country: "CH",
    provider: "swiss_trails",
    kind: provider === "wanderland" ? "walking_trail" : "bicycle_trail",
    point: nearestVertex(row.geometry, q, Math.min(q.radius, 6000), [
      5.8,
      45.7,
      10.6,
      47.9,
    ]),
    source: swiss + layer + "/" + id + "?lang=de",
  };
}

function windyCamera(row) {
  const rawId = row.webcamId ?? row.id;
  if (typeof rawId !== "string" && !Number.isSafeInteger(rawId)) return null;
  const id = String(rawId);
  if (!/^[1-9]\d{0,17}$/.test(id) || (row.status != null && row.status !== "active")) return null;
  // V37 also accepted entries without urls.detail. A stable link tied to the
  // verified ID never persists a provider redirect or a temporary token.
  const source = "https://www.windy.com/webcams/" + id;
  const location = row.location || {};
  const coordinate = value => typeof value === "number" ||
      (typeof value === "string" && value.trim() !== "") ? Number(value) : NaN;
  const tags = (Array.isArray(row.categories) ? row.categories : []).flatMap(c => [c?.id,c?.name]);
  const name = row.title || row.name || "Windy vefmyndavél";
  const words = [name, ...tags].join(" ").toLowerCase();
  const views = [
    ["Gamli bær", /old town|historic cent(?:re|er)|altstadt/],
    ["Kennileiti", /landmark|monument|castle|cathedral/],
    ["Vatn / höfn", /harbou?r|marina|lake|beach|coast|river|sea\b/],
    ["Náttúra", /mountain|landscape|nature|valley|forest/],
    ["Borgaryfirlit", /panorama|skyline|cityscape|city overview/],
  ];
  function player(value) {
    if (value && typeof value === "object") value = value.available === true ? value.embed : null;
    if (!value) return null;
    try {
      const url = new URL(value);
      if (url.protocol === "https:" && ["player.windy.com","webcams.windy.com","embed.windy.com"].includes(url.host) &&
          !url.username && !url.password) {
        // A qualified player may be signed. Link to the durable camera page
        // instead of storing the qualified URL in the shared response cache.
        return url.search || url.hash ? source : url.href;
      }
    } catch { /* Optional player data. */ }
    return null;
  }
  return {
    name, kind: "webcam", country: location.country_code || location.countryCode || "",
    point: [coordinate(location.longitude ?? location.lon ?? location.lng), coordinate(location.latitude ?? location.lat)], source,
    view: views.find(([,pattern]) => pattern.test(words))?.[0] || "Önnur sýn",
    hasStill: [row.images?.current, row.images?.daylight].some(image => [image?.preview, image?.thumbnail, image?.icon].some(value => typeof value === "string" && value.startsWith("https://"))),
    dayPlayer: player(row.player?.day), livePlayer: row.status === "active" ? player(row.player?.live) : null,
  };
}

export async function normalize(provider, payload, q) {
  const rows = provider === "tfl" ? payload?.places : provider === "digitraffic" ? payload?.features : provider === "windy" ? payload?.webcams : geo[provider] || provider === "brest_trails"
    ? payload?.features
    : provider === "helsinki_events"
    ? payload?.data
    : payload?.results;
  if (
    !Array.isArray(rows) ||
    (provider === "brest_trails" && payload.type !== "FeatureCollection")
  ) {
    return { status: "invalid_response", items: [] };
  }
  const all = new Map();
  let unavailableCameras = 0;
  for (const row of rows.slice(0, provider === "digitraffic" ? 2000 : 100)) {
    if (!row || typeof row !== "object") continue;
    let item;
    try {
      if (provider === "tfl") {
        const id = /^JamCams_([0-9]{5}\.[0-9]{5})$/.exec(row.id);
        if (!id || row.placeType !== "JamCam" || !Array.isArray(row.additionalProperties)) continue;
        const property = key => row.additionalProperties.find(p => p.category === "payload" && p.key === key)?.value;
        if (property("available") === "false") { unavailableCameras++; continue; }
        const still = property("imageUrl");
        if (property("available") !== "true" || still !== "https://s3-eu-west-1.amazonaws.com/jamcams.tfl.gov.uk/" + id[1] + ".jpg") continue;
        item = {name:row.commonName, country:"GB", kind:"webcam", point:[row.lon,row.lat],
          source:"https://api.tfl.gov.uk/Place/" + row.id, still};
      } else if (provider === "digitraffic") {
        const station = row.properties;
        if (row.geometry?.type !== "Point" || !/^C[0-9]{5}$/.test(station?.id)) continue;
        const preset = station.presets?.find(p => p.inCollection === true &&
          /^C[0-9]{7}$/.test(p.id) && p.id.startsWith(station.id));
        if (!preset) continue;
        item = {name:station.name, country:"FI", kind:"webcam", point:row.geometry.coordinates.slice(0,2),
          source:"https://tie.digitraffic.fi/api/weathercam/v1/stations/" + station.id,
          still:"https://weathercam.digitraffic.fi/" + preset.id + ".jpg"};
      } else item = provider === "windy" ? windyCamera(row) : geo[provider]
        ? place(provider, row, q)
        : provider === "brussels_markets"
        ? market(row)
        : provider.endsWith("_events")
        ? event(provider, row, q)
        : trail(provider, row, q);
    } catch {
      continue;
    }
    const point = item?.point;
    if (
      !Array.isArray(point) || point.length !== 2 ||
      !inBounds(point[1], point[0]) ||
      typeof item.name !== "string" || item.name.trim().length < 2 ||
      item.name.trim().length > 250
    ) continue;
    const distance = metres(q.lat, q.lon, point[1], point[0]);
    if (distance > q.radius) continue;
    const key = provider === "brest_trails"
      ? item.name.toLowerCase()
      : JSON.stringify([item.kind, item.source, item.dates]);
    if (all.has(key) && all.get(key).distance <= distance) continue;
    const { point: [longitude, latitude], ...rest } = item;
    all.set(key, {
      distance,
      item: {
        ...rest,
        name: item.name.trim(),
        latitude,
        longitude,
        provider: item.provider || provider,
        validUntil: daysAfter(q.today, 1),
      },
    });
  }
  const selected = [...all.values()].sort((a, b) => a.distance - b.distance)
    .slice(0, provider === "windy" ? 50 : 25);
  const items = await Promise.all(selected.map(async ({ item }) => {
    const bytes = new TextEncoder().encode(
      JSON.stringify([item.kind, item.source, item.dates]),
    );
    const hash = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes))
      .slice(0, 12);
    return {
      ...item,
      id: Array.from(hash, (n) => n.toString(16).padStart(2, "0")).join(""),
    };
  }));
  return {
    status: items.length ? "ok" : rows.length && !(provider === "tfl" && unavailableCameras === Math.min(rows.length,100)) ? "invalid_items" : "empty",
    items,
  };
}
