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
        for provider, category in [('geoapify', 'food'), ('windy', 'webcams'), ('ticketmaster', 'events')]:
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

    def test_wikipedia_geoapify_and_windy_shapes(self):
        for provider, category, env, payload in [
            ('iswiki', 'sights', {}, {'query': {'geosearch': [
                {'title': 'Sýni', 'pageid': 1, 'lat': CENTER[0], 'lon': CENTER[1]}]}}),
            ('geoapify', 'food', {'GEOAPIFY_API_KEY': 'fixture'}, {'features': [
                {'properties': {'name': 'Sýni'}, 'geometry': {'coordinates': list(reversed(CENTER))}}]}),
            ('windy', 'webcams', {'WINDY_API_KEY': 'fixture'}, {'webcams': [
                {'title': 'Sýni', 'location': dict(zip(('latitude', 'longitude'), CENTER)),
                 'urls': {'detail': 'https://www.windy.com/webcams/1'}}]}),
        ]:
            with self.subTest(provider=provider):
                result = self.attempt(provider, category, lambda *_: payload, env)
                self.assertEqual(result['status'], 'ok')
                self.assertEqual(result['sample'][0]['distance_m'], 0)

    def test_event_dates_venue_and_source(self):
        def event(date, link='https://www.ticketmaster.com/event/1', status='onsale'):
            return {'name': 'Sýni', 'url': link, 'dates': {'start': {'localDate': date},
                    'status': {'code': status}}, '_embedded': {'venues': [
                        {'location': dict(zip(('latitude', 'longitude'), CENTER))}]}}
        valid = event('2026-11-30')
        rows = [valid, valid, event('2026-11-28'), event('2026-11-30', 'javascript:alert(1)'),
                event('2026-11-30', status='canceled'), dict(valid, _embedded={'venues': []})]
        result = self.attempt('ticketmaster', 'events',
                              lambda *_: {'page': {'totalElements': len(rows)}, '_embedded': {'events': rows}},
                              {'TICKETMASTER_API_KEY': 'fixture'})
        self.assertEqual((result['raw_count'], result['accepted_count']), (6, 1))
        self.assertEqual(result['sample'][0]['date'], '2026-11-30')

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
                    return {'provider': provider, 'status': status if provider == 'geoapify' else 'ok'}
                result = probe.run('rome', 'sights', 5000, START, END, invoke=invoke)
                self.assertEqual(result['selected'], 'overpass')
                self.assertEqual(len(result['attempts']), 2)
                comparison = probe.run('rome', 'sights', 5000, START, END, True, invoke)
                self.assertEqual(comparison['selected'], 'overpass')
                self.assertEqual(len(comparison['attempts']), 4)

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
                result = probe.run('rome', category, 5000, START, END, invoke=invoke)
                self.assertEqual(result['selected'], fallback)
                self.assertEqual(len(result['attempts']), 2)


if __name__ == '__main__':
    unittest.main()
