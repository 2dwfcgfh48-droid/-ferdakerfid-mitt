"""Bounded live diagnostics for candidate public discovery providers."""

from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import json
from pathlib import Path
import runpy
from urllib.error import HTTPError


probe = runpy.run_path(str(Path(__file__).with_name('provider-probe.py')))
BREST = 'https://geo.brest-metropole.fr/arcgis/rest/services/public/GPB_PTL/MapServer/'
HELSINKI = 'https://api.hel.fi/linkedevents/v1/event/'


def inspect(job):
    name, endpoint, key, fields = job
    try:
        payload = probe['read_json'](endpoint, {})
        rows = payload.get(key, []) if isinstance(payload, dict) else payload
        summary = {'source': name, 'counts': len(rows), 'keys': list(payload)[:15]
                   if isinstance(payload, dict) else []}
        if isinstance(rows, list):
            examples = []
            for row in rows[:8]:
                if not isinstance(row, dict):
                    continue
                properties = row.get('properties') or row
                example = {field: properties.get(field) for field in fields}
                if 'location' in fields and isinstance(example['location'], dict):
                    example['location'] = {field: example['location'].get(field) for field in ('id','position')}
                if 'geometry' in row:
                    example['feature_id'] = row.get('id')
                    geometry = row.get('geometry') or {}
                    example['geometry'] = geometry.get('type')
                    if name.startswith('vienna_fountains'):
                        example['coordinates'] = geometry.get('coordinates')
                        example['properties'] = list(properties)
                examples.append(example)
            summary.update(sample=examples, fields=list(rows[0]) if rows and isinstance(rows[0], dict) else [])
        if isinstance(payload, dict) and 'error' in payload:
            summary['provider_error'] = payload['error']
        if name.startswith('helsinki'):
            catalog = runpy.run_path(str(Path(__file__).with_name('refresh-catalog.py')))
            today = dt.datetime.now(dt.timezone.utc).date()
            start = today + dt.timedelta(days=name == 'helsinki_future')
            _, accepted = catalog['municipal_items']('helsinki_events', payload, 'fi',
                                                     (60.17, 24.94), 6000, start,
                                                     today + dt.timedelta(days=30))
            summary['accepted'] = len(accepted)
            summary['local_days'] = sorted({day for event in accepted for day in event['dates']})
        return summary
    except HTTPError as error:
        return {'source': name, 'http': error.code}
    except (OSError, ValueError, KeyError, TypeError) as error:
        return {'source': name, 'error': type(error).__name__}


def main():
    today = dt.datetime.now(dt.timezone.utc).date()
    hparams = dict(start=str(today), end=str(today+dt.timedelta(days=30)), include='location', page_size=50)
    hfields = ('id', 'start_time', 'end_time', 'event_status', 'super_event_type','location')
    bparams = dict(f='geojson', where="DESIG IS NOT NULL AND DESIG <> 'Autre'", outSR=4326, inSR=4326,
                   geometryType='esriGeometryEnvelope', geometry='-4.58,48.34,-4.35,48.47',
                   spatialRel='esriSpatialRelIntersects', resultRecordCount=12)
    water = probe['url']('https://data.wien.gv.at/daten/geo', service='WFS',
                         version='2.0.0', request='GetFeature', typeNames='ogdwien:TRINKBRUNNENOGD',
                         count=6, outputFormat='application/json', srsName='EPSG:4326',
                         bbox='48.197,16.35,48.22,16.39,EPSG:4326')
    jobs = [
        *((name, url, 'features', ('OBJECTID', 'TYP_NUM', 'BEZEICHNUNG', 'ADRESSE', 'SAISON', 'STANDORT', 'INBETRIEB'))
          for name, url in (('vienna_fountains_lon_lat', water.replace('48.197%2C16.35%2C48.22%2C16.39', '16.35%2C48.197%2C16.39%2C48.22')),
                            ('vienna_fountains_unbounded_sample', water.split('&bbox=', 1)[0]))),
        ('helsinki_control', probe['url'](HELSINKI, **hparams), 'data', hfields),
        ('helsinki_targeted', probe['prepare']('helsinki_events', 'events', (60.17, 24.94), 6000,
                                               today, today+dt.timedelta(days=30), '')[0], 'data', hfields),
        ('helsinki_future', probe['prepare']('helsinki_events', 'events', (60.17, 24.94), 6000,
                                             today+dt.timedelta(days=1), today+dt.timedelta(days=30), '')[0],
         'data', hfields),
        ('brest_segments', probe['url'](BREST+'2011005/query', **bparams, outFields='OBJECTID,DESIG,CLASSE'),
         'features', ('OBJECTID','DESIG','CLASSE')),
        ('brest_circuits', probe['url'](BREST+'2011006/query', **bparams, outFields='OBJECTID_12,DESIG,TYPE'),
         'features', ('OBJECTID_12','DESIG','TYPE')),
        ('france_events', probe['url']('https://france-evasion-regions.com/api/open/evenements.json',
                                       departement='31', limit=3), 'events',
         ('id','name','title','source','start','end','date_debut','date_fin','latitude','longitude')),
    ]
    trails = runpy.run_path(str(Path(__file__).with_name('brest-trails.py')))
    for area_name, center in (('Brest', (48.39, -4.49)), ('Plougastel', (48.37, -4.37))):
        status, items = trails['collect'](('fr', *center), 6000, today, probe['read_json'])
        print(json.dumps({'source': 'brest_normalized', 'area': area_name, 'status': status,
                          'count': len(items),
                          'sample': items[:5]}, ensure_ascii=False), flush=True)
    fountains = runpy.run_path(str(Path(__file__).with_name('vienna-water.py')))
    status, rows = fountains['collect'](('at', 48.21, 16.37), 5000, today, probe['read_json'])
    exact_match = None
    if rows:
        try:
            exact_match = len(probe['read_json'](rows[0]['source'], {})['features'])
        except (OSError, ValueError, KeyError):
            exact_match = None
    print(json.dumps({'source': 'vienna_normalized', 'status': status, 'count': len(rows),
                      'exact_match': exact_match, 'sample': rows[:2]}, ensure_ascii=False), flush=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        for result in pool.map(inspect, jobs):
            print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
