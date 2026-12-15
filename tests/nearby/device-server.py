"""Serve the isolated Nearby Discovery panel and synthetic responses on a test LAN."""

import argparse
import datetime as dt
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import runpy
import socket
import time
import urllib.parse


live = runpy.run_path(str(Path(__file__).with_name('live-discovery.py')))
translation = live['translation']
ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / 'tests/nearby'
SCENARIOS = {'fresh', 'empty', 'outage', 'stale', 'limited', 'delayed', 'sources', 'windy'}
ENTRY_PAGE = 'uppgotva-tengiprof.html'
FILES = {
    '': (FIXTURES / 'device.html', 'text/html; charset=utf-8'),
    ENTRY_PAGE: (FIXTURES / 'device.html', 'text/html; charset=utf-8'),
    'device.js': (FIXTURES / 'device.js', 'text/javascript; charset=utf-8'),
    'nearby-reviewed.js': (ROOT / 'nearby-reviewed.js', 'text/javascript; charset=utf-8'),
    'nearby-discovery.js': (ROOT / 'nearby-discovery.js', 'text/javascript; charset=utf-8'),
    'nearby-discovery.css': (ROOT / 'nearby-discovery.css', 'text/css; charset=utf-8'),
    'nearby-knowledge.json': (ROOT / 'nearby-knowledge.json', 'application/json; charset=utf-8'),
    'nearby-culture.js': (ROOT / 'nearby-culture.js', 'text/javascript; charset=utf-8'),
    'nearby-photos.js': (ROOT / 'nearby-photos.js', 'text/javascript; charset=utf-8'),
    'nearby-food-data.js': (ROOT / 'nearby-food-data.js', 'text/javascript; charset=utf-8'),
}
ROWS = {
    'events': [
        ('paris_events', 'event', 'Prufuviðburður', 'https://www.paris.fr/evenements/prufuvidburdur'),
        ('geoapify_markets', 'market', 'Prufumarkaður', 'https://www.openstreetmap.org/node/42'),
    ],
    'outdoors': [
        ('geoapify_nature', 'nature_reserve', 'Prufunáttúrusvæði', 'https://www.openstreetmap.org/way/42'),
        ('geoapify_bicycles', 'bicycle_rental', 'Prufuhjólaleiga', 'https://www.openstreetmap.org/node/44'),
        ('wiki_trails', 'walking_trail', 'Prufugönguleið', 'https://en.wikipedia.org/?curid=42'),
        ('wiki_trails', 'bicycle_trail', 'Prufuhjólaleið', 'https://en.wikipedia.org/?curid=43'),
    ],
    'webcams': [('windy', 'webcam', 'Prufumyndavél', 'https://www.windy.com/webcams/42')],
    'sights': [('geoapify_sights', 'sight', 'Prufustaður', 'https://www.openstreetmap.org/node/45')],
    'food': [('geoapify_food', 'food', 'Prufuveitingastaður', 'https://www.openstreetmap.org/node/46')],
    'practical': [('geoapify_practical', 'practical', 'Prufuþjónusta', 'https://www.openstreetmap.org/node/47')],
}
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
       "img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
SOURCES_CSP = CSP.replace(
    "connect-src 'self'", "connect-src 'self' https://is.wikipedia.org https://en.wikipedia.org "
    "https://www.wikidata.org https://commons.wikimedia.org "
    + " ".join(f"https://{lang}.wikipedia.org" for lang in sorted(translation['LANGUAGES'] - {'en'}))
).replace("img-src 'self' data:", "img-src 'self' data: https://upload.wikimedia.org https://thumb.wikimedia.org")


def fixture(scenario, category, area):
    country, lat, lon = area
    today = dt.datetime.now(dt.timezone.utc).date()
    rows = []
    for provider, kind, name, source in ROWS[category]:
        if kind == 'event' and country != 'fr':
            continue
        row = {
            'id': kind.replace('_', '-'), 'name': name, 'provider': provider, 'kind': kind, 'source': source,
            'latitude': lat, 'longitude': lon, 'country': country.upper(),
            'validUntil': (today + dt.timedelta(days=1)).isoformat(),
            'stale': scenario == 'stale',
        }
        if kind == 'event':
            row['dates'] = [(today + dt.timedelta(days=offset)).isoformat() for offset in (-1, 0, 1)]
        rows.append(row)
    status = {'empty': 'empty', 'stale': 'network_error', 'limited': 'cooldown'}.get(scenario, 'ok')
    return {
        'version': 1, 'reviewedOn': today.isoformat(), 'feeds': {'fixture': status},
        'items': [] if scenario in {'empty', 'limited'} else rows,
        'calendarAvailable': category == 'events' and country == 'fr' and status in {'ok', 'empty'},
    }


class DeviceHandler(BaseHTTPRequestHandler):
    def handle(self):
        try:
            super().handle()
        except (BrokenPipeError, ConnectionResetError):
            # Safari can abandon a request before the response body is written.
            self.close_connection = True

    def log_message(self, *_):
        pass

    def do_POST(self):
        if self.path != '/sources/nearby-translate':
            self.send_error(404)
            return
        translation['handle_translation'](self, getattr(self.server, 'translator', None))

    def reply(self, status, body, mime='application/json', *, location=None, csp=CSP):
        self.send_response(status)
        self.send_header('Content-Security-Policy', csp)
        self.send_header('Content-Type', mime)
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        if location:
            self.send_header('Location', location)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def do_GET(self):
        target = urllib.parse.urlsplit(self.path)
        scope, separator, name = target.path[1:].partition('/')
        if scope in SCENARIOS:
            if not separator:
                self.reply(302, b'', 'text/plain; charset=utf-8', location=target.path + '/')
                return
        else:
            scope, name = 'fresh', target.path[1:]
        if scope == 'windy' and name == 'nearby-cameras.json':
            self.reply(200, (ROOT / name).read_bytes())
            return
        if name in FILES:
            path, mime = FILES[name]
            self.reply(200, path.read_bytes(), mime, csp=SOURCES_CSP if scope == 'sources' else CSP + '; frame-src https://webcams.windy.com' if scope == 'windy' else CSP)
        elif name in {'nearby-reviewed.json', 'nearby-generated.json'}:
            today = dt.datetime.now(dt.timezone.utc).date().isoformat()
            self.reply(200, json.dumps({'version': 1, 'reviewedOn': today, 'items': []}).encode())
        elif name == 'nearby-live':
            try:
                category, area, _ = live['parse_query'](target.query)
            except (ValueError, OverflowError):
                self.reply(400, b'{}')
                return
            if scope == 'outage':
                self.reply(503, b'{}')
                return
            if scope == 'delayed':
                time.sleep(3)
            self.reply(200, json.dumps(fixture(scope, category, area)).encode())
        else:
            self.reply(404, b'Not found.\n', 'text/plain; charset=utf-8')

    do_HEAD = do_GET


def local_address():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as network:
            network.connect(('192.0.2.1', 9))
            return network.getsockname()[0]
    except OSError:
        return None


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    translation['add_options'](parser)
    parser.add_argument('--lan', action='store_true', help='Listen on IPv4 network interfaces for Safari testing.')
    args = parser.parse_args()
    bind = '0.0.0.0' if args.lan else '127.0.0.1'
    with ThreadingHTTPServer((bind, args.port), DeviceHandler) as server:
        server.translator = translation['configure'](args)
        address = local_address() if args.lan else bind
        url = f'http://{address or "<Wi-Fi IP tölvunnar>"}:{server.server_port}/{ENTRY_PAGE}'
        print(f'Opna í Safari: {url}', flush=True)
        server.serve_forever()
