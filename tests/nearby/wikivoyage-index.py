"""Validate saved public action=parse responses offline. No requests or credentials.

Use formatversion=2, prop=tocdata|properties|revid, page=<reviewed title>.
The reviewed country mapping must also agree with nearby-culture.js.
"""
import json
import sys
from pathlib import Path

cities = {'Brussels': ('Q239', 'BE'), 'Basel': ('Q78', 'CH'),
          'Vienna': ('Q1741', 'AT'), 'Valencia': ('Q8818', 'ES')}
source = (Path(__file__).resolve().parents[2] / 'nearby-culture.js').read_text()
seen = set()
for path in sys.argv[1:]:
    page = json.loads(Path(path).read_text())['parse']
    title = page['title']
    city, country = cities[title]
    revision = page['revid']
    if (page['properties']['wikibase_item'] != city or type(revision) is not int
            or revision < 1 or title in seen):
        raise ValueError(title)
    anchors = [s['anchor'] for s in page['tocdata']['sections']
               if s['hLevel'] == 2 and s['fromTitle'] == title]
    for anchor in ('See', 'Do', 'Buy', 'Eat', 'Drink', 'Get_around', 'Cope'):
        if anchors.count(anchor) != 1:
            raise ValueError((title, anchor))
    entry = f"'{city}:{country}':{revision}"
    if entry not in source:
        raise ValueError(f'Review revision before updating index: {entry}')
    print(title, entry, 'OK')
    seen.add(title)
if seen != set(cities):
    raise ValueError(f'Missing cities: {set(cities)-seen}')
