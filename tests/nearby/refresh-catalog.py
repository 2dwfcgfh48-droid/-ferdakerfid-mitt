"""Refresh a public discovery catalogue from public coordinates and whitelisted APIs."""

import argparse
import datetime as dt
import fcntl
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import runpy
import tempfile
import urllib.error
import urllib.parse
from zoneinfo import ZoneInfo


probe = runpy.run_path(str(Path(__file__).with_name('provider-probe.py')))
MUNICIPAL = {
    'paris_events': ('fr', (48.8566, 2.3522), 'Europe/Paris'),
    'helsinki_events': ('fi', (60.1699, 24.9384), 'Europe/Helsinki'),
}
PLACES_SOURCES = ('geoapify_markets', 'geoapify_bicycles', 'geoapify_boats', 'geoapify_nature')


def area_arg(value):
    try:
        country, lat, lon = value.lower().split(',')
        lat, lon = float(lat), float(lon)
        if not re.fullmatch(r'[a-z]{2}', country) or not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError
        return country, lat, lon
    except ValueError as error:
        raise argparse.ArgumentTypeError('Expected CC,LATITUDE,LONGITUDE') from error


def local_day(value, zone):
    timestamp = probe['parse_timestamp'](value)
    if timestamp.utcoffset() is None:
        raise ValueError('Expected timezone-aware timestamp')
    return timestamp.astimezone(ZoneInfo(zone)).date()


def municipal_items(provider, payload, country, center, radius, first, last):
    zone = MUNICIPAL[provider][2]
    rows = payload['results' if provider == 'paris_events' else 'data']
    if not isinstance(rows, list):
        raise ValueError('Expected calendar rows')
    accepted = []
    for row in rows:
        try:
            if provider == 'paris_events':
                name, lat, lon, source, _, start = probe['candidate'](provider, row)
                end = local_day(row['date_end'], zone)
                if not re.fullmatch(r'/evenements/[a-z0-9-]+', urllib.parse.urlsplit(source).path):
                    continue
            else:
                ident = row['id']
                if (not re.fullmatch(r'helsinki:[a-z0-9]+', ident) or
                        row['event_status'] != 'EventScheduled' or row.get('super_event_type') or row.get('deleted')):
                    continue
                name = row['name'].get('fi') or row['name'].get('en') or row['name'].get('sv')
                if row['location']['position']['type'] != 'Point':
                    continue
                lon, lat = row['location']['position']['coordinates']
                start, end = (local_day(row[key], zone) for key in ('start_time', 'end_time'))
                source = 'https://tapahtumat.hel.fi/fi/tapahtumat/' + ident
            if not isinstance(name, str) or not name.strip() or len(name) > 250:
                continue
            if not probe['safe_link'](source) or start != end or not first <= start <= last:
                continue
            lat, lon = probe['parse_coordinates'](lat, lon)
            if (lat, lon) == (0, 0) or probe['distance'](center, lat, lon) > radius:
                continue
            accepted.append({'name': name.strip(), 'latitude': lat, 'longitude': lon,
                             'source': source, 'kind': 'event', 'country': country.upper(),
                             'dates': [start.isoformat()]})
        except (TypeError, KeyError, ValueError, AttributeError):
            continue
    return len(rows), accepted


