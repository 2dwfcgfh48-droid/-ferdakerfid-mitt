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
SIGHT_TYPES = dict.fromkeys((
    'Q7362268', 'Q483453', 'Q867143', 'Q839954', 'Q174782', 'Q23413', 'Q207694',
    'Q33506', 'Q16970', 'Q16560', 'Q12280', 'Q1440300', 'Q5393308', 'Q7138926',
    'Q4989906', 'Q53536964', 'Q1081138',
), 'sight')
QID = re.compile(r'Q[1-9][0-9]{0,14}')
SIGHT_CANDIDATES = 4
SIGHT_CALLS = 1 + SIGHT_CANDIDATES * 2
LANDMARK_HINT = re.compile(r'\b(?:archaeological site|amphitheat[re]+|church|museum|palace|castle|fountain|monument|tower|temple)\b',
                           re.IGNORECASE)


def claims(entity, property_id):
    values = [claim for claim in entity.get('claims', {}).get(property_id, [])
              if claim.get('rank') != 'deprecated' and claim['mainsnak']['snaktype'] == 'value']
    if any(claim['rank'] == 'preferred' for claim in values):
        values = [claim for claim in values if claim['rank'] == 'preferred']
    return [claim['mainsnak']['datavalue']['value'] for claim in values]


def typed_items(pages, entities, center, radius, today, types, provider):
    matches = []
    for page in pages:
        try:
            name, page_id = page['title'], page['pageid']
            qid = page['pageprops']['wikibase_item']
            if (page.get('ns', 0) != 0 or 'disambiguation' in page['pageprops'] or
                    not isinstance(name, str) or not name.strip() or type(page_id) is not int or page_id <= 0):
                continue
            if not QID.fullmatch(qid):
                continue
            entity = entities[qid]
            if entity.get('id') != qid or entity.get('type') != 'item':
                continue
            kinds = {types.get(value.get('id')) for value in claims(entity, 'P31')} - {None}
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
                'id': 'wiki-' + qid.lower(), 'name': name, 'kind': kinds.pop(), 'provider': provider,
                'source': 'https://en.wikipedia.org/?curid=' + str(page_id), 'wikidata': qid,
                'latitude': lat, 'longitude': lon, 'country': '',
                'validUntil': (today + dt.timedelta(days=2)).isoformat(),
            })
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
    return matches


def route_items(pages, entities, center, radius, today):
    return typed_items(pages, entities, center, radius, today, TRAIL_TYPES, 'wiki_trails')


def collect_sights(area, radius, day, fetch, evidence=None):
    country, lat, lon = area
    if not country:
        return 'empty', []

    def entity(qid):
        response = fetch(f'https://www.wikidata.org/wiki/Special:EntityData/{qid}.json', {})
        found = response['entities'][qid]
        if found.get('id') != qid or found.get('type') != 'item':
            raise ValueError('Invalid entity')
        return found

    def views(page):
        return sum(value for value in (page.get('pageviews') or {}).values()
                   if type(value) is int and value >= 0)

    def rank(page):
        title = page.get('title', '')
        summary = (page.get('pageprops') or {}).get('wikibase-shortdesc', '')
        return bool(LANDMARK_HINT.search(f'{title} {summary}')), views(page)

    try:
        endpoint = probe['url']('https://en.wikipedia.org/w/api.php', action='query', generator='geosearch',
                                ggscoord=f'{lat}|{lon}', ggsradius=min(10000, radius), ggsnamespace=0,
                                ggslimit=25, prop='coordinates|pageprops|pageviews', pvipdays=7,
                                formatversion=2, format='json', maxlag=5)
        result = fetch(endpoint, {})
        if result.get('error'):
            return ('http_429' if result['error'].get('code') in ('ratelimited', 'maxlag')
                    else 'invalid_response'), []
        pages = sorted(result.get('query', {}).get('pages', []), key=rank, reverse=True)
        known = set()
        countries = {}
        matches = []
        for page in pages:
            props = page.get('pageprops') or {}
            qid = props.get('wikibase_item', '')
            if (page.get('ns') != 0 or 'disambiguation' in props or
                    not isinstance(qid, str) or not QID.fullmatch(qid) or qid in known):
                continue
            if len(known) == SIGHT_CANDIDATES:
                break
            known.add(qid)
            try:
                item = entity(qid)
            except urllib.error.HTTPError as error:
                if error.code != 404:
                    raise
                continue
            rows = typed_items([page], {qid: item}, (lat, lon), radius, day, SIGHT_TYPES, 'wiki_sights')
            if not rows:
                continue
            jurisdictions = {value.get('id') for value in claims(item, 'P17')}
            if len(jurisdictions) != 1:
                continue
            jurisdiction = jurisdictions.pop()
            if not isinstance(jurisdiction, str) or not QID.fullmatch(jurisdiction):
                continue
            if jurisdiction not in countries:
                countries[jurisdiction] = claims(entity(jurisdiction), 'P297')
            if countries[jurisdiction] == [country.upper()]:
                matches.extend(dict(row, country=country.upper()) for row in rows)
                if evidence is not None:
                    evidence[qid] = item
        return ('ok' if matches else 'empty'), matches
    except urllib.error.HTTPError as error:
        return f'http_{error.code}', []
    except (OSError, HTTPException):
        return 'network_error', []
    except (AttributeError, KeyError, TypeError, ValueError):
        return 'invalid_response', []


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
