"""Run from root with python -B tests/nearby/quality_refresh.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from tools.origins import extract
from tools.stage_content import compare

row=dict(giIdentifier='EUGI1',registration=dict(status='REGISTERED',registrationDate='01-01-2020'),
         removedFlag=False,cancellation=[],productType='Wine',giType='PDO',countries=['es'],
         protectedNames=['Test'],modificationDateTime='2026-01-01T12:00:00Z')
pages=[dict(number=i,totalPages=2,totalElements=2,content=[dict(row,giIdentifier='EUGI'+str(i))]) for i in range(2)]
assert len(extract(pages))==2
for key,value in [('removedFlag',True),('registration',dict(status='APPLIED')),('cancellation',[{}])]:
    pages[1]['content']=[dict(row,**{key:value})]
    assert len(extract(pages))==1
for invalid in [[],pages[0]['content']]:
    pages[1]['content']=invalid
    try:
        extract(pages)
    except ValueError:
        continue
    raise AssertionError('Accepted incomplete or duplicate register')
delta=compare({'items':[{'id':1}]},{'items':[{'id':2}]})['items']
assert delta['removed']==delta['added']==1
print('Register exclusions, incomplete pages and same-size changes OK')
