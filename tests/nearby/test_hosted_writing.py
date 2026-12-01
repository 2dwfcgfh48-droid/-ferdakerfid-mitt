import datetime as dt
import json
from pathlib import Path
import runpy
import tempfile
import unittest


hosted = runpy.run_path(str(Path(__file__).with_name('hosted-writing-benchmark.py')))


class HostedWritingTests(unittest.TestCase):
    def test_fallback_requires_exact_review_and_matching_numbers(self):
        sample = json.loads(hosted['grounded']['SAMPLES'].read_text(encoding='utf-8'))[-1]
        text = 'Tókýó-turninn er 333 metra hár stálturn sem var reistur árið 1958. Hann var skráður sem menningarminjar árið 2013.'
        reply = {'provider': 'groq', 'status': 'ok', 'model': hosted['MODELS']['groq'][0], 'output': text}
        digest = hosted['identity']('groq', sample, text)
        self.assertIs(hosted['eligible'](sample, [{**reply, 'provider': 'gemini'}, reply], {digest}), reply)
        changed = text.replace('1958', '1960')
        self.assertIsNone(hosted['eligible'](sample, [{**reply, 'output': changed}],
                                           {hosted['identity']('groq', sample, changed)}))
        self.assertIsNone(hosted['eligible'](sample, [reply], set()))

    def test_four_calls_per_provider_and_day_are_reserved_before_network(self):
        day = dt.date(2026, 12, 1)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'budget.sqlite'
            self.assertEqual([hosted['reserve'](path, 'gemini', day) for _ in range(5)], [True] * 4 + [False])
            self.assertTrue(hosted['reserve'](path, 'groq', day))
            self.assertTrue(hosted['reserve'](path, 'gemini', day + dt.timedelta(days=1)))

    def test_credentials_are_only_in_request_headers(self):
        sample = json.loads(hosted['grounded']['SAMPLES'].read_text(encoding='utf-8'))[0]
        environment = dict.fromkeys(('GEMINI_API_KEY', 'GROQ_API_KEY', 'CLOUDFLARE_API_TOKEN'), 'fixture-key')
        environment['CLOUDFLARE_ACCOUNT_ID'] = 'a' * 32
        for provider in hosted['MODELS']:
            request = hosted['request_for'](provider, sample, environment)
            self.assertNotIn('fixture-key', request.full_url)
            self.assertNotIn(b'fixture-key', request.data)
