"""Read-only nearby discovery service for local same-origin integration tests."""

import argparse
from collections import Counter, OrderedDict
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import email.utils
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.client import HTTPException
import json
import math
import os
from pathlib import Path
import re
import runpy
import threading
import time
import urllib.error
import urllib.parse


catalog = runpy.run_path(str(Path(__file__).with_name('refresh-catalog.py')))
local_data = runpy.run_path(str(Path(__file__).with_name('local-open-data.py')))
vienna_water = runpy.run_path(str(Path(__file__).with_name('vienna-water.py')))
brest_trails = runpy.run_path(str(Path(__file__).with_name('brest-trails.py')))
swiss_trails = runpy.run_path(str(Path(__file__).with_name('swiss-trails.py')))
wiki_trails = runpy.run_path(str(Path(__file__).with_name('wiki-trails.py')))
openagenda = runpy.run_path(str(Path(__file__).with_name('openagenda-feed.py')))
translation = runpy.run_path(str(Path(__file__).with_name('translate_text.py')))
probe = catalog['probe']
SOURCES = {
    'sights': ('geoapify_sights', 'opentripmap'),
    'events': ('geoapify_markets',),
    'food': ('geoapify_food',),
    'outdoors': ('geoapify_nature', 'geoapify_bicycles', 'geoapify_boats'),
    'webcams': ('windy',),
    'practical': ('geoapify_practical',),
}
OK = {'ok', 'empty'}
BUDGETS = {'minute': 18, 'day': 240}  # Calls per credential.
WINDOWS = {'windy': (300, 900), 'opentripmap': (21600, 86400)}
MAX_CACHE = 128
WIKI_COST = {'wiki_trails': 2, 'wiki_sights': wiki_trails['SIGHT_CALLS']}


def parse_query(query):
    args = urllib.parse.parse_qs(query, keep_blank_values=True, max_num_fields=5)
    if set(args) != {'category', 'lat', 'lon', 'radius', 'country'} or any(len(v) != 1 for v in args.values()):
        raise ValueError('Invalid query')
    category, lat, lon, radius, country = (args[k][0] for k in ('category', 'lat', 'lon', 'radius', 'country'))
    if category not in SOURCES or not re.fullmatch(r'(?:[a-zA-Z]{2})?', country):
        raise ValueError('Invalid category or country')
    lat, lon, radius = float(lat), float(lon), int(radius)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180 and 1 <= radius <= 20):
        raise ValueError('Invalid coordinates or radius')
    rounded = round(lat, 2), round(lon, 2)
    # The client still applies its exact radius. Add a margin for the rounded centre.
    return category, (country.lower(), *rounded), math.ceil(radius / 5) * 5000 + 1000


def https_origin(value):
    try:
        parsed = urllib.parse.urlsplit(value)
        if (parsed.scheme == 'https' and parsed.hostname and
                parsed.netloc == parsed.hostname and value == 'https://' + parsed.hostname):
            return value
    except ValueError:
        pass
    raise argparse.ArgumentTypeError('Expected an exact HTTPS origin without a path or port')


def collect_special(source, area, radius, day, fetch, env):
    key = env.get(probe['KEYS'][source], '').strip()
    if not key:
        return 'missing_key', []
    kind, category = ('webcam', 'webcams') if source == 'windy' else ('sight', 'sights')
    center = area[1:]
    endpoint, headers = probe['prepare'](source, category, center, radius, day, day, key)
    try:
        count, rows = probe['normalize'](source, fetch(endpoint, headers), center, radius, day, day)
    except urllib.error.HTTPError as error:
        return f'http_{error.code}', []
    except (OSError, HTTPException):
        return 'network_error', []
    except (TypeError, ValueError, KeyError, AttributeError):
        return 'invalid_response', []
    if count and not rows:
        return 'invalid_items', []
    items = []
    for row in rows:
        identity = hashlib.sha256(row['source'].encode()).hexdigest()[:24]
        items.append({
            'id': identity, 'name': row['name'], 'kind': kind,
            'latitude': row['latitude'], 'longitude': row['longitude'],
            'country': '', 'source': row['source'], 'provider': source,
            'validUntil': (day + dt.timedelta(days=1)).isoformat(),
            'listsLive': row.get('provider_lists_live', False),
        })
    return ('ok' if items else 'empty'), items


