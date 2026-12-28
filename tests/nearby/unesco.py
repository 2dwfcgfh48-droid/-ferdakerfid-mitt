"""Refresh reviewed ICH titles only. Pass a metadata file and a JSON export.
https://data.unesco.org/api/explore/v2.1/catalog/datasets/ich001
Append /exports/json?select=title_en,http_url_en,countries,ich_public_ref
No runtime requests, media rights, dates or location inference.
"""
import json
from pathlib import Path
import sys

# Exact local identity and reviewed translation. A title change requires review.
selection = [
    ('Q239', 'BE', '01366', 'Ommegang of Brussels, an annual historical procession and popular festival',
     'Ommegang í Brussel er söguleg skrúðganga og alþýðuhátíð.'),
    ('Q239', 'BE', '02313', "Brussels\' rod marionette tradition",
     'Í Brussel er hefð fyrir brúðuleikhúsi þar sem stöngum er beitt til að hreyfa brúðurnar.'),
    ('Q78', 'CH', '01262', 'Basel Carnival', 'Kjötkveðjuhátíð í Basel.'),
    ('Q8818', 'ES', '00859', 'Valencia Fallas festivity', 'Fallas er hátíðarhefð í Valencia.'),
    ('Q1741', 'AT', '01106', 'Classical horsemanship and the High School of the Spanish Riding School Vienna',
     'Spænski reiðskólinn í Vín varðveitir hefð klassískrar reiðlistar.'),
]


def extract(metadata, rows):
    license = metadata['metas']['default']['license_url']
    if metadata['dataset_id'] != 'ich001' or license != 'https://creativecommons.org/licenses/by-sa/4.0/':
        raise ValueError('Review dataset and license')
    result = []
    for city, country, ref, title, text in selection:
        row, = [r for r in rows if r['ich_public_ref'] == str(int(ref))]
        if (row['title_en'] != title or row['http_url_en'] != 'https://ich.unesco.org/en/RL/' + ref
                or [c.strip('"') for c in row['countries']] != [country]):
            raise ValueError(ref)
        result.append(dict(city=city, country=country, ref=ref, text=text))
    return result


if __name__ == '__main__':
    data = extract(*(json.loads(Path(path).read_text()) for path in sys.argv[1:]))
    target = Path(__file__).resolve().parents[2] / 'nearby-unesco.json'
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
