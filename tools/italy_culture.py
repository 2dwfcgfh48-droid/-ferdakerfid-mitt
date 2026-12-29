"""Offline builder. python tools/italy_culture.py DATE package.json Lazio.ttl Campania.rdf
Use rdflib 7.1.4 and the public Ministry exports listed in VEITUR.md.
"""
from datetime import date
from html import unescape
import json
import re
import sys
from pathlib import Path

import rdflib as rdf

TYPES = {
    'Museo, Galleria e/o raccolta': ('museums','Safn eða sýningarsalur'),
    'Chiesa o edificio di culto': ('churches','Kirkja eða guðshús'),
    'Area Archeologica': ('historic','Fornleifasvæði'),
    'Monumento': ('historic','Minnismerki'),
    'Monumento Funerario': ('historic','Grafarminjar'),
    'Parco Archeologico': ('historic','Fornleifagarður'),
    'Villa o Palazzo di interesse storico o artistico': ('historic','Sögulegt hús eða höll'),
    'Architettura Fortificata': ('historic','Varnarvirki'),
    'Parco o Giardino di interesse storico o artistico': ('historic','Sögulegur garður'),
    'Biblioteca Statale': ('library','Ríkisbókasafn'),
    'Biblioteca': ('library','Bókasafn'),
    'Archivio di Stato': ('archive','Ríkisskjalasafn'),
}
DAYS = dict(zip('Lunedì Martedì Mercoledì Giovedì Venerdì Sabato Domenica'.split(),
                'mán þri mið fim fös lau sun'.split()))
CLOCK = r'(?:[01]\d|2[0-3]):[0-5]\d'


def hours(record):
    groups = {}
    seen = set(record.get('Chiusura','').split('|'))
    for field in record.get('Orari','').split('|'):
        match = re.fullmatch(r'(\w+) \(([^()]+)\)',field.strip())
        if not match or match[1] not in DAYS or match[1] in seen:
            return ''
        seen.add(match[1])
        times = match[2]
        if not re.fullmatch(f'{CLOCK}[,-]{CLOCK}(,{CLOCK}-{CLOCK})?',times):
            return ''
        clocks = re.findall(CLOCK,times)
        if clocks != sorted(set(clocks)):
            return ''
        label = ', '.join(a+'–'+b for a,b in zip(clocks[::2],clocks[1::2]))
        groups.setdefault(label,[]).append(DAYS[match[1]])
    return ' · '.join(', '.join(days)+' '+time for time,days in groups.items())


def extract(path,fmt,city,bounds):
    g = rdf.Graph().parse(path,format=fmt)
    ns = {k:rdf.Namespace(v) for k,v in g.namespaces()}
    ns['geo'] = rdf.Namespace('http://www.w3.org/2003/01/geo/wgs84_pos#')

    def values(subject,key):
        prefix,field = key.split(':')
        return list(g.objects(subject,ns[prefix][field])) if subject else []

    def one(subject,key):
        vals = values(subject,key)
        return vals[0] if len(vals)==1 else None

    for obj in g.subjects(rdf.RDF.type,ns['cis'].CulturalInstituteOrSite):
        site = one(obj,'cis:hasSite')
        address = one(site,'cis:siteAddress')
        if not str(one(address,'clvapit:hasCity')).endswith('/City/'+city):
            continue
        kind = TYPES.get(str(one(obj,'dc:type')))
        name = one(obj,'cis:institutionalCISName')
        ident = str(obj).split('/')[-1]
        geometry = one(site,'clvapit:hasGeometry')
        coords = [one(obj,'geo:'+axis) for axis in ('long','lat')]
        if not kind or not name or not ident.isdigit() or not all(coords):
            continue
        if coords != [one(geometry,'clvapit:'+axis) for axis in ('long','lat')]:
            continue
        x,y = map(float,coords)
        west,south,east,north = bounds
        if not (west<x<east and south<y<north):
            continue
        text = next((str(v) for v in values(obj,'l0:description') if v.language=='it'),'')
        text = ' '.join(unescape(re.sub('<[^>]*>',' ',text)).split())
        if re.search(r'chius[oa] (?:al pubblico|per |temporaneamente)|temporaneamente chius',text,re.I):
            continue
        if len(text)>460:
            text = text[:457].rsplit(' ',1)[0]+'…'
        schedule = {}
        for ref in values(obj,'accessCondition:hasAccessCondition'):
            if '/OpeningHoursSpecification/' in str(ref):
                schedule[str(ref).split('/')[-1].split('_')[0]] = str(one(ref,'l0:description') or '')
        yield dict(id='mic-'+ident,name=str(name).strip(),x=x,y=y,filter=kind[0],label=kind[1],
                   address=str(one(address,'clvapit:fullAddress') or ''),language='it',
                   text=text,hours=hours(schedule))


if __name__=='__main__':
    stamp,meta,lazio,campania = sys.argv[1:]
    package = json.loads(Path(meta).read_text())['result']
    assert package['id']=='f43f148b-01fb-406d-8337-b92f8dbb6543' and 'CC BY 4.0' in package['license_id']
    for path,fmt,city,bounds in [(lazio,'turtle','Roma',(12.2,41.65,12.8,42.1)),
                                  (campania,'xml','Napoli',(14.1,40.77,14.4,40.95))]:
        rows = sorted(extract(path,fmt,city,bounds),key=lambda r:r['id'])
        assert rows and len({r['id'] for r in rows})==len(rows)
        payload = dict(provider='mic',date=date.fromisoformat(stamp).isoformat(),
                       credit='Ministero dei Beni Culturali · Luoghi della cultura · CC BY 4.0',rows=rows)
        Path('nearby-'+city.lower()+'.json').write_text(json.dumps(payload,ensure_ascii=False,indent=1)+'\n')
        print(city,len(rows),sum(bool(r['hours']) for r in rows))
