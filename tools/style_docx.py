"""Post-process the pandoc docx: 2 cm margins, grey table borders, dark header row, 9 pt table text."""
import sys
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

path = sys.argv[1] if len(sys.argv) > 1 else "Healthcare-Knowledge-Graph-Reference.docx"
doc = Document(path)
for sec in doc.sections:
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2)

for table in doc.tables:
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "4"); el.set(qn("w:color"), "BFBFBF")
        borders.append(el)
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblPr.append(borders)
    for r, row in enumerate(table.rows):
        for cell in row.cells:
            if r == 0:
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "1F3864")
                cell._tc.get_or_add_tcPr().append(shd)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
                    if r == 0:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
doc.save(path)
print(f"styled {len(doc.tables)} tables in {path}")
