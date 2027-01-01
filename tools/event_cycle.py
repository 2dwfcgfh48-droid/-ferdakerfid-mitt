"""One local UTC cycle. Writes review material only, outside the application."""
import datetime as dt
from email.utils import parsedate_to_datetime
import fcntl
from http.client import HTTPException
import json
from pathlib import Path
import sys
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPRedirectHandler

import event_guard
import regional
from refresh_open import download
from stage_content import compare


class Direct(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Unavailable(Exception):
    """Preserve service errors even through the Paris parser."""


def save(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2) + '\n')
    tmp.replace(path)


def retry_after(header):
    if not header:
        return 0
    if header.isascii() and header.isdigit():
        return time.time() + int(header)
    return parsedate_to_datetime(header).timestamp()


class Requests:
    def __init__(self, name, opener, state, persist):
        self.open = opener
        self.state = state
        self.persist = persist
        self.calls = 0
        self.limit = 6 if name == 'hub' else 2
        self.retries = 0

    def __call__(self, url, target, **kwargs):
        # Metadata needs a complete HTTP response, but may be cached longer than events.
        kwargs.setdefault('guard', lambda headers, now: None)
        while True:
            if self.calls >= self.limit + self.retries:
                raise Unavailable('request_limit')
            self.calls += 1
            try:
                return download(url, target, opener=self.open, timeout=20, **kwargs)
            except HTTPError as error:
                error.close()
                reason = f'http_{error.code}'
                delay = (error.headers or {}).get('Retry-After')
                if delay or error.code == 429:
                    until = time.time() + 86400
                    try:
                        until = max(until, retry_after(delay))
                    except (ValueError, TypeError, OverflowError):
                        pass
                    self.state['until'] = until
                    self.persist()
                    raise Unavailable(reason) from error
                if error.code not in (502, 503, 504):
                    raise Unavailable(reason) from error
            except (OSError, HTTPException) as error:
                reason = 'timeout' if isinstance(getattr(error,'reason',error), TimeoutError) else 'network'
            if self.retries:
                raise Unavailable(reason)
            self.retries += 1
            time.sleep(3)


def cycle(work, root=regional.ROOT, opener=None):
    work = work.resolve()
    if work.is_relative_to(root.resolve()):
        raise ValueError('Use private storage outside the checkout')
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (work/'cycle.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return run(work, root, opener or build_opener(Direct).open)


def run(work, root, opener):
    today = regional.TODAY
    out = work/str(today)
    out.mkdir()  # One reservation per UTC day, even after a crash.
    path = work/'state.json'
    state = json.loads(path.read_text()) if path.exists() else {}
    def persist():
        save(path, state)

    report = {}
    failed = False
    for name, reader in regional.EVENT_READERS.items():
        entry = state.setdefault(name, {})
        filename = f'nearby-{name}-events.json'
        previous = work/entry['last'] if 'last' in entry else root
        client = Requests(name, opener, entry, persist)
        try:
            if time.time() < entry.get('until', 0):
                raise Unavailable('cooldown')
            with tempfile.TemporaryDirectory() as folder:
                count = event_guard.stage(out, previous, name, lambda tmp: reader(tmp, client),
                                          Path(folder), today)
            old = json.loads((out/'previous'/filename).read_bytes())
            new = json.loads((out/filename).read_bytes())
            result = dict(status='review' if count else 'empty', count=count,
                          delta=compare(old,new)['items'],
                          removed=sorted({r['id'] for r in old['items']} - {r['id'] for r in new['items']}))
            entry['last'] = out.name
            persist()
        except Unavailable as error:
            result = dict(status='unavailable', reason=str(error))
        except (ValueError, KeyError, TypeError, IndexError, AttributeError, StopIteration, OverflowError) as error:
            result = dict(status='invalid', reason=type(error).__name__ + ': ' + str(error)[:120])
        failed |= 'count' not in result
        ttl = event_guard.SOURCES[name][-1]
        last = entry.get('last')
        baseline = last or json.loads((root/filename).read_bytes())['reviewedOn']
        expiry = dt.date.fromisoformat(baseline) + dt.timedelta(days=ttl)
        report[name] = dict(result, calls=client.calls, retries=client.retries,
                            lastCandidate=last, validUntil=str(expiry), expired=expiry < today,
                            blockedUntil=entry.get('until'))
        save(out/'status.json', report)
        print(name, result['status'], client.calls, flush=True)
    save(out/'complete.json', dict(day=str(today), allPassed=not failed))
    return int(failed)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 -B tools/event_cycle.py PRIVATE_STATE_DIRECTORY')
    try:
        sys.exit(cycle(Path(sys.argv[1])))
    except (BlockingIOError, FileExistsError):
        sys.exit('Cycle already running or UTC day reserved')
