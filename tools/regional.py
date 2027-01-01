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
from open_routes import trails

TODAY = dt.date.today()
END = TODAY + dt.timedelta(days=30)
PUBLISHER = 'DataTourisme - Région Bretagne'
UID = 5038375


def paris(folder):
    reader = runpy.run_path(str(ROOT/'tests/nearby/refresh-catalog.py'))
    url = 'https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/que-faire-a-paris-'
    meta = json.loads(download(url,folder/'meta').read_bytes())['metas']['default']
    if 'odbl' not in str(meta.get('license_url','')).lower():
        raise ValueError('Review licence',meta.get('license'),meta.get('license_url'))
    def fetch(endpoint,headers):
        data = json.loads(download(endpoint,folder/'events').read_bytes())
        data['results'] = [r for r in data['results'] if not r.get('cancelled') and not r.get('canceled')
                           and r.get('date_start') and r.get('date_end') and
                           dt.datetime.fromisoformat(r['date_start']) < dt.datetime.fromisoformat(r['date_end'])]
        return data
    status, rows = reader['collect']('paris_events',('fr',48.8566,2.3522),15000,TODAY,fetch,{})
    if status!='ok':
        raise ValueError(status)
    return list({r['id']:r for r in rows}.values())


def helsinki(folder):
    # Same source, date semantics and canonical links as the live municipal feed.
    reader = runpy.run_path(str(ROOT/'tests/nearby/refresh-catalog.py'))
    meta = json.loads(download('https://hri.fi/data/api/3/action/package_search?q=Linked%20Events',folder/'hri').read_bytes())
    dataset = next(d for d in meta['result']['results'] if d['name']=='linked-events-tapahtumarajapinta')
    if dataset.get('license_url')!='https://creativecommons.org/licenses/by/4.0/':
        raise ValueError('Review Helsinki licence')
    url = (f'https://api.hel.fi/linkedevents/v1/event/?start={TODAY}&end={END}&include=location'
           '&page_size=100&sort=start_time&max_duration=24h&data_source=helsinki&super_event_type=none')
    data = json.loads(download(url,folder/'events').read_bytes())
    data['data'] = [r for r in data['data'] if r.get('data_source')=='helsinki' and
                    r.get('location') and r['location'].get('id')!='helsinki:internet' and
                    not r['location'].get('deleted') and r.get('start_time') and r.get('end_time') and
                    dt.datetime.fromisoformat(r['start_time'])<dt.datetime.fromisoformat(r['end_time'])]
    _, rows = reader['municipal_items']('helsinki_events',data,'FI',(60.1699,24.9384),15000,TODAY,END)
    return [dict(r,id=r['source'].split('/')[-1].replace(':','-'),provider='helsinki_events',
                 validUntil=str(TODAY+dt.timedelta(days=1))) for r in {r['source']:r for r in rows}.values()][:30]


def brittany(folder):
    reader = runpy.run_path(str(ROOT/'tests/nearby/openagenda-feed.py'))
    html = download('https://openagenda.com/fr/datatourisme-region-bretagne',folder/'license').read_text().replace(r'\"','"')
    rights = json.JSONDecoder().raw_decode(html.split('"rights":',1)[1])[0]
    if (rights['license']['id']!='etalab-2.0' or rights['publisher']['name']!=PUBLISHER or
            f'"agendaUid":{UID}' not in html):
        raise ValueError('Review agenda rights')
    url = f'https://openagenda.com/agendas/{UID}/events.json?oaq%5Border%5D=proximity&oaq%5Blat%5D=48.11&oaq%5Blng%5D=-1.68'
    data = json.loads(download(url,folder/'agenda').read_bytes())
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


def hub(folder):
    places, events = {}, {}
    groups = {
        'sights':{'museums':'Safn','forts castles':'Kastali eða virki','historical buildings':'Söguleg bygging','churches monasteries':'Kirkja eða klaustur'},
        'practical':{'pharmacies':'Apótek','public wlan':'Þráðlaust net','information office':'Upplýsingaskrifstofa','bus stops':'Strætóstopp','libraries':'Bókasafn','parking areas':'Bílastæði','electric charging stations':'Hleðslustöð'},
        'food':{'restaurants':'Veitingastaður','ice cream parlor':'Ísbúð','barscafesbistros':'Bar, kaffihús eða bístró','wineries':'Víngerð'},
        'outdoors':{'viewpoints':'Útsýnisstaður','playgrounds':'Leikvöllur','outdoor pools':'Útisundlaug'}
    }
    for kind in ['Poi','Gastronomy','Event']:
        url=f'https://tourism.api.opendatahub.com/v1/{kind}?pagesize=100&lang=en&searchfilter=Bolzano'
        if kind=='Event':
            url+=f'&begindate={TODAY}&enddate={END}'
        data=json.loads(download(url,folder/kind).read_bytes())
        if data['TotalPages']>1:
            raise ValueError('Review pagination')
        for r in data['Items']:
            if (r['LicenseInfo']['License']!='CC0' or r['LicenseInfo']['ClosedData'] is not False or
                    not r['Active'] or not r['OdhActive']):
                continue
            name=(r['Detail'].get('en') or {}).get('Title')
            points={(p['Longitude'],p['Latitude']) for p in r['GpsInfo'] if p['Gpstype']=='position'}
            if len(points)!=1 or not name:
                continue
            x,y=points.pop()
            if not (10.3<x<12.6 and 46.2<y<47.2):
                continue
            key=r['Id']
            if kind=='Event':
                if not re.fullmatch('[A-F0-9]{32}',key):
                    continue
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
            elif re.fullmatch('smgpoi[a-z0-9]+',key):
                labels={cat:next((v for k,v in tags.items() if k in r['TagIds']),None) for cat,tags in groups.items()}
                if any(labels.values()):
                    places[key]=dict(id='hub-'+key,name=name,x=x,y=y,labels=labels,updated=r['LastChange'][:10])
    return dict(provider='hub',date=str(TODAY),credit='Open Data Hub · CC0',rows=list(places.values())),list(events.values())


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
    builds={'bretagne':brittany,'hub':hub,'teide':tenerife,'helsinki':helsinki,'paris':paris}
    failed=False
    for name in sys.argv[2:] or builds:
        build=builds[name]
        with tempfile.TemporaryDirectory() as tmp:
            try:
                result=build(Path(tmp))
                if name=='hub':
                    places,result=result
                    if not places['rows']:
                        raise ValueError('No places')
                    (out/'nearby-hub.json').write_text(json.dumps(places,ensure_ascii=False,indent=1)+'\n')
                if name!='teide':
                    result=dict(version=1,reviewedOn=str(TODAY),items=result)
                count=len(result.get('items',result.get('rows')))
                if not count:
                    raise ValueError('No records')
                print(name,count,flush=True)
                (out/f'nearby-{name}-{"routes" if name=="teide" else "events"}.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
            except Exception as error:
                failed=True
                print(name,repr(error),flush=True)
    sys.exit(int(failed))
