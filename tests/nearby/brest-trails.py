"""Read public named hiking circuits from Brest Métropole."""

import datetime as dt
from http.client import HTTPException
import math
from pathlib import Path
import runpy
from urllib.error import HTTPError


probe = runpy.run_path(str(Path(__file__).with_name('provider-probe.py')))
BASE = 'https://geo.brest-metropole.fr/arcgis/rest/services/public/GPB_PTL/MapServer/2011006/query'
ANCHOR = 48.3904, -4.4861
WALKING = ('APIEDS', 'APIEDS-Urbain', 'Variante APIEDS',
           'Multi-usage - APIEDS', 'Multi-usage - Variante APIEDS')
BOUNDS = -4.76, 48.24, -4.19, 48.57


def collect(area, radius, day, fetch):
    country, lat, lon = area
    if country != 'fr' or probe['distance'](ANCHOR, lat, lon) > radius + 20000:
        return 'empty', []
    radius = min(radius, 10000)
    lat_pad = radius / 110_000
    lon_pad = lat_pad / math.cos(math.radians(lat))
    classifications = ','.join("'" + kind + "'" for kind in WALKING)
    endpoint = probe['url'](
        BASE, f='geojson', where=f"DESIG IS NOT NULL AND DESIG <> 'Autre' AND TYPE IN ({classifications})",
        outSR=4326, inSR=4326, geometryType='esriGeometryEnvelope',
        geometry=f'{lon-lon_pad},{lat-lat_pad},{lon+lon_pad},{lat+lat_pad}',
        spatialRel='esriSpatialRelIntersects', resultRecordCount=40, outFields='OBJECTID_12,DESIG,TYPE',
    )
    try:
        payload = fetch(endpoint, {})
        features = payload['features']
        if payload['type'] != 'FeatureCollection' or not isinstance(features, list):
            raise ValueError('Expected a FeatureCollection')
    except HTTPError as error:
        return f'http_{error.code}', []
    except (OSError, HTTPException):
        return 'network_error', []
    except (TypeError, ValueError, KeyError):
        return 'invalid_response', []
    by_name = {}
    for feature in features[:40]:
        try:
            props = feature['properties']
            identity, name = props['OBJECTID_12'], props['DESIG']
            if (props['TYPE'] not in WALKING or feature['type'] != 'Feature' or type(identity) is not int or identity < 1 or
                    feature['id'] != identity or not isinstance(name, str) or not 3 <= len(name.strip()) <= 100 or
                    name.strip().lower() in ('autre', 'piéton', 'vélo/vtt', 'sans nom', 'inconnu') or
                    name.strip().lower().startswith(('trace gps', 'liaison '))):
                continue
            point = probe['nearest_route_vertex'](feature['geometry'], (lat, lon), radius, BOUNDS)
            if not point:
                continue
            key = name.strip().casefold()
            separation = probe['distance']((lat, lon), *point)
            if key in by_name and by_name[key][0] <= separation:
                continue
            by_name[key] = separation, {
                'id': f'brest-trail-{identity}', 'name': name.strip(), 'kind': 'walking_trail',
                'country': 'FR', 'provider': 'brest_trails', 'latitude': point[0], 'longitude': point[1],
                'source': probe['url'](BASE, objectIds=identity, returnGeometry='false', f='pjson'),
                'validUntil': (day + dt.timedelta(days=2)).isoformat(),
            }
        except (TypeError, KeyError, ValueError):
            continue
    items = [item for _, item in by_name.values()]
    return ('ok' if items else 'empty'), items
