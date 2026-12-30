"""Generate a review candidate from two bounded public register requests."""
import datetime
import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen

URL='https://webgate.ec.europa.eu/eambrosia-api/api/geographical-indications'
TARGET=Path(__file__).resolve().parents[1]/'nearby-origins.json'


def fetch(page):
    with urlopen(f'{URL}?size=2000&page={page}', timeout=120) as response:
        payload=response.read(16000001)
    if len(payload)>16000000:
        raise ValueError('Oversized register')
    return json.loads(payload)


def extract(pages):
    records={}
    for number,page in enumerate(pages):
        if page['number']!=number or page['totalPages']!=2 or page['totalElements']!=pages[0]['totalElements']:
            raise ValueError('Review pagination')
        for row in page['content']:
            key=row['giIdentifier']
            if key in records or not re.fullmatch('EUGI[0-9]+',key):
                raise ValueError('Review identifier')
            records[key]=row
    if len(records)!=pages[0]['totalElements']:
        raise ValueError('Incomplete register')
    rows=[]
    for key,r in sorted(records.items()):
        reg=r.get('registration') or {}
        if (reg.get('status')!='REGISTERED' or not reg.get('registrationDate') or
            reg.get('cancellationDate') or r['removedFlag'] is not False or r['cancellation'] or
            r['productType'] not in ('Food','Wine','Spirit drink') or r['giType'] not in ('PDO','PGI','GI')):
            continue
        if len(r['countries'])==1 and r['protectedNames']:
            if not re.fullmatch('[a-zA-Z]{2}',r['countries'][0]) or not all(
                    isinstance(n,str) and 0<len(n.strip())<=500 for n in r['protectedNames']):
                raise ValueError('Review country or names')
            datetime.date.fromisoformat(r['modificationDateTime'][:10])
            rows.append([key,r['countries'][0].upper(),r['productType'],r['giType'],r['protectedNames'],r['modificationDateTime'][:10]])
    return rows


def build(out,pages):
    rows=extract(pages)
    old=json.loads(TARGET.read_text())['rows'] if TARGET.exists() else []
    index={r[0]:r for r in rows}
    if not rows or any(r[0] not in index or index[r[0]][-1]<r[-1] for r in old):
        raise ValueError('Review removal or older record')
    print(len(old),'->',len(rows),'changed',sum(r!=index[r[0]] for r in old))
    with out.open('x') as file:
        json.dump(dict(checked=datetime.date.today().isoformat(),rows=rows),file,ensure_ascii=False,separators=(',',':'))


if __name__=='__main__':
    build(Path(sys.argv[1]),[fetch(i) for i in range(2)])
