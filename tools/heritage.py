"""Refresh the shared text-only UNESCO snapshot. No scheduled job."""
import datetime
import html
import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'nearby-heritage.json'
LICENSE = 'https://creativecommons.org/licenses/by-sa/4.0/'


def get(path):
    with urlopen('https://data.unesco.org/api/explore/v2.1/catalog/datasets/'+path, timeout=60) as response:
        return json.load(response)


def extract(dataset, meta, rows):
    info = meta['metas']['default']
    if meta['dataset_id'] != dataset or info['license_url'] != LICENSE:
        raise ValueError('Review dataset and licence')
    result = []
    wh = dataset == 'whc001'
    for row in rows:
        codes = [c.strip('"').upper() for c in row['iso_codes' if wh else 'countries'] or []]
        if not codes or not all(re.fullmatch('[A-Z]{2}', c) for c in codes):
            continue
        if wh:
            if row['date_end'] or not row['coordinates']:
                continue
            geom = row['coordinates']['geometry']
            points = geom['coordinates']
            if geom['type'] == 'Point':
                points = [points]
            elif geom['type'] != 'MultiPoint':
                continue
            if not all(-180 <= x <= 180 and -90 <= y <= 90 for x,y in points):
                raise ValueError('coordinates')
            item = dict(id=row['id_no'], kind=row['category'], points=points,
                        title=row['name_en'], year=row['date_inscribed'])
            text = row['short_description_en']
        else:
            if row['type_acronym'] not in ('RL','USL'):
                continue
            ref = row['ich_public_ref'].zfill(5)
            if row['http_url_en'] != f"https://ich.unesco.org/en/{row['type_acronym']}/{ref}":
                continue
            item = dict(id=ref, kind=row['type_acronym'], title=row['title_en'], year=row['inscription_year'])
            text = row['description_en']
        if not re.fullmatch(r'\d+', item['id']) or not item['title']:
            continue
        clean = ' '.join(html.unescape(re.sub('<[^>]*>', ' ', text or '')).split())
        result.append(dict(item, codes=codes, text=clean if len(clean)<=460 else clean[:460].rsplit(' ',1)[0]+'…'))
    if len(result) < (1100 if wh else 760):
        raise ValueError('Incomplete export')
    return dict(modified=info['modified'], rows=result)


if __name__ == '__main__':
    old = json.loads(TARGET.read_text()) if TARGET.exists() else {}
    data = {}
    for d in ['ich001','whc001']:
        meta = get(d)
        data[d] = extract(d, meta, get(d+'/exports/json'))
        if d in old and (len(data[d]['rows']) < len(old[d]['rows']) or
                         data[d]['modified'] < old[d]['modified']):
            raise ValueError('Review removed records or older export')
        print(d,len(data[d]['rows']))
    data['checked'] = datetime.date.today().isoformat()
    if len(sys.argv)>1:
        TARGET=Path(sys.argv[1])
        if TARGET.exists():raise FileExistsError(TARGET)
    temp = TARGET.with_suffix('.tmp')
    temp.write_text(json.dumps(data, ensure_ascii=False, separators=(',',':')))
    temp.replace(TARGET)
