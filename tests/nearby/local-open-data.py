"""Read independently published local events and recurring market schedules."""

import datetime as dt
import hashlib
from http.client import HTTPException
from pathlib import Path
import re
import runpy
import urllib.error
import urllib.parse


probe = runpy.run_path(str(Path(__file__).with_name('provider-probe.py')))
TOULOUSE = 'https://data.toulouse-metropole.fr'
BRUSSELS = 'https://opendata.brussels.be'
EVENTS = 'agenda-des-manifestations-culturelles-so-toulouse'
MARKETS = 'marches-alimentaires-region-bruxelloise'
SOURCES = {
    'toulouse_events': ('fr', (43.6045, 1.4440)),
    'brussels_markets': ('be', (50.8503, 4.3517)),
}
WEEKDAYS = {name: n for n, name in enumerate(
    ('lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'), 1)}


def safe_city_market(row, name):
    for key, host, path in (('internet_link_fr', 'marches.bruxelles.be', '/marches/'),
                            ('internet_link_nl', 'markten.brussel.be', '/markten/')):
        url = urllib.parse.urlsplit(row.get(key) or '')
        if (url.scheme == 'https' and url.netloc == host and not url.query and not url.fragment and
                re.fullmatch(path + r'[a-z0-9-]+/?', url.path)):
            return url.geturl()
    return probe['url'](BRUSSELS + '/explore/dataset/' + MARKETS + '/table/', **{'refine.name_fr': name})


def collect(source, area, radius, today, fetch):
    country, center = SOURCES[source][0], area[1:]
    events = source == 'toulouse_events'
    last = today + dt.timedelta(days=30)
    host, dataset = (TOULOUSE, EVENTS) if events else (BRUSSELS, MARKETS)
    params = {'limit': 100}
    if events:
        params.update(where=f"date_debut >= date'{today}' and date_debut <= date'{last}'",
                      order_by='date_debut asc',
                      select='identifiant,nom_de_la_manifestation,date_debut,date_fin,'
                             'modification_derniere_minute,commune,code_postal,geo_point')
    try:
        rows = fetch(probe['url'](host + '/api/explore/v2.1/catalog/datasets/' + dataset + '/records',
                                  **params), {})['results']
        if not isinstance(rows, list):
            raise ValueError('Expected publisher result list')
    except urllib.error.HTTPError as error:
        return f'http_{error.code}', []
    except (OSError, HTTPException):
        return 'network_error', []
    except (TypeError, ValueError, KeyError):
        return 'invalid_response', []
    accepted = []
    for row in rows[:100]:
        try:
            if events:
                identifier = row['identifiant']
                start = dt.date.fromisoformat(row['date_debut'])
                end = dt.date.fromisoformat(row['date_fin'])
                if (not re.fullmatch(r'[A-Z0-9]{8,32}', identifier) or not today <= start == end <= last or
                        row.get('modification_derniere_minute') or row['commune'].strip().upper() != 'TOULOUSE' or
                        not re.fullmatch(r'31[0-9]{3}', str(row['code_postal']))):
                    continue
                name, point = row['nom_de_la_manifestation'], row['geo_point']
                source_url = probe['url'](host + '/explore/dataset/' + dataset + '/table/',
                                          **{'refine.identifiant': identifier})
                data = {'kind': 'event', 'dates': [start.isoformat()]}
            else:
                if row['type_infrastructure_fr'] != 'Marché alimentaire':
                    continue
                name = row['name_fr'] or row['name_nl']
                point = row['coordonnees_geographiques']
                source_url = safe_city_market(row, name)
                tokens = re.split(r'\s*[,;/]\s*|\s+et\s+', (row.get('openingdays_fr') or '').lower().strip())
                days = sorted({WEEKDAYS[token] for token in tokens if token in WEEKDAYS})
                data = {'kind': 'market'}
                if days and all(token in WEEKDAYS for token in tokens):
                    data['marketDays'] = days
                identifier = [name, point]
            if not isinstance(name, str) or not 2 <= len(name.strip()) <= 200:
                continue
            lat, lon = probe['parse_coordinates'](point['lat'], point['lon'])
            if (lat, lon) == (0, 0) or probe['distance'](center, lat, lon) > radius:
                continue
            digest = hashlib.sha256(repr(identifier).encode()).hexdigest()[:24]
            accepted.append({**data, 'id': digest, 'name': name.strip(), 'latitude': lat, 'longitude': lon,
                             'source': source_url, 'country': country.upper(), 'provider': source,
                             'validUntil': (today + dt.timedelta(days=2 if events else 7)).isoformat()})
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
    return ('ok' if accepted else 'empty'), accepted