class Discovery:
    def __init__(self, fetch=probe['read_json'], clock=time.time, env=os.environ, evidence=None):
        self.fetch = fetch
        self.evidence = evidence
        self.clock = clock
        self.env = env
        self.agendas = openagenda['configured_feeds'](env.get('NEARBY_OPENAGENDA', ''))
        self.lock = threading.Lock()
        self.cache = OrderedDict()
        self.inflight = set()
        self.cooldowns = {}
        self.counters = {'minute': Counter(), 'day': Counter()}
        self.windows = {'minute': None, 'day': None}
        self.pool = ThreadPoolExecutor(max_workers=4)

    def spend(self, quota, now, cost=1):
        if now < self.cooldowns.get(quota, 0):
            return 'cooldown'
        for window, duration in (('minute', 60), ('day', 86400)):
            period = int(now // duration)
            if self.windows[window] != period:
                self.counters[window].clear()
                self.windows[window] = period
        if any(self.counters[window][quota] + cost > cap for window, cap in BUDGETS.items()):
            return 'budget'
        for counter in self.counters.values():
            counter[quota] += cost
        return None

    def feed(self, source, area, radius, interactive=True):
        key = source, area, radius
        municipal_source = 'helsinki_events' if source == 'helsinki_future_events' else source
        quota = probe['KEYS'].get(source, municipal_source)
        if source in WIKI_COST:
            quota = 'wikimedia'
        elif source in swiss_trails['LAYERS']:
            quota = 'swiss_trails'
        elif source in self.agendas:
            quota = 'openagenda'
        now = self.clock()
        with self.lock:
            entry = self.cache.get(key)
            if entry:
                self.cache.move_to_end(key)
                if interactive:
                    entry['used'] = now
                if now < entry['retry']:
                    return self.cached(entry, now)
            if key in self.inflight:
                return self.cached(entry, now, 'pending')
            if quota in probe['KEYS'].values() and not self.env.get(quota, '').strip():
                return self.cached(entry, now, 'missing_key')
            stop = self.spend(quota, now, cost=WIKI_COST.get(source, 1))
            if stop:
                return self.cached(entry, now, stop)
            self.inflight.add(key)
        retry_after = 0

        def fetch(endpoint, headers):
            nonlocal retry_after
            try:
                return self.fetch(endpoint, headers)
            except urllib.error.HTTPError as error:
                value = error.headers.get('Retry-After', '') if error.headers else ''
                if error.code == 429 and value.isascii() and value.isdigit() and len(value) <= 7:
                    retry_after = int(value)
                elif error.code == 429 and value:
                    try:
                        retry_after = max(0, email.utils.parsedate_to_datetime(value).timestamp() - now)
                    except (TypeError, ValueError, OverflowError):
                        pass
                raise

        day = dt.datetime.fromtimestamp(now, dt.timezone.utc).date()
        collect = collect_special if source in ('windy', 'opentripmap') else catalog['collect']
        provider_area = ((catalog['MUNICIPAL'][municipal_source][0], *area[1:])
                         if municipal_source in catalog['MUNICIPAL'] else area)
        try:
            if source == 'wiki_trails':
                status, items = wiki_trails['collect'](area, radius, day, fetch)
            elif source == 'wiki_sights':
                status, items = wiki_trails['collect_sights'](area, radius, day, fetch)
            elif source in local_data['SOURCES']:
                status, items = local_data['collect'](source, area, radius, day, fetch)
            elif source == 'vienna_water':
                status, items = vienna_water['collect'](area, radius, day, fetch)
            elif source == 'brest_trails':
                status, items = brest_trails['collect'](area, radius, day, fetch)
            elif source in swiss_trails['LAYERS']:
                status, items = swiss_trails['collect'](source, area, radius, day, fetch)
            elif source in self.agendas:
                status, items = openagenda['collect'](self.agendas[source], area, radius, day, fetch)
            elif source == 'helsinki_future_events':
                status, items = collect(municipal_source, provider_area, radius, day, fetch, self.env,
                                        first=day + dt.timedelta(days=1))
            else:
                status, items = collect(source, provider_area, radius, day, fetch, self.env)
            finished = self.clock()
            with self.lock:
                calendar = municipal_source in catalog['MUNICIPAL'] or source in self.agendas or source == 'toulouse_events'
                fresh, keep = WINDOWS.get(source, (1800, 7200) if calendar
                                          else (21600, 172800))
                used = max((entry or {}).get('used', 0), now if interactive else 0)
                if status in OK:
                    if status == 'empty':
                        fresh = keep = 600
                    entry = {'rows': items, 'fresh': finished + fresh, 'expires': finished + keep,
                             'retry': finished + fresh, 'used': used, 'status': status}
                else:
                    if status == 'http_429':
                        self.cooldowns[quota] = finished + max(900, retry_after)
                    entry = {
                        **(entry or {'rows': [], 'fresh': 0, 'expires': 0}),
                        'retry': finished + 180, 'used': used, 'status': status,
                    }
                self.cache[key] = entry
                self.cache.move_to_end(key)
                while len(self.cache) > MAX_CACHE:
                    self.cache.popitem(last=False)
                return self.cached(entry, finished)
        finally:
            with self.lock:
                self.inflight.discard(key)

    @staticmethod
    def cached(entry, now, status=None):
        rows = entry['rows'] if entry and now < entry['expires'] else []
        stale = bool(rows and now >= entry['fresh'])
        return status or entry['status'], rows, stale

    def search(self, category, area, radius):
        sources = SOURCES[category]
        if category == 'events':
            sources += tuple(source for source, (cc, anchor) in local_data['SOURCES'].items()
                             if area[0] in ('', cc) and probe['distance'](anchor, *area[1:]) < radius + 15000)
            sources += tuple(source for source, (cc, anchor, _) in catalog['MUNICIPAL'].items()
                             if area[0] in ('', cc) and probe['distance'](anchor, *area[1:]) < radius + 20000)
            if 'helsinki_events' in sources:
                sources += ('helsinki_future_events',)
            nearby_agendas = []
            for source, feed in self.agendas.items():
                if area[0] not in ('', feed['area'][0]):
                    continue
                distance = probe['distance'](feed['area'][1:], *area[1:])
                if distance <= radius + feed['radius']:
                    nearby_agendas.append((distance, source))
            sources += tuple(source for _, source in sorted(nearby_agendas)[:2])
        if category == 'practical' and area[0] == 'at' and (
                probe['distance'](vienna_water['ANCHOR'], *area[1:]) <= radius + 16000):
            sources += ('vienna_water',)
        if category == 'outdoors' and area[0] == 'fr' and (
                probe['distance'](brest_trails['ANCHOR'], *area[1:]) <= radius + 20000):
            sources += ('brest_trails',)
        if category == 'outdoors' and area[0] == 'ch':
            sources += tuple(swiss_trails['LAYERS'])
        if category == 'outdoors' and self.env.get('NEARBY_ENABLE_WIKI_TRAILS') == '1':
            sources += ('wiki_trails',)
        if category == 'sights':
            first = self.feed(sources[0], area, radius)
            responses = (first,) if first[1] and not first[2] else (first, self.feed(sources[1], area, radius))
            sources = sources[:len(responses)]
            if area[0] and not any(rows and not stale for _, rows, stale in responses):
                sources += ('wiki_sights',)
                responses += (self.feed('wiki_sights', area, radius),)
        else:
            futures = [self.pool.submit(self.feed, source, area, radius) for source in sources]
            responses = tuple(future.result() for future in futures)
        entries = []
        statuses = {}
        for source, (status, rows, stale) in zip(sources, responses):
            statuses[source] = status
            entries.extend(dict(row, stale=stale) for row in rows)
        day = dt.datetime.fromtimestamp(self.clock(), dt.timezone.utc).date()
        if self.evidence is not None:
            self.evidence.try_capture(category, entries, day)
        calendars = (*catalog['MUNICIPAL'], *self.agendas, 'helsinki_future_events')
        return {'version': 1, 'reviewedOn': day.isoformat(), 'items': entries, 'feeds': statuses,
                'calendarAvailable': statuses.get('toulouse_events') == 'ok' or
                any(statuses.get(source) in OK for source in calendars)}

    def refresh_due(self):
        now = self.clock()
        with self.lock:
            due = [key for key, entry in self.cache.items()
                   if entry['status'] not in ('missing_key', 'budget')
                   and now - entry['used'] < 86400 and now >= entry['retry']]
        for key in due[:4]:
            self.feed(*key, interactive=False)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        if self.path != '/nearby-translate':
            self.send_error(404)
            return
        try:
            translation['handle_translation'](self, getattr(self.server, 'translator', None),
                                              getattr(self.server, 'app_origin', None))
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        if not self.path.startswith('/nearby-live?'):
            self.send_error(404)
            return
        app_origin = getattr(self.server, 'app_origin', None)
        if app_origin and self.headers.get_all('Origin') != [app_origin]:
            self.send_error(403)
            return
        target = urllib.parse.urlsplit(self.path)
        try:
            if len(target.query) > 160:
                raise ValueError('Query too long')
            query = parse_query(target.query)
        except (ValueError, OverflowError):
            self.send_error(400)
            return
        result = self.server.discovery.search(*query)
        data = json.dumps(result, ensure_ascii=False, separators=(',', ':')).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-store')
        if app_origin:
            self.send_header('Access-Control-Allow-Origin', app_origin)
            self.send_header('Vary', 'Origin')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8766)
    parser.add_argument('--knowledge-evidence', type=Path,
                        help='Store public discovery candidates in a local SQLite queue.')
    parser.add_argument('--app-origin', type=https_origin)
    translation['add_options'](parser)
    args = parser.parse_args()
    evidence = None
    if args.knowledge_evidence:
        queue = runpy.run_path(str(Path(__file__).with_name('knowledge_evidence.py')))
        evidence = queue['EvidenceQueue'](args.knowledge_evidence)
    discovery = Discovery(evidence=evidence)
    stop = threading.Event()

    def maintain():
        while not stop.wait(60):
            discovery.refresh_due()

    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as server:
        server.discovery = discovery
        server.app_origin = args.app_origin
        server.translator = translation['configure'](args)
        threading.Thread(target=maintain, daemon=True).start()
        try:
            server.serve_forever()
        finally:
            stop.set()
            discovery.pool.shutdown(cancel_futures=True)


if __name__ == '__main__':
    main()
