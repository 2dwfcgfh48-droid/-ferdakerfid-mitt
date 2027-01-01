"""Public geographic extract for the existing ODH coverage area. No device coordinates."""
import datetime as dt
import html
import json
import math
import re

from refresh_open import download
from urllib.parse import urlsplit

BASE = 'https://tourism.api.opendatahub.com/v1/'
AREA = 'language=en&latitude=46.5&longitude=11.35&radius=15000&active=true&odhactive=true'
FIELDS = 'Id,Detail,LicenseInfo,Source,GpsInfo,TagIds,LastChange,Active,OdhActive,ContactInfos,ImageGallery'

# A compound tag such as barscafesbistros cannot verify the cafe filter.
GROUPS = {
    'sights': {
        'museums': ('Safn','museums'), 'forts castles': ('Kastali eða virki','historic'),
        'historical buildings': ('Söguleg bygging','historic'), 'historical squares': ('Sögulegt torg','historic'),
        'churches monasteries': ('Kirkja eða klaustur',None), 'monuments natural monuments': ('Minnismerki eða náttúruvætti',None),
        'architecture': ('Byggingarlist',None), 'viewpoints': ('Útsýnisstaður',None)},
    'practical': {
        'pharmacies': ('Apótek','pharmacy'), 'dentists': ('Tannlæknir','dentist'), 'doctors': ('Læknir','medical'),
        'refill points for drinking water': ('Drykkjarvatn','water'), 'groceries': ('Matvara','groceries'),
        'electric charging stations': ('Hleðslustöð','charging'), 'ebike charging station': ('Hleðsla rafhjóla',None),
        'banks cash machines': ('Banki eða hraðbanki',None), 'public wlan': ('Þráðlaust net',None),
        'information office': ('Upplýsingaskrifstofa',None), 'bus stops': ('Strætóstopp',None),
        'libraries': ('Bókasafn',None), 'parking areas': ('Bílastæði',None)},
    'food': {
        'wine bars': ('Vínbar','wine'), 'restaurants': ('Veitingastaður','restaurants'),
        'ice cream parlor': ('Ísbúð',None), 'barscafesbistros': ('Bar, kaffihús eða bístró',None),
        'wineries': ('Víngerð',None), 'pizzerias': ('Pítsustaður','restaurants')},
    'outdoors': {
        'viewpoints': ('Útsýnisstaður',None), 'playgrounds': ('Leikvöllur',None),
        'outdoor pools': ('Útisundlaug',None), 'cycling': ('Hjólaleið',None), 'hiking': ('Gönguleið',None)}
}


def pages(kind, folder):
    seen = set()
    total = None
    for number in range(1, 11):
        url = f'{BASE}{kind}?pagesize=500&{AREA}&fields={FIELDS}&pagenumber={number}'
        data = json.loads(download(url, folder/f'page{number}').read_bytes())
        if total is None:
            total = data['TotalResults']
        if data['CurrentPage'] != number or total != data['TotalResults']:
            raise ValueError('Changed pagination')
        for row in data['Items']:
            if row['Id'] in seen:
                raise ValueError('Duplicate page item')
            seen.add(row['Id'])
            yield row
        if number == data['TotalPages'] and len(seen) == total:
            return
    raise ValueError('Incomplete regional extract')


def eligible(r):
    rights = r['LicenseInfo']
    return (rights['License']=='CC0' and rights['ClosedData'] is False and
            r['Active'] is True and r['OdhActive'] is True)


def point(r, kind):
    points = {(p['Longitude'],p['Latitude']) for p in r['GpsInfo'] or [] if p.get('Gpstype')==kind}
    if len(points)==1:
        x,y = points.pop()
        if 10.3<x<12.6 and 46.2<y<47.2:
            return x,y


def plain(text):
    return ' '.join(html.unescape(re.sub('<[^>]*>', ' ', text or '')).split())


