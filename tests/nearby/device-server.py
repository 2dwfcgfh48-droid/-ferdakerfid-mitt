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
ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / 'tests/nearby'
SCENARIOS = {'fresh', 'empty', 'outage', 'stale', 'limited', 'delayed'}
FILES = {
    '': (FIXTURES / 'device.html', 'text/html; charset=utf-8'),
    'device.js': (FIXTURES / 'device.js', 'text/javascript; charset=utf-8'),
    'nearby-reviewed.js': (ROOT / 'nearby-reviewed.js', 'text/javascript; charset=utf-8'),
    'nearby-discovery.js': (ROOT / 'nearby-discovery.js', 'text/javascript; charset=utf-8'),
    'nearby-discovery.css': (ROOT / 'nearby-discovery.css', 'text/css; charset=utf-8'),
    'nearby-culture.js': (ROOT / 'nearby-culture.js', 'text/javascript; charset=utf-8'),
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
    def log_message(self, *_):
        pass

    def reply(self, status, body, mime='application/json'):
        self.send_response(status)
        self.send_header('Content-Security-Policy', CSP)
        self.send_header('Content-Type', mime)
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        target = urllib.parse.urlsplit(self.path)
        if target.path == '/' or target.path[1:] in SCENARIOS:
            self.send_response(302)
            self.send_header('Location', '/fresh/' if target.path == '/' else target.path + '/')
            self.end_headers()
            return
        scope, _, name = target.path.lstrip('/').partition('/')
        if scope not in SCENARIOS:
            self.reply(404, b'{}')
            return
        if name in FILES:
            path, mime = FILES[name]
            self.reply(200, path.read_bytes(), mime)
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
            self.reply(404, b'{}')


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
    parser.add_argument('--lan', action='store_true', help='Listen on IPv4 network interfaces for Safari testing.')
    args = parser.parse_args()
    bind = '0.0.0.0' if args.lan else '127.0.0.1'
    with ThreadingHTTPServer((bind, args.port), DeviceHandler) as server:
        address = local_address() if args.lan else bind
        print(f'Opna í Safari: http://{address or "<Wi-Fi IP tölvunnar>"}:{server.server_port}/', flush=True)
        server.serve_forever()
