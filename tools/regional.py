"""Stage additional OpenAgenda, Open Data Hub and Waymarked Trails records."""
import datetime as dt
import json
from pathlib import Path
import re
import runpy
import sys
import tempfile
import time

from refresh_open import download, ROOT
import event_guard
from open_routes import trails
from hub_places import AREA, BASE, catalogue, eligible, point, plain

TODAY = dt.datetime.now(dt.timezone.utc).date()
END = TODAY + dt.timedelta(days=30)
PUBLISHER = 'DataTourisme - Région Bretagne'
UID = 5038375


def paris(folder, get=None):
    get = get or download
    reader = runpy.run_path(str(ROOT/'tests/nearby/refresh-catalog.py'))
    url = 'https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/que-faire-a-paris-'
    meta = json.loads(get(url,folder/'meta').read_bytes())['metas']['default']
    if 'odbl' not in str(meta.get('license_url','')).lower():
        raise ValueError('Review licence',meta.get('license'),meta.get('license_url'))
    empty = None
    def fetch(endpoint,headers):
        nonlocal empty
        data = json.loads(get(endpoint,folder/'events',guard=event_guard.fresh).read_bytes())
        if data.get('partial') or data.get('error') or data.get('complete') is False:
            raise ValueError('Incomplete response')
        empty = event_guard.empty_result(data['results'], data['total_count'],
            lambda r: r.get('cancelled') is True or r.get('canceled') is True)
        if len(data['results'])!=min(25,data['total_count']):
            raise ValueError('Incomplete Paris page')
        data['results'] = [r for r in data['results'] if not r.get('cancelled') and not r.get('canceled')
                           and r.get('date_start') and r.get('date_end') and
                           dt.datetime.fromisoformat(r['date_start']) < dt.datetime.fromisoformat(r['date_end'])]
        return data
    status, rows = reader['collect']('paris_events',('fr',48.8566,2.3522),15000,TODAY,fetch,{})
    if status=='empty' and empty is event_guard.CONFIRMED_EMPTY:
        return empty
    if status!='ok':
        raise ValueError(status)
    return list({r['id']:r for r in rows}.values())


def helsinki(folder, get=None):
    get = get or download
    # Same source, date semantics and canonical links as the live municipal feed.
    reader = runpy.run_path(str(ROOT/'tests/nearby/refresh-catalog.py'))
    meta = json.loads(get('https://hri.fi/data/api/3/action/package_search?q=Linked%20Events',folder/'hri').read_bytes())
    dataset = next(d for d in meta['result']['results'] if d['name']=='linked-events-tapahtumarajapinta')
    if dataset.get('license_url')!='https://creativecommons.org/licenses/by/4.0/':
        raise ValueError('Review Helsinki licence')
    url = (f'https://api.hel.fi/linkedevents/v1/event/?start={TODAY}&end={END}&include=location'
           '&page_size=100&sort=start_time&max_duration=24h&data_source=helsinki&super_event_type=none')
    data = json.loads(get(url,folder/'events',guard=event_guard.fresh).read_bytes())
    if data.get('partial') or data.get('error') or data.get('complete') is False:
        raise ValueError('Incomplete response')
    meta = data['meta']
    if meta.get('previous') or len(data['data'])!=min(100,meta['count']) or bool(meta.get('next'))!=(meta['count']>100):
        raise ValueError('Incomplete Helsinki page')
    if not meta.get('next'):
        empty = event_guard.empty_result(data['data'], meta['count'],
            lambda r: r.get('event_status') in ('EventCancelled','EventPostponed') or r.get('deleted') is True)
        if empty is event_guard.CONFIRMED_EMPTY:
            return empty
    data['data'] = [r for r in data['data'] if r.get('data_source')=='helsinki' and
                    r.get('location') and r['location'].get('id')!='helsinki:internet' and
                    not r['location'].get('deleted') and r.get('start_time') and r.get('end_time') and
                    dt.datetime.fromisoformat(r['start_time'])<dt.datetime.fromisoformat(r['end_time'])]
    _, rows = reader['municipal_items']('helsinki_events',data,'FI',(60.1699,24.9384),15000,TODAY,END)
    return [dict(r,id=r['source'].split('/')[-1].replace(':','-'),provider='helsinki_events',
                 validUntil=str(TODAY+dt.timedelta(days=1))) for r in {r['source']:r for r in rows}.values()][:30]


def brittany(folder, get=None):
    get = get or download
    reader = runpy.run_path(str(ROOT/'tests/nearby/openagenda-feed.py'))
    html = get('https://openagenda.com/fr/datatourisme-region-bretagne',folder/'license').read_text().replace(r'\"','"')
    rights = json.JSONDecoder().raw_decode(html.split('"rights":',1)[1])[0]
    if (rights['license']['id']!='etalab-2.0' or rights['publisher']['name']!=PUBLISHER or
            f'"agendaUid":{UID}' not in html):
        raise ValueError('Review agenda rights')
    url = f'https://openagenda.com/agendas/{UID}/events.json?oaq%5Border%5D=proximity&oaq%5Blat%5D=48.11&oaq%5Blng%5D=-1.68'
    data = json.loads(get(url,folder/'agenda',guard=event_guard.fresh).read_bytes())
    if data.get('partial') or data.get('error') or data.get('complete') is False:
        raise ValueError('Incomplete response')
    if len(data['events']) < min(20, data.get('total',20)):
        raise ValueError('Incomplete agenda page')
    if 'total' in data:
        empty = event_guard.empty_result(data['events'], data['total'], lambda r: r.get('cancelled') is True or r.get('status') in ('cancelled','postponed'))
        if empty is event_guard.CONFIRMED_EMPTY:
            return empty
    checked = []
    for row in data['events']:
        if (row.get('status')!=1 or row['origin']['uid']!=UID or
                row['location'].get('timezone')!='Europe/Paris' or
                row['permalink']!=f"https://openagenda.com/agendas/{UID}/events/{row['uid']}"):
            continue
        checked.append(dict(row,canonicalUrl=row['permalink']))
    area=('fr',48.2,-3.0)
    feed=dict(uid=UID,area=area,radius=150000,publisher=PUBLISHER)
    return reader['event_items']({'events':checked},feed,area,150000,TODAY)[1]


