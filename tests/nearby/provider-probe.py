"""Read-only coverage probe. Never calls the app, Supabase, or trip services."""

import argparse
import datetime as dt
import json
import math
import os
from pathlib import Path
import re
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo


PLACES = {
    'rome': (41.9028, 12.4964), 'vatican': (41.9029, 12.4534),
    'naples': (40.8518, 14.2681), 'trieste': (45.6495, 13.7768),
    'garda': (45.577, 10.707), 'bol': (43.261, 16.655),
    'costa-adeje': (28.089, -16.736), 'budapest': (47.4979, 19.0402),
    'copenhagen': (55.6761, 12.5683), 'reykjavik': (64.1466, -21.9426),
    'paris': (48.8566, 2.3522), 'munich': (48.1374, 11.5755),
    'helsinki': (60.1699, 24.9384),
    'tokyo': (35.6762, 139.6503), 'bangkok': (13.7563, 100.5018),
    'new-york': (40.7128, -74.006), 'sydney': (-33.8688, 151.2093),
    'cape-town': (-33.9249, 18.4241), 'buenos-aires': (-34.6037, -58.3816),
}
OSM_TAGS = {
    'sights': [('tourism', 'attraction|museum'), ('historic', None)],
    'food': [('amenity', 'restaurant|cafe|bar|pub')],
    'outdoors': [('route', 'hiking|bicycle'), ('rental', 'boat')],
    'webcams': [('man_made', 'webcam')],
    'practical': [('amenity', 'pharmacy|atm|toilets|drinking_water|charging_station'),
                  ('shop', 'supermarket|convenience')],
}
GEOAPIFY = {
    'sights': 'tourism.sights',
    'food': 'catering',
    'practical': 'healthcare.pharmacy,commercial.supermarket,service.financial.atm',
}
GEOAPIFY_LISTINGS = {
    'geoapify_markets': {'commercial.marketplace': 'market'},
    'geoapify_rentals': {'rental.bicycle': 'bicycle_rental', 'rental.boat': 'boat_rental'},
    'geoapify_nature': {'leisure.park.nature_reserve': 'nature_reserve'},
    'geoapify_bicycles': {'rental.bicycle': 'bicycle_rental'},
    'geoapify_boats': {'rental.boat': 'boat_rental'},
    'geoapify_sights': {'tourism.sights': 'sight'},
    'geoapify_food': {'catering': 'food'},
    'geoapify_practical': {
        'healthcare.pharmacy': 'practical', 'commercial.supermarket': 'practical',
        'service.financial.atm': 'practical', 'amenity.toilet': 'practical',
    },
}
LISTING_DETAIL = {
    'geoapify_food': {
        'catering.restaurant': 'restaurant', 'catering.cafe': 'cafe', 'catering.bar': 'bar',
        'catering.pub': 'pub', 'catering.fast_food': 'fast_food',
    },
    'geoapify_practical': {
        'healthcare.pharmacy': 'pharmacy', 'commercial.supermarket': 'supermarket',
        'service.financial.atm': 'atm', 'amenity.toilet': 'toilet',
    },
}
EXPECTED_COUNTRIES = {
    'rome': ('it', 'va'), 'vatican': ('va', 'it'), 'naples': ('it',), 'trieste': ('it',),
    'garda': ('it',), 'bol': ('hr',), 'costa-adeje': ('es',), 'budapest': ('hu',),
    'copenhagen': ('dk',), 'reykjavik': ('is',), 'paris': ('fr',), 'munich': ('de',),
    'helsinki': ('fi',), 'tokyo': ('jp',), 'bangkok': ('th',), 'new-york': ('us',),
    'sydney': ('au',), 'cape-town': ('za',), 'buenos-aires': ('ar',),
}
CHAINS = {
    'sights': ('geoapify', 'opentripmap', 'overpass', 'iswiki', 'enwiki'),
    'events': ('reviewed_calendar',),
    'food': ('geoapify', 'overpass'),
    'outdoors': ('overpass', 'reviewed_routes', 'geoapify_rentals'),
    'webcams': ('windy', 'overpass'),
    'practical': ('geoapify', 'overpass'),
}
SNAPSHOTS = {
    'reviewed_calendar': 'NEARBY_REVIEWED_CALENDAR',
    'reviewed_routes': 'NEARBY_REVIEWED_ROUTES',
}
KEYS = {'geoapify': 'GEOAPIFY_API_KEY', 'opentripmap': 'OPENTRIPMAP_API_KEY',
        'windy': 'WINDY_API_KEY',
        **dict.fromkeys(GEOAPIFY_LISTINGS, 'GEOAPIFY_API_KEY')}


