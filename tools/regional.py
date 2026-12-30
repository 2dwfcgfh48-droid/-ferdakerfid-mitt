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
                dates=sorted({d['From'][:10] for d in r['EventDate'] if d.get('Cancelled')=='0'
                    and not d.get('IsCancelled') and d.get('Active') is not False and d['From'][:10]==d['To'][:10]
                    and TODAY<=dt.date.fromisoformat(d['From'][:10])<=END})
                if dates:
                    events[key]=dict(id='odh-'+key.lower(),name=name,kind='event',provider='odh_events',
                        source='https://tourism.api.opendatahub.com/v1/Event/'+key,latitude=y,longitude=x,
                        country='IT',dates=dates,validUntil=str(TODAY+dt.timedelta(days=1)))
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
    for name,build in [('bretagne',brittany),('hub',hub),('teide',tenerife)]:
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
                print(name,repr(error),flush=True)
    sys.exit(int(len(list(out.glob('*.json')))!=4))
