"""Fail closed before writing a review candidate. The installed edition is read only."""
import datetime as dt
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re

SOURCES = {
    'hub': ('odh_events','IT',(10.3,46.2,12.6,47.2),1),
    'bretagne': ('openagenda','FR',(-5.7,46.8,-0.8,49.1),1),
    'helsinki': ('helsinki_events','FI',(24.5,59.9,25.4,60.5),1),
    'paris': ('paris_events','FR',(1.9,48.5,2.8,49.2),2)
}


def fresh(headers, now):
    stamp = parsedate_to_datetime(headers['Date'])
    age = int(headers.get('Age','0'))
    if not 0<=age<=3600 or not -300<=(now-stamp).total_seconds()<=3600:
        raise ValueError('Stale or future HTTP response')


# Only a provider reader that verified the response envelope may signal zero.
CONFIRMED_EMPTY = object()


def empty_result(rows, total, cancelled):
    if type(total) is not int or total < 0 or not isinstance(rows, list) or len(rows) > total:
        raise ValueError('Invalid result count')
    if len(rows) == total and all(cancelled(row) for row in rows):
        return CONFIRMED_EMPTY
    if not rows:
        raise ValueError('Missing provider rows')


def validate(name, edition, today, previous):
    provider, country, (w,s,e,n), ttl = SOURCES[name]
    day = today.isoformat()
    if (edition['version']!=1 or edition['reviewedOn']!=day or previous['reviewedOn']>day
            or not isinstance(edition['items'],list) or edition.get('error') or edition.get('partial') or edition.get('complete') is False
            or type(edition.get('count',0)) is not int or edition.get('count',len(edition['items']))!=len(edition['items'])):
        raise ValueError('Empty, future or stale edition')
    if not edition['items']:
        if edition.get('complete') is True and edition.get('count')==0:
            return
        raise ValueError('Unconfirmed empty edition')
    seen = set()
    sources = set()
    for row in edition['items']:
        ident, url, dates = row['id'], row['source'], row['dates']
        if (row['provider']!=provider or row['kind']!='event' or row['country']!=country
                or row.get('cancelled') or row.get('canceled') or row.get('stale')
                or not w<row['longitude']<e or not s<row['latitude']<n
                or not row['name'].strip() or len(row['name'])>250
                or not re.fullmatch('[a-z0-9-]+',ident) or ident in seen or url in sources):
            raise ValueError('Invalid identity, region or duplicate')
        ok = {
            'hub': re.fullmatch('odh-[a-f0-9]{32}',ident) and url=='https://tourism.api.opendatahub.com/v1/Event/'+ident[4:].upper(),
            'paris': re.fullmatch(r'https://www\.paris\.fr/evenements/[a-z0-9-]+',url),
            'helsinki': re.fullmatch('helsinki-[a-z0-9]+',ident) and url=='https://tapahtumat.hel.fi/fi/tapahtumat/'+ident.replace('-',':'),
            'bretagne': re.fullmatch('openagenda-[0-9]+',ident) and url=='https://openagenda.com/agendas/5038375/events/'+ident[11:]
        }
        if not ok[name]:
            raise ValueError('Unexpected source')
        if (row['validUntil']!=str(today+dt.timedelta(days=ttl)) or not dates or dates!=sorted(set(dates))
                or any(not today<=dt.date.fromisoformat(d)<=today+dt.timedelta(days=30) for d in dates)):
            raise ValueError('Invalid date or validity')
        for date,times in row.get('times',{}).items():
            if not isinstance(times,list) or date not in dates or any(not re.fullmatch('(?:[01][0-9]|2[0-3]):[0-5][0-9]',t) for t in times):
                raise ValueError('Invalid time')
        seen.add(ident)
        sources.add(url)
    expected = sum(any(d>=day for d in r['dates']) for r in previous['items'])
    if len(seen)*2<expected:
        raise ValueError('Coverage fell by over half, inspect manually')


def stage(out, root, name, build, folder, today):
    filename = 'nearby-'+name+'-events.json'
    original = (root/filename).read_bytes()
    prior = json.loads(original)
    archive = out/'previous'
    archive.mkdir(exist_ok=True)
    (archive/filename).write_bytes(original)
    rows = build(folder)
    if rows is CONFIRMED_EMPTY:
        edition = dict(version=1,reviewedOn=str(today),items=[],complete=True,count=0)
    else:
        edition = dict(version=1,reviewedOn=str(today),items=rows,count=len(rows))
    if today!=dt.datetime.now(dt.timezone.utc).date():
        raise ValueError('UTC day changed during fetch')
    validate(name,edition,today,prior)
    target = out/filename
    tmp = target.with_suffix('.tmp')
    tmp.write_text(json.dumps(edition,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
    tmp.replace(target)
    return len(edition['items'])