def url(base, **params):
    return base + '?' + urllib.parse.urlencode(params)


def prepare(provider, category, center, radius, start, end, key):
    lat, lon = center
    if provider == 'overpass':
        clauses = []
        for tag, values in OSM_TAGS[category]:
            selector = f'["{tag}"~"^({values})$"]' if values else f'["{tag}"]'
            clauses.append(f'nwr(around:{radius},{lat},{lon}){selector};')
        query = '[out:json][timeout:10];(' + ''.join(clauses) + ');out center 25;'
        return url('https://overpass-api.de/api/interpreter', data=query), {}
    if provider in ('iswiki', 'enwiki'):
        return url(f'https://{provider[:2]}.wikipedia.org/w/api.php', action='query',
                   list='geosearch', gscoord=f'{lat}|{lon}', gsradius=radius,
                   gslimit=25, format='json'), {}
    if provider == 'geoapify' or provider in GEOAPIFY_LISTINGS:
        categories = ','.join(GEOAPIFY_LISTINGS[provider]) if provider in GEOAPIFY_LISTINGS else GEOAPIFY[category]
        return url('https://api.geoapify.com/v2/places', categories=categories,
                   filter=f'circle:{lon},{lat},{radius}', bias=f'proximity:{lon},{lat}',
                   limit=25, apiKey=key), {}
    if provider == 'opentripmap':
        return url('https://api.opentripmap.com/0.1/en/places/radius', lon=lon, lat=lat,
                   radius=radius, kinds='interesting_places', format='geojson', limit=25, apikey=key), {}
    if provider == 'helsinki_events':
        lat_pad = radius / 110_000
        lon_pad = lat_pad / max(0.01, math.cos(math.radians(lat)))
        box = f'{max(-180, lon-lon_pad)},{max(-90, lat-lat_pad)},{min(180, lon+lon_pad)},{min(90, lat+lat_pad)}'
        return url('https://api.hel.fi/linkedevents/v1/event/', start=start, end=end,
                   include='location', page_size=50, bbox=box, sort='start_time', max_duration='24h',
                   data_source='helsinki', super_event_type='none'), {}
    if provider in ('paris_events', 'paris_markets'):
        base = 'https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/'
        if provider == 'paris_markets':
            return url(base + 'marches-decouverts/records', limit=100), {}
        stop = end + dt.timedelta(days=1)
        return url(base + 'que-faire-a-paris-/records', limit=25, order_by='date_start asc',
                   where=f"date_start >= date'{start}' AND date_start < date'{stop}'",
                   timezone='Europe/Paris'), {}
    # The service accepts whole kilometres. Keep the exact radius in normalize().
    return url('https://api.windy.com/webcams/api/v3/webcams',
               nearby=f'{lat},{lon},{math.ceil(radius / 1000)}', include='location,urls,player',
               limit=25), {'x-windy-api-key': key}


class NoRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_json(endpoint, headers):
    request = urllib.request.Request(endpoint, headers={
        'User-Agent': 'FerdakerfidMitt/coverage-probe (github.com/2dwfcgfh48-droid/-ferdakerfid-mitt)',
        'Accept': 'application/json', **headers,
    })
    with urllib.request.build_opener(NoRedirects()).open(request, timeout=15) as response:
        payload = response.read(4_000_001)
        if len(payload) > 4_000_000:
            raise ValueError('Provider response exceeds size limit')
        return json.loads(payload)


def nearest_route_vertex(geometry, center, radius, bounds):
    west, south, east, north = bounds
    kind, coordinates = geometry['type'], geometry['coordinates']
    if kind not in ('LineString', 'MultiLineString'):
        return None
    paths = [coordinates] if kind == 'LineString' else coordinates
    best = None
    closest = radius
    for path in paths:
        if len(path) < 2:
            continue
        for lon, lat in path:
            if not (type(lon) in (int, float) and type(lat) in (int, float) and
                    west <= lon <= east and south <= lat <= north):
                continue
            separation = distance(center, lat, lon)
            if separation <= closest:
                best, closest = (lat, lon), separation
    return best


