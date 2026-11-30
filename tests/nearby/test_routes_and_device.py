import datetime as dt
from pathlib import Path
import runpy
import unittest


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
