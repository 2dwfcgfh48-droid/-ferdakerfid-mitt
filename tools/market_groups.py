"""Derived market areas, never individual vendor pins."""
import math
from collections import defaultdict

goods = {'pescaderia':'fiskur', 'frutas verduras':'ávextir og grænmeti',
         'carniceria':'kjöt', 'polleria':'alifuglar', 'panaderia pasteleria':'brauð og kökur',
         'charcuteria':'álegg', 'comidas preparadas':'tilbúnir réttir', 'congelados':'frystivörur'}


def farmer_address(p):
    number = p['direccion_numero']
    return ' '.join([p['direccion_nombre_via'], number if number and number.isdigit() else '',
                     str(p['direccion_codigo_postal'])]).replace('  ', ' ')


def areas(shops):
    groups = defaultdict(list)
    for feature in shops['features']:
        p = feature['properties']
        name = (p.get('referencia') or '').split(' Lc ')[0].strip()
        if 'Mercado ' not in name or name == 'Mercado Municipal':
            continue
        geo = feature.get('geometry') or {}
        if geo.get('type') != 'Point' or geo['coordinates'] != [p['longitud'], p['latitud']]:
            continue
        groups[name].append(p)
    for name, vendors in sorted(groups.items()):
        sites = {(p['municipio_codigo'], p['direccion_codigo_postal'], p['direccion_nombre_via'],
                  p['direccion_numero']) for p in vendors}
        points = {(p['longitud'], p['latitud']) for p in vendors}
        types = sorted({goods[k] for p in vendors
                        if (k := p['actividad_tipo'].removeprefix('alimentacion ')) in goods})
        if len(sites) != 1 or len(points) < 5 or len(types) < 3:
            continue
        x,y = [round(math.fsum(axis)/len(points),7) for axis in zip(*sorted(points))]
        if not (-17 < x < -16 and 27.9 < y < 28.7) or any(
                math.hypot((lon-x)*99000,(lat-y)*112000)>65 for lon,lat in points):
            continue
        _, postal, street, number = sites.pop()
        address = street + (' '+number if number and number!='0' else '') + ', '+str(postal)
        year = max(p['fecha_actualizacion'][:4] for p in vendors)
        facts = f'Markaðssvæði · {address} · Reiknaður miðpunktur sölustaða. Síðasta uppfærsla þeirra {year}. Þá skráð eftir tegund sölustaða: '+', '.join(types)+'. Núverandi framboð og opnun óstaðfest.'
        yield [1,name,x,y,facts,['events'],'area']
