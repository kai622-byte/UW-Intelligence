"""Compile the offline review guide and a candidate full skill version from a chosen baseline.
Usage: python3 -B build.py /local/path/to/synth/uw_synth/inputs/skills
Use the actual approved export as baseline for any organization-specific pilot.
"""
import json
import hashlib
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from pathlib import Path
from review import ROOT, LINES, SECTORS, catalog

SKILL = 'specialty-evidence'
REVISION = '10bb86a34dea620e22b6f7da0940fe86b0315232'
def digest(data):
    return hashlib.sha256(data).hexdigest()

def generate(data):
    out = {}
    for agent, scope in [('casualty','BGWAX'),('property','BP')]:
        base = f'{agent}/{SKILL}/'
        index = ['---',f'name: {SKILL}',
                 'description: Open during reconciliation for hotels, restaurants, habitational, commercial real estate, construction, manufacturers or transport. Compare evidence for each relevant operation and requested line, including complex programs.',
                 '---','','# Specialty evidence','',
                 'Use get_standing for requested lines. Read the operations in get_facts and read_page. Use list_documents to locate supporting records. Use get_earlier_submissions, get_conflicts, get_losses and get_outside_findings as relevant. An appetite tier describes appetite. It cannot establish account size or operational complexity.','',
                 'Use read_skill with this skill name and a path below. Open only relevant files. Start with the activity actually evidenced. Add another activity only when the same insured has that exposure. Preserve distinct entities, site, interest, period and source dates. An industry code or a customer of the insured alone is insufficient. If unresolved, use only the relevant common comparisons.','',
                 'In each note, use the first comparison for a focused review. Where several operations or locations need comparison, add the grouped check. Where the file shows a portfolio, acquisition, retained risk or layered program, also look at the complex evidence for affected lines. Skip unrelated operations. Read the industry note alongside the existing general method. Do not infer thresholds or a business segment.','',
                 'Questions describe what evidence might resolve. Ask no one. Use only records returned by available tools. For numerical comparisons read only values already supplied. Never calculate, estimate, set terms, imply coverage, select a class, score, recommend or decide. Where a comparison requires unavailable work, leave it unresolved. The examples are methods and never evidence.','',
                 'Use the existing public record method only when the web is enabled. A review or an image can suggest a lead. Rely on verifiable records tied to the right operation. Follow the existing restrictions on searches and personal information.','',
                 'Open recording-findings before record_finding. For a discrepancy use separate sources with exact in-run support on each side, within your requested lines. Do not duplicate findings from other methods. Missing evidence alone cannot support a disagreement. Never invent another side. Follow the normal playbook sequence.','','## Read the matching references','']
        groups = [(s,name,[r for r in data['criteria'] if r['sector']==s and r['line'] in scope]) for s,name in SECTORS.items()]
        for line in scope:
            groups.append(('base-'+line.lower(),LINES[line]+' common comparisons',
                           [r for r in data['criteria'] if r['sector']=='common' and r['line']==line]))
        groups.append(('complex','Complex program comparisons',[r for r in data['criteria'] if r['sector']=='complex' and r['line'] in scope]))
        for slug,title,items in groups:
            ref='references/'+slug+'.md'
            index.append('- '+title+' — `'+ref+'`')
            doc=['# '+title,'','Use get_facts, read_page and get_losses for the same operation and period. Each pair names possible records. Apply only supported comparisons on requested lines. Leave a calculation to Workbench code.','']
            last=''
            for r in items:
                if last!=r['line']:
                    last=r['line']
                    doc.extend(['## '+LINES[last],''])
                doc.extend([f"**{r['id']} · {r['title']}**",
                            f"- Compare {r['first']} with {r['other']}. {r['question']}",
                            f"- Grouped review — {r['middle']}",
                            f"- Complex review — {r['large']}",''])
            text='\n'.join(doc)+'\n'
            assert len(text)<8000,(ref,len(text))
            out[base+ref]=text.encode()
        out[base+'SKILL.md']=('\n'.join(index)+'\n').encode()
    return out

def main(baseline):
    data=catalog()
    mapping=['# From the hotel guide to the investigation library','',
             'All 137 original decisions are retained in the [full hotel guide](../research/Hotel-Underwriting-Guide-WC-and-Auto.xlsx). Row numbers apply to each revenue sheet. A related check identifies the closest evidence comparison. It does not certify that the agent covers a whole topic. Use the original supplement when a detail is material.','',
             '“Compare” indicates a method that can be investigated with appropriate records. “Partial” retains detail in the supplement. “Specialist” routes sensitive, regulated or separate coverage issues to appropriate review. “Calculation” reserves arithmetic for tested services. “Human” reserves judgment to people. “Out-of-scope” excludes rating.','',
             '| Original ID | Row | Decision | Treatment | Related checks | Boundary |',
             '| --- | --- | --- | --- | --- | --- |']
    for hid,h in sorted(data['hotel_map'].items()):
        mapping.append(f"| {hid} | {h['workbook_row']} | {h['title']} | {h['mode']} | {', '.join(h['related']) or '—'} | {h['note']} |")
    (ROOT/'hotel-crosswalk.md').write_text('\n'.join(mapping)+'\n',encoding='utf8')
    (ROOT/'catalog.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    template=(ROOT/'explorer.template.html')
    if template.exists():
        serial=json.dumps(data,ensure_ascii=False).replace('</','<\\/')
        (ROOT/'Underwriting-Intelligence.html').write_text(template.read_text(encoding='utf8').replace('__CATALOG__',serial),encoding='utf8')
    if not baseline:
        return
    raw=Path(baseline)
    if raw.is_dir():
        existing={f.relative_to(raw).as_posix():f.read_bytes() for f in raw.rglob('*.md')}
    else:
        with ZipFile(raw) as z:
            existing={name:z.read(name) for name in z.namelist() if name.endswith('.md')}
    assert all(f'{agent}/recording-findings/SKILL.md' in existing for agent in ('casualty','property')), 'Use the full two-agent baseline, with both agent folders at the root'
    assert all(k=='README.md' or k.split('/')[0] in ('property','casualty') and '..' not in k.split('/') for k in existing)
    new=generate(data)
    if any('/'+SKILL+'/' in k for k in existing):
        raise ValueError('The baseline already has this skill. Reconcile its version before rebuilding.')
    compiled={**existing,**new}
    assert len(compiled)<=500 and sum(map(len,compiled.values()))<=5*1024**2
    archive=ROOT/'Workbench-skills-DRAFT.zip'
    with ZipFile(archive,'w') as z:
        for k,v in sorted(compiled.items()):
            z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)
    info=dict(reference_commit=REVISION,source='Baseline provided to the compiler. Compare against the active organization version before use.',archive_sha256=digest(archive.read_bytes()),baseline={k:digest(v) for k,v in sorted(existing.items())},added={k:digest(v) for k,v in sorted(new.items())})
    (ROOT/'manifest.json').write_text(json.dumps(info,indent=2)+'\n')
    print(len(existing),'baseline files and',len(new),'added files including skill indexes.')
if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else None)