def collect(provider, area, radius, today, fetch, env, first=None):
    country, lat, lon = area
    center = lat, lon
    key_name = probe['KEYS'].get(provider)
    key = env.get(key_name, '').strip() if key_name else ''
    if key_name and not key:
        return 'missing_key', []
    first = first or today
    end = today + dt.timedelta(days=30)
    category = 'events' if provider in MUNICIPAL or provider == 'geoapify_markets' else 'outdoors'
    endpoint, headers = probe['prepare'](provider, category, center, radius, first, end, key)
    try:
        payload = fetch(endpoint, headers)
        if provider in MUNICIPAL:
            count, rows = municipal_items(provider, payload, country, center, radius, first, end)
        else:
            count, places = probe['normalize'](
                provider, payload, center, radius, today, end, (country,) if country else (),
            )
            rows = [
                {'name': p['name'], 'latitude': p['latitude'], 'longitude': p['longitude'],
                 'source': p['source'], 'kind': kind, 'country': p['country'].upper(),
                 **{key: p[key] for key in ('wikidata', 'detailKind') if key in p}}
                for p in places for kind in p['kinds']
            ]
    except urllib.error.HTTPError as error:
        return f'http_{error.code}', []
    except (OSError, HTTPException):
        return 'network_error', []
    except (TypeError, ValueError, KeyError, AttributeError):
        return 'invalid_response', []
    if count and not rows:
        return 'invalid_items', []
    for row in rows:
        identity = json.dumps([row['kind'], row['source'], row.get('dates')])
        row.update(id=hashlib.sha256(identity.encode()).hexdigest()[:24], provider=provider,
                   validUntil=(today + dt.timedelta(days=2 if provider in MUNICIPAL else 7)).isoformat())
    return ('ok' if rows else 'empty'), rows


def refresh(previous, areas, radius, today, fetch=probe['read_json'], env=os.environ, only_sources=()):
    batches = {}
    for key, rows in previous.get('batches', {}).items():
        current = [row for row in rows if row['validUntil'] >= today.isoformat()]
        if current:
            batches[key] = current
    statuses = []
    blocked = set()
    for area in areas:
        country, lat, lon = area
        sources = list(PLACES_SOURCES)
        sources.extend(
            name for name, (cc, anchor, _) in MUNICIPAL.items()
            if cc == country and probe['distance'](anchor, lat, lon) <= 20000 + radius
        )
        for source in sources:
            if only_sources and source not in only_sources:
                continue
            batch = json.dumps([source, *area, radius], separators=(',', ':'))
            quota = probe['KEYS'].get(source, source)
            status, rows = ('skipped_after_429', []) if quota in blocked else collect(
                source, area, radius, today, fetch, env,
            )
            statuses.append((source, country.upper(), status, len(rows)))
            if status == 'http_429':
                blocked.add(quota)
            if status in ('ok', 'empty'):
                if rows:
                    batches[batch] = rows
                else:
                    batches.pop(batch, None)
    # A newer successful observation takes precedence over older overlapping batches.
    items = {}
    for rows in batches.values():
        for row in rows:
            existing = items.get(row['id'])
            if not existing or row['validUntil'] > existing['validUntil']:
                items[row['id']] = row
    return {'version': 1, 'reviewedOn': today.isoformat(), 'batches': batches,
            'items': sorted(items.values(), key=lambda row: row['id'])}, statuses


def update_catalog(args):
    previous = {}
    if args.output.exists():
        previous = json.loads(args.output.read_text(encoding='utf-8'))
        if not isinstance(previous, dict) or previous.get('version') != 1 or not isinstance(
            previous.get('batches'), dict
        ):
            raise SystemExit('Output contains a different file type. Existing file kept.')
    today = dt.datetime.now(dt.timezone.utc).date()
    report, statuses = refresh(previous, list(dict.fromkeys(args.area)), args.radius_m, today,
                               only_sources=args.source)
    for entry in statuses:
        print(*entry)
    if not any(status in ('ok', 'empty') for _, _, status, _ in statuses):
        raise SystemExit('No feed refreshed. Existing catalogue kept.')
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=args.output.parent,
                                         delete=False) as stream:
            temp = Path(stream.name)
            json.dump(report, stream, ensure_ascii=False, separators=(',', ':'))
            stream.write('\n')
        temp.replace(args.output)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--area', type=area_arg, action='append', required=True)
    parser.add_argument('--radius-m', type=int, default=5000)
    parser.add_argument('--source', choices=[*PLACES_SOURCES, *MUNICIPAL], action='append')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not 1000 <= args.radius_m <= 20000 or len(args.area) > 12:
        parser.error('Use 1–12 areas and a radius of 1000–20000 metres')
    # Serialize local updates in the output directory before reading the previous version.
    directory = os.open(args.output.parent, os.O_RDONLY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        update_catalog(args)
    finally:
        os.close(directory)


if __name__ == '__main__':
    main()
