"""Regenerate offline coaching from the shared curriculum. No game build required."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent
bank = json.loads((root.parent / 'curriculum' / 'underwriting.json').read_text())
# Keep the tiers separate. The file protocol cannot portably fetch the JSON at runtime.
data = {}
for tier in ('small', 'middle', 'large'):
    data[tier] = {
        int(d['id'][1:]): dict(id=d['id'], title=d['decision'], row=d['workbookRow'], **d[tier])
        for d in bank['decisions']
    }
(root / 'guide.js').write_text('// Generated from curriculum/underwriting.json by extract_guide.py\n'
                              'const GUIDE = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
