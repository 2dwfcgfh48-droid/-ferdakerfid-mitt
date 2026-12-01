"""Optional translation to Icelandic through local models or an existing Azure F0 resource."""

from collections import OrderedDict
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import socket
from threading import Lock
from time import monotonic
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPRedirectHandler, Request


MAX_TEXT = 750
MAX_BATCH = 8
MAX_BODY = 28_000
LANGUAGES = {'en', 'it', 'es', 'fr', 'de', 'pt', 'da', 'hu', 'ja', 'nl', 'sv'}
AZURE_LIMIT = 100_000
RULESET = 'icelandic-165'
HISTORICAL_TERMS = (
    (r'\b(?:republic|république|república|repubblica)\b', r'lýðveld'),
    (r'\b(?:empire|imperio|impero)\b', r'(?<!lýð)veld[ia]|keisaradæm'),
    (r'\b(?:according to legend|selon la légende|según la leyenda|secondo la leggenda)\b',
     r'þjóðsög|þjóðsögn|arfsögn|sagan segir|munnmæl|samkvæmt sög'),
    (r'(?<!\w)(?:b\.?\s*c\.?(?:e\.?)?|av\.\s*j\.-c\.|a\.\s*c\.)(?!\w)',
     r'f\.\s*kr\.|fyrir krist'),
    (r'\b(?:world heritage site|site du patrimoine mondial|patrimonio mundial)\b',
     r'heimsminja(?!safn)|heimsminjaskrá'),
)


@contextmanager
def cache_db(path):
    try:
        import sqlite3
    except ImportError as error:
        raise OSError('SQLite support is required for the translation cache') from error

    try:
        with closing(sqlite3.connect(path)) as db, db:
            yield db
    except sqlite3.Error as error:
        raise OSError('Translation cache unavailable') from error


class LocalTranslator:
    def __init__(self, translate=None, *, providers=(), cache_path=None, reviewer=None):
        self.providers = [(set(LANGUAGES), lambda _, texts: translate(texts))] if translate else list(providers)
        self.cache = OrderedDict()
        self.retry = OrderedDict()
        self.cache_path = cache_path
        self.reviewer = reviewer
        self.lock = Lock()

    @classmethod
    def from_directory(cls, directory):
        return cls(local_model(directory))

    def batch(self, texts, source='en', names=()):
        if not self.lock.acquire(blocking=False):
            return None
        try:
            keys = {text: cache_key(text, source, names, self.reviewer is not None) for text in texts}
            now = monotonic()
            missing = {text for text, key in keys.items() if key not in self.cache and self.retry.get(key, 0) <= now}
            if self.cache_path and missing:
                with cache_db(self.cache_path) as db:
                    self.initialize(db)
                    for text in list(missing):
                        row = db.execute('SELECT value FROM translations WHERE key=?', (keys[text],)).fetchone()
                        if row and valid_translation(text, row[0], names):
                            self.cache[keys[text]] = row[0]
                            missing.remove(text)
            pending = [text for text in keys if text in missing]
            accepted = {}
            for languages, provider in self.providers:
                if not pending or source not in languages:
                    continue
                try:
                    outputs = provider(source, pending)
                except (OSError, RuntimeError, TypeError, ValueError):
                    continue
                if not isinstance(outputs, (list, tuple)) or len(outputs) != len(pending):
                    continue
                for text, translated in zip(pending, outputs):
                    if valid_translation(text, translated, names) and self.accepts_language(translated):
                        accepted[text] = translated.strip()
                pending = [text for text in pending if text not in accepted]
            if self.cache_path and accepted:
                with cache_db(self.cache_path) as db:
                    db.executemany('INSERT OR REPLACE INTO translations(key,value) VALUES (?,?)',
                                   [(keys[text], output) for text, output in accepted.items()])
                    db.execute('DELETE FROM translations WHERE rowid IN '
                               '(SELECT rowid FROM translations ORDER BY rowid DESC LIMIT -1 OFFSET 4096)')
            for text, output in accepted.items():
                self.cache[keys[text]] = output
            for text in pending:
                self.retry[keys[text]] = now + 60
                self.retry.move_to_end(keys[text])
            result = [self.cache.get(keys[text]) for text in texts]
            for key in keys.values():
                if key in self.cache:
                    self.cache.move_to_end(key)
            while len(self.cache) > 512:
                self.cache.popitem(last=False)
            while len(self.retry) > 512:
                self.retry.popitem(last=False)
            return result
        finally:
            self.lock.release()

    @staticmethod
    def initialize(db):
        db.execute('CREATE TABLE IF NOT EXISTS translations (key TEXT UNIQUE, value TEXT NOT NULL)')

    def accepts_language(self, text):
        if self.reviewer is None:
            return True
        try:
            return self.reviewer(text)
        except (OSError, RuntimeError, TypeError, ValueError):
            return False


