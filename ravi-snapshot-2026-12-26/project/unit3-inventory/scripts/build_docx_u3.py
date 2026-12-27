"""Convert unit3-inventory.md (headings, bullets, numbered items, pipe tables, **bold**) to a landscape .docx for the Google Doc."""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
OUT = Path.home() / 'workspace/your_files/section-zero-unit-3-visual-inventory'
md = (OUT / 'unit3-inventory.md').read_text(encoding='utf-8').splitlines()
d = Document()
s = d.sections[0]; s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Cm(29.7), Cm(21)
for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'): setattr(s, m, Cm(1.5))
st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(10)

def runs(p, text, size=None, bold_all=False):
    for i, part in enumerate(re.split(r'\*\*', text.replace('`', ''))):
        r = p.add_run(part); r.bold = bold_all or (i % 2 == 1)
        if size: r.font.size = Pt(size)

def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), hexc); tcPr.append(sh)

i = 0
while i < len(md):
    l = md[i]
    if l.startswith('|'):
        tb = []
        while i < len(md) and md[i].startswith('|'):
            if not re.match(r'^\|[-| ]+\|$', md[i]): tb.append([c.strip() for c in md[i].strip('|').split(' | ')])
            i += 1
        n = len(tb[0]); t = d.add_table(rows=0, cols=n); t.style = 'Table Grid'
        for k, row in enumerate(tb):
            cells = t.add_row().cells
            for j in range(n):
                txt = row[j] if j < len(row) else ''
                cells[j].text = ''; runs(cells[j].paragraphs[0], txt, size=8, bold_all=(k == 0))
                if k == 0: shade(cells[j], 'D9E2F3')
                if txt == 'Keep but adjust': shade(cells[j], 'FFF2CC')
        d.add_paragraph()
        continue
    if l.startswith('# '): d.add_heading(l[2:], 0)
    elif l.startswith('## '): d.add_heading(l[3:], 1)
    elif l.startswith('- '): runs(d.add_paragraph(style='List Bullet'), l[2:])
    elif re.match(r'^\d+\. ', l): runs(d.add_paragraph(style='List Number'), re.sub(r'^\d+\. ', '', l))
    elif l.strip(): runs(d.add_paragraph(), l)
    i += 1
p = OUT / 'Section-Zero-Unit-3-Visual-Inventory-Cut-15.docx'; d.save(p); print(p)
