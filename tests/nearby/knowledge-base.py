"""Prepare public evidence for Codex review and maintain the shared Icelandic catalogue."""

import argparse
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import re
import runpy
import tempfile
from urllib.parse import urlsplit


HERE = Path(__file__).parent
CATALOGUE = HERE.parents[1] / 'nearby-knowledge.json'
wiki = runpy.run_path(str(HERE / 'wiki-trails.py'))
probe = wiki['probe']
area_arg = runpy.run_path(str(HERE / 'refresh-catalog.py'))['area_arg']
QID = re.compile(r'Q[1-9][0-9]{0,14}')
SECTIONS = {
    'sights': {'Yfirlit og saga', 'Saga og menning', 'Vissir þú að?'},
    'events': {'Viðburðir og hátíðir', 'Íþróttir og leikir', 'Markaðir og messur'},
    'food': {'Dæmigerðir réttir', 'Dæmigerðir drykkir'},
    'outdoors': {'Náttúra og upplifanir', 'Hjólaferðir (allar)', 'Leiðsagðar ferðir'},
    'webcams': set(), 'practical': set(),
}
KNOWN_SOURCE = {
    'whc.unesco.org': r'/en/list/[1-9]\d*/?',
    'www.boe.es': r'/boe/dias/\d{4}/\d{2}/\d{2}/pdfs/[A-Z0-9-]+\.pdf',
    'kunishitei.bunka.go.jp': r'/heritage/detail/\d+/\d+',
    'www.wikidata.org': r'/wiki/Q[1-9]\d{0,14}',
    'ich.unesco.org': r'/en/RL/[a-z0-9-]+-[0-9]{5}',
    'www.wien.info': r'/en/(?:dine-drink/viennese-cuisine/recipes/meat-fish/schnitzel-357484|livable-vienna/water-in-vienna/viennese-water-364316|see-do/sights-from-a-to-z/city-hall-343230)',
    'www.wien.gv.at': r'/(?:en/(?:content/webcam-city-hall|environment/watersupply|leisure/rathauspark)|freizeit/prater)',
    'www.historicenvironment.scot': r'/visit/all/holyrood-park/history-and-stories/',
    'blog.visitvalencia.com': r'/curiosidades-barrios-de-valencia-para-contar-ninos',
    'schweizmobil.ch': r'/en/cycling-in-switzerland/route-[1-9][0-9]*/stage-[1-9][0-9]*',
    'www.myswitzerland.com': r'/en-us/experiences/route/aare-route-8_03/',
    'kyoto-honnouji.jp': r'/en/pages/about',
}
KINDS = {
    'sight': 'sights', 'event': 'events', 'market': 'events', 'food': 'food', 'webcam': 'webcams',
    'practical': 'practical', **dict.fromkeys(('walking', 'walking_trail', 'bicycle_trail',
        'bicycle_rental', 'boat_rental', 'nature_reserve'), 'outdoors'),
}


def source_url(value):
    u = urlsplit(value)
    if (u.scheme == 'https' and re.fullmatch(r'[a-z]{2,3}\.wikipedia\.org', u.netloc) and
            u.path == '/w/index.php' and re.fullmatch(r'oldid=[1-9]\d{0,15}', u.query) and not u.fragment):
        return True
    pattern = KNOWN_SOURCE.get(u.netloc)
    if u.scheme != 'https' or not pattern or not re.fullmatch(pattern, u.path) or u.query:
        return False
    return not u.fragment or (u.hostname == 'www.wikidata.org' and re.fullmatch(r'P[1-9]\d*', u.fragment))


def valid_listing(listing, category):
    if not isinstance(listing, dict) or set(listing) != {'url', 'latitude', 'longitude'}:
        return False
    lat, lon = listing['latitude'], listing['longitude']
    if not (type(lat) in (int, float) and type(lon) in (int, float) and -90 <= lat <= 90 and -180 <= lon <= 180):
        return False
    patterns = {
        'webcams': r'https://(?:www\.)?windy\.com/webcams/[1-9][0-9]*',
        'outdoors': r'https://api3\.geo\.admin\.ch/rest/services/api/MapServer/ch\.astra\.(?:wanderland|veloland)/[1-9][0-9]*\.[0-9]+\?lang=de',
        'practical': (r'https://data\.wien\.gv\.at/daten/geo\?service=WFS&version=2\.0\.0&request=GetFeature'
                      r'&typeNames=ogdwien%3ATRINKBRUNNENOGD&outputFormat=application%2Fjson'
                      r'&srsName=EPSG%3A4326&CQL_FILTER=OBJECTID%3D[1-9][0-9]*'),
    }
    return (isinstance(listing['url'], str) and category in patterns and
            bool(re.fullmatch(patterns[category], listing['url'])))


