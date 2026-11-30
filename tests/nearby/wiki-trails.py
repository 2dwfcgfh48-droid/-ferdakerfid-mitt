"""Find nearby reference points for explicitly typed trails using Wikimedia."""

import datetime as dt
from pathlib import Path
import re
import runpy
import urllib.error
from http.client import HTTPException


probe = runpy.run_path(str(Path(__file__).with_name('provider-probe.py')))
TRAIL_TYPES = {
    'Q2143825': 'walking_trail',  # hiking trail
    'Q13405588': 'walking_trail',  # long-distance trail
    'Q353027': 'bicycle_trail',  # cycling route
}


def claims(entity, property_id):
    values = [claim for claim in entity.get('claims', {}).get(property_id, [])
              if claim.get('rank') != 'deprecated' and claim['mainsnak']['snaktype'] == 'value']
    if any(claim['rank'] == 'preferred' for claim in values):
        values = [claim for claim in values if claim['rank'] == 'preferred']
    return [claim['mainsnak']['datavalue']['value'] for claim in values]


def route_items(pages, entities, center, radius, today):
    matches = []
    for page in pages:
        try:
            name, page_id = page['title'], page['pageid']
            qid = page['pageprops']['wikibase_item']
            if not isinstance(name, str) or not name.strip() or type(page_id) is not int or page_id <= 0:
                continue
            if not re.fullmatch(r'Q[1-9][0-9]{0,14}', qid):
                continue
            entity = entities[qid]
            if entity.get('id') != qid or entity.get('type') != 'item':
                continue
            kinds = {TRAIL_TYPES.get(value.get('id')) for value in claims(entity, 'P31')} - {None}
            if len(kinds) != 1:
                continue
            point, = page['coordinates']
            lat, lon = probe['parse_coordinates'](point['lat'], point['lon'])
            if point.get('globe') != 'earth' or probe['distance'](center, lat, lon) > radius:
                continue
            coords = claims(entity, 'P625')
            if not coords or any(
                p.get('globe') != 'http://www.wikidata.org/entity/Q2' or
                probe['distance']((lat, lon), *probe['parse_coordinates'](p['latitude'], p['longitude'])) > 250
                for p in coords
            ):
                continue
            matches.append({
                'id': 'wiki-' + qid.lower(), 'name': name, 'kind': kinds.pop(), 'provider': 'wiki_trails',
                'source': 'https://en.wikipedia.org/?curid=' + str(page_id), 'wikidata': qid,
                'latitude': lat, 'longitude': lon, 'country': '',
                'validUntil': (today + dt.timedelta(days=2)).isoformat(),
            })
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
    return matches


def collect(area, radius, day, fetch):
    center = area[1:]
    try:
        search = probe['url']('https://en.wikipedia.org/w/api.php', action='query', generator='geosearch',
                              ggscoord=f'{center[0]}|{center[1]}', ggsradius=min(10000, radius),
                              ggslimit=30, prop='coordinates|pageprops', ppprop='wikibase_item',
                              formatversion=2, format='json', maxlag=5)
        discovery = fetch(search, {})
        if discovery.get('error'):
            return ('http_429' if discovery['error'].get('code') in ('ratelimited', 'maxlag')
                    else 'invalid_response'), []
        pages = discovery.get('query', {}).get('pages', [])
        if not isinstance(pages, list):
            return 'invalid_response', []
        ids = set()
        for page in pages:
            qid = (page.get('pageprops') or {}).get('wikibase_item')
            if isinstance(qid, str) and re.fullmatch(r'Q[1-9][0-9]{0,14}', qid):
                ids.add(qid)
        if not ids:
            return 'empty', []
        details = probe['url']('https://www.wikidata.org/w/api.php', action='wbgetentities',
                               ids='|'.join(sorted(ids)[:30]), props='claims', format='json', maxlag=5)
        evidence = fetch(details, {})
        if evidence.get('error'):
            return ('http_429' if evidence['error'].get('code') in ('ratelimited', 'maxlag')
                    else 'invalid_response'), []
        rows = route_items(pages, evidence['entities'], center, radius, day)
        return ('ok' if rows else 'empty'), rows
    except urllib.error.HTTPError as error:
        return f'http_{error.code}', []
    except (OSError, HTTPException):
        return 'network_error', []
    except (AttributeError, KeyError, TypeError, ValueError):
        return 'invalid_response', []
