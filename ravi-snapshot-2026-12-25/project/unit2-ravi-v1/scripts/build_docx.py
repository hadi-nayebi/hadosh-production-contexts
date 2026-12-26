"""Build the Unit 2 visual inventory .docx (inventory table, reasons & critique, optional Ravi v1 changes)."""
import json, sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
ROOT = Path(__file__).resolve().parent.parent
OUT = Path.home() / 'workspace/your_files/section-zero-unit-2-visual-inventory'
inv = json.load(open(ROOT / 'logs/inventory.json'))
summ = json.load(open(ROOT / 'logs/inventory_summary.json'))
v1 = json.load(open(ROOT / 'logs/v1_doc_section.json')) if '--v1' in sys.argv else None
rows = inv['rows']
d = Document()
s = d.sections[0]; s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Cm(29.7), Cm(21)
for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'): setattr(s, m, Cm(1.5))
st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(10)

def shade(cell, hexc):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), hexc); tcPr.append(sh)

def table(head, data, widths=None, size=8):
    t = d.add_table(rows=1, cols=len(head)); t.style = 'Table Grid'
    for i, h in enumerate(head):
        c = t.rows[0].cells[i]; c.text = ''; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(size); shade(c, 'DCE6F0')
    for row in data:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    return t

def bullets(items):
    for it in items: d.add_paragraph(it, style='List Bullet')

d.add_heading('Section Zero · Unit 2 · Visual Inventory (Cut 14)', 0)
d.add_paragraph('Unit 2 "One number" — every visual change, with reasons and a critique. Cut 14 picture = Cut 13 picture for this unit. '
                'Frames are local Unit 2 frames (30 fps). Cut 14 film time = Cut 13 film time + 2.20 s (Unit 2 starts at 0:45.20).')
d.add_heading('Summary', 1)
bullets(summ['summary'])
d.add_heading('Counts by type', 2)
table(['Type', 'Count'], sorted(inv['cats'].items(), key=lambda x: -x[1]), [6, 2], 9)
d.add_heading('Completeness score: %d / 100' % summ['score'], 2)
bullets(summ['score_reasons'])
d.add_heading('Inventory', 1)
table(['ID', 'Category', 'What happens', 'Where', 'Frames', 'Local time', 'Cut 14 film time', 'Dur (s)', 'Words spoken (frame, time)', 'Blender driver'],
      [[r['ID'], r['Category'], r['What'], r['Where'], '%d–%d' % (r['Start'], r['End']), '%s–%s' % (r['LocalStart'], r['LocalEnd']),
        '%s–%s' % (r['FilmStart'], r['FilmEnd']), r['Dur'], r['WordTimes'] or '—', r['Driver']] for r in rows],
      [1.2, 1.8, 4.6, 2.2, 1.6, 2.2, 2.2, 1.1, 5.2, 4.6], 7)
d.add_heading('Reasons and critique', 1)
d.add_paragraph('Source codes: SB P# = approved storyboard v5 panel (unit-02.pdf, Hadi\'s score 100); INTENT = approved_units/README core intent; '
                'CODE = build-script comment in opening/*.py; README = opening/README.md; INFERRED = my reading (no written source found).')
d.add_heading('Verdict totals', 2)
bullets(['%s: %d' % kv for kv in inv['verdicts'].items()])
d.add_heading('Top critique points', 2)
bullets(summ['top'])
for h, key in (('Busiest moments', 'busiest'), ('Still stretches over 2.5 s', 'stills'), ('Word sync (label lands on its word, ±1 frame)', 'sync'),
               ('Phone legibility', 'legibility'), ('LANGUAGE MODELS sign / back bench', 'sign')):
    d.add_heading(h, 2); bullets(summ[key])
d.add_heading('Per row', 2)
table(['ID', 'Time', 'Frames', 'What', 'Reason', 'Source', 'Critique', 'Verdict'],
      [[r['ID'], r['LocalStart'], '%d–%d' % (r['Start'], r['End']), r['What'], r['Reason'], r['Source'], r['Critique'], r['Verdict']] for r in rows],
      [1.2, 1.4, 1.6, 5.0, 5.0, 3.6, 6.0, 2.4], 7)
if v1:
    d.add_heading('Ravi v1 changes', 1)
    for p in v1['intro']: d.add_paragraph(p)
    table(v1['head'], v1['rows'], v1.get('widths'), 8)
    for h, items in v1['sections']:
        d.add_heading(h, 2); bullets(items)
name = OUT / 'Section-Zero-Unit-2-Visual-Inventory-Cut-14.docx'
d.save(name); print(name)
