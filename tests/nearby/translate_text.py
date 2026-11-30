"""Optional English-to-Icelandic translation using a model installed on this machine."""

from collections import OrderedDict
import json
from pathlib import Path
import re
import socket
from threading import Lock


MAX_TEXT = 750
MAX_BATCH = 8
MAX_BODY = 8192


class LocalTranslator:
    def __init__(self, translate):
        self.translate = translate
        self.cache = OrderedDict()
        self.lock = Lock()

    @classmethod
    def from_directory(cls, directory):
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

        return cls(infer)

    def batch(self, texts):
        if not self.lock.acquire(blocking=False):
            return None
        try:
            missing = list(dict.fromkeys(text for text in texts if text not in self.cache))
            if missing:
                outputs = self.translate(missing)
                if len(outputs) != len(missing):
                    raise ValueError('Incorrect translation response length')
                for text, translated in zip(missing, outputs):
                    translated = translated.strip()
                    # Reject unchanged prose, lost/added digits and malformed responses.
                    original_digits = re.findall(r'\d', text)
                    if (not translated or len(translated) > 1500 or
                            translated.casefold() == text.casefold() or
                            re.findall(r'\d', translated) != original_digits):
                        translated = None
                    self.cache[text] = translated
            result = [self.cache[text] for text in texts]
            for text in texts:
                self.cache.move_to_end(text)
            while len(self.cache) > 512:
                self.cache.popitem(last=False)
            return result
        finally:
            self.lock.release()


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
        if (set(data) != {'texts'} or not isinstance(texts, list) or not 1 <= len(texts) <= MAX_BATCH or
                any(not isinstance(text, str) or not 1 <= len(text) <= MAX_TEXT or not text.strip()
                    for text in texts)):
            raise ValueError
    except (socket.timeout, TypeError, KeyError, ValueError):
        send(400, {})
        return
    try:
        result = translator.batch(texts)
    except (RuntimeError, ValueError, TypeError):
        result = None
    send(503 if result is None else 200, {} if result is None else {'language': 'is', 'texts': result})
