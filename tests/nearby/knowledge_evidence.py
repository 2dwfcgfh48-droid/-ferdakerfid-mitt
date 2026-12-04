"""Bounded local queue of public discovery records awaiting source review."""

from contextlib import closing
import datetime as dt
import re
import sqlite3
from urllib.parse import parse_qsl, urlsplit


CATEGORIES = {
    'sights': {'sight'}, 'events': {'event', 'market'}, 'food': {'food'},
    'outdoors': {'walking', 'walking_trail', 'bicycle_trail', 'bicycle_rental', 'boat_rental', 'nature_reserve'},
    'webcams': {'webcam'}, 'practical': {'practical'},
}
HOSTS = {
    'www.openstreetmap.org', 'opentripmap.com', 'en.wikipedia.org', 'windy.com', 'www.windy.com',
    'openagenda.com', 'www.openagenda.com', 'www.paris.fr', 'tapahtumat.hel.fi',
    'data.toulouse-metropole.fr', 'opendata.brussels.be', 'marches.bruxelles.be',
    'markten.brussel.be', 'api3.geo.admin.ch', 'geo.brest-metropole.fr', 'data.wien.gv.at',
}


def candidate(category, row):
    if row.get('kind') not in CATEGORIES.get(category, ()) or row.get('stale'):
        return None
    name, source = row.get('name'), row.get('source')
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 200 or not isinstance(source, str) or len(source) > 500:
        return None
    try:
        url = urlsplit(source)
        query = parse_qsl(url.query, max_num_fields=15)
    except ValueError:
        return None
    if (url.scheme != 'https' or url.netloc not in HOSTS or url.fragment or
            any(re.sub(r'[^a-z]', '', key.lower()) in {'apikey', 'token', 'key', 'accesstoken', 'password', 'auth'}
                for key, _ in query)):
        return None
    country, qid = row.get('country'), row.get('wikidata')
    return (category, source, name.strip(), row['kind'],
            country if isinstance(country, str) and re.fullmatch(r'[A-Z]{2}', country) else '',
            qid if isinstance(qid, str) and re.fullmatch(r'Q[1-9][0-9]{0,14}', qid) else None)


class EvidenceQueue:
    def __init__(self, path, limit=2000):
        self.path = path
        self.limit = limit
        with closing(self.connect()) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS evidence (
                    category TEXT NOT NULL, source TEXT NOT NULL, name TEXT NOT NULL,
                    kind TEXT NOT NULL, country TEXT NOT NULL, qid TEXT, seen TEXT NOT NULL,
                    PRIMARY KEY (category, source)
                ) WITHOUT ROWID
            """)
            db.execute('CREATE INDEX IF NOT EXISTS evidence_seen ON evidence(seen, category, source)')

    def connect(self):
        return sqlite3.connect(self.path, timeout=0.15)

    def try_capture(self, category, rows, day):
        try:
            self.capture(category, rows, day)
        except (OSError, sqlite3.Error):
            pass  # An unavailable editorial queue must not break discovery.

    def capture(self, category, rows, day):
        values = [(*row, day.isoformat()) for item in rows[:100]
                  if (row := candidate(category, item)) is not None]
        if not values:
            return
        with closing(self.connect()) as db, db:
            db.executemany("""
                INSERT INTO evidence VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(category, source) DO UPDATE SET name=excluded.name,
                    kind=excluded.kind, country=excluded.country, qid=excluded.qid, seen=excluded.seen
                WHERE excluded.seen >= evidence.seen AND (
                    name != excluded.name OR kind != excluded.kind OR country != excluded.country OR
                    qid IS NOT excluded.qid OR seen != excluded.seen
                )
            """, values)
            db.execute('DELETE FROM evidence WHERE seen < ?', ((day - dt.timedelta(days=120)).isoformat(),))
            db.execute("""
                DELETE FROM evidence WHERE (category, source) IN (
                    SELECT category, source FROM evidence ORDER BY seen DESC, category, source LIMIT -1 OFFSET ?
                )
            """, (self.limit,))

    def entries(self, limit=100):
        with closing(self.connect()) as db, db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute("""
                SELECT category, source, name, kind, country, qid, seen
                FROM evidence ORDER BY seen DESC, category, source LIMIT ?
            """, (limit,))]
