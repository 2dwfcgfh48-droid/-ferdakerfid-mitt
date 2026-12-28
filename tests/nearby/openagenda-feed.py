"""Read a whitelisted public OpenAgenda export with explicit occurrence dates."""

import datetime as dt
from http.client import HTTPException
import json
from pathlib import Path
import re
import runpy
import urllib.error
import urllib.parse


catalog = runpy.run_path(str(Path(__file__).with_name('refresh-catalog.py')))
probe = catalog['probe']
LICENSE = 'Licence Ouverte 2.0'


def configured_feeds(raw):
    if not raw:
        return {}
    configs = json.loads(raw)
    if not isinstance(configs, list) or len(configs) > 16:
        raise ValueError('Expected up to 16 OpenAgenda sources')
    result = {}
    for entry in configs:
        uid = entry['uid']
        if type(uid) is not int or not 0 < uid < 1_000_000_000:
            raise ValueError('Invalid agenda ID')
        if entry['license'] != LICENSE or not isinstance(entry['publisher'], str) or not entry['publisher'].strip():
            raise ValueError('A reviewed open licence and publisher are required')
        area = catalog['area_arg'](','.join(str(entry[key]) for key in ('country', 'lat', 'lon')))
        radius = entry['radius_m']
        if type(radius) is not int or not 1000 <= radius <= 150_000:
            raise ValueError('Invalid agenda coverage')
        key = 'openagenda-' + str(uid)
        if key in result:
            raise ValueError('Duplicate agenda ID')
        result[key] = {'uid': uid, 'area': area, 'radius': radius, 'publisher': entry['publisher'].strip()[:160]}
    return result


def event_items(data, feed, area, radius, day):
    rows = data['events']
    if not isinstance(rows, list):
        raise ValueError('Invalid event export')
    country = feed['area'][0]
    center = area[1:]
    until = day + dt.timedelta(days=30)
    items = {}
    for row in rows[:200]:
        try:
            uid = row['uid']
            place = row['location']
            if (type(uid) is not int or uid <= 0 or row['origin']['uid'] != feed['uid']
                or place['countryCode'].lower() != country
                or row.get('cancelled') or row.get('status') in ('cancelled', 'postponed')):
                continue
            titles = row['title']
            name = titles.get('is') or titles.get('en') or titles.get('fr') or next(
                (value for value in titles.values() if isinstance(value, str) and value.strip()), ''
            )
            if not isinstance(name, str) or not name.strip() or len(name) > 250:
                continue
            source = urllib.parse.urlsplit(row['canonicalUrl'])
            if source.scheme != 'https' or source.netloc not in ('openagenda.com', 'www.openagenda.com') or not re.fullmatch(
                r'/[a-z0-9-]+(?:/[a-z0-9-]+)?/events/[a-z0-9_-]+', source.path
            ):
                continue
            source = source._replace(query='', fragment='')
            lat, lon = probe['parse_coordinates'](place['latitude'], place['longitude'])
            if ((lat, lon) == (0, 0) or probe['distance'](center, lat, lon) > radius or
                    probe['distance'](feed['area'][1:], lat, lon) > feed['radius']):
                continue
            dates = set()
            for timing in row['timings'][:150]:
                try:
                    start = catalog['local_day'](timing['start'], place['timezone'])
                    end = catalog['local_day'](timing['end'], place['timezone'])
                    if start == end and day <= start <= until:
                        dates.add(start.isoformat())
                except (TypeError, KeyError, ValueError):
                    continue
            if not dates:
                continue
            ident = f'openagenda-{uid}'
            existing = items.get(ident)
            if existing:
                if (existing['source'], existing['latitude'], existing['longitude']) == (
                    source.geturl(), lat, lon
                ):
                    existing['dates'] = sorted(set(existing['dates']) | dates)
                continue
            items[ident] = {
                'id': ident, 'name': name.strip(), 'kind': 'event', 'provider': 'openagenda',
                'source': source.geturl(), 'publisher': feed['publisher'],
                'latitude': lat, 'longitude': lon, 'country': country.upper(), 'dates': sorted(dates),
                'validUntil': (day + dt.timedelta(days=1)).isoformat(),
            }
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
    return ('ok' if items else 'invalid_items' if rows else 'empty'), list(items.values())


def collect(feed, area, radius, day, fetch):
    endpoint = probe['url'](
        f"https://openagenda.com/agendas/{feed['uid']}/events.json",
        **{'oaq[order]': 'proximity', 'oaq[lat]': area[1], 'oaq[lng]': area[2]},
    )
    try:
        return event_items(fetch(endpoint, {}), feed, area, radius, day)
    except urllib.error.HTTPError as error:
        return f'http_{error.code}', []
    except (OSError, HTTPException):
        return 'network_error', []
    except (KeyError, TypeError, ValueError):
        return 'invalid_response', []
