"""Bounded reading of the City of Vienna's open drinking-fountain registry."""

import datetime as dt
from http.client import HTTPException
import math
from pathlib import Path
import runpy
from urllib.error import HTTPError


probe = runpy.run_path(str(Path(__file__).with_name('provider-probe.py')))
ORIGIN = 'https://data.wien.gv.at/daten/geo'
LAYER = 'ogdwien:TRINKBRUNNENOGD'
ANCHOR = 48.21, 16.37


def endpoint(**extra):
    return probe['url'](ORIGIN, service='WFS', version='2.0.0', request='GetFeature',
                        typeNames=LAYER, outputFormat='application/json', srsName='EPSG:4326', **extra)


def collect(area, radius, day, fetch):
    country, lat, lon = area
    if country != 'at' or probe['distance'](ANCHOR, lat, lon) > radius + 16000:
        return 'empty', []
    radius = min(radius, 10000)
    lat_pad = radius / 110_000
    lon_pad = lat_pad / math.cos(math.radians(lat))
    bbox = f'{lon-lon_pad},{lat-lat_pad},{lon+lon_pad},{lat+lat_pad},EPSG:4326'
    try:
        data = fetch(endpoint(count=120, bbox=bbox), {})
        features = data['features']
        if data['type'] != 'FeatureCollection' or not isinstance(features, list):
            raise ValueError('Expected a GeoJSON FeatureCollection')
    except HTTPError as error:
        return f'http_{error.code}', []
    except (OSError, HTTPException):
        return 'network_error', []
    except (TypeError, KeyError, ValueError):
        return 'invalid_response', []
    seen, items = set(), []
    for row in features:
        try:
            props, point = row['properties'], row['geometry']
            identifier = props['OBJECTID']
            if (row['type'] != 'Feature' or point['type'] != 'Point' or type(identifier) is not int or
                    identifier <= 0 or identifier in seen or str(props['BASIS_TYP']) not in ('4', '5') or
                    not props['BASIS_TYP_TXT'].casefold().startswith('trinkbrunnen')):
                continue
            x, y = point['coordinates']
            if not (16.16 <= x <= 16.60 and 48.08 <= y <= 48.35 and
                    probe['distance']((lat, lon), y, x) <= radius):
                continue
            seen.add(identifier)
            items.append({
                'id': f'vienna-fountain-{identifier}', 'kind': 'practical', 'detailKind': 'drinking_water',
                'provider': 'vienna_water', 'country': 'AT', 'name': 'Drykkjarbrunnur',
                'latitude': y, 'longitude': x,
                'source': endpoint(CQL_FILTER=f'OBJECTID={identifier}'),
                'validUntil': (day + dt.timedelta(days=2)).isoformat(),
            })
        except (AttributeError, TypeError, ValueError, KeyError):
            continue
    items.sort(key=lambda item: probe['distance']((lat, lon), item['latitude'], item['longitude']))
    return ('ok' if items else 'empty'), items[:15]
