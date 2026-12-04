import datetime as dt
import json
from pathlib import Path
import runpy
import unittest
from urllib.parse import urlsplit


HERE = Path(__file__).parent
live = runpy.run_path(str(HERE / 'live-discovery.py'))
feed = live['openagenda']
DAY = dt.date(2026, 11, 30)
AREA = ('fr', 43.60, 1.44)
CONFIG = {'uid': 42, 'country': 'FR', 'lat': AREA[1], 'lon': AREA[2], 'radius_m': 10000,
          'license': 'Licence Ouverte 2.0', 'publisher': 'Fixture municipality'}


class OpenAgendaTest(unittest.TestCase):
    def row(self, **changes):
        return {
            'uid': 777, 'origin': {'uid': 42},
            'title': {'is':'Opinn viðburður', 'fr':'Fixture'},
            'canonicalUrl': 'https://openagenda.com/fr/fixture/events/test?track=x',
            'location': {'countryCode': 'fr', 'timezone': 'Europe/Paris',
                         'latitude': AREA[1], 'longitude': AREA[2]},
            'timings': [
                {'start':'2026-11-29T23:30:00Z', 'end':'2026-11-30T00:30:00Z'},
                {'start':'2026-11-30T23:30:00Z', 'end':'2026-12-02T00:30:00Z'},
            ],
            **changes,
        }

    def test_exact_occurrences_require_publisher_license_country_and_public_source(self):
        configured = feed['configured_feeds'](json.dumps([CONFIG]))['openagenda-42']
        payload = {'events':[self.row(), self.row(uid=78, cancelled=True),
                             self.row(uid=79, origin={'uid':300}),
                             self.row(uid=81, canonicalUrl='https://untrusted.invalid/events/test')]}
        status, results = feed['event_items'](payload, configured, AREA, 3000, DAY)
        self.assertEqual(status, 'ok')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['country'], 'FR')
        self.assertEqual(results[0]['name'], 'Opinn viðburður')
        self.assertEqual(results[0]['source'], 'https://openagenda.com/fr/fixture/events/test')
        self.assertEqual(results[0]['dates'], ['2026-11-30'])
        with self.assertRaises(ValueError):
            feed['configured_feeds'](json.dumps([dict(CONFIG, license='unknown')]))

    def test_live_service_uses_nearby_registered_export_and_caches_it(self):
        requests = []
        def fetch(url, headers):
            parsed = urlsplit(url)
            if parsed.hostname == 'data.toulouse-metropole.fr':
                return {'results': []}
            self.assertEqual(parsed.hostname, 'openagenda.com')
            self.assertEqual(parsed.path, '/agendas/42/events.json')
            requests.append(parsed.path)
            return {'events': [self.row()]}
        service = live['Discovery'](fetch=fetch, env={'NEARBY_OPENAGENDA':json.dumps([CONFIG])},
                                    clock=lambda:dt.datetime(2026,11,30,tzinfo=dt.timezone.utc).timestamp())
        try:
            response = service.search('events', AREA, 6000)
            self.assertTrue(response['calendarAvailable'])
            self.assertEqual(response['items'][0]['publisher'], CONFIG['publisher'])
            self.assertEqual(response, service.search('events', AREA, 6000))
            other = service.search('events', ('it', 45.15, 10.79), 6000)
            self.assertFalse(other['calendarAvailable'])
            self.assertFalse(other['items'])
            self.assertEqual(len(requests), 1)
        finally:
            service.pool.shutdown()