def parse_timestamp(value):
    if isinstance(value, str) and value.endswith('Z'):
        value = value[:-1] + '+00:00'
    return dt.datetime.fromisoformat(value)


def candidate(provider, row):
    if provider in SNAPSHOTS:
        date = dt.date.fromisoformat(row['date']) if provider == 'reviewed_calendar' else None
        return row['name'], row['latitude'], row['longitude'], row['source'], None, date
    if provider == 'overpass':
        point = row.get('center', row)
        tags = row.get('tags', {})
        kind, ident = row['type'], int(row['id'])
        if kind not in ('node', 'way', 'relation'):
            raise ValueError('OSM type')
        name = tags.get('name') or tags.get('operator')
        if not name and tags.get('amenity') == 'toilets':
            name = 'Almenningssalerni'
        return (name, point['lat'], point['lon'], f'https://www.openstreetmap.org/{kind}/{ident}',
                tags.get('website') or tags.get('contact:website'), None)
    if provider in ('iswiki', 'enwiki'):
        return (row['title'], row['lat'], row['lon'],
                f'https://{provider[:2]}.wikipedia.org/?curid={int(row["pageid"])}', None, None)
    if provider == 'geoapify' or provider in GEOAPIFY_LISTINGS:
        props = row['properties']
        lon, lat = row['geometry']['coordinates']
        return props['name'], lat, lon, None, props.get('website'), None
    if provider == 'opentripmap':
        lon, lat = row['geometry']['coordinates']
        props = row['properties']
        xid = props['xid']
        if not re.fullmatch(r'[A-Za-z0-9_-]+', xid):
            raise ValueError('OpenTripMap ID')
        return props['name'], lat, lon, f'https://opentripmap.com/en/card/{xid}', None, None
    if provider == 'paris_events':
        timestamp = parse_timestamp(row['date_start'])
        if timestamp.tzinfo is None:
            raise ValueError('event time zone')
        point = row['lat_lon']
        source = row['url']
        if urllib.parse.urlsplit(source).hostname != 'www.paris.fr':
            raise ValueError('Paris agenda source')
        return (row['title'], point['lat'], point['lon'], source, None,
                timestamp.astimezone(ZoneInfo('Europe/Paris')).date())
    if provider == 'paris_markets':
        point = row['geo_point_2d']
        return (row['nom_long'], point['lat'], point['lon'],
                'https://opendata.paris.fr/explore/dataset/marches-decouverts/', None, None)
    point = row['location']
    return row['title'], point['latitude'], point['longitude'], row['urls']['detail'], None, None


def parse_coordinates(lat, lon):
    if isinstance(lat, bool) or isinstance(lon, bool):
        raise ValueError('coordinates')
    return float(lat), float(lon)


