"""Compare explicitly verified, billing-free provider accounts on public evidence only."""

import argparse
from contextlib import closing
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import sqlite3
from time import monotonic
from urllib.error import HTTPError, URLError
from urllib.request import Request


HERE = Path(__file__).parent
grounded = runpy.run_path(str(HERE / 'grounded-writing.py'))
probe = runpy.run_path(str(HERE / 'provider-probe.py'))
MODELS = {
    'gemini': ('gemini-3.8-flash', 'GEMINI_API_KEY'),
    'groq': ('qwen/qwen3.8-27b', 'GROQ_API_KEY'),
    'cloudflare': ('@cf/google/gemma-4-26b-a4b-it', 'CLOUDFLARE_API_TOKEN'),
}
QUOTA_HEADERS = ('x-ratelimit-limit-requests', 'x-ratelimit-remaining-requests',
                 'x-ratelimit-limit-tokens', 'x-ratelimit-remaining-tokens', 'retry-after')


def identity(provider, sample, output):
    data = [provider, MODELS[provider][0], sample['id'], sample['facts'], sample['sources'], output]
    return hashlib.sha256(json.dumps(data, ensure_ascii=False).encode()).hexdigest()


def samples_for(task):
    if task == 'compose':
        return json.loads(grounded['SAMPLES'].read_text(encoding='utf-8'))
    previous = runpy.run_path(str(HERE / 'translation-benchmark.py'))
    return [
        {'id': f'translation-{lang}', 'subject': '', 'facts': [original], 'sources': [reference],
         'checks': previous['FACTS'][index], 'numbers': sorted(set(re.findall(r'\d+', original))),
         'language': lang, 'names': names}
        for index, (lang, original, names, reference) in enumerate(previous['CASES'])
        if index in (1, 3, 4, 5)
    ]


def output_checks(sample, output):
    checks = grounded['facts_match'](output, sample)
    if 'language' in sample:
        from translate_text import valid_translation
        checks['passed_mechanical_checks'] = valid_translation(sample['facts'][0], output, sample['names'])
    return checks


def eligible(sample, results, approved):
    """Use the first exact response approved for the same facts and model."""
    for result in results:
        provider, output = result.get('provider'), result.get('output')
        if (provider not in MODELS or result.get('status') != 'ok' or
                result.get('model') != MODELS[provider][0] or not isinstance(output, str) or not output):
            continue
        check = output_checks(sample, output)
        if (all(check['mentions']) and check['numbers_exact'] and check.get('passed_mechanical_checks', True) and
                identity(provider, sample, output) in approved):
            return result
    return None


def request_for(provider, sample, env):
    model, key_name = MODELS[provider]
    key = env.get(key_name, '').strip()
    if not key:
        return None
    instructions = grounded['INSTRUCTION']
    notes = sample['subject'] + '\n' + '\n'.join(sample['facts'])
    if 'language' in sample:
        instructions = ('Translate this text into natural Icelandic. Preserve facts, names, dates, '
                        'qualifications and chronology. Add nothing. Return only the Icelandic paragraph.')
        notes = sample['facts'][0]
    messages = [{'role': 'system', 'content': instructions}, {'role': 'user', 'content': notes}]
    if provider == 'gemini':
        url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
        headers = {'x-goog-api-key': key}
        payload = {
            'systemInstruction': {'parts': [{'text': instructions}]},
            'contents': [{'parts': [{'text': notes}]}],
            'generationConfig': {'maxOutputTokens': 400, 'temperature': 0},
        }
    else:
        headers = {'Authorization': 'Bearer ' + key}
        payload = {'messages': messages, 'max_completion_tokens': 400, 'temperature': 0}
        if provider == 'groq':
            url = 'https://api.groq.com/openai/v1/chat/completions'
            payload['model'] = model
        else:
            account = env.get('CLOUDFLARE_ACCOUNT_ID', '')
            if not re.fullmatch(r'[a-f0-9]{32}', account):
                return None
            url = f'https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}'
    return Request(url, data=json.dumps(payload).encode(), method='POST',
                   headers={**headers, 'Content-Type': 'application/json'})


