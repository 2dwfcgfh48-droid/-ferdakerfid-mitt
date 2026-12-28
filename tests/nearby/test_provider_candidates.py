import datetime as dt
import unittest
from provider_candidates import historical_candidate, french_record, breton_events, europeana_query

class Candidates(unittest.TestCase):
    def test_europeana(self):
        self.assertIn('title%3A',europeana_query('Test Market'))
        cc='http://creativecommons.org/publicdomain/zero/1.0/'
        url='https://example.org/archive.jpg'
        row=dict(id='/123/photo',title=['Test Market'],type='IMAGE',edmPlaceLatitude=[48.85],
                 edmPlaceLongitude=[2.35],edmIsShownBy=[url],rights=[cc])
        def find(item,evidence={(row['id'],url,cc)}):
            return historical_candidate(item,'Test Market',(48.85,2.35),evidence)
        self.assertTrue(find(row)['caption'].startswith('Söguleg mynd'))
        self.assertIsNone(find(row,set()))
        for change in [dict(rights=[]),dict(edmPlaceLatitude=[49]),dict(edmIsShownBy=[url+'2']),
                       dict(rights=[cc,'restricted']),dict(title=['Other'])]:
            self.assertIsNone(find(dict(row,**change)))

    def test_french(self):
        row={'rdfs:label':{'fr':['Marché test']},'hasBeenCreatedBy':{'legalName':'Office test'},
             'lastUpdate':'2026-11-10','hasDescription':[{'dc:description':{'fr':['Produits locaux']}}],
             'isLocatedAt':[{'address':[{'addressCountry':'FR'}],'geo':dict(latitude=48.85,longitude=2.35)}],
             'takesPlaceAt':[dict(startDate='2026-11-12',endDate='2026-11-12'),
                             dict(startDate='2026-11-13',endDate='2026-11-30')]}
        def read(item):
            return french_record(item,(48.85,2.35),1000,dt.date(2026,11,10))
        self.assertEqual(read(row)['dates'],['2026-11-12'])
        self.assertIsNone(read(dict(row,lastUpdate='2026-11-31')))
        self.assertIsNone(read(dict(row,hasBeenCreatedBy={})))

    def test_openagenda(self):
        # Public title, page, dates, times and credit. Synthetic UID, coordinates and envelope.
        area=('fr',48.4,-1.65)
        feed=dict(area=area,uid=42,publisher='DataTourisme - Région Bretagne',radius=5000)
        row=dict(uid=77,origin={'uid':42},title={'fr':'Marché de Saint-Léger-des-Prés'},
                 canonicalUrl='https://openagenda.com/fr/datatourisme-region-bretagne/events/35149814_marche-de-saint-leger-des-pres',
                 location=dict(countryCode='fr',timezone='Europe/Paris',latitude=area[1],longitude=area[2]),
                 timings=[dict(start=d+'T16:00:00+01:00',end=d+'T19:00:00+01:00')
                          for d in ['2026-11-13','2026-11-27','2026-12-11','2026-12-25']])
        def read(day):
            return breton_events([row],feed,area,5000,dt.date.fromisoformat(day),
                'SPL Destination Saint-Malo Baie du Mont-Saint-Michel','2026-11-10')
        self.assertEqual(read('2026-11-13')[0]['dates'],['2026-11-13','2026-11-27','2026-12-11'])
        self.assertEqual(read('2026-12-11')[0]['dates'],['2026-12-11','2026-12-25'])
        self.assertFalse(read('2026-12-26'))
        row['cancelled']=True
        self.assertFalse(read('2026-12-11'))