def photo(r, name):
    for image in r.get('ImageGallery') or []:
        caption = plain((image.get('ImageDesc') or {}).get('en'))
        words = set(re.findall(r'[a-z]{4,}', name.lower())) & set(re.findall(r'[a-z]{4,}',caption.lower()))
        if not words - {'tour','hiking','trail','from','walk','winter','summer','bike','cycling','route','excursion','with','mountain','south','tyrol'}:
            continue
        if (image.get('License')=='CC0' and image.get('IsInGallery') and image.get('CopyRight')
                and not image.get('ValidTo') and not image.get('ValidFrom')
                and re.fullmatch(r'https://doc\.lts\.it/image-server/api/render-images\?ID=[a-f0-9]{32}',image.get('ImageUrl',''))):
            return dict(url=image['ImageUrl'],author=image['CopyRight'],title=caption,license='CC0')


def places(rows):
    results = []
    for r in rows:
        key = r['Id']
        detail = r['Detail'].get('en') or {}
        name = plain(detail.get('Title'))
        if not eligible(r) or not name or not re.fullmatch(r'[a-zA-Z0-9_-]{3,100}',key):
            continue
        tags = set(r['TagIds'] or [])
        trail = 'activity' in tags and bool(tags & {'hiking','cycling'})
        coords = point(r, 'startingpoint' if trail else 'position')
        if not coords:
            continue
        labels, filters = {}, {}
        for cat, options in GROUPS.items():
            for tag,(label,sub) in options.items():
                if tag not in tags or (tag in ('cycling','hiking') and not trail):
                    continue
                labels.setdefault(cat,label)
                if sub and sub not in filters.get(cat,[]):
                    filters.setdefault(cat,[]).append(sub)
        # Composite sites: retain supported activities without implying a single-purpose venue.
        if {'parks','playgrounds'} <= tags:
            labels['outdoors'] = 'Garður með leikvelli'
            if tags & {'football fields','beach volleyball'}:
                labels['outdoors'] = 'Garður með leikvelli og íþróttasvæði'
        if {'groceries','fashion clothing','sports equipment','pet supplies'} <= tags:
            labels['practical'] = 'Verslanir með matvöru og öðrum vörum'
        # A joint nightlife/shop classification alone is not proof of a grocery shop.
        if 'groceries' in tags and 'nightlife and entertainment' in tags:
            filters['practical'].remove('groceries')
            if labels.get('practical')=='Matvara':
                labels['practical']='Verslun og afþreying'
        if labels.get('sights')=='Kastali eða virki' and not re.search(r'\b(castle|fort|fortress|castel|schloss|burg)\b',name,re.I):
            labels['sights']='Sögustaður'
        for tag,pattern,cat,label,sub in [
            ('banks cash machines',r'\b(atm|bankomat|bancomat)\b','practical','Hraðbanki','atm'),
            ('barscafesbistros',r'\bcaf[eéè]\b','food','Kaffihús','cafes'),
            ('churches monasteries',r'\b(church|chapel|cathedral|chiesa|kirche)\b','sights','Kirkja eða kapella','churches')
        ]:
            if tag in tags and re.search(pattern,name,re.I):
                filters.setdefault(cat,[]).append(sub)
                labels[cat]=label
        if not labels:
            continue
        x,y = coords
        item = dict(id='hub-'+key,name=name,x=x,y=y,labels=labels,filters=filters,updated=r['LastChange'][:10])
        if trail:
            labels['outdoors'] = 'Hjólaleið' if 'cycling' in tags else 'Gönguleið'
            item['trail'] = 'bicycle_trail' if 'cycling' in tags else 'walking_trail'
            if len(tags & {'summer','winter'})==1:
                item['season'] = next(iter(tags & {'summer','winter'}))
            picture = photo(r,name)
            if picture:
                item['picture'] = picture
        body = plain(detail.get('BaseText'))
        if detail.get('Language')=='en' and 60<=len(body)<=3500 and re.search(r'\b(the|is|of|and|was|has)\b',body,re.I):
            item.update(text=body,language='en')
        contact = ((r.get('ContactInfos') or {}).get('en') or {}).get('Url')
        item['_site'] = urlsplit(contact or '').netloc.lower().removeprefix('www.')
        results.append(item)
    # Prefer the documented record for the same named site within 20 m.
    kept = []
    def identity(item):
        name=item['name'].casefold()
        if 'sights' in item['labels']:
            name=re.sub(r'(?<=\w)/\w+(?=\s)', '',name).split(' - ')[0]
            if name.startswith('castle '):
                name=name[7:]+' castle'
        return name
    for item in sorted(results,key=lambda r:(not bool(r.get('text')),r['id'])):
        name = identity(item)
        for r in kept:
            if (item.get('trail')!=r.get('trail')
                    or math.hypot(77000*(item['x']-r['x']),111200*(item['y']-r['y']))>20):
                continue
            other = identity(r)
            same_site = item['_site'] and item['_site']==r['_site']
            if item['labels']!=r['labels']:
                # Distinct activities may share a building. Require overlapping categories
                # and corroboration before merging a POI with another provider record.
                if (name!=other or not set(item['labels']).intersection(r['labels']) or
                        item.get('trail') or not (same_site or
                        (not item['_site'] and not r['_site'] and
                         math.hypot(77000*(item['x']-r['x']),111200*(item['y']-r['y']))<=5))):
                    continue
            if name==other or (same_site and 'sights' in item['labels'] and
                               (name.startswith(other+' ') or other.startswith(name+' '))):
                for cat,label in item['labels'].items():
                    if cat not in r['labels']:
                        r['labels'][cat]=label
                    elif label not in r['labels'][cat].split(' · '):
                        r['labels'][cat]+=' · '+label
                for cat,values in item['filters'].items():
                    r['filters'][cat]=sorted(set(values).union(r['filters'].get(cat,[])))
                r.setdefault('aliases',[]).append(item['id'])
                break
        else:
            kept.append(item)
    for item in kept:
        del item['_site']
    return kept


