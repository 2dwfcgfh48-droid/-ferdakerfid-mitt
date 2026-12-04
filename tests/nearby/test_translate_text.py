import argparse
import json
from pathlib import Path
import tempfile
import unittest

import translate_text as translation


class TranslationTest(unittest.TestCase):
    def test_cloud_translation_cannot_start_under_zero_cost_rule(self):
        parser = argparse.ArgumentParser()
        translation.add_options(parser)
        with self.assertRaisesRegex(ValueError, 'zero additional operating cost'):
            translation.configure(parser.parse_args(['--translation-azure-f0']))

    def test_historical_distinctions_are_preserved_before_cache(self):
        cases = [
            ('The city became the centre of the Roman Republic and later the Roman Empire.',
             'Borgin varð miðstöð Rómaveldis og síðar Rómaveldis.',
             'Borgin varð miðstöð rómverska lýðveldisins og síðar Rómaveldis.'),
            ('The city became the centre of the Roman Republic and later the Roman Empire.',
             'Borgin varð miðstöð rómverska lýðveldisins og síðar rómverska lýðveldisins.',
             'Borgin varð miðstöð rómverska lýðveldisins og síðar Rómaveldis.'),
            ('Selon la légende, la ville fut fondée en 753 av. J.-C.',
             'Borgin var stofnuð árið 753.',
             'Sagan segir að borgin hafi verið stofnuð árið 753 f.Kr.'),
            ('The ruins are part of a World Heritage site.',
             'Rústirnar eru hluti af heimsminjasafni.',
             'Rústirnar eru hluti af heimsminjasvæði.'),
            ('塔は333メートルです。', 'Turninn er 333 metra hæð.', 'Turninn er 333 metra hár.'),
        ]
        for original, wrong, correct in cases:
            with self.subTest(correct=correct):
                self.assertFalse(translation.valid_translation(original, wrong, ()))
                self.assertTrue(translation.valid_translation(original, correct, ()))

    def test_fallback_validates_names_dates_and_selected_language(self):
        first = []
        second = []

        def provider_one(source, texts):
            first.append((source, texts))
            return ['Safnið opnaði árið 1818.', 'Antonio Rossi opnaði húsið árið 1870.']

        def provider_two(source, texts):
            second.append((source, texts))
            return ['Museo del Prado opnaði árið 1819.']

        engine = translation.LocalTranslator(providers=[
            ({'es'}, provider_one), ({'es', 'it'}, provider_two),
        ])
        texts = ['Museo del Prado abrió en 1819.', 'Antonio Rossi inauguró la casa en 1870.']
        expected = ['Museo del Prado opnaði árið 1819.', 'Antonio Rossi opnaði húsið árið 1870.']
        self.assertEqual(engine.batch(texts, 'es', ['Museo del Prado', 'Antonio Rossi']), expected)
        self.assertEqual(first, [('es', texts)])
        self.assertEqual(second, [('es', texts[:1])])
        self.assertEqual(engine.batch(texts[:1], 'it', ['Museo del Prado']), expected[:1])
        self.assertEqual(second[-1][0], 'it')

    def test_disk_cache_survives_restart_without_reusing_unreviewed_answers(self):
        text = 'La casa inaugurata da Antonio Rossi nel 1890.'
        accepted = 'Húsið var opnað af Antonio Rossi árið 1890.'
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / 'cache.sqlite3'
            first = translation.LocalTranslator(providers=[({'it'}, lambda _source, _text: [accepted])],
                                                cache_path=database)
            self.assertEqual(first.batch([text], 'it', ['Antonio Rossi']), [accepted])
            second = translation.LocalTranslator(cache_path=database)
            self.assertEqual(second.batch([text], 'it', ['Antonio Rossi']), [accepted])
            self.assertEqual(second.batch([text], 'es', ['Antonio Rossi']), [None])
            reviewed = translation.LocalTranslator(cache_path=database, reviewer=lambda text: False)
            self.assertEqual(reviewed.batch([text], 'it', ['Antonio Rossi']), [None])

    def test_azure_f0_sends_source_language_and_respects_disk_budget(self):
        calls = []

        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def read(self, _):
                return json.dumps([{'translations': [{'to': 'is', 'text': 'Gamla borgin.'}]}]).encode()

        def open_request(request, timeout):
            calls.append((request.full_url, json.loads(request.data), timeout))
            return Response()

        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / 'cache.sqlite3'
            provider = translation.azure_f0(database, 'fixture-key', '', opener=open_request)
            self.assertEqual(provider('fr', ['La vieille ville.']), ['Gamla borgin.'])
            self.assertEqual(calls[0][1], [{'Text': 'La vieille ville.'}])
            self.assertIn('from=fr&to=is', calls[0][0])
            with translation.cache_db(database) as db:
                db.execute('UPDATE azure_quota SET used=?', (translation.AZURE_LIMIT,))
            self.assertEqual(provider('fr', ['La ville.']), [None])
            self.assertEqual(len(calls), 1)
