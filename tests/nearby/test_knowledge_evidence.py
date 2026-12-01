import datetime as dt
from pathlib import Path
import runpy
import tempfile
import unittest

from knowledge_evidence import CATEGORIES, EvidenceQueue


DAY = dt.date(2026, 12, 1)
live = runpy.run_path(str(Path(__file__).with_name('live-discovery.py')))


class EvidenceQueueTests(unittest.TestCase):
    def test_persistent_selection_captures_all_six_without_stale_or_trip_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / 'review.sqlite'
            queue = EvidenceQueue(db)
            for i, (category, kinds) in enumerate(CATEGORIES.items()):
                row = {'kind': sorted(kinds)[0], 'source': f'https://www.openstreetmap.org/node/{i + 1}',
                       'name': 'Public sample', 'country': 'AT', 'owner': 'private', 'latitude': 32}
                queue.capture(category, [row, row, {**row, 'stale': True},
                                         {**row, 'source': 'https://example.invalid/private'},
                                         {**row, 'source': row['source']+'?apiKey=fixture'}], DAY)
            kept = EvidenceQueue(db).entries()
            self.assertEqual({row['category'] for row in kept}, set(CATEGORIES))
            self.assertEqual(len(kept), 6)
            self.assertTrue(all('owner' not in row and 'latitude' not in row for row in kept))

    def test_search_populates_queue_on_first_selection_and_reuses_same_key(self):
        def fetch(*_):
            return {'features': [{
                'geometry': {'coordinates': [16.37, 48.21]},
                'properties': {'name': 'Fixture', 'categories': ['catering', 'catering.cafe'], 'country_code': 'at',
                               'datasource': {'raw': {'osm_type': 'n', 'osm_id': 321}}},
            }]}
        with tempfile.TemporaryDirectory() as directory:
            queue = EvidenceQueue(Path(directory) / 'review.sqlite')
            clock = lambda: dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc).timestamp()
            service = live['Discovery'](fetch=fetch, clock=clock, env={'GEOAPIFY_API_KEY': 'fixture'}, evidence=queue)
            try:
                self.assertEqual(service.search('food', ('at', 48.21, 16.37), 6000)['feeds'], {'geoapify_food': 'ok'})
                service.search('food', ('at', 48.21, 16.37), 6000)
                self.assertEqual([row['source'] for row in queue.entries()], ['https://www.openstreetmap.org/node/321'])
            finally:
                service.pool.shutdown()