def cache_key(text, source, names, reviewed=False):
    relevant = sorted(name.casefold() for name in names if name.casefold() in text.casefold())
    return sha256(json.dumps([RULESET, source, relevant, reviewed, text], ensure_ascii=False).encode()).hexdigest()


def valid_translation(text, translated, names):
    if not isinstance(translated, str) or not translated.strip() or len(translated) > 1500:
        return False
    normalized = translated.casefold().strip()
    if any(re.search(source, text, re.IGNORECASE) and not re.search(target, normalized)
           for source, target in HISTORICAL_TERMS):
        return False
    if re.search(r'\ber\s+\d+(?:[.,]\d+)?\s+metra hæð\b', normalized):
        return False
    return (normalized != text.casefold().strip() and
            re.findall(r'\d', text) == re.findall(r'\d', translated) and
            all(name.casefold() in normalized for name in names if name.casefold() in text.casefold()))


def local_model(directory):
    import ctranslate2
    import sentencepiece

    root = Path(directory)
    engine = ctranslate2.Translator(str(root), device='cpu', intra_threads=2)
    source = sentencepiece.SentencePieceProcessor(model_file=str(root / 'source.spm'))
    target = sentencepiece.SentencePieceProcessor(model_file=str(root / 'target.spm'))

    def infer(texts):
        inputs = [tokens + ['</s>'] for tokens in source.encode(texts, out_type=str)]
        result = engine.translate_batch(inputs, beam_size=3, max_input_length=512,
                                        max_decoding_length=512)
        return [target.decode(row.hypotheses[0]) for row in result]

    return infer


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *_args, **_kwargs):
        return None


def azure_f0(cache_path, key, region, *, opener=None):
    opener = opener or build_opener(NoRedirects()).open
    blocked_until = 0

    def translate(source, texts):
        nonlocal blocked_until
        if monotonic() < blocked_until:
            return [None] * len(texts)
        month = datetime.now(timezone.utc).strftime('%Y-%m')
        count = sum(len(text) for text in texts)
        with cache_db(cache_path) as db:
            db.execute('CREATE TABLE IF NOT EXISTS azure_quota (month TEXT PRIMARY KEY, used INTEGER NOT NULL)')
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT used FROM azure_quota WHERE month=?', (month,)).fetchone()
            if (row[0] if row else 0) + count > AZURE_LIMIT:
                return [None] * len(texts)
            db.execute('INSERT INTO azure_quota VALUES (?,?) ON CONFLICT(month) DO UPDATE SET used=used+excluded.used',
                       (month, count))
        url = 'https://api.cognitive.microsofttranslator.com/translate?' + urlencode(
            {'api-version': '3.0', 'from': source, 'to': 'is'}
        )
        headers = {'Content-Type': 'application/json', 'Ocp-Apim-Subscription-Key': key}
        if region:
            headers['Ocp-Apim-Subscription-Region'] = region
        data = json.dumps([{'Text': text} for text in texts]).encode()
        try:
            with opener(Request(url, data=data, headers=headers), timeout=6) as response:
                result = json.loads(response.read(32000))
            return [next((row['text'] for row in item['translations'] if row['to'] == 'is'), None)
                    for item in result]
        except HTTPError as error:
            if error.code in {429, 503}:
                wait = error.headers.get('Retry-After', '')
                blocked_until = monotonic() + (min(3600, max(60, int(wait))) if wait.isdecimal() and len(wait) < 6 else 60)
            return [None] * len(texts)
        except (URLError, KeyError, ValueError, TypeError):
            return [None] * len(texts)
    return translate