def validate(note, today):
    required = {'id', 'qid', 'country', 'category', 'section', 'text', 'sources', 'reviewedOn'}
    if not isinstance(note, dict) or set(note) not in (required, required | {'listing'}):
        raise ValueError('Expected a reviewed note with the catalogue fields')
    if any(not isinstance(note[key], str) for key in required - {'sources', 'qid'}):
        raise ValueError('Expected text metadata in the reviewed note')
    day = dt.date.fromisoformat(note['reviewedOn'])
    identity_valid = (note.get('qid') is None and not note['section'] and valid_listing(note.get('listing'), note['category'])
                      if 'listing' in note else isinstance(note['qid'], str) and QID.fullmatch(note['qid']))
    if (day.isoformat() != note['reviewedOn'] or day > today or not identity_valid or
            not re.fullmatch(r'[A-Z]{2}', note['country']) or
            not re.fullmatch(r'[a-z0-9-]{1,80}', note['id']) or note['category'] not in SECTIONS or
            note['section'] and note['section'] not in SECTIONS[note['category']] or
            not isinstance(note['text'], str) or not 35 <= len(note['text']) <= 750):
        raise ValueError('Invalid reviewed note')
    if not isinstance(note['sources'], list) or not 1 <= len(note['sources']) <= 4:
        raise ValueError('Expected a bounded list of sources')
    for source in note['sources']:
        if (not isinstance(source, dict) or set(source) != {'label', 'url'} or
                not isinstance(source['label'], str) or not isinstance(source['url'], str) or
                not 1 <= len(source['label']) <= 90 or not source_url(source['url'])):
            raise ValueError('Source must use an approved permanent reference')
    return note


def merge(previous, reviewed, today):
    if not isinstance(previous, dict) or previous.get('version') != 1 or not isinstance(previous.get('items'), list):
        raise ValueError('Invalid knowledge catalogue')
    entries = {}
    for note in [*previous['items'], *reviewed]:
        validate(note, today)
        key = note['qid'] or note['listing']['url'], note['category'], note['section'], note['id']
        old = entries.get(key)
        if old and note['reviewedOn'] < old['reviewedOn']:
            raise ValueError('Revisions may not predate the current review')
        entries[key] = note
    return {'version': 1, 'items': [entries[key] for key in sorted(entries)]}


def candidates(rows):
    """Keep public hints and omit deadlines, trip data and unverified prose."""
    for row in rows:
        category = KINDS.get(row.get('kind'))
        name = row.get('name')
        source = probe['safe_link'](row.get('source'))
        if not category or not source or not isinstance(name, str) or not 1 <= len(name) <= 200:
            continue
        qid = row.get('wikidata')
        yield {'category': category, 'name': name, 'source': source,
               'qid': qid if isinstance(qid, str) and QID.fullmatch(qid) else None}


def dated_evidence(qid, entity, today):
    for prop, label in (('P571', 'Upphafsár'), ('P1619', 'Ár opinberrar opnunar')):
        selected = [c for c in entity.get('claims', {}).get(prop, [])
                    if c.get('rank') != 'deprecated' and c.get('mainsnak', {}).get('snaktype') == 'value']
        preferred = [c for c in selected if c.get('rank') == 'preferred']
        selected = preferred or selected
        if not selected or not all(not c.get('qualifiers') and any(
                any(ref.get('snaks', {}).get(field) for field in ('P248', 'P854'))
                for ref in c.get('references', [])) for c in selected):
            continue
        values = [c['mainsnak'].get('datavalue', {}).get('value') for c in selected]
        if any(not isinstance(value, dict) or value.get('precision', 0) < 9 or
               value.get('calendarmodel') != 'http://www.wikidata.org/entity/Q1985727' for value in values):
            continue
        times = {value.get('time', '')[:6] for value in values}
        if len(times) != 1:
            continue
        found = re.fullmatch(r'\+([0-9]{4})-', times.pop())
        if found and 0 < int(found[1]) <= today.year:
            yield {'label': label, 'year': int(found[1]),
                   'source': f'https://www.wikidata.org/wiki/{qid}#{prop}'}


def prepare(area, today, fetch):
    evidence = {}
    status, rows = wiki['collect_sights'](area, 10000, today, fetch, evidence)
    return {'status': status, 'candidates': [
        {**row, 'facts_to_verify': list(dated_evidence(row['qid'], evidence.get(row['qid'], {}), today))}
        for row in candidates(rows)
    ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    draft = commands.add_parser('prepare')
    source = draft.add_mutually_exclusive_group(required=True)
    source.add_argument('--area', type=area_arg)
    source.add_argument('--search-result', type=Path)
    source.add_argument('--queue', type=Path)
    revise = commands.add_parser('merge')
    revise.add_argument('reviewed', type=Path)
    revise.add_argument('--catalogue', type=Path, default=CATALOGUE)
    args = parser.parse_args()
    today = dt.datetime.now(dt.timezone.utc).date()
    if args.command == 'prepare':
        if args.area:
            output = prepare(args.area, today, probe['read_json'])
        elif args.queue:
            if not args.queue.is_file():
                parser.error('Queue path must refer to an existing SQLite file')
            queue = runpy.run_path(str(HERE / 'knowledge_evidence.py'))['EvidenceQueue'](args.queue)
            output = {'status': 'pending_review', 'candidates': queue.entries()}
        else:
            rows = json.loads(args.search_result.read_text(encoding='utf-8'))['items']
            output = {'status': 'saved_search', 'candidates': list(candidates(rows))}
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return
    directory = os.open(args.catalogue.parent, os.O_RDONLY)
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        paths = args.catalogue, args.reviewed
        previous, reviewed = (json.loads(path.read_text(encoding='utf-8')) for path in paths)
        updated = merge(previous, reviewed, today)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile('w', dir=args.catalogue.parent, encoding='utf-8', delete=False) as stream:
                temporary = stream.name
                json.dump(updated, stream, ensure_ascii=False, indent=2)
                stream.write('\n')
            os.replace(temporary, args.catalogue)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
    finally:
        os.close(directory)



if __name__ == '__main__':
    main()
