import datetime as dt
from pathlib import Path
import runpy
from threading import Event, Thread
import unittest
import urllib.error


live = runpy.run_path(str(Path(__file__).with_name('live-discovery.py')))
AREA = ('at', 47.27, 11.40)
RADIUS = 6000
KEY = {'GEOAPIFY_API_KEY': 'fixture'}


class LiveDiscoveryTest(unittest.TestCase):
    def service(self, fetch, env=KEY):
        self.now = dt.datetime(2026, 11, 30, tzinfo=dt.timezone.utc).timestamp()
        service = live['Discovery'](fetch=fetch, clock=lambda: self.now, env=env)
        self.addCleanup(service.pool.shutdown)
        return service

    def test_unknown_area_only_accepts_valid_query_and_reuses_rounded_area(self):
        parse = live['parse_query']
        query = 'category=events&country=AT&lat=47.2692&lon=11.4041&radius=5'
        self.assertEqual(parse(query), ('events', AREA, RADIUS))
        for wrong in ('&trip_id=secret', '&lon=9', '&url=https://example.invalid'):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                parse(query + wrong)
        with self.assertRaises(ValueError):
            parse(query.replace('47.2692', 'NaN'))

    @staticmethod
    def market():
        return {'features': [{
            'geometry': {'coordinates': [AREA[2], AREA[1]]},
            'properties': {'name': 'Fixture', 'categories': ['commercial.marketplace'], 'country_code': 'at',
                           'datasource': {'raw': {'osm_type': 'n', 'osm_id': 123}}},
        }]}

    def test_cache_refresh_stale_and_expiration(self):
        calls = []
        def fetch(*_):
            calls.append(self.now)
            if len(calls) == 1:
                return self.market()
            raise TimeoutError()
        service = self.service(fetch)
        get = lambda: service.search('events', AREA, RADIUS)
        self.assertEqual(get()['items'][0]['kind'], 'market')
        self.assertFalse(get()['calendarAvailable'])
        self.assertEqual(len(calls), 1)
        self.now += 21599
        get()  # Keep the area eligible for periodic refresh.
        self.now += 2
        service.refresh_due()
        stale = get()
        self.assertEqual(stale['feeds']['geoapify_markets'], 'network_error')
        self.assertTrue(stale['items'][0]['stale'])
        self.assertEqual(len(calls), 2)
        self.now += 172800
        self.assertFalse(get()['items'])

    def test_empty_is_not_a_failure_and_429_propagates_across_provider_aliases(self):
        calls = []
        def fetch(endpoint, *_):
            calls.append(endpoint)
            if len(calls) == 1:
                return {'features': []}
            raise urllib.error.HTTPError(endpoint, 429, '', {'Retry-After': '3600'}, None)
        service = self.service(fetch)
        self.assertEqual(service.search('events', AREA, RADIUS)['feeds'], {'geoapify_markets': 'empty'})
        self.assertEqual(service.search('food', AREA, RADIUS)['feeds'], {'geoapify_food': 'http_429'})
        self.now += 1000
        self.assertEqual(service.search('practical', AREA, RADIUS)['feeds'], {'geoapify_practical': 'cooldown'})
        self.assertEqual(len(calls), 2)

    def test_budget_and_inflight_deduplicate_requests(self):
        started, done = Event(), Event()
        first = []
        def fetch(*_):
            started.set()
            if not done.wait(3):
                raise TimeoutError()
            return {'features': []}
        service = self.service(fetch)
        runner = Thread(target=lambda: first.append(service.feed('geoapify_markets', AREA, RADIUS)))
        runner.start()
        try:
            self.assertTrue(started.wait(1))
            self.assertEqual(service.feed('geoapify_markets', AREA, RADIUS)[0], 'pending')
        finally:
            done.set()
            runner.join()
        self.assertEqual(first[0][0], 'empty')
        for i in range(live['BUDGETS']['minute'] - 1):
            self.assertEqual(service.feed('geoapify_markets', ('at', 46 + i / 100, 11), RADIUS)[0], 'empty')
        self.assertEqual(service.feed('geoapify_food', AREA, RADIUS)[0], 'budget')

    def test_sights_uses_second_provider_after_empty(self):
        seen = []
        def fetch(endpoint, *_):
            seen.append(endpoint)
            if len(seen) == 1:
                return {'features': []}
            return {'features': [{'geometry': {'coordinates': [AREA[2], AREA[1]]},
                                  'properties': {'name': 'Fixture', 'xid': 'Q42'}}]}
        service = self.service(fetch, {**KEY, 'OPENTRIPMAP_API_KEY': 'fixture'})
        result = service.search('sights', AREA, RADIUS)
        self.assertEqual(result['feeds'], {'geoapify_sights': 'empty', 'opentripmap': 'ok'})
        self.assertEqual(result['items'][0]['source'], 'https://opentripmap.com/en/card/Q42')
