"""Offline exercise of the four readers with isolated HTTP responses and UTC days."""
import datetime as dt
from email.utils import format_datetime
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'tools'))
import event_cycle as job
import regional

real_datetime = dt.datetime
day = dt.date(2030,1,1)


class Clock(real_datetime):
    @classmethod
    def now(cls, tz=None):
        return cls.combine(day, dt.time(6,17), tzinfo=tz)


def response(url, cancel):
    start, end = f'{day}T10:00:00Z', f'{day}T11:00:00Z'
    if 'hri.fi' in url:
        return dict(result=dict(results=[dict(name='linked-events-tapahtumarajapinta',
            license_url='https://creativecommons.org/licenses/by/4.0/')]))
    if 'api.hel.fi' in url:
        return dict(meta=dict(count=1),data=[dict(id='helsinki:a',data_source='helsinki',
            name=dict(en='Test'), event_status='EventScheduled', start_time=start,end_time=end,
            location=dict(position=dict(type='Point',coordinates=[24.94,60.17])))])
    if 'paris.fr' in url:
        if '/records' not in url:
            return dict(metas=dict(default=dict(license_url='odbl')))
        return dict(total_count=1,results=[dict(title='Test',url='https://www.paris.fr/evenements/test',
            date_start=start,date_end=end,lat_lon=dict(lat=48.86,lon=2.35))])
    if 'openagenda.com/fr/' in url:
        return dict(rights=dict(license=dict(id='etalab-2.0'),publisher=dict(name=regional.PUBLISHER)),
                    agendaUid=regional.UID)
    if 'openagenda.com' in url:
        return dict(total=1,events=[dict(uid=11,status=1,origin=dict(uid=regional.UID),
            location=dict(countryCode='FR',latitude=48.11,longitude=-1.68,timezone='Europe/Paris'),
            permalink='https://openagenda.com/agendas/5038375/events/11',
            title=dict(en='Test'),timings=[dict(start=start,end=end)])])
    assert 'tourism.api.opendatahub.com' in url
    return dict(CurrentPage=1,TotalPages=1,TotalResults=2,Items=[
        dict(Id=k*32,Detail=dict(en=dict(Title='Test '+k)),Active=True,OdhActive=True,
             LicenseInfo=dict(License='CC0',ClosedData=False),
             GpsInfo=[dict(Gpstype='position',Longitude=11.35,Latitude=46.5)],
             EventDate=[dict(From=start,To=end,Cancelled='1' if cancel and k=='A' and 'latitude' in url else '0')])
        for k in 'AB'])


