import datetime as dt
import importlib.util
import json
from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
import urllib.error
from urllib.parse import parse_qs, urlsplit


spec = importlib.util.spec_from_file_location('probe', Path(__file__).with_name('provider-probe.py'))
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
START = dt.date(2026, 11, 29)
END = dt.date(2026, 12, 13)
CENTER = probe.PLACES['rome']


class ProviderProbeTest(unittest.TestCase):
    def attempt(self, provider, category, fetch, env=None):
        return probe.probe(provider, category, CENTER, 5000, START, END, fetch, env or {})

    def test_unavailable_keys_skip_without_fetching(self):
        for provider, category in [('geoapify', 'food'), ('windy', 'webcams'), ('opentripmap', 'sights')]:
            with self.subTest(provider=provider):
                result = self.attempt(provider, category, lambda *_: self.fail('unexpected fetch'))
                self.assertEqual((result['status'], result['calls']), ('missing_key', 0))

    def test_overpass_categories_and_garbage(self):
        valid = {'type': 'node', 'id': 123, 'lat': CENTER[0], 'lon': CENTER[1], 'tags': {'name': 'Sýni'}}
        for category in probe.OSM_TAGS:
            with self.subTest(category=category):
                def fetch(endpoint, headers):
                    self.assertIn('out center 25', parse_qs(urlsplit(endpoint).query)['data'][0])
                    return {'elements': [valid, valid, dict(valid, lat=0), dict(valid, lon='NaN'), None]}
                result = self.attempt('overpass', category, fetch)
                self.assertEqual((result['raw_count'], result['accepted_count']), (5, 1))
                self.assertEqual(result['sample'][0]['source'], 'https://www.openstreetmap.org/node/123')

    def test_wikipedia_and_geoapify_shapes(self):
        for provider, category, env, payload in [
            ('iswiki', 'sights', {}, {'query': {'geosearch': [
                {'title': 'Sýni', 'pageid': 1, 'lat': CENTER[0], 'lon': CENTER[1]}]}}),
            ('geoapify', 'food', {'GEOAPIFY_API_KEY': 'fixture'}, {'features': [
                {'properties': {'name': 'Sýni'}, 'geometry': {'coordinates': list(reversed(CENTER))}}]}),
        ]:
            with self.subTest(provider=provider):
                result = self.attempt(provider, category, lambda *_: payload, env)
                self.assertEqual(result['status'], 'ok')
                self.assertEqual(result['sample'][0]['distance_m'], 0)

    def test_windy_webcams_v3_request_and_listings(self):
        row = {
            'webcamId': 1,
            'status': 'active',
            'title': 'Sýni',
            'location': dict(zip(('latitude', 'longitude'), CENTER)),
            'urls': {'detail': 'https://www.windy.com/webcams/1'},
        }
        live = dict(row, webcamId=2, urls={'detail': 'https://www.windy.com/webcams/2'},
                    player={'live': 'https://example.invalid/player?token=fixture'})

        def fetch(endpoint, headers):
            parsed = urlsplit(endpoint)
            self.assertEqual((parsed.hostname, parsed.path),
                             ('api.windy.com', '/webcams/api/v3/webcams'))
            self.assertEqual(parse_qs(parsed.query)['nearby'], [f'{CENTER[0]},{CENTER[1]},6'])
            self.assertEqual(headers, {'x-windy-api-key': 'fixture'})
            outside = dict(row, webcamId=3, location={
                'latitude': CENTER[0] + 0.05, 'longitude': CENTER[1],
            })
            unrelated = dict(row, webcamId=4, urls={'detail': 'https://example.invalid/webcam'})
            return {'webcams': [row, dict(row, title='Tvítekið'), live, outside, unrelated,
                                dict(row, webcamId=5, status='inactive')]}

        result = probe.probe('windy', 'webcams', CENTER, 5100, START, END, fetch,
                             {'WINDY_API_KEY': 'fixture'})
        self.assertEqual((result['status'], result['raw_count'], result['accepted_count']), ('ok', 6, 2))
        self.assertEqual([row['provider_lists_live'] for row in result['sample']], [False, True])
        self.assertNotIn('token=fixture', json.dumps(result))

    def test_paris_local_dates_and_market_are_separate(self):
        center = probe.PLACES['paris']
        point = dict(zip(('lat', 'lon'), center))
        item = {'title': 'Sýni', 'lat_lon': point, 'date_start': '2026-11-28T23:30:00Z',
                'url': 'https://www.paris.fr/evenements/fixture'}
        data = {'results': [item, item, dict(item, url='https://example.invalid/'),
                            dict(item, date_start='2026-11-28T20:00:00Z')]}
        count, items = probe.normalize('paris_events', data, center, 5000, START, END)
        self.assertEqual((count, len(items), items[0]['date']), (4, 1, str(START)))
        _, markets = probe.normalize('paris_markets',
                                    {'results': [{'nom_long': 'Markaður', 'geo_point_2d': point}]},
                                    center, 5000, START, END)
        self.assertIsNone(markets[0]['date'])
        def invoke(provider, *_):
            return {'provider': provider, 'status': 'ok' if provider.endswith('markets') else 'empty'}
        report = probe.run('paris', 'events', 5000, START, END, invoke=invoke)
        self.assertIsNone(report['selected'])
        self.assertEqual([a['provider'] for a in report['attempts']],
                         ['paris_events', 'reviewed_calendar', 'paris_markets'])
        compared = probe.run('paris', 'events', 5000, START, END, compare=True, invoke=invoke)
        self.assertIsNone(compared['selected'])
        self.assertEqual([a['provider'] for a in compared['attempts']],
                         ['paris_events', 'reviewed_calendar', 'paris_markets', 'geoapify_markets'])

    def test_opentripmap_uses_fixed_host_and_validates_id(self):
        point = {'geometry': {'coordinates': list(reversed(CENTER))}}
        good = dict(point, properties={'name': 'Sýni', 'xid': 'Q1'})
        bad = dict(point, properties={'name': 'Sýni', 'xid': '../Q1'})
        def fetch(endpoint, headers):
            self.assertEqual(urlsplit(endpoint).hostname, 'api.opentripmap.com')
            self.assertEqual(parse_qs(urlsplit(endpoint).query)['apikey'], ['fixture'])
            return {'features': [good, bad]}
        result = self.attempt('opentripmap', 'sights', fetch, {'OPENTRIPMAP_API_KEY': 'fixture'})
        self.assertEqual(result['accepted_count'], 1)

    def test_response_and_transport_errors(self):
        for error, expected in [
            (TimeoutError(), 'timeout'),
            (urllib.error.URLError('Tunnel connection failed: 403 Forbidden'), 'proxy_error'),
            (urllib.error.HTTPError('https://example.invalid', 429, '', {}, None), 'http_error'),
        ]:
            with self.subTest(error=error):
                def fetch(*_):
                    raise error
                self.assertEqual(self.attempt('overpass', 'sights', fetch)['status'], expected)
        self.assertEqual(self.attempt('overpass', 'sights', lambda *_: {'elements': []})['status'], 'empty')
        self.assertEqual(self.attempt('overpass', 'sights', lambda *_: {'elements': [None]})['status'],
                         'invalid_items')
        self.assertEqual(self.attempt('overpass', 'sights', lambda *_: {'remark': 'timed out'})['status'],
                         'invalid_response')

    def test_fallback_and_comparison(self):
        for status in ('missing_key', 'empty', 'invalid_items', 'timeout', 'http_error'):
            with self.subTest(status=status):
                def invoke(provider, *_):
                    return {'provider': provider, 'status': status if provider in ('geoapify', 'opentripmap') else 'ok'}
                result = probe.run('rome', 'sights', 5000, START, END, invoke=invoke)
                self.assertEqual(result['selected'], 'overpass')
                self.assertEqual(len(result['attempts']), 3)
                comparison = probe.run('rome', 'sights', 5000, START, END, True, invoke)
                self.assertEqual(comparison['selected'], 'overpass')
                self.assertEqual(len(comparison['attempts']), 5)

    def test_skipped_providers_do_not_run_and_fallback_is_kept(self):
        def invoke(provider, *_):
            self.assertEqual(provider, 'reviewed_calendar')
            return {'provider': provider, 'status': 'missing_snapshot'}

        report = probe.run('paris', 'events', 5000, START, END, invoke=invoke,
                           skip_providers={'paris_events', 'paris_markets', 'geoapify_markets'})
        self.assertIsNone(report['selected'])
        self.assertEqual([attempt['status'] for attempt in report['attempts']],
                         ['skipped', 'missing_snapshot', 'skipped', 'skipped'])
        self.assertEqual(report['attempts'][0]['calls'], 0)
        self.assertEqual(report['attempts'][2]['calls'], 0)

    def test_matrix_stops_requests_to_rate_limited_provider(self):
        called = []

        def invoke(provider, *_):
            called.append(provider)
            if provider in ('geoapify', 'iswiki'):
                return {'provider': provider, 'status': 'http_error', 'http_status': 429, 'calls': 1}
            return {'provider': provider, 'status': 'ok', 'calls': 1}

        rows = list(probe.run_matrix(
            ['rome', 'garda'], ['sights', 'food'], 5000, START, END,
            compare=True, skip_providers={'overpass'}, invoke=invoke,
        ))
        self.assertEqual(called, ['geoapify', 'opentripmap', 'iswiki', 'opentripmap'])
        self.assertEqual(rows[2]['selected'], 'opentripmap')
        self.assertEqual(rows[2]['attempts'][0]['status'], 'skipped_after_429')
        self.assertEqual(rows[2]['attempts'][0]['calls'], 0)
        self.assertEqual(rows[0]['attempts'][-1]['status'], 'skipped_after_429')

    def test_reviewed_snapshots_are_bounded_and_expire(self):
        for category, provider in [('events', 'reviewed_calendar'), ('outdoors', 'reviewed_routes')]:
            with self.subTest(provider=provider), TemporaryDirectory() as directory:
                path = Path(directory) / 'snapshot.json'
                row = {'name': 'Hermifærsla', 'latitude': CENTER[0], 'longitude': CENTER[1],
                       'source': 'https://example.invalid/official', 'date': '2026-12-01'}
                data = {'reviewed_on': str(START), 'valid_until': str(END),
                        'coverage_start': str(START), 'coverage_end': str(END),
                        'scope': {'latitude': CENTER[0], 'longitude': CENTER[1], 'radius_m': 6000},
                        'items': [row, dict(row, source='http://example.invalid/')]}
                path.write_text(json.dumps(data), encoding='utf-8')
                env = {probe.SNAPSHOTS[provider]: str(path)}
                result = probe.probe_snapshot(provider, CENTER, 5000, START, END, env, START)
                self.assertEqual((result['status'], result['accepted_count'], result['calls']), ('ok', 1, 0))
                self.assertEqual(probe.probe_snapshot(provider, CENTER, 7000, START, END, env, START)['status'],
                                 'outside_snapshot_area')
                expired = END + dt.timedelta(days=1)
                self.assertEqual(probe.probe_snapshot(provider, CENTER, 5000, START, END, env, expired)['status'],
                                 'stale_snapshot')
                if category == 'events':
                    result = probe.probe_snapshot(provider, CENTER, 5000, START, expired, env, START)
                    self.assertEqual(result['status'], 'outside_snapshot_window')

    def test_events_and_outdoors_select_reviewed_fallbacks(self):
        for category, fallback in [('events', 'reviewed_calendar'), ('outdoors', 'reviewed_routes')]:
            with self.subTest(category=category):
                def invoke(provider, *_):
                    return {'provider': provider, 'status': 'ok' if provider == fallback else 'timeout'}
                result = probe.run('paris' if category == 'events' else 'rome', category, 5000, START, END, invoke=invoke)
                self.assertEqual(result['selected'], fallback)
            self.assertEqual(len(result['attempts']), 4 if category == 'events' else 2)

    def test_geoapify_listings_keep_market_and_rental_meanings(self):
        for provider, category, tag, kind in [
            ('geoapify_markets', 'events', 'commercial.marketplace', 'market'),
            ('geoapify_rentals', 'outdoors', 'rental.bicycle', 'bicycle_rental'),
        ]:
            with self.subTest(provider=provider):
                props = {'name': 'Sýni', 'country_code': 'it', 'categories': [tag],
                         'datasource': {'raw': {'osm_id': 123, 'osm_type': 'n'}}}
                row = {'properties': props, 'geometry': {'coordinates': list(reversed(CENTER))}}

                def fetch(endpoint, _):
                    self.assertIn(tag, parse_qs(urlsplit(endpoint).query)['categories'][0].split(','))
                    return {'features': [row, row,
                                         dict(row, properties=dict(props, categories=['tourism.sights'])),
                                         dict(row, properties=dict(props, country_code='is'))]}

                result = self.attempt(provider, category, fetch, {'GEOAPIFY_API_KEY': 'fixture'})
                self.assertEqual((result['raw_count'], result['accepted_count']), (4, 1))
                self.assertEqual(result['sample'][0]['kinds'], [kind])
                self.assertEqual(result['sample'][0]['source'], 'https://www.openstreetmap.org/node/123')
                self.assertIsNone(result['sample'][0]['date'])

    def test_public_food_and_practical_details_require_an_unambiguous_class(self):
        for provider, category, base, detail, conflict in (
            ('geoapify_food', 'food', ['catering'], 'catering.cafe', 'catering.restaurant'),
            ('geoapify_practical', 'practical', [], 'healthcare.pharmacy', 'service.financial.atm'),
        ):
            raw = {'osm_id': 321, 'osm_type': 'n'}
            props = {'name': 'Sýni', 'country_code': 'it', 'categories': [*base, detail],
                     'datasource': {'raw': raw}}
            row = {'properties': props, 'geometry': {'coordinates': list(reversed(CENTER))}}
            alternate = {**row, 'properties': {**props, 'categories': [*base, detail, conflict],
                                                'datasource': {'raw': {**raw, 'osm_id': 322}}}}
            result = self.attempt(provider, category, lambda *_: {'features': [row, alternate]},
                                  {'GEOAPIFY_API_KEY': 'fixture'})
            self.assertEqual(len(result['sample']), 2)
            self.assertEqual(result['sample'][0]['detailKind'], detail.rsplit('.', 1)[-1])
            self.assertNotIn('detailKind', result['sample'][1])


if __name__ == '__main__':
    unittest.main()
