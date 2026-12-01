"""Inspect bounded, unauthenticated samples from official nearby data sources."""

from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import json
from pathlib import Path
import runpy
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def explore(host, path, **params):
    return f'https://{host}/api/explore/v2.1/catalog/datasets{path}?' + urlencode(params)


def swiss(layer, longitude, latitude):
    return 'https://api3.geo.admin.ch/rest/services/api/MapServer/identify?' + urlencode({
        'geometry': f'{longitude},{latitude}', 'geometryType': 'esriGeometryPoint',
        'sr': 4326, 'layers': 'all:' + layer, 'lang': 'de', 'tolerance': 15,
        'mapExtent': f'{longitude-.045},{latitude-.03},{longitude+.045},{latitude+.03}',
        'imageDisplay': '500,500,96', 'returnGeometry': 'true', 'geometryFormat': 'geojson',
    })


def sample(item):
    name, url = item
    try:
        with urlopen(Request(url, headers={'User-Agent': 'FerdakerfidNearby/1.0 public data evaluation'}),
                     timeout=16) as response:
            data = json.loads(response.read(2_000_001))
            rows = data.get('results', data.get('datasets', []))
            if name.startswith('swiss_'):
                rows = [{**{key: value for key, value in row.items() if key != 'geometry'},
                         'geometry_keys': list(row.get('geometry') or {}),
                         'geometry_type': (row.get('geometry') or {}).get('type'),
                         'first_path': ((row.get('geometry') or {}).get('coordinates') or [])[:1][0][:2]
                         if (row.get('geometry') or {}).get('coordinates') else []} for row in rows]
            if name == 'swiss_feature':
                rows = [{key: value for key, value in data.get('feature', {}).items() if key != 'geometry'}]
            if name in ('toulouse_events', 'brussels_markets'):
                rows = [{key: value if not isinstance(value, str) else value[:160]
                         for key, value in row.items()} for row in rows]
            if name.endswith('_catalog'):
                rows = [{'datasetid': row.get('datasetid'), 'title': row.get('metas', {}).get('title'),
                         'license': row.get('metas', {}).get('license')} for row in rows]
            return {'source': name, 'http': response.status,
                    'total': data.get('total_count', len(rows)), 'sample': rows[:6] if name.endswith('_catalog') else rows[:2]}
    except HTTPError as error:
        return {'source': name, 'http': error.code}
    except (OSError, ValueError) as error:
        return {'source': name, 'error': type(error).__name__}


def main():
    today = dt.datetime.now(dt.timezone.utc).date()
    routes = runpy.run_path(str(Path(__file__).with_name('swiss-trails.py')))
    local = runpy.run_path(str(Path(__file__).with_name('local-open-data.py')))
    calendar = runpy.run_path(str(Path(__file__).with_name('refresh-catalog.py')))
    toulouse = 'data.toulouse-metropole.fr'
    brussels = 'opendata.brussels.be'
    def search(host, query):
        return f'https://{host}/api/datasets/1.0/search/?' + urlencode({'q': query, 'rows': 6})
    targets = {
        'toulouse_catalog': search(toulouse, 'agenda'),
        'toulouse_events': explore(toulouse, '/agenda-des-manifestations-culturelles-so-toulouse/records', limit=2),
        'brussels_markets': explore(brussels, '/marches-alimentaires-region-bruxelloise/records', limit=2),
        'brussels_market_catalog': search(brussels, 'marchés'),
        'brussels_event_catalog': search(brussels, 'agenda'),
        'swiss_walking_lucerne': swiss('ch.astra.wanderland', 8.3093, 47.0505),
        'swiss_cycling_bern': swiss('ch.astra.veloland', 7.4472, 46.9481),
        'swiss_feature': 'https://api3.geo.admin.ch/rest/services/api/MapServer/ch.astra.veloland/8.03?lang=de',
        'swiss_cycling_lucerne': swiss('ch.astra.veloland', 8.3093, 47.0505),
    }
    for city, area in (('Bern', ('ch', 46.95, 7.45)), ('Luzern', ('ch', 47.05, 8.31))):
        for layer in routes['LAYERS']:
            status, items = routes['collect'](layer, area, 6000, today, routes['probe']['read_json'])
            print(json.dumps({'city': city, 'layer': layer, 'status': status,
                              'count': len(items), 'samples': items[:2]}, ensure_ascii=False), flush=True)
    for source, (country, center) in local['SOURCES'].items():
        status, items = local['collect'](source, (country, *center), 6000, today, routes['probe']['read_json'])
        print(json.dumps({'provider': source, 'status': status,
                          'count': len(items), 'samples': items[:3]}, ensure_ascii=False), flush=True)
    status, items = local['collect']('toulouse_events', ('fr', 43.6045, 1.4440), 6000,
                                     dt.date(2026, 1, 29), routes['probe']['read_json'])
    print(json.dumps({'historical_provider': 'toulouse_events', 'status': status,
                      'count': len(items), 'samples': items[:2]}, ensure_ascii=False), flush=True)
    for source, (country, center, _) in calendar['MUNICIPAL'].items():
        status, items = calendar['collect'](source, (country, *center), 6000, today, routes['probe']['read_json'], {})
        print(json.dumps({'provider': source, 'status': status,
                          'count': len(items), 'samples': items[:2]}, ensure_ascii=False), flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(sample, targets.items()):
            print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
