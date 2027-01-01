"""Build public extracts in a new review directory. Never overwrite app files."""
import datetime
import gzip
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

import open_routes

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
TODAY = datetime.date.today().isoformat()


def download(url, target, *, guard=None, opener=urlopen, timeout=50):
    with opener(url, timeout=timeout) as response:
        if guard:
            if response.status!=200 or response.headers.get('Content-Range'):
                raise ValueError('Incomplete HTTP response')
            guard(response.headers, datetime.datetime.now(datetime.timezone.utc))
        data = response.read(60000001)
        if guard and int(response.headers.get('Content-Length', len(data))) != len(data):
            raise ValueError('Truncated response')
    if data.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
            data=stream.read(60000001)
    if not data or len(data)>60000000:
        raise ValueError('Unexpected response size')
    target.write_bytes(data)
    return target


def build(source, work):
    def run(script,*args):
        return subprocess.check_output([sys.executable, '-B', TOOLS/script,*args],cwd=work)
    if source=='paris':
        api='https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/marches-decouverts'
        data=run('paris_markets.py', download(api,work/'meta'),
                 download(api+'/records?limit=100',work/'records'))
        (work/'nearby-paris.json').write_bytes(data)
    elif source=='tenerife':
        run('tenerife.py',work/'cache')
    elif source=='mic':
        api='https://www.dati.gov.it/opendata/api/3/action/package_show?id=f43f148b-01fb-406d-8337-b92f8dbb6543'
        meta=download(api,work/'meta')
        links={r['url'] for r in open_routes.read(meta)['result']['resources']}
        files=[]
        for file in ['Lazio.ttl','Campania.rdf']:
            url='https://dati.beniculturali.it/dataset/dataset-luoghi'+file
            if url not in links:
                raise ValueError('Resource not listed')
            files.append(download(url,work/file))
        run('italy_culture.py',TODAY,meta,*files)
    else:
        current=open_routes.read(ROOT/f'nearby-{source}.json')
        if source=='odh':
            files=[]
            for city in ['Bolzano','Merano']:
                for page in range(1,11):
                    url=f'https://tourism.api.opendatahub.com/v1/Activity?pagesize=30&lang=en&searchfilter={city}&pagenumber={page}'
                    path=download(url,work/(city+str(page)))
                    result=open_routes.read(path)
                    if result['CurrentPage']!=page or result['TotalPages']>10:
                        raise ValueError('Review pagination')
                    files.append(path)
                    if page==result['TotalPages']:
                        break
            rows=open_routes.starts(files)
        elif source=='wmt':
            # Revalidate known relations only. No expansion to unreviewed networks.
            for row in current['rows']:
                ident=row['id'].split('-')[1]
                site='cycling' if row['label']=='Hjólaleið' else 'hiking'
                time.sleep(1)
                download(f'https://{site}.waymarkedtrails.org/api/v1/details/relation/{int(ident)}',work/ident)
            rows=open_routes.trails(work)
        else:
            url='https://datos.madrid.es/egob/catalogo/200967-0-mercados.json'
            rows=open_routes.markets(download(url,work/'markets'))
        unique={r['id']:r for r in rows}
        payload=dict(provider=source,date=TODAY,credit=current['credit'],rows=[unique[k] for k in sorted(unique)])
        if source=='madrid':
            payload['retrieved']=True
        (work/f'nearby-{source}.json').write_text(json.dumps(payload,ensure_ascii=False,indent=1)+'\n')


def main(out,sources):
    out.mkdir(exist_ok=False)
    failed=False
    for source in sources:
        try:
            with tempfile.TemporaryDirectory() as tmp:
                work=Path(tmp)
                build(source,work)
                paths=list(work.glob('nearby-*.json'))
                if len(paths)!=(2 if source=='mic' else 1):
                    raise ValueError('Missing output')
                for path in paths:
                    key='items' if source=='paris' else 'rows'
                    old=open_routes.read(ROOT/path.name)[key]
                    new=open_routes.read(path)[key]
                    print(path.name,len(old),'->',len(new),flush=True)
                    if not new or len(new)<len(old):
                        raise ValueError('Review reduced coverage')
                for path in paths:
                    (out/path.name).write_bytes(path.read_bytes())
        except Exception as err:
            print(source,err,flush=True)
            failed=True
    return int(failed)


if __name__=='__main__':
    names=['paris','madrid','odh','mic','tenerife','wmt']
    if not __debug__ or len(sys.argv)<2 or set(sys.argv[2:])-set(names):
        sys.exit('python tools/refresh_open.py NEW_FOLDER [paris madrid odh mic tenerife wmt]')
    sys.exit(main(Path(sys.argv[1]),sys.argv[2:] or names))
