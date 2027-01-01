"""Build the local Cabildo extract. Run from repo root with a fresh download directory."""
from market_groups import areas, farmer_address
import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen

cache = Path(sys.argv[1])
cache.mkdir(exist_ok=True)
sources, rows = [], []


def read(name, url):
    file = cache / name
    if not file.exists():
        assert url.startswith('https://datos.tenerife.es/ckan/')
        with urlopen(url, timeout=60) as response:
            data = response.read()
        json.loads(data.decode('utf-8-sig'))
        file.write_bytes(data)
    return json.loads(file.read_text(encoding='utf-8-sig'))


def dataset(slug, fmt='GeoJSON'):
    package = read('pkg'+slug, 'https://datos.tenerife.es/ckan/api/3/action/package_show?id='+slug)['result']
    assert package['name'] == slug and package['license_url'] == 'http://www.opendefinition.org/licenses/cc-by'
    resource, = [r for r in package['resources'] if r['format'] == fmt and 'diccionario' not in r['url']]
    sources.append(dict(slug=slug, author=package['author'], date=resource['last_modified'][:10]))
    return read('geo'+slug if fmt == 'GeoJSON' else slug+'.json', resource['url'])


# Require an unambiguous numbered street. Keep duplicate keys as blockers.
food = dataset('establecimientos-de-hosteleria-y-restauracion-de-tenerife', 'JSON')
for town in food['municipios']:
    for mode in town['modalidades']:
        for group in mode['tipos']:
            for item in group['establecimientos']:
                street = (item['direccion'] or '').strip()
                postcode = str(item['codigo_postal'])
                if not re.fullmatch(r'[^\d]+[ ,]\d+[a-zA-Z]?', street) or not re.fullmatch('38[0-9]{3}', postcode):
                    continue
                facts = [group['tipo']]
                for field, label in [('aforo_interior', 'Sæti inni'), ('aforo_terraza', 'Sæti á verönd')]:
                    count = item[field]
                    if type(count) is int and 0 < count <= 5000:
                        facts.append(f'{label} {count}')
                rows.append([0, item['nombre'], street, postcode, ' · '.join(facts)])


def add(feature, name, categories, facts):
    geo = feature['geometry']
    if name and geo and geo['type'] == 'Point' and facts:
        lon, lat = geo['coordinates']
        props = feature['properties']
        if (lon, lat) != (props.get('longitud'), props.get('latitud')):
            raise ValueError(f'Conflicting coordinates for {name}')
        if -17 < lon < -16 and 27.9 < lat < 28.7:
            rows.append([len(sources)-1, name, lon, lat, ' · '.join(facts), categories])


shops = dataset('comercios-de-alimentacion-en-tenerife')
for feature in shops['features']:
    p = feature['properties']
    kind = p['actividad_tipo']
    if kind == 'alimentacion mercado del agricultor':
        add(feature, p['nombre'], ['events'], ['Bændamarkaður', p['referencia'], farmer_address(p)])
    elif kind.startswith('alimentacion ') and kind != 'alimentacion mayor':
        add(feature, p['nombre'], ['practical', 'food'], [kind.removeprefix('alimentacion ')])

rows.extend(areas(shops))

outdoors = dataset('equipamientos-recreativos-de-la-isla-de-tenerife')
for feature in outdoors['features']:
    p = feature['properties']
    categories = ['outdoors']
    if p['equipamiento_tipo'] in ('Mirador', 'Centro de visitantes'):
        categories.append('sights')
    if p['equipamiento_tipo'] in ('Zona de aparcamiento', 'Área de descanso', 'Centro de visitantes'):
        categories.append('practical')
    add(feature, p['equipamiento_nombre'], categories,
        list(filter(None, [p['equipamiento_tipo'], p['espacio_natural_nombre']])))

offices = dataset('oficinas-de-informacion-turistica-de-tenerife')
for feature in offices['features']:
    p = feature['properties']
    if p.get('oficina_estado') == 'Abierto':
        add(feature, p['oficina_nombre'], ['practical'], ['Oficina de información turística'])

result = dict(credit='Cabildo de Tenerife · CC BY · https://www.opendefinition.org/licenses/cc-by',
              sources=sources, rows=rows)
Path('nearby-tenerife.json').write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':'))+'\n')
