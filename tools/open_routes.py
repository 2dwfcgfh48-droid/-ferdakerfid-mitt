"""Build offline extracts from downloaded JSON, see VEITUR.md. No network access."""
import json
import math
import re
import sys
from datetime import date
from html import unescape
from pathlib import Path


def read(path):
    return json.loads(Path(path).read_text())


def write(provider,stamp,credit,rows):
    by_id = {r['id']:r for r in rows}
    assert by_id
    data = dict(provider=provider,date=date.fromisoformat(stamp).isoformat(),
                credit=credit,rows=[by_id[k] for k in sorted(by_id)])
    Path('nearby-'+provider+'.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    print(provider,len(by_id))


def clean(s):
    return ' '.join(unescape(unescape(re.sub('<[^>]*>',' ',s or ''))).split())


def weekly(text):
    # Only complete, unqualified weekly schedules. Never generalise summer,
    # holiday, restaurant-only or individual stall hours to a whole market.
    span = r'de [0-9:]+ a [0-9:]+ horas\.'
    if re.fullmatch(r'de lunes a sábados?:? '+span,text.lower()):
        return [1,2,3,4,5,6]
    if re.fullmatch('de lunes a viernes:? '+span+' sábados?:? '+span,text.lower()):
        return [1,2,3,4,5,6]
    return []


def markets(path):
    for r in read(path)['@graph']:
        if not r['@type'].endswith('/Comercios/Mercados') or r['address']['locality']!='MADRID':
            continue
        x,y = r['location']['longitude'],r['location']['latitude']
        if not (-3.9<x<-3.5 and 40.3<y<40.6 and r['id'].isdigit()):
            continue
        org = r['organization']
        text = clean(org.get('organization-desc'))
        if re.search('cerrado temporalmente|cerrado por obras',text,re.I):
            continue
        stalls = {'carnicerías':'kjöt', 'fruterías':'ávextir', 'pescaderías':'fiskur',
                  'verdulerías':'grænmeti', 'panaderías':'brauð', 'pollerías':'alifuglar',
                  'charcuterías':'álegg'}
        products = [label for word,label in stalls.items() if word in text.lower()]
        if len(products)<2:
            products = []
        schedule = clean(org.get('schedule'))
        if len(text)>600:
            text = text[:597].rsplit(' ',1)[0]+'…'
        yield dict(id='madrid-'+r['id'],name=clean(r['title']),x=x,y=y,label='Borgarmarkaður',
                   address=r['address']['street-address'],language='es',text=text,
                   hours=schedule,products=products,days=weekly(schedule))


def starts(paths):
    for path in paths:
        for r in read(path)['Items']:
            rights = r['LicenseInfo']
            if rights['License']!='CC0' or rights['ClosedData'] or not r['Active'] or not r['OdhActive']:
                continue
            tags = set(r['TagIds'])
            kinds = tags & {'hiking','cycling'}
            seasons = tags & {'summer','winter'}
            if len(kinds)!=1 or len(seasons)!=1 or not re.fullmatch('smgpoi[a-z0-9]+',r['Id']):
                continue
            points = {(p['Longitude'],p['Latitude']) for p in r['GpsInfo']
                      if p['Gpstype'] in ('startingpoint','startingandarrivalpoint')}
            name = r['Detail'].get('en',{}).get('Title')
            if len(points)!=1 or not name:
                continue
            x,y = points.pop()
            if not (10.3<x<12.6 and 46.2<y<47.2):
                continue
            yield dict(id='odh-'+r['Id'],name=clean(name),x=x,y=y,language='en',
                       label='Gönguleið' if 'hiking' in tags else 'Hjólaleið',
                       season=seasons.pop(),updated=r['LastChange'][:10])


def lines(parts,bounds=(11.8,40.4,15,42.6)):
    west,south,east,north=bounds
    for part in parts:
        if part['route_type']=='split':
            yield from lines(part['forward'],bounds)
            yield from lines(part['backward'],bounds)
            continue
        if part['route_type']!='linear':
            raise ValueError('nested relation')
        for way in part['ways']:
            geom = way['geometry']
            if geom['type']!='LineString' or len(geom['coordinates'])<2:
                raise ValueError('incomplete line')
            line = []
            for x,y in geom['coordinates']:
                lon = math.degrees(x/6378137)
                lat = math.degrees(math.atan(math.sinh(y/6378137)))
                if not (west<lon<east and south<lat<north):
                    raise ValueError('outside region')
                line.append((round(lon*1e5),round(lat*1e5)))
            yield line


def pack(line):
    # Delta encoding in 1e-5 degrees. Each OSM way is independent.
    result = []
    prev = (0,0)
    for point in line:
        for coord,old in zip(point,prev):
            delta = coord-old
            n = 2*delta if delta>=0 else -2*delta-1
            while n>=32:
                result.append(chr(95+(n&31)))
                n >>= 5
            result.append(chr(63+n))
        prev = point
    return ''.join(result)


def trails(directory,bounds=(11.8,40.4,15,42.6)):
    for file in sorted(Path(directory).iterdir()):
        if not file.name.isdigit():
            continue
        r = read(file)
        tags = r['tags']
        kind = tags.get('route')
        if (r['type']!='relation' or str(r['id'])!=file.name or tags.get('type')!='route'
                or kind not in ('hiking','foot','bicycle') or not r.get('name')
                or tags.get('access') in ('private','no') or tags.get('seasonal')):
            continue
        route = r['route']
        if not 0<route['length']<=60000:
            continue
        try:
            geometry = [pack(line) for line in lines(route['main'],bounds)]
        except ValueError as error:
            print(file.name,error)
            continue
        if not geometry or len(json.dumps(geometry))>26000:
            continue
        yield dict(id='wmt-'+file.name,name=r['name'],label='Hjólaleið' if kind=='bicycle' else 'Gönguleið',
                   language='und',metres=route['length'],lines=geometry)


if __name__=='__main__':
    stamp,directory,madrid,modified,*odh = sys.argv[1:]
    write('wmt',stamp,'Waymarked Trails · © OpenStreetMap contributors · ODbL 1.0',trails(directory))
    write('odh',stamp,'Open Data Hub · CC0',starts(odh))
    write('madrid',modified,'Ayuntamiento de Madrid · Mercados municipales · CC BY 4.0',markets(madrid))
