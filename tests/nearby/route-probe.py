"""Validate a computed walking or cycling line for two explicit public points."""

import argparse
import math
import os
from pathlib import Path
import runpy
import urllib.error


probe = runpy.run_path(str(Path(__file__).with_name('provider-probe.py')))


def parse_point(text):
    try:
        lat, lon = (float(item) for item in text.split(','))
        probe['distance']((lat, lon), lat, lon)
        return lat, lon
    except (TypeError, ValueError) as error:
        raise argparse.ArgumentTypeError('Expected LATITUDE,LONGITUDE') from error


def check_route(data, start, end):
    features = data['features']
    if not isinstance(features, list) or not features:
        raise ValueError('No route')
    route = features[0]
    geometry = route['geometry']
    legs = geometry['coordinates']
    if geometry['type'] == 'LineString':
        legs = [legs]
    elif geometry['type'] != 'MultiLineString':
        raise ValueError('Unexpected geometry')
    if not isinstance(legs, list) or not 1 <= len(legs) <= 20:
        raise ValueError('Unexpected leg count')
    positions = []
    length = 0.0
    for leg in legs:
        if not isinstance(leg, list) or not 2 <= len(leg) <= 12000:
            raise ValueError('Unexpected vertex count')
        points = [probe['parse_coordinates'](point[1], point[0]) for point in leg]
        if any(not -90 <= lat <= 90 or not -180 <= lon <= 180 for lat, lon in points):
            raise ValueError('Invalid position')
        if positions and probe['distance'](positions[-1], *points[0]) > 30:
            raise ValueError('Disconnected route')
        length += sum(probe['distance'](a, *b) for a, b in zip(points, points[1:]))
        positions.extend(points)
    first = probe['distance'](start, *positions[0])
    last = probe['distance'](end, *positions[-1])
    if max(first, last) > 150:
        raise ValueError('Route did not meet the requested endpoints')
    reported = route['properties']['distance']
    if type(reported) not in (int, float) or not math.isfinite(reported) or reported <= 0:
        raise ValueError('Invalid reported distance')
    if abs(length - reported) > max(150, reported * 0.15):
        raise ValueError('Computed and reported distances disagree')
    return {'distance_m': round(reported), 'vertices': len(positions),
            'start_gap_m': round(first), 'end_gap_m': round(last)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['hike', 'bicycle'], required=True)
    parser.add_argument('--start', type=parse_point, required=True)
    parser.add_argument('--end', type=parse_point, required=True)
    args = parser.parse_args()
    if not 100 <= probe['distance'](args.start, *args.end) <= 30_000:
        parser.error('Use two distinct public points 0.1–30 km apart')
    key = os.environ.get('GEOAPIFY_API_KEY', '').strip()
    if not key:
        parser.exit(2, 'Geoapify test binding unavailable\n')
    waypoints = '|'.join(f'{lat},{lon}' for lat, lon in (args.start, args.end))
    url = probe['url']('https://api.geoapify.com/v1/routing', waypoints=waypoints, mode=args.mode, apiKey=key)
    try:
        checked = check_route(probe['read_json'](url, {}), args.start, args.end)
        print({'kind': 'calculated_route', 'mode': args.mode, **checked})
    except urllib.error.HTTPError as error:
        parser.exit(1, f'Provider returned HTTP {error.code}\n')
    except (OSError, TypeError, ValueError, KeyError, IndexError):
        parser.exit(1, 'Provider connection or route validation failed\n')


if __name__ == '__main__':
    main()
