"""Build the Phase 1 research edition. Uses only the frozen local research and editorial inputs."""
from pathlib import Path
import json,re,collections
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
old=json.loads((BASE/'catalog.json').read_text())
hotel=json.loads((BASE.parent/'curriculum/underwriting.json').read_text())
codes={'RS':'restaurants','HA':'habitational','CN':'construction','MF':'manufacturing','RE':'commercial-real-estate','TR':'transportation','BASE':'common','LC':'complex'}
sectors={k:old['sectors'][k] for k in list(codes.values())[:6]}
lines=old['lines']
def records(filename):
    for row in (ROOT/(filename+'.psv')).read_text().splitlines():
        if row and not row.startswith('#'):
            fields=[s.strip() for s in row.split('|')]
            assert all(fields),row
            yield fields
def indexed(filename):
    rows=list(records(filename))
    mapping={f[0]:f[1:] for f in rows}
    assert len(mapping)==len(rows),filename
    return mapping
sources=dict(old['sources'])
for key,title,role,limit,url in records('sources'):
    assert key not in sources
    sources[key]=dict(title=title,role=role,limit=limit,url=url)
assert len(sources)==68
supplement={'BASE-G11':'PACER','BASE-W04':'BLS STATE','BASE-A01':'BIZCAR','BASE-X01':'EXCESS','BASE-P08':'MODELS','BASE-W11':'STATE','LC-G02':'PACER','BASE-X02':'EXCESS','BASE-A07':'BIZCAR','BASE-X05':'EXCESS','BASE-G02':'CERT'}
ext=indexed('extensions')
examples=indexed('cases')
rows=[]
for item in old['criteria']:
    if item['sector']=='hotels':
        continue
    r=dict(item)
    first,signal,action,*extra=ext.pop(r['id'])
    r.update(small=first,signal=signal,action=action,sources=[*r['sources'],*' '.join(extra).split()])
    rows.append(r)
assert not ext
for file in ('core','industries'):
    for key,title,first,other,question,small,middle,large,signal,action,links in records(file):
        code,suffix=key.split('-')
        rows.append(dict(id=key,line=suffix[0],sector=codes[code],title=title,first=first,other=other,
                         question=question,small=small,middle=middle,large=large,signal=signal,action=action,sources=links.split()))
front=set('BASE-B01 BASE-B02 BASE-B04 BASE-P01 BASE-P04 BASE-P05 BASE-P06 BASE-G01 BASE-G02 BASE-G04 BASE-W01 BASE-W02 BASE-W04 BASE-A01 BASE-A02 BASE-A06 BASE-X01 BASE-X02 BASE-X04'.split())
plus='RS-P02 RS-G02 RS-W01 RS-A04 RS-X02 HA-P01 HA-G01 HA-W04 HA-A04 HA-X02 CN-P01 CN-G01 CN-W01 CN-A01 CN-X02 MF-P01 MF-G01 MF-W01 MF-A03 MF-X02 RE-P05 RE-G03 RE-W02 RE-A03 RE-X02 TR-P01 TR-G02 TR-W03 TR-A04 TR-X02'.split()
front.update(plus)
front.update(examples)
for r in rows:
    rid=r['id']
    assert r['line'] in lines and r['sector']==codes[rid.split('-')[0]] and r['line']==rid.split('-')[1][0]
    r['sources']=list(dict.fromkeys(r['sources']+supplement.get(rid,'').split()))
    if len(r['sources'])>1 and 'NONE' in r['sources']:
        r['sources'].remove('NONE')
    assert set(r['sources'])<=sources.keys(),r
    r['scope']='Complex only' if r['sector']=='complex' else ('Start here' if rid in front else 'If exposed')
    if rid in examples:
        owner,claim,narrow,wide=examples[rid]
        r['case']=dict(owner=owner,claim=claim,narrow=narrow,wide=wide)
    for k in ('question','first','other','signal','action','small','middle','large'):
        assert r[k],(rid,k)
    assert len({r[b] for b in ['small','middle','large']})==3
    if r['sector']=='complex':
        r.pop('small')
        r.pop('middle')
ids={r['id'] for r in rows}
assert len(ids)==len(rows)==411 and front<=ids and len(examples)==30
used={k for r in rows for k in r['sources']}
assert sources.keys()-used=={'HOTEL'}  # The hotel reference has its own source list.
sources={k:s for k,s in sources.items() if k in used}
assert all(r['sources'] for r in rows)
assert sum(s['url'].startswith('https://') for s in sources.values())==65
assert sum(r['scope']=='Start here' and r['sector']=='common' for r in rows)==19
assert sum(r['sector']=='complex' and r['line'] in 'GWAX' for r in rows)==11
for sec in [*sectors,'common','complex']:
    own=[r for r in rows if r['sector']==sec]
    assert len(own)=={'common':85,'complex':14}.get(sec,52),(sec,len(own))
    if sec in sectors:
        assert collections.Counter(r['line'] for r in own)==dict(P=14,G=10,W=11,A=11,X=6)
        assert {r['line'] for r in own if 'case' in r}==set('PGWAX')
        assert len([r for r in own if r['scope']=='Start here'])==10
assert len(hotel['decisions'])==137 and len(hotel['interviews'])==27 and len(hotel['sources'])==65
assert all(x['id'] in old['hotel_map'] for x in hotel['decisions'])
def hotel_line(n):
    if 10<=n<=34 or 113<=n<=119 or n in [125,127]:return 'P'
    if 35<=n<=45:return 'G'
    if 46<=n<=73:return 'W'
    if 74<=n<=101:return 'A'
    if n==128:return 'X'
    return 'B'
for h in hotel['decisions']:
    h.update(line=hotel_line(int(h['id'][1:])),boundary=old['hotel_map'][h['id']]['mode'])
    for tier in ('small','middle','large'):
        t=h[tier]
        t['refs']=sorted(set(re.findall(r'\b[A-Z]\d\d\b',' '.join(t.values())))&hotel['sources'].keys())
patterns=old['patterns']
for s in patterns:
    patterns[s]['B']=dict(owner='Controller and broker',reason='Set the insured perimeter and comparison period before reconciling the lines.',unit='Entity, activity, financial period, loss valuation date and coverage period')
rows.sort(key=lambda r: (list(codes.values()).index(r['sector']),'BPGWAX'.index(r['line']),r['scope']!='Start here',r['id']))
data=dict(version='1.0-research',country='US',sectors=sectors,lines=lines,workbench_lines=old['workbench_lines'],
          segment_rules=dict(small_below_usd=10000000,middle_through_usd=1000000000,portfolio_more_than_locations=100,
                             large_casualty_lines=['G','W','A','X'],unknown_revenue='unclassified',
                             portfolio_review='Use large depth across all lines, retaining the revenue band.',
                             large_casualty_review='Use large depth on casualty lines only, retaining the revenue band.'),
          patterns=patterns,criteria=rows,sources=sources,hotel_reference=hotel)
(ROOT/'knowledge.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
template=ROOT/'guide.template.html'
if template.exists():
    serial=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    (ROOT/'Specialty-Guide.html').write_text(template.read_text().replace('__CATALOG__',serial))
print('Criteria by line',collections.Counter(i['line'] for i in rows))
print('Source keys without matches',sources.keys()-set(k for r in rows for k in r['sources']))
print('Scope',collections.Counter(i['scope'] for i in rows))
print('The hotel workbook is retained as a separate reference.')
