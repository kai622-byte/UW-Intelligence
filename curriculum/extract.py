"""Build the local training index from the saved underwriting workbook."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import json, re

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "research" / "Hotel-Underwriting-Guide-WC-and-Auto.xlsx"
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

def extract():
    with ZipFile(SOURCE) as archive:
        def xml(name):
            return ET.fromstring(archive.read(name))
        strings = [el.findtext(N+'t','') for el in xml('xl/sharedStrings.xml')] if 'xl/sharedStrings.xml' in archive.namelist() else []
        def sheet(index, width):
            root = xml(f'xl/worksheets/sheet{index}.xml')
            cells = {}
            for cell in root.iter(N+'c'):
                ref = cell.get('r')
                value = cell.findtext(N+'v','')
                if cell.get('t') == 's':
                    value = strings[int(value)]
                if cell.get('t') == 'inlineStr':
                    value = ''.join(t.text or '' for t in cell.iter(N+'t'))
                cells[ref] = value
            count = max(int(x[1:]) for x in cells if re.fullmatch('B[0-9]+', x) and cells[x])
            return [[cells.get(chr(66+i)+str(y),'') for i in range(width)] for y in range(6, count+1)]
        groups = [sheet(i,8) for i in (2,3,4)]
        assert [len(g) for g in groups] == [137,137,137]
        decisions = []
        for num, entries in enumerate(zip(*groups),1):
            row = entries[0]
            assert all((r[0],r[1])==tuple(row[:2]) for r in entries)
            item = dict(id=f'H{num:03}',step=row[0],decision=row[1],workbookRow=num+5)
            for band,r in zip(('small','middle','large'),entries):
                item[band] = dict(zip(('when','firstAction','recordType','evidence','verification','uncertainty'),r[2:]))
                assert all(item[band].values())
            decisions.append(item)
        contacts = [dict(zip(('scope','contact','finding','ask','request','response'),row)) for row in sheet(5,6)]
        rels = {x.get('Id'):x.get('Target') for x in xml('xl/worksheets/_rels/sheet6.xml.rels')}
        links = {x.get('ref'):rels[x.get(R+'id')] for x in xml('xl/worksheets/sheet6.xml').iter(N+'hyperlink')}
        sources = {}
        for k,(code,access,title,use,limit) in enumerate(sheet(6,5),6):
            sources[code]=dict(title=title,access=access,use=use,limitations=limit,url=links.get(f'D{k}'))
        assert (len(contacts),len(sources),len(links)) == (27,65,63)
        return dict(workbook=SOURCE.name,decisions=decisions,interviews=contacts,sources=sources)

if __name__ == '__main__':
    payload = extract()
    (HERE/'underwriting.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for item in payload['decisions']:
        print(item['id'],item['decision'])

