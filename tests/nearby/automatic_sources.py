"""Collect the three-city public responses used by automatic.py."""
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

folder=Path(os.getenv('PAGES','/tmp'))
folder.mkdir(exist_ok=True,parents=True)


def read(url):
    user='FerdakerfidMitt/155 (https://github.com/2dwfcgfh48-droid/-ferdakerfid-mitt)'
    with urlopen(Request(url,headers={'User-Agent':user}),timeout=30) as response:
        return json.load(response)


def api(site,**kwargs):
    args=urlencode(dict(**kwargs,format='json',formatversion=2,origin='*',maxlag=5))
    return read('https://'+site+'/w/api.php?'+args)


rights=api('en.wikivoyage.org',action='query',meta='siteinfo',siprop='rightsinfo')
for name,qid in [('Graz','Q13298'),('Porto','Q36433'),('Tallinn','Q1770')]:
    e=read('https://www.wikidata.org/wiki/Special:EntityData/'+qid+'.json')['entities'][qid]
    data={'links':{k:v for k,v in e['sitelinks'].items() if k in ('enwiki','iswiki','enwikivoyage')}}
    voyage=api('en.wikivoyage.org',action='parse',page=data['links']['enwikivoyage']['title'],prop='text|properties|revid')
    assert voyage['parse']['properties']['wikibase_item']==qid
    (folder/(name+'.json')).write_text(json.dumps(voyage))
    for lang in ['is','en']:
        if lang+'wiki' not in data['links']:
            continue
        title=data['links'][lang+'wiki']['title']
        site=lang+'.wikipedia.org'
        q=api(site,action='query',titles=title,redirects=1,prop='pageprops',meta='siteinfo',siprop='rightsinfo')
        p=api(site,action='parse',pageid=q['query']['pages'][0]['pageid'],prop='text|revid',disableeditsection=1)
        data[site]=dict(q=q,p=p)
    data['rights']=rights
    (folder/(name+'wiki.json')).write_text(json.dumps(data))
