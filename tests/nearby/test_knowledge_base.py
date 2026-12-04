import datetime as dt
import json
from pathlib import Path
import runpy
import unittest


knowledge = runpy.run_path(str(Path(__file__).with_name('knowledge-base.py')))
TODAY = dt.date(2026, 12, 1)
EMPTY = {'version': 1, 'items': []}


class KnowledgeBaseTest(unittest.TestCase):
    def test_catalogue_is_valid_and_merging_same_content_is_idempotent(self):
        existing = json.loads(knowledge['CATALOGUE'].read_text(encoding='utf-8'))
        self.assertTrue(existing['items'])
        self.assertEqual(knowledge['merge'](existing, existing['items'], dt.date.today()), existing)

    def test_drafts_future_reviews_and_lookalike_source_hosts_are_rejected(self):
        note = json.loads(knowledge['CATALOGUE'].read_text(encoding='utf-8'))['items'][0]
        for candidate in (
            {k: v for k, v in note.items() if k != 'reviewedOn'},
            {**note, 'reviewedOn': '2027-01-01'},
            {**note, 'sources': [{'label': 'Fake', 'url': 'https://whc.unesco.org.invalid/en/list/91'}]},
            {**note, 'sources': [{'label': 'Fake', 'url': 'https://whc.unesco.org/en/list/91?q=payload'}]},
        ):
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                knowledge['merge'](EMPTY, [candidate], TODAY)

    def test_wikipedia_requires_a_permanent_revision(self):
        self.assertTrue(knowledge['source_url']('https://is.wikipedia.org/w/index.php?oldid=42'))
        self.assertFalse(knowledge['source_url']('https://is.wikipedia.org/wiki/Test'))
        self.assertFalse(knowledge['source_url']('https://is.wikipedia.org/w/index.php?oldid=42&other=1'))

    def test_all_six_categories_prepare_only_public_fields_and_leave_unknown_ids_unmatched(self):
        kinds = ('sight', 'event', 'food', 'walking_trail', 'webcam', 'practical')
        rows = [{'kind': kind, 'name': kind, 'source': 'https://www.openstreetmap.org/node/42',
                 'tripId': 'private', 'description': 'unverified', 'wikidata': 'Q42' if i else 'wrong'}
                for i, kind in enumerate(kinds)]
        prepared = list(knowledge['candidates'](rows))
        self.assertEqual({row['category'] for row in prepared}, set(knowledge['SECTIONS']))
        self.assertTrue(all(set(row) == {'category', 'name', 'source', 'qid'} for row in prepared))
        self.assertIsNone(prepared[0]['qid'])

    def test_dated_review_hints_require_unambiguous_sourced_year(self):
        def claim(year):
            return {'rank': 'normal', 'mainsnak': {'snaktype': 'value', 'datavalue': {'value': {
                'time': f'+{year}-01-01T00:00:00Z', 'precision': 9,
                'calendarmodel': 'http://www.wikidata.org/entity/Q1985727',
            }}}, 'references': [{'snaks': {'P248': [{'datavalue': {'value': {'id': 'Q123'}}}]}}]}
        entity = {'claims': {'P571': [claim(1815)], 'P1619': [claim(1815), claim(1816)]}}
        self.assertEqual(list(knowledge['dated_evidence']('Q42', entity, TODAY)), [
            {'label': 'Upphafsár', 'year': 1815, 'source': 'https://www.wikidata.org/wiki/Q42#P571'},
        ])
