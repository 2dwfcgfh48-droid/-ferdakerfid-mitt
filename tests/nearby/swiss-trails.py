"""Read named hiking and cycling segments from the Swiss federal geoportal."""

import datetime as dt
from http.client import HTTPException
import math
from pathlib import Path
import re
import runpy
import urllib.error


probe = runpy.run_path(str(Path(__file__).with_name('provider-probe.py')))
BASE = 'https://api3.geo.admin.ch/rest/services/api/MapServer/'
LAYERS = {
    'ch.astra.wanderland': ('walking_trail', 'hike'),
    'ch.astra.veloland': ('bicycle_trail', 'cycle'),
}


def identify_url(layer, lat, lon, radius):
    lat_pad = radius / 110_000
    lon_pad = lat_pad / math.cos(math.radians(lat))
    return probe['url'](
        BASE + 'identify', geometry=f'{lon},{lat}', geometryType='esriGeometryPoint',
        sr=4326, layers='all:' + layer, lang='de', tolerance=250, imageDisplay='500,500,96',
        mapExtent=f'{lon-lon_pad},{lat-lat_pad},{lon+lon_pad},{lat+lat_pad}',
        returnGeometry='true', geometryFormat='geojson',
    )


def nearest_vertex(geometry, center, radius):
    kind, coordinates = geometry['type'], geometry['coordinates']
    if kind not in ('LineString', 'MultiLineString'):
        return None
    paths = [coordinates] if kind == 'LineString' else coordinates
    best = None
    closest = radius
    for path in paths:
        if len(path) < 2:
            continue
        for lon, lat in path:
            if not (type(lon) in (int, float) and type(lat) in (int, float) and
                    5.8 <= lon <= 10.6 and 45.7 <= lat <= 47.9):
                continue
            distance = probe['distance'](center, lat, lon)
            if distance <= closest:
                best, closest = (lat, lon), distance
    return best


def collect(layer, area, radius, day, fetch):
    country, lat, lon = area
    if country != 'ch' or not (5.8 <= lon <= 10.6 and 45.7 <= lat <= 47.9):
        return 'empty', []
    kind, prefix = LAYERS[layer]
    try:
        payload = fetch(identify_url(layer, lat, lon, min(radius, 6000)), {})
        records = payload['results']
        if not isinstance(records, list):
            raise ValueError('Expected result list')
    except urllib.error.HTTPError as error:
        return f'http_{error.code}', []
    except (OSError, HTTPException):
        return 'network_error', []
    except (ValueError, TypeError, KeyError):
        return 'invalid_response', []
    items = []
    for row in records[:50]:
        try:
            identifier, properties = row['featureId'], row['properties']
            name = properties['chmobil_title']
            number = properties['chmobil_route_number']
            if (row['type'] != 'Feature' or row['layerBodId'] != layer or row['id'] != identifier or
                    not re.fullmatch(r'[1-9][0-9]{0,3}\.[0-9]{1,3}', identifier) or
                    type(number) is not int or str(number) != identifier.split('.')[0] or
                    not isinstance(name, str) or not 2 <= len(name.strip()) <= 200):
                continue
            point = nearest_vertex(row['geometry'], (lat, lon), min(radius, 6000))
            if point is None:
                continue
            items.append({
                'provider': 'swiss_trails', 'kind': kind, 'country': 'CH', 'name': name.strip(),
                'id': 'ch-' + prefix + '-' + identifier.replace('.', '-'), 'latitude': point[0], 'longitude': point[1],
                'source': BASE + layer + '/' + identifier + '?lang=de',
                'validUntil': (day + dt.timedelta(days=2)).isoformat(),
            })
        except (AttributeError, TypeError, ValueError, KeyError):
            continue
    return ('ok' if items else 'empty'), items
