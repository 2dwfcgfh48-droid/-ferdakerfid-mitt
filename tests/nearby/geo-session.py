"""One opt-in PR45 probe. Requires the isolated user's password, never an admin key."""
from datetime import datetime, timezone
from getpass import getpass
from pathlib import Path
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, HTTPRedirectHandler, build_opener

PROJECT = 'https://omvfsaokykpclzecfqlw.supabase.co'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def probe(call, password):
    session = call('/auth/v1/token?grant_type=password', dict(email=EMAIL, password=password))
    if session['user']['id'] != USER:
        raise SystemExit('Wrong test identity')
    token = session['access_token']
    rows = call('/rest/v1/trips?select=id&owner_id=eq.' + USER + '&id=eq.' + TRIP, None, token)
    if rows != [{'id': TRIP}]:
        raise SystemExit('No access to isolated trip')
    day = datetime.now(timezone.utc).date().isoformat()
    data = call('/functions/v1/nearby-supplement', dict(trip_id=TRIP, category='events',
        subtype='market', country='DK', center=[12.57,55.68], radius_km=5, start=day, end=day), token)
    items = data['items']
    print(json.dumps(dict(feed=data['feeds']['geoapify_markets'], results=len(items),
        stale=sum(bool(x.get('stale')) for x in items),
        with_goods=sum(bool(x.get('offerings')) for x in items),
        with_description=sum(bool(x.get('description')) for x in items),
        with_wikidata=sum(bool(x.get('wikidata')) for x in items),
        products=sorted({code for x in items for code in x.get('offerings', [])})),ensure_ascii=False))


if __name__ == '__main__':
    from uuid import UUID
    if not sys.stdin.isatty():
        raise SystemExit('Use an interactive terminal')
    USER = str(UUID(input('PR45 test user UUID: ').strip()))
    TRIP = str(UUID(input('PR45 isolated trip UUID: ').strip()))
    EMAIL = f'pr45-{USER}@example.invalid'
    html = (Path(__file__).resolve().parents[2]/'index.html').read_text()
    key = re.search(r"const SUPABASE_KEY='(sb_publishable_[^']+)'",html)[1]
    client = build_opener(NoRedirect)

    def call(path, body, token=None):
        headers = {'apikey':key,'Content-Type':'application/json'}
        if token:
            headers['Authorization'] = 'Bearer '+token
        req = Request(PROJECT+path, json.dumps(body).encode() if body else None, headers)
        try:
            with client.open(req,timeout=20) as response:
                print(path.split('/')[1], 'HTTP', response.status)
                return json.load(response)
        except HTTPError as error:
            raise SystemExit(f'{path.split("/")[1]} HTTP {error.code}')
        except (URLError,TimeoutError):
            raise SystemExit('Connection failed. Check logs before retrying.')

    probe(call,getpass('PR45 test password: '))