def add_options(parser):
    parser.add_argument('--translation-model', type=Path, help='Local English to Icelandic model.')
    parser.add_argument('--translation-pair', action='append', default=[], metavar='LANG=DIR')
    parser.add_argument('--translation-cache', type=Path)
    parser.add_argument('--translation-azure-f0', action='store_true',
                        help='Use an existing Azure F0 resource as a fallback.')
    parser.add_argument('--translation-review', action='store_true',
                        help='Enable local GreynirCorrect grammar checks.')


def configure(args, env=os.environ):
    providers = []
    pairs = {'en': args.translation_model} if args.translation_model else {}
    for spec in args.translation_pair:
        code, _, path = spec.partition('=')
        if code not in LANGUAGES or not path or code in pairs:
            raise ValueError('Expected a unique translation pair LANG=DIR')
        pairs[code] = Path(path)
    for code, path in pairs.items():
        model = local_model(path)
        providers.append(({code}, lambda _, texts, model=model: model(texts)))
    if args.translation_azure_f0:
        key = env.get('AZURE_TRANSLATOR_F0_KEY', '').strip()
        if not key or not args.translation_cache:
            raise ValueError('Azure F0 requires AZURE_TRANSLATOR_F0_KEY and a local --translation-cache')
        providers.append((LANGUAGES, azure_f0(args.translation_cache, key, env.get('AZURE_TRANSLATOR_REGION', ''))))
    reviewer = None
    if (providers or args.translation_cache) and args.translation_review:
        from reynir_correct import GreynirCorrectAPI
        engine = GreynirCorrectAPI.from_options()

        def reviewer(text):
            result = engine.correct(text)
            return bool(result.sentences) and not any(
                annotation.code.startswith(('P_WRONG_CASE', 'P_WRONG_OP_CASE'))
                for sentence in result.sentences for annotation in (sentence.annotations or [])
            )

    if providers or args.translation_cache:
        return LocalTranslator(providers=providers, cache_path=args.translation_cache, reviewer=reviewer)
    return None


def handle_translation(handler, translator, origin=None):
    def send(status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode()
        handler.send_response(status)
        handler.send_header('Content-Type', 'application/json; charset=utf-8')
        handler.send_header('Cache-Control', 'no-store')
        handler.send_header('X-Content-Type-Options', 'nosniff')
        if origin:
            handler.send_header('Access-Control-Allow-Origin', origin)
            handler.send_header('Vary', 'Origin')
        handler.send_header('Content-Length', str(len(data)))
        handler.end_headers()
        handler.wfile.write(data)

    if origin and handler.headers.get_all('Origin') != [origin]:
        handler.send_error(403)
        return
    if not translator:
        send(404, {})
        return
    try:
        length = int(handler.headers.get('Content-Length', '0'))
        if not 0 < length <= MAX_BODY or handler.headers.get_content_type() != 'text/plain':
            raise ValueError
        handler.connection.settimeout(5)
        data = json.loads(handler.rfile.read(length))
        texts = data['texts']
        source, names = data.get('source', 'en'), data.get('names', [])
        if (set(data) - {'texts', 'source', 'names'} or source not in LANGUAGES or
                not isinstance(names, list) or len(names) > 12 or
                any(not isinstance(name, str) or not 2 <= len(name) <= 80 for name in names) or
                not isinstance(texts, list) or not 1 <= len(texts) <= MAX_BATCH or
                any(not isinstance(text, str) or not 1 <= len(text) <= MAX_TEXT or not text.strip()
                    for text in texts)):
            raise ValueError
    except (socket.timeout, TypeError, KeyError, ValueError):
        send(400, {})
        return
    try:
        result = translator.batch(texts, source, names)
    except (OSError, RuntimeError, ValueError, TypeError):
        result = None
    send(503 if result is None else 200, {} if result is None else {'language': 'is', 'texts': result})
