import datetime as dt
from io import BytesIO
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

    def test_translation_uses_one_fixed_public_sample_from_each_language(self):
        samples = hosted['samples_for']('translate')
        self.assertEqual([row['language'] for row in samples], ['en', 'fr', 'es', 'ja'])
        env = {'CLOUDFLARE_API_TOKEN': 'fixture-key', 'CLOUDFLARE_ACCOUNT_ID': 'a' * 32}
        request = hosted['request_for']('cloudflare', samples[2], env)
        body = json.loads(request.data)
        self.assertTrue(request.full_url.startswith('https://api.cloudflare.com/'))
        self.assertTrue(request.full_url.endswith('/@cf/google/gemma-4-26b-a4b-it'))
        self.assertEqual(body['max_completion_tokens'], 400)
        self.assertIn('Translate this text', body['messages'][0]['content'])
        self.assertEqual(body['messages'][1]['content'], samples[2]['facts'][0])
        good = 'Árið 1962 var Museo Nacional del Prado lýst sögulegt og listrænt minnismerki.'
        wrong = good.replace('1962', '1963')
        self.assertTrue(hosted['output_checks'](samples[2], good)['passed_mechanical_checks'])
        self.assertFalse(hosted['output_checks'](samples[2], wrong)['passed_mechanical_checks'])

    def test_four_calls_per_provider_and_day_are_reserved_before_network(self):
        day = dt.date(2026, 12, 1)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'budget.sqlite'
            self.assertEqual([hosted['reserve'](path, 'gemini', day) for _ in range(5)], [True] * 4 + [False])
            self.assertTrue(hosted['reserve'](path, 'groq', day))
            self.assertTrue(hosted['reserve'](path, 'gemini', day + dt.timedelta(days=1)))

    def test_cloudflare_response_retains_usage_without_upstream_error_details(self):
        class Reply(BytesIO):
            headers = {'retry-after': '30', 'authorization': 'fixture-key'}

        class Opener:
            def __init__(self, data):
                self.data = data

            def open(self, request, timeout):
                return Reply(json.dumps(self.data).encode())

        sample = hosted['samples_for']('translate')[0]
        request = hosted['request_for']('cloudflare', sample,
                                         {'CLOUDFLARE_API_TOKEN': 'fixture-key', 'CLOUDFLARE_ACCOUNT_ID': 'a' * 32})
        output = 'Róm var miðstöð lýðveldisins og síðar keisaraveldisins.'
        choice = {'message': {'content': output, 'reasoning_content': 'private reasoning'}, 'finish_reason': 'stop'}
        reply = {'choices': [choice], 'usage': {'total_tokens': 21}}
        success = hosted['execute']('cloudflare', request, Opener({'success': True, 'result': reply}))
        self.assertEqual(success['output'], output)
        self.assertEqual(success['usage'], {'total_tokens': 21})
        self.assertEqual(success['quota'], {'retry-after': '30'})
        choice['finish_reason'] = 'length'
        truncated = hosted['execute']('cloudflare', request, Opener({'success': True, 'result': reply}))
        self.assertEqual(truncated, {'status': 'truncated_response'})
        rejected = hosted['execute']('cloudflare', request,
                                      Opener({'success': False, 'result': reply, 'errors': ['fixture-key']}))
        self.assertEqual(rejected, {'status': 'provider_error'})

    def test_credentials_are_only_in_request_headers(self):
        sample = json.loads(hosted['grounded']['SAMPLES'].read_text(encoding='utf-8'))[0]
        environment = dict.fromkeys(('GEMINI_API_KEY', 'GROQ_API_KEY', 'CLOUDFLARE_API_TOKEN'), 'fixture-key')
        environment['CLOUDFLARE_ACCOUNT_ID'] = 'a' * 32
        for provider in hosted['MODELS']:
            request = hosted['request_for'](provider, sample, environment)
            self.assertNotIn('fixture-key', request.full_url)
            self.assertNotIn(b'fixture-key', request.data)