def cameras(folder):
    data = json.loads(download(BASE+'WebcamInfo?pagesize=200&'+AREA,folder/'webcams').read_bytes())
    if data['TotalPages']!=1:
        raise ValueError('Incomplete camera coverage')
    for r in data['Items']:
        loc = point(r,'position')
        if not eligible(r) or not loc or r['Source']!='feratel':
            continue
        url = (r['ContactInfos'].get('en') or {}).get('Url') or ''
        name = plain((r['Detail'].get('en') or {}).get('Title'))
        if not name or not re.fullmatch(r'https://www\.feratel\.com/en/webcams/italy/[a-z0-9/-]+-\d+',url):
            continue
        if url.split('-')[-1]!=str(r['WebcamId']) or not re.fullmatch('FERATEL_[A-Z0-9_-]+',r['Id']):
            continue
        yield dict(id='hub-'+r['Id'],name=name,x=loc[0],y=loc[1],labels={'webcams':'Vefmyndavél'},camera=url)


def catalogue(folder):
    records = {r['Id']:r for r in pages('ODHActivityPoi',folder)}
    # Preserve outlying records from the earlier keyword search at their actual coordinates.
    for kind in ['Poi','Gastronomy']:
        url = BASE+kind+'?pagesize=100&lang=en&searchfilter=Bolzano'
        extra = json.loads(download(url,folder/kind).read_bytes())
        if extra['TotalPages']>1:
            raise ValueError('Incomplete supplementary coverage')
        for r in extra['Items']:
            records.setdefault(r['Id'],r)
    rows = places(records.values())
    rows.extend(cameras(folder))
    if not all(any(cat in r['labels'] for r in rows) for cat in [*GROUPS,'webcams']):
        raise ValueError('Missing category')
    return dict(provider='hub',date=str(dt.date.today()),credit='Open Data Hub · CC0',rows=rows)
