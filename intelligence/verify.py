"""Local scope tests. Optionally pass a Workbench source root for a read-only contract check."""
import sys, json
from datetime import UTC, datetime
from collections import Counter
from zipfile import ZipFile
from review import ROOT, SECTORS, WORKBENCH, catalog, plan, band, classify
from build import digest, generate

def verify():
    c=catalog()
    assert c==json.loads((ROOT/'catalog.json').read_text())
    assert [band(x) for x in (None,'9999999.99',10000000,1000000000,'1000000000.01')]==['unknown','small','middle','middle','large']
    checks=0
    for s in SECTORS:
        for line,letter in WORKBENCH.items():
            for amount,depth in [(None,'unknown'),(9000000,'small'),(10000000,'middle'),(2000000000,'large')]:
                p=plan([s],[line],amount,1)
                assert {r['line'] for r in p['candidates']}=={'B',letter}
                assert {r['depth'] for r in p['candidates']}=={depth}
                assert any(r['sector']=='complex' for r in p['candidates'])==(depth=='large')
                assert all(r['state']=='unreviewed' for r in p['candidates'])
                checks+=1
    assert plan([],['property'],100000,100)['portfolio_review'] is False
    assert plan([],['property'],None,None)['portfolio_review'] is None
    p=plan(['hotels','restaurants'],['property','commercial_auto'],8000000,100,True)
    assert p['revenue_segment']=='small'
    assert {r['depth'] for r in p['candidates'] if r['line']=='P'}=={'small'}
    assert {r['depth'] for r in p['candidates'] if r['line']=='A'}=={'large'}
    assert len(p['candidates'])==len({r['id'] for r in p['candidates']})
    assert plan(['hotels'],['property'],8000000,101)['candidates'][0]['depth']=='large'
    assert plan([],['property'],8000000,5,revenue_confirmed=False)['revenue_segment']=='unknown'
    for kwargs in [dict(locations=-1),dict(revenue=-1),dict(revenue='NaN'),dict(large_casualty='false')]:
        try:
            plan([],['property'],**kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError(kwargs)
    a={'origin':'broker-email','evidence':'verified'}
    b={'origin':'dispatch-log','evidence':'verified'}
    assert classify([])=='unreviewed'
    assert classify([],expected='dispatch record')=='open_question'
    assert classify([a,a],compared=True,conflict=True)=='open_question'
    assert classify([a,dict(b,evidence='not_found')])=='source_check_needed'
    assert classify([a,b])=='awaiting_comparison'
    assert classify([a,b],compared=True)=='reconciled'
    assert classify([a,b],compared=True,conflict=True)=='discrepancy_for_review'
    assert classify([a,b],compared=True,stale=True)=='recheck'
    assert classify([],skip_reason='No third-party passenger operation in scope')=='inapplicable_with_reason'
    archive=(ROOT/'Workbench-skills-DRAFT.zip')
    manifest=json.loads((ROOT/'manifest.json').read_text())
    assert digest(archive.read_bytes())==manifest['archive_sha256']
    with ZipFile(archive) as z:
        assert {k:digest(z.read(k)) for k in z.namelist()}=={**manifest['baseline'],**manifest['added']}
        assert all(z.read(k)==content for k,content in generate(c).items())
        for r in c['criteria']:
            for agent in ['property','casualty']:
                hit=sum(r['id'] in z.read(k).decode() for k in manifest['added'] if k.startswith(agent+'/'))
                assert hit==int(r['line']=='B' or (r['line']=='P')==(agent=='property')),r['id']
    print(checks,'sector, line and depth combinations passed, plus mixed operations, scope overrides, evidence states and archive integrity.')
    print(len(c['criteria']),'criteria',dict(Counter(r['line'] for r in c['criteria'])))
    return archive,manifest

def upstream(repo,archive,manifest):
    sys.path.insert(0,str(repo/'api'))
    from app.agent import skills,steps,kinds
    from app.agent.ledger import Call
    from app.enums import AgentKind,Line
    assert (repo/'api').resolve() in __import__('pathlib').Path(skills.__file__).resolve().parents
    actual=skills.files_from_zip(archive.read_bytes())
    tree=skills.read_tree(actual)
    fresh=skills.read_tree({k:actual[k] for k in manifest['added']})
    assert not skills.figure_lines(fresh)
    assert all(len(skills.pages_of(f.content))==1 for f in fresh)
    assert {str(l) for l in Line}==set(WORKBENCH)
    for line,letter in WORKBENCH.items():
        assert kinds.agents_for([line])==[AgentKind.PROPERTY if letter=='P' else AgentKind.CASUALTY]
    print('Workbench parser accepted',len(tree),'loaded files in',len({(f.agent,f.skill) for f in tree}),'skills. All added files fit a single page. No new figure warnings.')
    calls=[Call('get_standing',1,None,datetime.now(UTC)),Call('list_documents',2,None,datetime.now(UTC)),Call('get_playbook_flags',4,None,datetime.now(UTC))]
    states=steps.steps(calls,working=False,finished=True)
    print('Synthetic call ledger with no page read, comparison or playbook start:',{n:s['state'] for n,s in states.items()})
    assert states['2']['state']=='done' and states['4']['state']=='done'
    fixture=repo/'synth/uw_synth/inputs/agent-cases.json'
    if fixture.exists():
        expected=json.loads(fixture.read_text())['expected']
        print('Existing fixture expected rows by line',dict(Counter(row['line'] for row in expected)))

if __name__=='__main__':
    a,m=verify()
    if len(sys.argv)>1:
        from pathlib import Path
        upstream(Path(sys.argv[1]),a,m)
