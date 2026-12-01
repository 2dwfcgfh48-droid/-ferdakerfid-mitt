import datetime as dt
from http.server import ThreadingHTTPServer
from pathlib import Path
import runpy
from threading import Event, Thread
import unittest
import urllib.error
import urllib.request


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

    def test_cors_denies_unrecognized_origin_before_an_upstream_call(self):
        origin = 'https://app.example.invalid'
        calls = []
        def fetch(*_):
            calls.append(True)
            return self.market()
        service = self.service(fetch)
        with ThreadingHTTPServer(('127.0.0.1', 0), live['Handler']) as server:
            server.app_origin = live['https_origin'](origin)
            server.discovery = service
            thread = Thread(target=server.serve_forever, kwargs={'poll_interval':0.01})
            thread.start()
            try:
                endpoint = (f'http://127.0.0.1:{server.server_port}/nearby-live'
                            '?category=events&country=AT&lat=47.27&lon=11.40&radius=5')
                for headers in ({}, {'Origin': origin + '.other.invalid'}):
                    with self.assertRaises(urllib.error.HTTPError) as rejected:
                        urllib.request.urlopen(urllib.request.Request(endpoint, headers=headers), timeout=3)
                    self.assertEqual(rejected.exception.code, 403)
                self.assertEqual(calls, [])
                with urllib.request.urlopen(urllib.request.Request(endpoint, headers={'Origin':origin}),
                                            timeout=3) as response:
                    self.assertEqual(response.headers['Access-Control-Allow-Origin'], origin)
                    self.assertEqual(response.headers['Vary'], 'Origin')
                    self.assertNotIn('Access-Control-Allow-Credentials', response.headers)
                    self.assertIn(b'Fixture', response.read())
                self.assertEqual(len(calls), 1)
            finally:
                server.shutdown()
                thread.join()

    def test_experimental_trail_source_accounts_for_both_calls_and_respects_cooldown(self):
        def limited(endpoint, *_):
            raise urllib.error.HTTPError(endpoint, 429, '', {'Retry-After':'1800'}, None)
        service = self.service(limited, {'NEARBY_ENABLE_WIKI_TRAILS':'1'})
        self.assertEqual(service.search('outdoors', AREA, RADIUS)['feeds']['wiki_trails'], 'http_429')
        self.assertEqual(service.counters['minute']['wikimedia'], 2)
        another = ('se', 59.33, 18.07)
        self.assertEqual(service.search('outdoors', another, RADIUS)['feeds']['wiki_trails'], 'cooldown')

    def test_wikimedia_sights_require_landmark_type_country_and_agreeing_coordinates(self):
        def claim(value):
            return {'rank': 'normal', 'mainsnak': {'snaktype': 'value', 'datavalue': {'value': value}}}

        _, lat, lon = AREA
        item = {'id': 'Q42', 'type': 'item', 'claims': {
            'P31': [claim({'id': 'Q23413'})],
            'P17': [claim({'id': 'Q40'})],
            'P625': [claim({'latitude': lat, 'longitude': lon, 'globe': 'http://www.wikidata.org/entity/Q2'})],
        }}
        country = {'id': 'Q40', 'type': 'item', 'claims': {'P297': [claim('AT')]}}
        pages = [{'ns': 0, 'title': 'Fixture castle', 'pageid': 91, 'pageprops': {'wikibase_item': 'Q42'},
                  'coordinates': [{'lat': lat, 'lon': lon, 'globe': 'earth'}]}]
        calls = []

        def fetch(endpoint, _headers):
            calls.append(endpoint)
            if 'wikipedia.org' in endpoint:
                return {'query': {'pages': pages}}
            qid = endpoint.split('/')[-1].removesuffix('.json')
            return {'entities': {qid: {'Q42': item, 'Q40': country}[qid]}}

        service = self.service(fetch, {})
        result = service.search('sights', AREA, RADIUS)
        self.assertEqual(result['feeds'], {
            'geoapify_sights': 'missing_key', 'opentripmap': 'missing_key', 'wiki_sights': 'ok',
        })
        self.assertEqual((result['items'][0]['source'], result['items'][0]['country']),
                         ('https://en.wikipedia.org/?curid=91', 'AT'))
        self.assertEqual(service.search('sights', AREA, RADIUS), result)
        self.assertEqual(len(calls), 3)
        self.assertEqual(service.counters['minute']['wikimedia'], 9)
        self.assertEqual(self.service(fetch, {}).search('sights', ('it', lat, lon), RADIUS)['items'], [])
        pages[0]['coordinates'][0]['lat'] += 0.01
        self.assertEqual(self.service(fetch, {}).search('sights', AREA, RADIUS)['items'], [])
