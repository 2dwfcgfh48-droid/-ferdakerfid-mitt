"""python tools/paris_markets.py META RECORDS > nearby-paris.json
GET https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/marches-decouverts
and the same path with /records?limit=100 (decompressed).
"""
import datetime
import json
import re
import sys

meta = json.load(open(sys.argv[1]))['metas']['default']
data = json.load(open(sys.argv[2]))
assert meta['license'] == 'Open Database License (ODbL)'
assert len(data['results']) == data['total_count']
day = datetime.date.fromisoformat(meta['data_processed'][:10])
types = {'Alimentaire': 'Matvörumarkaður', 'Alimentaire bio': 'Lífrænn matvörumarkaður',
         'Fleurs': 'Blómamarkaður', 'Puces': 'Flóamarkaður',
         'Création artistique': 'Listamarkaður', 'Timbres': 'Frímerkjamarkaður'}
week = 'lundi mardi mercredi jeudi vendredi samedi dimanche'.split()
labels = 'mán þri mið fim fös lau sun'.split()
items = {}
for r in data['results']:
    key = str(r['id_marche'])
    assert key.isdigit() and key not in items
    x, y = (r['geo_point_2d'][k] for k in ('lon', 'lat'))
    assert 2.2 < x < 2.5 and 48.8 < y < 48.91
    days = [i for i,d in enumerate(week,1) if r[d] == 1]
    text = r['jours_tenue'].lower()
    stated = [i for i,d in enumerate(week,1) if d in text]
    if 'les jours' in text:
        stated = [i for i in range(1,8) if i not in stated] if 'sauf' in text else list(range(1,8))
    if not days or stated != days:
        print('Conflicting weekdays, skipped',key,file=sys.stderr)
        continue
    shifts = []
    for i in days:
        suffix = {6:'sam', 7:'dim'}.get(i,'sem_1')
        start, end = (r['h_'+k+'_'+suffix] for k in ('deb','fin'))
        if not all(re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', t or '') for t in (start,end)) or start >= end:
            break
        shifts.append(labels[i-1]+' '+start+'–'+end)
    hours = ', '.join(shifts) if len(shifts)==len(days) else ''
    items[key] = dict(id='paris-market-'+key, provider='paris_markets', kind='market', country='FR',
        name=re.sub(r'\bIi\b', 'II', r['nom_long'].strip().title()), longitude=x, latitude=y, marketDays=days,
        marketClass=types[r['produit']], address=r['localisation'], schedule=' · '.join(filter(None,[hours,
        'Skrá Parísarborgar unnin '+str(day)+'. Athugið frávik fyrir heimsókn.'])),
        source='https://opendata.paris.fr/explore/dataset/marches-decouverts/table/?refine.id_marche='+key,
        validUntil=str(day+datetime.timedelta(days=90)))
json.dump(dict(version=1,reviewedOn=str(day),author=meta['publisher'],modified=meta['modified'],
    license='https://opendatacommons.org/licenses/odbl/1-0/',items=[items[k] for k in sorted(items)]),
    sys.stdout,ensure_ascii=False,indent=2)
print()
