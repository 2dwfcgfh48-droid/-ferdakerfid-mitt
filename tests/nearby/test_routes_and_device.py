import datetime as dt
from http.client import HTTPConnection
import json
from pathlib import Path
import re
import runpy
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.parse import urljoin


HERE = Path(__file__).parent
route = runpy.run_path(str(HERE / 'route-probe.py'))
trails = runpy.run_path(str(HERE / 'wiki-trails.py'))
device = runpy.run_path(str(HERE / 'device-server.py'))


class RouteAndDeviceTest(unittest.TestCase):
    def test_calculated_route_checks_vertices_continuity_and_endpoints(self):
        def feature(legs):
            return {'features': [{'geometry': {'type': 'MultiLineString', 'coordinates': legs},
                                  'properties': {'distance': 225}}]}
        start, end = (50, 0), (50.002, 0)
        result = route['check_route'](feature([[[0, 50], [0, 50.001], [0, 50.002]]]), start, end)
        self.assertEqual(result, {'distance_m': 225, 'vertices': 3, 'start_gap_m': 0, 'end_gap_m': 0})
        with self.assertRaisesRegex(ValueError, 'Disconnected'):
            route['check_route'](feature([[[0, 50], [0, 50.0002]], [[0, 50.0018], [0, 50.002]]]), start, end)
        with self.assertRaisesRegex(ValueError, 'endpoints'):
            route['check_route'](feature([[[0, 50.002], [0, 50.004]]]), start, end)

    def test_documented_trails_require_an_explicit_type_and_matching_points(self):
        def claim(value):
            return {'rank':'normal', 'mainsnak':{'snaktype':'value', 'datavalue':{'value':value}}}
        page = {'title': 'Fixture route', 'pageid': 42, 'pageprops': {'wikibase_item':'Q42'},
                'coordinates': [{'lat': 50, 'lon': 0, 'globe':'earth'}]}
        shared = {'globe':'http://www.wikidata.org/entity/Q2', 'latitude':50, 'longitude':0}
        entity = {'id':'Q42', 'type':'item',
                  'claims':{'P31':[claim({'id':'Q353027'})], 'P625':[claim(shared)]}}
        day = dt.date(2026, 11, 30)
        result = trails['route_items']([page], {'Q42': entity}, (50, 0), 6000, day)
        self.assertEqual((result[0]['kind'], result[0]['source'], result[0]['country']),
                         ('bicycle_trail', 'https://en.wikipedia.org/?curid=42', ''))
        entity['claims']['P625'] = [claim(dict(shared, latitude=50.01))]
        self.assertEqual(trails['route_items']([page], {'Q42': entity}, (50, 0), 6000, day), [])

    def test_device_scenarios_have_only_synthetic_data_and_sandboxed_assets(self):
        fixture = device['fixture']
        area = ('fr', 45.90, 6.13)
        self.assertEqual([row['kind'] for row in fixture('fresh', 'events', area)['items']], ['event', 'market'])
        self.assertTrue(fixture('stale', 'webcams', area)['items'][0]['stale'])
        self.assertEqual(fixture('limited', 'events', area)['items'], [])
        self.assertEqual(fixture('empty', 'events', area)['feeds'], {'fixture': 'empty'})
        for row in fixture('fresh', 'outdoors', area)['items']:
            self.assertRegex(row['id'], r'^[a-z0-9-]+$')
        self.assertNotIn('index.html', device['FILES'])
        self.assertIn("connect-src 'self'", device['CSP'])


class DeviceHTTPTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = device['ThreadingHTTPServer'](('127.0.0.1', 0), device['DeviceHandler'])
        cls.addClassCleanup(cls.server.server_close)
        thread = Thread(target=cls.server.serve_forever, kwargs={'poll_interval': 0.01}, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join)
        cls.addClassCleanup(cls.server.shutdown)

    def request(self, path, method='GET', body=None, headers=None):
        connection = HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_entry_pages_and_assets(self):
        for page in ('/', '/uppgotva-tengiprof.html', '/fresh/', '/stale/', '/sources/'):
            with self.subTest(page=page):
                status, headers, html = self.request(page)
                self.assertEqual((status, headers['Content-Type']), (200, 'text/html; charset=utf-8'))
                self.assertEqual(headers['Cache-Control'], 'no-store')
                self.assertIn(b'<title>Fer', html)
                status, head_headers, body = self.request(page, 'HEAD')
                self.assertEqual((status, head_headers['Content-Length'], body), (200, str(len(html)), b''))
                assets = re.findall(r'(?:src|href)="(\./[^"]+\.(?:js|css))"', html.decode())
                self.assertEqual(len(assets), 7)
                for asset in assets:
                    status, headers, body = self.request(urljoin(page, asset))
                    mime = 'text/css' if asset.endswith('.css') else 'text/javascript'
                    self.assertEqual((status, headers['Content-Type']), (200, mime + '; charset=utf-8'))
                    self.assertTrue(body)

    def test_fixture_routes_and_isolation(self):
        query = '?category=events&lat=48.85&lon=2.35&radius=5&country=FR'
        for prefix, stale in (('/', False), ('/stale/', True)):
            with self.subTest(prefix=prefix):
                status, headers, body = self.request(prefix + 'nearby-live' + query)
                self.assertEqual((status, headers['Content-Type']), (200, 'application/json'))
                self.assertEqual(json.loads(body)['items'][0]['stale'], stale)
                for catalog in ('nearby-reviewed.json?v=1', 'nearby-generated.json'):
                    status, _, body = self.request(prefix + catalog)
                    self.assertEqual((status, json.loads(body)['items']), (200, []))
        status, headers, body = self.request('/empty')
        self.assertEqual((status, headers['Location'], headers['Content-Length'], body), (302, '/empty/', '0', b''))
        self.assertEqual(self.request('/outage/nearby-live' + query)[0], 503)
        for path in ('/index.html', '/fresh/index.html', '/.git/config', '/fresh/../index.html'):
            status, headers, _ = self.request(path)
            self.assertEqual((status, headers['Content-Type']), (404, 'text/plain; charset=utf-8'))
        self.assertNotIn('wikidata.org', self.request('/')[1]['Content-Security-Policy'])
        self.assertIn('https://www.wikidata.org', self.request('/sources/')[1]['Content-Security-Policy'])
        self.assertNotIn('supabase', self.request('/sources/')[1]['Content-Security-Policy'])
        self.assertEqual(self.request('/sources/index.html')[0], 404)

    def test_peer_disconnect_is_handled_without_hiding_other_errors(self):
        handler = object.__new__(device['DeviceHandler'])
        for error in (ConnectionResetError, BrokenPipeError):
            handler.close_connection = False
            with patch.object(device['BaseHTTPRequestHandler'], 'handle', side_effect=error):
                handler.handle()
            self.assertTrue(handler.close_connection)
        with patch.object(device['BaseHTTPRequestHandler'], 'handle', side_effect=ValueError):
            with self.assertRaises(ValueError):
                handler.handle()

    def test_optional_translation_uses_bounded_batches_and_cache(self):
        headers = {'Content-Type': 'text/plain; charset=UTF-8'}
        path = '/sources/nearby-translate'
        self.assertEqual(self.request(path, 'POST', '{}', headers)[0], 404)
        self.assertEqual(self.request('/nearby-translate', 'POST', '{}', headers)[0], 404)
        calls = []

        def translate(texts):
            calls.append(texts)
            return [text.replace('Opened', 'Opnaði').replace('1900', '1899') if text.endswith('1900.')
                    else text.replace('Opened', 'Opnaði') for text in texts]

        self.server.translator = device['translation']['LocalTranslator'](translate)
        try:
            body = json.dumps({'texts': ['Opened in 1920.', 'Opened in 1900.', 'Opened in 1920.']})
            for _ in range(2):
                status, _, response = self.request(path, 'POST', body, headers)
                self.assertEqual(status, 200)
                self.assertEqual(json.loads(response), {'language': 'is', 'texts': ['Opnaði in 1920.', None, 'Opnaði in 1920.']})
            self.assertEqual(calls, [['Opened in 1920.', 'Opened in 1900.']])
            bad = json.dumps({'texts': ['x' * 751]})
            self.assertEqual(self.request(path, 'POST', bad, headers)[0], 400)
        finally:
            del self.server.translator
