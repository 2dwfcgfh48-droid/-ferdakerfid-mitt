"""Inspect bounded, unauthenticated samples from official nearby data sources."""

from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import json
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
        'imageDisplay': '500,500,96', 'returnGeometry': 'false',
    })


def sample(item):
    name, url = item
    try:
        with urlopen(Request(url, headers={'User-Agent': 'FerdakerfidNearby/1.0 public data evaluation'}),
                     timeout=16) as response:
            data = json.loads(response.read(180_001))
            rows = data.get('results', [])
            return {'source': name, 'http': response.status,
                    'total': data.get('total_count', len(rows)), 'sample': rows[:2]}
    except HTTPError as error:
        return {'source': name, 'http': error.code}
    except (OSError, ValueError) as error:
        return {'source': name, 'error': type(error).__name__}


def main():
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    toulouse = 'data.toulouse-metropole.fr'
    brussels = 'opendata.brussels.be'
    targets = {
        'toulouse_catalog': explore(toulouse, '', select='dataset_id,metas', where="dataset_id like '%agenda%'", limit=2),
        'toulouse_events': explore(toulouse, '/evenements-publics-openagenda/records',
                                   where=f"lastdate_begin >= date'{today}'", limit=2),
        'brussels_market_catalog': explore(brussels, '', select='dataset_id,metas', where="dataset_id like '%march%'", limit=2),
        'brussels_event_catalog': explore(brussels, '', select='dataset_id,metas', where="dataset_id like '%event%'", limit=2),
        'swiss_walking_lucerne': swiss('ch.astra.wanderland', 8.3093, 47.0505),
        'swiss_cycling_bern': swiss('ch.astra.veloland', 7.4472, 46.9481),
        'swiss_cycling_lucerne': swiss('ch.astra.veloland', 8.3093, 47.0505),
    }
    with ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(sample, targets.items()):
            print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
