"""Offline review queue only. Never request credentials, fetch media or publish."""
import datetime as dt
from pathlib import Path
import re
import runpy
from urllib.parse import urlencode, urlsplit

agenda = runpy.run_path(str(Path(__file__).with_name('openagenda-feed.py')))
probe = agenda['probe']


def europeana_query(title):
    # Search metadata only. Authentication belongs on a configured server.
    if not re.fullmatch(r"[\w ’'.,-]{3,100}", title):
        raise ValueError('Invalid search phrase')
    return 'https://api.europeana.eu/record/v2/search.json?' + urlencode({
        'query': 'title:"' + title + '"', 'rows': 10, 'profile': 'rich'
    })


def historical_candidate(item, title, center, verified_media):
    """Require separate evidence for the exact digital object, never a thumbnail."""
    if item.get('type') != 'IMAGE' or title not in (item.get('title') or []):
        return
    if not re.fullmatch(r'/[\w-]+/[\w.-]+', item.get('id', '')):
        return
    lat, lon = item.get('edmPlaceLatitude'), item.get('edmPlaceLongitude')
    if not (isinstance(lat,list) and isinstance(lon,list) and len(lat)==len(lon)==1):
        return
    try:
        point = probe['parse_coordinates'](lat[0],lon[0])
        if probe["distance"](center,*point)>100:
            return
    except (ValueError,TypeError):
        return
    rights = 'http://creativecommons.org/publicdomain/zero/1.0/'
    if item.get('rights') not in ([rights], [rights.replace('http:', 'https:')]):
        return
    media = item.get('edmIsShownBy')
    if not isinstance(media,list) or len(media)!=1 or not isinstance(media[0],str):
        return
    url = urlsplit(media[0])
    if url.scheme!='https' or not url.hostname or url.username or url.password:
        return
    if (item['id'],media[0],item['rights'][0]) not in verified_media:
        return
    return {'caption':'Söguleg mynd · '+title, 'source':'https://www.europeana.eu/item'+item['id'],
            'rights':item['rights'][0], 'object':media[0]}


def french_record(record, center, radius, today):
    """DATAtourisme JSON-LD export subset. Keep French text in review only."""
    try:
        location = record['isLocatedAt'][0]
        if location['address'][0]['addressCountry'] != 'FR':
            return
        geo = location['geo']
        point = probe['parse_coordinates'](geo['latitude'],geo['longitude'])
        if probe['distance'](center,*point)>radius:
            return
        updated = dt.date.fromisoformat(record['lastUpdate'])
        if updated>today:
            return
        author = record['hasBeenCreatedBy']['legalName']
        title = record['rdfs:label']['fr'][0]
        about = record['hasDescription'][0]['dc:description']['fr'][0]
        if not all(isinstance(v,str) and v.strip() for v in (author,title,about)):
            return
        dates = set()
        for period in record.get('takesPlaceAt',[]):
            first = dt.date.fromisoformat(period['startDate'])
            if first==dt.date.fromisoformat(period['endDate']) and today<=first<=today+dt.timedelta(days=30):
                dates.add(first.isoformat())
        return dict(title=title,fr=about,author=author,updated=updated.isoformat(),
                    point=point,dates=sorted(dates))
    except (TypeError,ValueError,KeyError,IndexError):
        return


def breton_events(rows, feed, area, radius, day, creator, updated):
    """Re-use the OpenAgenda date/area contract for a reviewed regional feed."""
    if (feed['area'][0]!='fr' or area[0]!='fr' or not creator.strip() or
            dt.date.fromisoformat(updated)>day or feed['publisher']!='DataTourisme - Région Bretagne'):
        return []
    publisher = f"{feed['publisher']} · {creator} · {updated}"
    if len(publisher)>160:
        return []
    events = [r for r in rows if re.fullmatch(
        r'https://openagenda\.com/fr/datatourisme-region-bretagne/events/[a-z0-9_-]+',
        r.get('canonicalUrl',''))]
    return agenda['event_items']({'events':events},dict(feed,publisher=publisher),area,radius,day)[1]
