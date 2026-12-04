import datetime as dt
from pathlib import Path
import runpy
import unittest
from urllib.parse import parse_qs, urlsplit


local = runpy.run_path(str(Path(__file__).with_name('local-open-data.py')))
TODAY = dt.date(2026, 12, 1)


class LocalOpenDataTests(unittest.TestCase):
    def test_toulouse_uses_local_dates_and_verified_city(self):
        event = {'identifiant': 'FMAMID031V510B4V', 'nom_de_la_manifestation': 'Tónleikar',
                 'date_debut': '2026-12-10', 'date_fin': '2026-12-10', 'commune': 'TOULOUSE',
                 'code_postal': 31000, 'geo_point': {'lat': 43.60, 'lon': 1.44}}

        def fetch(endpoint, headers):
            where = parse_qs(urlsplit(endpoint).query)['where'][0]
            self.assertIn(str(TODAY), where)
            return {'results': [event, {**event, 'commune': 'Ailleurs'},
                                {**event, 'date_fin': '2026-12-11'},
                                {**event, 'modification_derniere_minute': 'Annulé'}]}

        status, rows = local['collect']('toulouse_events', ('fr', 43.60, 1.44), 2500, TODAY, fetch)
        self.assertEqual(status, 'ok')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['dates'], ['2026-12-10'])
        self.assertIn('refine.identifiant=FMAMID031V510B4V', rows[0]['source'])

    def test_brussels_regular_market_days_do_not_create_event_dates(self):
        market = {'type_infrastructure_fr': 'Marché alimentaire', 'name_fr': 'Marché Annessens',
                  'coordonnees_geographiques': {'lat': 50.84, 'lon': 4.35}, 'openingdays_fr': 'Mardi et jeudi',
                  'internet_link_fr': 'https://marches.bruxelles.be.example.org/marches/marche-anneessens'}
        status, rows = local['collect']('brussels_markets', ('be', 50.85, 4.35), 2500, TODAY,
                                        lambda *_: {'results': [market, {**market, 'name_fr': 'Prófun',
                                                                       'openingdays_fr': 'jours fériés'}]})
        self.assertEqual(status, 'ok')
        self.assertEqual(rows[0]['marketDays'], [2, 4])
        self.assertNotIn('dates', rows[0])
        self.assertNotIn('marketDays', rows[1])
        self.assertTrue(rows[0]['source'].startswith('https://opendata.brussels.be/'))
        self.assertNotEqual(rows[0]['source'], rows[1]['source'])
