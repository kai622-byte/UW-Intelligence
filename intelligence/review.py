"""Local design prototype. No connection to any insured file or Workbench database."""
from decimal import Decimal, InvalidOperation
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
VERSION = '0.1'
SECTORS = {'hotels':'Hotels & resorts','restaurants':'Restaurants & catering',
           'habitational':'Habitational','construction':'Construction',
           'manufacturing':'Manufacturing','commercial-real-estate':'Commercial real estate',
           'transportation':'Transportation & logistics'}
LINES = {'B':'Account foundation','P':'Property','G':'General liability',
         'W':'Workers’ compensation','A':'Commercial auto','X':'Excess & umbrella'}
WORKBENCH = {'property':'P','general_liability':'G','workers_compensation':'W',
             'commercial_auto':'A','excess':'X'}
DEPTH = {'small':'Check the material operation first. Expand only if evidence is inconsistent or exposure warrants it.',
         'middle':'Reconcile operations by site or business unit and inspect material exceptions.',
         'large':'Reconcile the full population, then validate concentrations, exceptions and acquisitions.',
         'unknown':'Confirm the period and revenue basis. Keep the account unclassified while investigating material exposures.'}

def read(name):
    for row in (ROOT / (name+'.psv')).read_text(encoding='utf8').splitlines():
        if row.strip() and not row.startswith('#'):
            yield row.split('|')

def catalog():
    sources = {k:dict(title=t,role=r,limit=m,url=u) for k,t,r,m,u in read('sources')}
    patterns = {s:{} for s in SECTORS}
    for sector,line,who,why,unit in read('patterns'):
        patterns[sector][line] = dict(owner=who,reason=why,unit=unit)
    rows = []
    for fields in read('criteria'):
        if len(fields)==1:
            sector=fields[0][1:-1]
            assert sector in {*SECTORS,'common','complex'}
            continue
        rid,line,title,first,other,question,mid,large,keys = fields
        assert all(fields) and line in LINES and set(keys.split()) <= sources.keys(), fields
        rows.append(dict(id=rid,sector=sector,line=line,title=title,first=first,other=other,
                         question=question,small=f'Use the current record for the operation in question. {question}',
                         middle=mid,large=large,sources=keys.split()))
    assert len({r['id'] for r in rows})==len(rows)
    for s in SECTORS:
        assert set(patterns[s])==set('PGWAX')
        assert {r['line'] for r in rows if r['sector']==s}==set('PGWAX')
    guide=json.loads((ROOT.parent/'curriculum/underwriting.json').read_text(encoding='utf8'))
    hotel={}
    for ids,mode,refs,note in read('hotel-links'):
        links=[] if refs=='-' else refs.split()
        assert set(links)<={r['id'] for r in rows}
        for number in ids.split():
            key='H'+number
            assert key not in hotel
            hotel[key]=dict(mode=mode,related=links,note=note)
    assert len(hotel)==len(guide['decisions'])==137
    for h in guide['decisions']:
        hotel[h['id']].update(title=h['decision'],workbook_row=h['workbookRow'])
    return dict(version=VERSION,sectors=SECTORS,lines=LINES,workbench_lines=WORKBENCH,
                depth=DEPTH,patterns=patterns,criteria=rows,sources=sources,hotel_map=hotel)

def band(revenue):
    """Input is verified consolidated USD annual revenue, provided as plain decimal text."""
    if revenue is None or not str(revenue).strip():
        return 'unknown'
    try:
        n = Decimal(str(revenue))
    except InvalidOperation as e:
        raise ValueError('Use a decimal USD amount or null') from e
    if not n.is_finite() or n<0:
        raise ValueError('Invalid annual revenue')
    return 'small' if n < 10_000_000 else 'middle' if n <= 1_000_000_000 else 'large'

def plan(sectors, lines, revenue=None, locations=None, large_casualty=False, revenue_confirmed=True):
    """Scope candidates only. Reviewers determine applicability. Industry inputs are confirmed activities."""
    data = catalog()
    if not lines or set(lines)-set(WORKBENCH) or set(sectors)-set(SECTORS):
        raise ValueError('Select recognized operations and at least one Workbench line')
    if locations is not None and (type(locations) is not int or locations < 0):
        raise ValueError('Locations must be a nonnegative integer or null')
    if type(large_casualty) is not bool or type(revenue_confirmed) is not bool:
        raise ValueError('Explicit flags must be booleans')
    size = band(revenue) if revenue_confirmed else 'unknown'
    portfolio = None if locations is None else locations>100
    scope = {WORKBENCH[x] for x in lines}|{'B'}
    out = []
    for r in data['criteria']:
        if r['sector'] not in {'common','complex',*sectors} or r['line'] not in scope:
            continue
        use_large = portfolio or (large_casualty and r['line'] in 'GWAX')
        depth = 'large' if use_large else size
        if r['sector']=='complex' and depth!='large':
            continue
        out.append(dict(id=r['id'],line=r['line'],sector=r['sector'],depth=depth,
                        method=r.get(depth,r['question']),state='unreviewed'))
    return dict(version=VERSION,revenue_segment=size,portfolio_review=portfolio,
                operations_unconfirmed=not sectors,large_casualty=large_casualty,
                candidates=out)

def classify(sides, *, compared=False, conflict=False, expected=None, stale=False, skip_reason=None):
    """Concept for a separate review record. Inputs are upstream-checked citations.
    A human or approved comparison rule supplies the comparison result. No truth inferred from quotes.
    """
    if stale:
        return 'recheck'
    if skip_reason and skip_reason.strip():
        if sides or compared or conflict:
            raise ValueError('Resolve existing evidence before marking inapplicable')
        return 'inapplicable_with_reason'
    if any(s.get('evidence') != 'verified' or not s.get('origin') for s in sides):
        return 'source_check_needed'
    distinct={s['origin'] for s in sides}
    if len(distinct)<2:
        if sides or expected:
            return 'open_question'
        return 'unreviewed'
    if not compared:
        return 'awaiting_comparison'
    return 'discrepancy_for_review' if conflict else 'reconciled'

if __name__=='__main__':
    import sys
    print(json.dumps(plan(**json.load(sys.stdin)),indent=2))
