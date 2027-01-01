"""One manual review batch. No credentials, installs, promotion or scheduling."""
import datetime
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
JOBS={'heritage':['heritage.py','nearby-heritage.json'],
      'origins':['origins.py','nearby-origins.json'],
      'regional':['regional.py','regional'],
      'open':['refresh_open.py','open']}


def compare(old,new):
    delta={}
    for key in ('whc001','ich001') if 'whc001' in old else ('items' if 'items' in old else 'rows',):
        def index(data):
            rows=data[key]['rows'] if key in ('whc001','ich001') else data[key]
            def identity(r):
                if isinstance(r,dict):
                    return str(r.get('id') or r)
                return r[0] if 'checked' in data else str(r[:4])
            return {identity(r):r for r in rows}
        a,b=index(old),index(new)
        if not b and not (key=='items' and new.get('complete') is True and new.get('count')==0):
            raise ValueError('Empty candidate')
        delta[key]=dict(before=len(a),after=len(b),added=len(b.keys()-a.keys()),
                        removed=len(a.keys()-b.keys()),changed=sum(a[i]!=b[i] for i in a.keys()&b.keys()))
    return delta


def stage(out,jobs):
    out.mkdir()
    report={'checked':datetime.date.today().isoformat(),'failed':[], 'review':{}}
    for job in jobs:
        script,target=JOBS[job]
        try:
            subprocess.run([sys.executable,'-B',ROOT/'tools'/script,out/target],check=True,timeout=600)
        except subprocess.SubprocessError:
            report['failed'].append(job)
    for path in out.rglob('nearby-*.json'):
        if 'previous' in path.relative_to(out).parts:continue
        try:
            old,new=[json.loads(p.read_text()) for p in (ROOT/path.name,path)]
            report['review'][path.name]=compare(old,new)
        except (OSError,ValueError,KeyError,TypeError):
            report['failed'].append(path.name)
    (out/'report.json').write_text(json.dumps(report,indent=2))
    return int(bool(report['failed']))


if __name__=='__main__':
    jobs=list(dict.fromkeys(sys.argv[2:] or JOBS))
    if set(jobs)-JOBS.keys():sys.exit('Unknown job')
    sys.exit(stage(Path(sys.argv[1]).resolve(),jobs))
