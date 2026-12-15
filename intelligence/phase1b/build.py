"""Bundle the review and its pinned catalog for offline use with file://."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def read(path):
    return (ROOT / path).read_text(encoding='utf-8')

def bundle():
    catalog = json.loads(read('../phase1/knowledge.json'))
    catalog['hotel_reference'].pop('interviews')
    for row in catalog['criteria']:
        row.pop('case', None)
    data = json.dumps(catalog, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    template = read('index.template.html')
    for name in ['style.css','scope.js','review.js','app.js']:
        template = template.replace('/* '+name+' */', read(name))
    return template.replace('/* catalog */', data)

if __name__ == '__main__':
    (ROOT / 'Submission-Review.html').write_text(bundle(), encoding='utf-8')
