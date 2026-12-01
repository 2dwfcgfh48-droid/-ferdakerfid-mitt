import datetime as dt
import runpy
from pathlib import Path
import unittest
from urllib.parse import parse_qs, urlsplit


routes = runpy.run_path(str(Path(__file__).with_name('swiss-trails.py')))


class SwissTrailsTests(unittest.TestCase):
    def test_reuses_nearby_geometry_without_approximating_from_bbox(self):
        layer = 'ch.astra.wanderland'
        row = {
            'type': 'Feature', 'layerBodId': layer, 'featureId': '3.10', 'id': '3.10',
            'properties': {'chmobil_title': 'Alpenpanorama-Weg', 'chmobil_route_number': 3},
            'geometry': {'type': 'MultiLineString', 'coordinates': [[[8.6, 47.3], [8.309, 47.05]]]},
        }
        forged = {**row, 'featureId': '3.11'}
        distant = {**row, 'featureId': '3.12', 'id': '3.12', 'geometry': {
            'type': 'LineString', 'coordinates': [[8.6, 47.3], [8.7, 47.4]],
        }}

        def fetch(endpoint, headers):
            params = parse_qs(urlsplit(endpoint).query)
            self.assertEqual(params['layers'], ['all:' + layer])
            self.assertEqual(params['geometryFormat'], ['geojson'])
            return {'results': [forged, distant, row]}

        status, rows = routes['collect'](layer, ('ch', 47.05, 8.31), 6000, dt.date(2026, 12, 1), fetch)
        self.assertEqual(status, 'ok')
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]['kind'], rows[0]['latitude'], rows[0]['longitude']),
                         ('walking_trail', 47.05, 8.309))
        self.assertTrue(rows[0]['source'].endswith('/ch.astra.wanderland/3.10?lang=de'))
        self.assertEqual(routes['collect'](layer, ('fr', 47.05, 8.31), 6000, dt.date(2026, 12, 1),
                                           lambda *_: self.fail('Wrong country was queried')), ('empty', []))
