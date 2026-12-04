import datetime as dt
from pathlib import Path
import runpy
import unittest
import urllib.error


catalog = runpy.run_path(str(Path(__file__).with_name('refresh-catalog.py')))
DAY = dt.date(2026, 11, 29)
AREA = ('si', 46.0569, 14.5058)
KEY = {'GEOAPIFY_API_KEY': 'fixture'}


def markets(endpoint, headers):
    if 'marketplace' not in endpoint:
        raise AssertionError('Unexpected feed')
    return {'features': [{
        'properties': {'name': 'Fixture market', 'country_code': 'si',
                       'categories': ['commercial.marketplace'],
                       'datasource': {'raw': {'osm_type': 'n', 'osm_id': 42, 'wikidata': 'Q42'}}},
        'geometry': {'coordinates': [AREA[2], AREA[1]]},
    }]}


class RefreshCatalogTest(unittest.TestCase):
    def refresh(self, previous, day, fetch):
        return catalog['refresh'](previous, [AREA], 5000, day, fetch, KEY, ('geoapify_markets',))

    def test_refresh_new_coordinates_and_retains_unexpired_on_outage(self):
        previous, stats = self.refresh({}, DAY, markets)
        self.assertEqual(stats, [('geoapify_markets', 'SI', 'ok', 1)])
        original = previous['items'][0]
        self.assertEqual((original['kind'], original['wikidata'], original['country']), ('market', 'Q42', 'SI'))
        self.assertNotIn('fixture', original['source'])
        def outage(*_):
            raise TimeoutError()
        retained, stats = self.refresh(previous, DAY + dt.timedelta(days=1), outage)
        self.assertEqual(stats[0][2], 'network_error')
        self.assertEqual(retained['items'], [original])
        expired, _ = self.refresh(previous, DAY + dt.timedelta(days=8), outage)
        self.assertEqual(expired['items'], [])
        empty, stats = self.refresh(previous, DAY, lambda *_: {'features': []})
        self.assertEqual(stats[0][2], 'empty')
        self.assertEqual(empty['items'], [])

    def test_rate_limit_stops_related_categories(self):
        calls = []
        def fetch(endpoint, headers):
            calls.append(1)
            raise urllib.error.HTTPError(endpoint, 429, 'fixture', {}, None)
        _, stats = catalog['refresh']({}, [AREA], 5000, DAY, fetch, KEY)
        self.assertEqual(len(calls), 1)
        self.assertEqual([row[2] for row in stats], ['http_429'] + ['skipped_after_429'] * 3)

    def test_municipal_dates_and_cancelled_events(self):
        paris = {'title': 'Fixture', 'lat_lon': {'lat': 48.8566, 'lon': 2.3522},
                 'url': 'https://www.paris.fr/evenements/fixture-42',
                 'date_start': '2026-11-28T23:30:00Z', 'date_end': '2026-11-29T00:30:00Z'}
        rows = [paris, dict(paris, date_end='2026-11-30T00:30:00Z')]
        _, accepted = catalog['municipal_items']('paris_events', {'results': rows},
                                                'fr', (48.8566, 2.3522), 5000, DAY, DAY)
        self.assertEqual([row['dates'] for row in accepted], [[str(DAY)]])
        helsinki = {'name': {'fi': 'Fixture'}, 'id': 'helsinki:abc42', 'event_status': 'EventScheduled',
                    'start_time': paris['date_start'], 'end_time': paris['date_end'],
                    'location': {'position': {'type':'Point', 'coordinates': [24.9384, 60.1699]}}}
        rows = [helsinki, dict(helsinki, event_status='EventCancelled'),
                dict(helsinki, super_event_type='recurring')]
        _, accepted = catalog['municipal_items']('helsinki_events', {'data': rows},
                                                'fi', (60.1699, 24.9384), 5000, DAY, DAY)
        self.assertEqual(len(accepted), 1)
        self.assertEqual(accepted[0]['source'], 'https://tapahtumat.hel.fi/fi/tapahtumat/helsinki:abc42')