class Cycle(unittest.TestCase):
    def setUp(self):
        global day
        day = dt.date(2030,1,1)
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)/'app'
        self.root.mkdir()
        self.work = self.root.parent/'review'
        for name in regional.EVENT_READERS:
            (self.root/f'nearby-{name}-events.json').write_text(json.dumps(
                dict(version=1,reviewedOn=str(day),items=[],complete=True,count=0)))
        self.initial = {p:p.read_bytes() for p in self.root.iterdir()}
        self.errors = {}
        self.cancel = False

    def fetch(self,url,timeout):
        self.assertEqual(timeout,20)
        payload = response(url,self.cancel)
        status = 200
        headers = {'Date':format_datetime(Clock.now(dt.timezone.utc))}
        for match,problem in self.errors.items():
            if match not in url:
                continue
            if problem=='timeout':
                raise TimeoutError()
            if problem=='once':
                self.errors[match]=None
                raise TimeoutError()
            if isinstance(problem,int):
                raise HTTPError(url,problem,'test',{'Retry-After':'172800'} if problem==429 else {},None)
            if problem=='partial':
                status=206
            if problem=='stale':
                headers['Age']='86400'
            if problem=='short':
                headers['Content-Length']='99999'
            if isinstance(problem,dict):
                payload=problem
        stream=BytesIO(json.dumps(payload,separators=(',',':')).encode())
        stream.status=status
        stream.headers=headers
        return stream

    def step(self,expected=0):
        global day
        self.out=self.work/str(day)
        with patch.object(dt,'datetime',Clock), patch.object(regional,'TODAY',day), \
                patch.object(regional,'END',day+dt.timedelta(days=30)), \
                patch.object(job.time,'time',return_value=Clock.now(dt.timezone.utc).timestamp()), \
                patch.object(job.time,'sleep'):
            self.assertEqual(job.cycle(self.work,self.root,self.fetch),expected)
        self.assertEqual(self.initial,{p:p.read_bytes() for p in self.root.iterdir()})
        self.assertEqual(json.loads((self.out/'complete.json').read_text())['allPassed'],not expected)
        day+=dt.timedelta(days=1)
        return json.loads((self.out/'status.json').read_text())

    def test_update_cancel_clear_and_outage(self):
        self.assertEqual([r['count'] for r in self.step().values()],[1,2,1,1])
        self.cancel=True
        hub=self.step()['hub']
        self.assertEqual(hub['removed'],['odh-'+'a'*32])
        self.assertEqual(hub['count'],1)
        self.errors={'tourism.api':dict(CurrentPage=1,TotalResults=0,TotalPages=0,Items=[]),
                     'events.json':dict(total=0,events=[]),'api.hel':dict(meta=dict(count=0),data=[]),
                     '/records':dict(total_count=0,results=[])}
        self.assertTrue(all(r['status']=='empty' for r in self.step().values()))
        self.errors={'https':503}
        self.step(1)
        for path in self.initial:
            self.assertFalse((self.out/path.name).exists())
            self.assertEqual(json.loads((self.out/'previous'/path.name).read_text())['count'],0)

    def test_errors_expiry_and_cooldown(self):
        self.step()
        previous=self.out
        self.errors={'tourism.api':'timeout','events.json':dict(total=10,events=[]),
                     'api.hel':429,'/records':503}
        report=self.step(1)
        self.assertEqual(report['hub']['reason'],'timeout')
        self.assertEqual(report['paris']['reason'],'http_503')
        self.assertEqual(report['helsinki']['reason'],'http_429')
        self.assertEqual(report['bretagne']['status'],'invalid')
        self.assertEqual([r['retries'] for r in report.values()],[0,1,0,1])
        self.errors={'tourism.api':'stale','events.json':'short','/records':'once'}
        report=self.step(1)
        self.assertEqual(report['helsinki']['calls'],0)
        self.assertTrue(report['helsinki']['expired'])
        self.assertEqual(report['paris']['status'],'review')
        self.assertEqual(report['paris']['retries'],1)
        for name in ('hub','bretagne'):
            self.assertTrue(report[name]['expired'])
            self.assertEqual(report[name]['status'],'invalid')
            file=f'nearby-{name}-events.json'
            self.assertFalse((self.out/file).exists())
            self.assertEqual((previous/file).read_bytes(),(self.out/'previous'/file).read_bytes())
        self.errors={}
        self.assertEqual(self.step()['helsinki']['status'],'review')

    def test_partial_and_call_ceiling(self):
        self.errors={'tourism.api':'partial','events.json':dict(events=[],partial=True,total=0),
                     'api.hel':dict(meta=dict(count=2),data=[]),'/records':dict(total_count=1,results=[])}
        self.assertTrue(all(r['status']=='invalid' for r in self.step(1).values()))
        self.assertFalse(list(self.out.glob('nearby-*.json')))
        self.errors={}
        client=job.Requests('hub',self.fetch,{},lambda:None)
        for _ in range(6):
            client('https://tourism.api.opendatahub.com/',self.work/'sample')
        with self.assertRaises(job.Unavailable):
            client('https://tourism.api.opendatahub.com/',self.work/'sample')
        self.assertEqual(client.calls,6)

    def test_lock_and_daily_limit(self):
        self.work.mkdir()
        with (self.work/'cycle.lock').open('a') as lock:
            job.fcntl.flock(lock,job.fcntl.LOCK_EX)
            with self.assertRaises(BlockingIOError):
                job.cycle(self.work,self.root,self.fetch)
        self.step()
        with patch.object(regional,'TODAY',dt.date.fromisoformat(self.out.name)):
            with self.assertRaises(FileExistsError):
                job.cycle(self.work,self.root,self.fetch)
        with self.assertRaises(ValueError):
            job.cycle(self.root/'state',self.root,self.fetch)


if __name__=='__main__':
    unittest.main()