def distance(center, lat, lon):
    if not -90 <= lat <= 90 or not -180 <= lon <= 180:
        raise ValueError('coordinates')
    lat1, lat2, dlon = map(math.radians, (center[0], lat, lon - center[1]))
    a = math.sin((lat2 - lat1) / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    return 12742000 * math.asin(math.sqrt(min(1, a)))


def safe_link(link):
    if not isinstance(link, str):
        return None
    parsed = urllib.parse.urlsplit(link)
    if parsed.scheme == 'https' and parsed.hostname and not parsed.username and not parsed.password:
        return link
    return None


def normalize(provider, data, center, radius, start, end, expected_countries=()):
    if provider in SNAPSHOTS:
        rows = data['items']
    elif provider == 'overpass':
        if data.get('remark'):
            raise ValueError('Overpass returned a partial response')
        rows = data['elements']
    elif provider in ('iswiki', 'enwiki'):
        rows = data['query']['geosearch']
    elif provider in ('paris_events', 'paris_markets'):
        rows = data['results']
    else:
        geojson = provider in ('geoapify', 'opentripmap') or provider in GEOAPIFY_LISTINGS
        rows = data['features' if geojson else 'webcams']
    if not isinstance(rows, list):
        raise ValueError('invalid rows')
    items = []
    seen = set()
    for row in rows:
        try:
            name, lat, lon, source, website, date = candidate(provider, row)
            if not isinstance(name, str) or not name.strip():
                continue
            lat, lon = parse_coordinates(lat, lon)
            meters = distance(center, lat, lon)
            if meters > radius or date and not start <= date <= end:
                continue
            source, website = safe_link(source), safe_link(website)
            if (provider in SNAPSHOTS or provider in ('paris_events', 'paris_markets', 'windy', 'opentripmap')) and not source:
                continue
            identity = (name.strip().casefold(), round(lat, 5), round(lon, 5), date)
            details = {}
            if provider in GEOAPIFY_LISTINGS:
                props = row['properties']
                classes = props['categories']
                if not isinstance(classes, list):
                    continue
                kinds = [kind for value, kind in GEOAPIFY_LISTINGS[provider].items() if value in classes]
                country = props['country_code'].lower()
                kinds = list(dict.fromkeys(kinds))
                if not kinds or not re.fullmatch(r'[a-z]{2}', country) or (
                    expected_countries and country not in expected_countries
                ):
                    continue
                raw = props['datasource']['raw']
                osm_type = {'n': 'node', 'w': 'way', 'r': 'relation'}[raw['osm_type']]
                osm_id = raw['osm_id']
                if type(osm_id) is not int or osm_id <= 0:
                    continue
                source = f'https://www.openstreetmap.org/{osm_type}/{osm_id}'
                identity = source
                details = {'kinds': kinds, 'country': country}
                choices = LISTING_DETAIL.get(provider, {})
                categories = {choices[value] for value in classes if isinstance(value, str) and value in choices}
                if len(categories) == 1:
                    details['detailKind'] = categories.pop()
                wikidata = raw.get('wikidata')
                if isinstance(wikidata, str) and re.fullmatch(r'Q[1-9][0-9]{0,14}', wikidata):
                    details['wikidata'] = wikidata
            if provider == 'windy':
                webcam_id = row['webcamId']
                if type(webcam_id) is not int or webcam_id <= 0 or row['status'] != 'active':
                    continue
                if urllib.parse.urlsplit(source).hostname not in ('windy.com', 'www.windy.com'):
                    continue
                identity = webcam_id
                player = row.get('player')
                details['provider_lists_live'] = (
                    isinstance(player, dict) and bool(safe_link(player.get('live')))
                )
            if identity in seen:
                continue
            seen.add(identity)
            items.append({'name': name.strip(), 'latitude': lat, 'longitude': lon,
                          'distance_m': round(meters), 'source': source, 'website': website,
                          'date': date.isoformat() if date else None, **details})
        except (ValueError, TypeError, KeyError, IndexError, OverflowError, AttributeError):
            continue
    return len(rows), items


def probe_snapshot(provider, center, radius, start, end, env, today):
    attempt = {'provider': provider, 'calls': 0}
    path = env.get(SNAPSHOTS[provider], '').strip()
    if not path:
        return dict(attempt, status='missing_snapshot')
    try:
        with Path(path).open(encoding='utf-8') as stream:
            data = json.load(stream)
        reviewed = dt.date.fromisoformat(data['reviewed_on'])
        valid_until = dt.date.fromisoformat(data['valid_until'])
        if not reviewed <= today <= valid_until:
            return dict(attempt, status='stale_snapshot')
        scope = data['scope']
        scope_lat, scope_lon = parse_coordinates(scope['latitude'], scope['longitude'])
        scope_radius = float(scope['radius_m'])
        if not math.isfinite(scope_radius) or scope_radius <= 0:
            raise ValueError('invalid snapshot scope')
        if distance(center, scope_lat, scope_lon) + radius > scope_radius:
            return dict(attempt, status='outside_snapshot_area')
        if provider == 'reviewed_calendar':
            first = dt.date.fromisoformat(data['coverage_start'])
            last = dt.date.fromisoformat(data['coverage_end'])
            if not first <= start <= end <= last:
                return dict(attempt, status='outside_snapshot_window')
        count, items = normalize(provider, data, center, radius, start, end)
        return dict(attempt, status='ok' if items else 'invalid_items' if count else 'empty',
                    reviewed_on=str(reviewed), valid_until=str(valid_until),
                    raw_count=count, accepted_count=len(items), sample=items[:3])
    except (OSError, TypeError, ValueError, KeyError):
        return dict(attempt, status='invalid_snapshot')


def probe(provider, category, center, radius, start, end, fetch=read_json, env=os.environ):
    if provider in SNAPSHOTS:
        return probe_snapshot(provider, center, radius, start, end, env,
                              dt.datetime.now(dt.timezone.utc).date())
    key = env.get(KEYS.get(provider, ''), '').strip()
    if provider in KEYS and not key:
        return {'provider': provider, 'status': 'missing_key', 'calls': 0}
    endpoint, headers = prepare(provider, category, center, radius, start, end, key)
    attempt = {'provider': provider, 'calls': 1}
    try:
        expected_countries = next((EXPECTED_COUNTRIES[place] for place, point in PLACES.items()
                                   if point == center), ())
        count, items = normalize(provider, fetch(endpoint, headers), center, radius, start, end,
                                 expected_countries)
        return dict(attempt, status='ok' if items else 'invalid_items' if count else 'empty',
                    raw_count=count, accepted_count=len(items), sample=items[:3])
    except urllib.error.HTTPError as error:
        return dict(attempt, status='http_error', http_status=error.code)
    except (TimeoutError, urllib.error.URLError) as error:
        reason = getattr(error, 'reason', error)
        match = re.search(r'Tunnel connection failed: (\d+)', str(reason))
        if match:
            return dict(attempt, status='proxy_error', proxy_status=int(match[1]))
        return dict(attempt, status='timeout' if isinstance(reason, TimeoutError) else 'network_error')
    except (TypeError, ValueError, KeyError, AttributeError):
        return dict(attempt, status='invalid_response')


def run(place, category, radius, start, end, compare=False, invoke=probe, skip_providers=()):
    attempts = []
    selected = None
    providers = CHAINS[category]
    if category == 'events' and place == 'paris':
        providers = ('paris_events', *providers)

    def attempt_provider(provider):
        if provider in skip_providers:
            return {'provider': provider, 'status': 'skipped', 'calls': 0}
        return invoke(provider, category, PLACES[place], radius, start, end)

    for provider in providers:
        attempt = attempt_provider(provider)
        attempts.append(attempt)
        if attempt['status'] == 'ok' and selected is None:
            selected = provider
            if not compare:
                break
    if category == 'events':
        if place == 'paris':
            attempts.append(attempt_provider('paris_markets'))
        if place != 'paris' or compare or attempts[-1]['status'] != 'ok':
            attempts.append(attempt_provider('geoapify_markets'))
    return {'place': place, 'category': category, 'selected': selected, 'attempts': attempts}


def run_matrix(places, categories, radius, start, end, compare=False, skip_providers=(),
               invoke=probe):
    rate_limited = set()

    def probe_until_rate_limited(provider, *args):
        quota = 'wikipedia' if provider in ('iswiki', 'enwiki') else KEYS.get(provider, provider)
        if quota in rate_limited:
            return {'provider': provider, 'status': 'skipped_after_429', 'calls': 0}
        attempt = invoke(provider, *args)
        if attempt.get('http_status') == 429:
            rate_limited.add(quota)
        return attempt

    for place in places:
        for category in categories:
            yield run(place, category, radius, start, end, compare,
                      invoke=probe_until_rate_limited, skip_providers=skip_providers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--place', choices=PLACES, action='append', required=True)
    parser.add_argument('--category', choices=CHAINS, action='append')
    parser.add_argument('--start', type=dt.date.fromisoformat, required=True)
    parser.add_argument('--end', type=dt.date.fromisoformat, required=True)
    parser.add_argument('--radius-m', type=int, default=5000, choices=range(1000, 10001),
                        metavar='1000–10000')
    parser.add_argument('--compare', action='store_true', help='Try remaining sources after a usable response.')
    providers = set().union(*CHAINS.values(), {'paris_events', 'paris_markets', 'geoapify_markets'})
    parser.add_argument('--skip-provider', choices=sorted(providers), action='append', default=[],
                        help='Record a source as skipped without contacting it.')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.end < args.start:
        parser.error('--end is earlier than --start')
    results = []
    for result in run_matrix(args.place, args.category or CHAINS, args.radius_m, args.start,
                             args.end, args.compare, args.skip_provider):
        results.append(result)
        statuses = ', '.join(f"{item['provider']}={item['status']}" for item in result['attempts'])
        print(f"{result['place']} {result['category']} {statuses}", flush=True)
    args.output.write_text(json.dumps({
        'radius_m': args.radius_m, 'start': str(args.start), 'end': str(args.end),
        'calls': sum(item['calls'] for row in results for item in row['attempts']),
        'results': results,
    }, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