def reserve(path, provider, day):
    """Reserve before sending, including failures, at most four requests per UTC day."""
    with closing(sqlite3.connect(path, timeout=2)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS requests(day TEXT, provider TEXT, used INT, PRIMARY KEY(day,provider))')
        updated = db.execute("""
            INSERT INTO requests VALUES (?, ?, 1)
            ON CONFLICT(day, provider) DO UPDATE SET used=used+1 WHERE used < 4
        """, (day.isoformat(), provider))
        return updated.rowcount == 1


def execute(provider, request, opener):
    started = monotonic()
    try:
        with opener.open(request, timeout=30) as response:
            quota = {name: response.headers[name] for name in QUOTA_HEADERS
                     if re.fullmatch(r'\d{1,12}', response.headers.get(name, ''))}
            body = response.read(250_001)
            if len(body) > 250_000:
                raise ValueError('Provider response exceeds size limit')
            data = json.loads(body)
        if provider == 'gemini':
            output = ' '.join(part['text'] for part in data['candidates'][0]['content']['parts']
                              if not part.get('thought') and isinstance(part.get('text'), str))
            usage = data.get('usageMetadata', {})
        elif provider == 'groq':
            output = data['choices'][0]['message']['content']
            usage = data.get('usage', {})
        else:
            if data.get('success') is not True:
                return {'status': 'provider_error'}
            result = data['result']
            if 'choices' in result:
                choice = result['choices'][0]
                if choice.get('finish_reason') == 'length':
                    return {'status': 'truncated_response'}
                output = choice['message']['content']
            else:
                output = result['response']
            usage = result.get('usage', {})
        if not isinstance(output, str) or not output.strip() or len(output) > 5000:
            raise ValueError('No bounded text returned')
        return {'status': 'ok', 'output': output.strip(), 'quota': quota,
                'bytes_sent': len(request.data), 'seconds': round(monotonic() - started, 3),
                'usage': {k: v for k, v in usage.items() if type(v) is int}}
    except HTTPError as error:
        return {'status': f'http_{error.code}'}
    except URLError:
        return {'status': 'network_error'}
    except (ValueError, KeyError, IndexError, TypeError, AttributeError, OSError):
        return {'status': 'invalid_response'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verified-free', choices=MODELS, action='append', default=[],
                        help='Confirm this dedicated account has no billing attached. Recheck before each run.')
    parser.add_argument('--task', choices=['compose', 'translate'], default='compose')
    parser.add_argument('--budget-file', type=Path)
    parser.add_argument('--select-results', type=Path, help='Select from saved JSONL replies without calling providers')
    parser.add_argument('--approved-digests', type=Path, help='JSON array of independently approved reply digests')
    args = parser.parse_args()
    samples = samples_for(args.task)
    if args.select_results or args.approved_digests:
        if not args.select_results or not args.approved_digests or args.verified_free:
            parser.error('Select using both files in offline mode')
        results = [json.loads(line) for line in args.select_results.read_text(encoding='utf-8').splitlines()]
        approved = set(json.loads(args.approved_digests.read_text(encoding='utf-8')))
        for sample in samples:
            found = eligible(sample, [row for row in results if row.get('id') == sample['id']], approved)
            print(json.dumps(found or {'id': sample['id'], 'status': 'no_approved_reply'}, ensure_ascii=False))
        return
    if args.verified_free and not args.budget_file:
        parser.error('A persistent --budget-file is required for a live run')
    day = dt.datetime.now(dt.timezone.utc).date()
    from urllib.request import build_opener
    opener = build_opener(probe['NoRedirects']())
    for provider, (model, _) in MODELS.items():
        if provider not in args.verified_free:
            print(json.dumps({'provider': provider, 'status': 'free_plan_unverified'}))
            continue
        reviewer = None
        for sample in samples:
            request = request_for(provider, sample, os.environ)
            if request is None:
                result = {'status': 'missing_credentials'}
            else:
                if reviewer is None:
                    from reynir_correct import GreynirCorrectAPI
                    reviewer = GreynirCorrectAPI.from_options()
                if not reserve(args.budget_file, provider, day):
                    result = {'status': 'local_quota'}
                else:
                    result = execute(provider, request, opener)
            if result['status'] == 'ok':
                output = result['output']
                result.update(output_checks(sample, output),
                              review_digest=identity(provider, sample, output),
                              grammar_findings=[a.code for sentence in reviewer.correct(output).sentences
                                                for a in (sentence.annotations or [])])
            print(json.dumps({'provider': provider, 'model': model, 'id': sample['id'],
                              'sources': sample['sources'], **result}, ensure_ascii=False), flush=True)
            if result['status'] != 'ok':
                break


if __name__ == '__main__':
    main()