def hub(folder, get=None):
    get = get or download
    events = {}
    total = None
    seen = set()
    cancelled = {}
    for number in range(6):
        target = AREA if number else 'searchfilter=Bolzano&language=en'
        url = f'{BASE}Event?pagesize=200&{target}&begindate={TODAY}&enddate={END}&pagenumber={number or 1}'
        data = json.loads(get(url,folder/f'Event{number}',guard=event_guard.fresh).read_bytes())
        if data.get('partial') or data.get('error') or data.get('complete') is False or data['CurrentPage']!=(number or 1):
            raise ValueError('Incomplete Hub page')
        if type(data['TotalResults']) is not int or data['TotalResults']<0 or not isinstance(data['Items'],list):
            raise ValueError('Invalid Hub response')
        if not data['TotalResults'] and not data['Items'] and data['TotalPages'] in (0,1):
            if number==0:
                continue
            if number==1:
                total=0
                break
        if not data['Items'] or (not number and data['TotalResults']!=len(data['Items'])):
            raise ValueError('Incomplete Hub response')
        if not 1<=data['TotalPages']<=(5 if number else 1):
            raise ValueError('Review pagination')
        if number:
            if total is None:
                total=data['TotalResults']
            if total!=data['TotalResults']:
                raise ValueError('Event page count changed')
        if len({r['Id'] for r in data['Items']})!=len(data['Items']):
            raise ValueError('Duplicate event')
        for r in data['Items']:
            if number:
                if r['Id'] in seen:
                    raise ValueError('Duplicate event page')
                seen.add(r['Id'])
            name = plain((r['Detail'].get('en') or {}).get('Title'))
            coords = point(r,'position')
            key = r['Id']
            # The area query follows the keyword query. A newer cancellation must supersede it.
            events.pop(key,None)
            dates = r.get('EventDate')
            cancelled[key] = bool(dates) and all(d.get('Cancelled')=='1' or d.get('IsCancelled') is True for d in dates)
            if eligible(r) and name and coords and re.fullmatch('[A-F0-9]{32}',key):
                x,y = coords
                sessions=[d for d in r['EventDate'] if d.get('Cancelled')=='0'
                    and not d.get('IsCancelled') and d.get('Active') is not False and d['From'][:10]==d['To'][:10]
                    and TODAY<=dt.date.fromisoformat(d['From'][:10])<=END]
                dates=sorted({d['From'][:10] for d in sessions})
                times={day:sorted({d['Begin'][:5] for d in sessions if d['From'][:10]==day and
                                  re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d:00',d.get('Begin') or '')}) for day in dates}
                if dates:
                    events[key]=dict(id='odh-'+key.lower(),name=name,kind='event',provider='odh_events',
                        source='https://tourism.api.opendatahub.com/v1/Event/'+key,latitude=y,longitude=x,
                        country='IT',dates=dates,times=times,validUntil=str(TODAY+dt.timedelta(days=1)))
        if number and number==data['TotalPages']:
            break
    if total!=len(seen):
        raise ValueError('Incomplete event pages')
    return event_guard.CONFIRMED_EMPTY if all(cancelled.values()) else list(events.values())


EVENT_READERS = {'bretagne':brittany, 'hub':hub, 'helsinki':helsinki, 'paris':paris}


def tenerife(folder):
    routes=folder/'routes'
    routes.mkdir()
    for mode in ['hiking','cycling']:
        api=f'https://{mode}.waymarkedtrails.org/api/v1/'
        data=json.loads(download(api+'list/by_area?bbox=-1850000,3298000,-1840000,3309000&limit=15',folder/mode).read_bytes())
        for r in data['results']:
            if r['type']=='relation' and r.get('name') and r['group'] in ('LOC','REG'):
                time.sleep(1)
                key=str(int(r['id']))
                download(api+'details/relation/'+key,routes/key)
    return dict(provider='wmt',date=str(TODAY),credit='Waymarked Trails · © OpenStreetMap contributors · ODbL 1.0',
                rows=list(trails(routes,(-17,27.9,-16,28.7))))


if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir()
    builds={**EVENT_READERS,'places':catalogue,'teide':tenerife}
    failed=False
    report={}
    for name in sys.argv[2:] or builds:
        build=builds[name]
        with tempfile.TemporaryDirectory() as tmp:
            try:
                if name in event_guard.SOURCES:
                    count=event_guard.stage(out,ROOT,name,build,Path(tmp),TODAY)
                    report[name]=dict(status='review' if count else 'empty',count=count)
                    print(name,count,flush=True)
                    continue
                result=build(Path(tmp))
                if name=='places':
                    if not result['rows']:
                        raise ValueError('No places')
                    (out/'nearby-hub.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
                    print('places',len(result['rows']),flush=True)
                    continue
                count=len(result['rows'])
                if not count:
                    raise ValueError('No records')
                print(name,count,flush=True)
                (out/f'nearby-{name}-routes.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
            except Exception as error:
                failed=True
                report[name]=dict(status='blocked',reason=str(error))
                print(name,repr(error),flush=True)
    (out/'status.json').write_text(json.dumps(report,indent=2)+'\n')
    sys.exit(int(failed))
