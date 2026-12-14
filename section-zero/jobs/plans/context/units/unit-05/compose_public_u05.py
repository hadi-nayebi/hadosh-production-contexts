#!/usr/bin/env python3
"""PUBLIC EDITION TARGET panels for Unit 5 (U05-RELEASE-0605, 2026-12-14).
Re-runs the SAME composition code that made the approved v7 TARGET panels (v6/v6b/v6e/v7 compose scripts, same renders)
into an output dir, with two changes in 'clean' mode: no 'TARGET - not yet in film' badge, and every drawn string passed
through SAN() (beat ids, flag ids, panel/row refs, recipe/source notes, cut-reference notes removed). Pictures identical.
'raw' mode = no changes, used to prove the wrapper reproduces the approved panels.
usage: compose_public_u05.py raw|clean <out_dir>"""
import sys, os, re, importlib.util, json
from PIL import ImageDraw
H = os.path.dirname(os.path.abspath(__file__))
mode, OUTD = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(OUTD, exist_ok=True)

DROP = re.compile(r'^\s*(Recipe:|cut reference|Frame 2 = |Colour = the boat word|Ghosts:|Five tags are tracked|P\d+ → P\d+ become)', re.I)
def SAN(t):
    s = str(t)
    if 'TARGET' in s and 'film' in s: return ''
    if DROP.search(s): return ''
    for a_, b_ in [('B049.1 (silent) ·', 'silent ·'), ('dimmed behind for B050', 'dimmed behind for the next line'), ('shares from B052.1 on', 'shares from the slow reveal on'),
                   ('stays into B056', 'stays into the next line'), ('to the P105 camera', 'to the same far side camera')]:
        s = s.replace(a_, b_)
    s = re.sub(r'\s*\((?:[^()]*\b(?:F\d+|P\d+|row|rows|B0\d\d|\.md|cut \d)[^()]*)\)', '', s)   # (F14), (P131/P132 camera), (B033), (B055.md:196)
    s = re.sub(r'\bB0\d\d(?:\.\d+)?\s*(?:→\s*B0\d\d(?:\.\d+)?)?\s*[·:]\s*', '', s)            # leading beat ids
    s = re.sub(r'\bB0\d\d(?:\.\d+)?\s*(?=")', '', s)                                         # B053.1 "As straight..."
    s = re.sub(r'\bP\d+(?:\s*→\s*P\d+)+', "the film's three views", s)
    s = re.sub(r'\bP\d+ end view', 'the end of the previous view', s)
    s = re.sub(r'\bas P\d+(?:\s*[-–]\s*P\d+)?', 'as before', s)
    s = re.sub(r'\bthe P\d+ (?=\w)', 'the ', s)
    s = re.sub(r':\s*P\d+\b', '', s)
    s = re.sub(r'\bP\d{1,3}\b', '', s); s = re.sub(r'\bF\d{1,2}\b', '', s); s = re.sub(r'\bB0\d\d(?:\.\d+)?\b', '', s)
    s = re.sub(r'\s+([.,;:])', r'\1', s); s = re.sub(r'^[.,;:]\s*', '', s); s = re.sub(r'  +', ' ', s).strip()
    return s

LOG = []
if mode == 'clean':
    _orig = ImageDraw.ImageDraw.text
    def _clean_text(self, xy, text, *a, **k):
        t = SAN(text)
        LOG.append((str(text), t))
        return _orig(self, xy, t, *a, **k) if t else None
    ImageDraw.ImageDraw.text = _clean_text

def load(path, name):
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.OUT = OUTD
    if mode == 'clean' and hasattr(m, 'banner'): m.banner = lambda im, txt=None: None
    return m

v6e = load(os.path.join(H, 'v6ework', 'compose_v6e.py'), 'compose_v6e')
if mode == 'clean': ImageDraw.ImageDraw.text = _clean_text   # v6e installs its own 13-guard wrapper at import; ours wraps the original draw
sys.modules['compose_v6e'] = v6e
v7 = load(os.path.join(H, 'v7work', 'compose_v7.py'), 'compose_v7'); v7.C = v6e; v6e.OUT = OUTD
v6 = load(os.path.join(H, 'v6work', 'compose_v6.py'), 'compose_v6')
v6b = load(os.path.join(H, 'v6bwork', 'compose_v6b.py'), 'compose_v6b')
if mode == 'clean':
    for m in (v6, v6b, v6e, v7): m.banner = lambda im, txt=None: None
    v6e.OUT = v7.OUT = OUTD

# v7 panels (incl. re-coloured P101-P103/P107, P120, wires)
for fn in ('recolour', 'p104', 'p108', 'p122', 'p124', 'p126', 'p134', 'p135', 'p131_132', 'p120'): v7.ALL[fn]()
# v6e panels (v7.recolour set C.R = v7 renders; v6e's own panels read v6cwork/render)
v6e.R = os.path.join(H, 'v6cwork', 'render')
for fn in ('p121', 'p123', 'p112'): getattr(v6e, fn)()
# v6b panels
for fn in ('p133', 'p114', 'p141'): getattr(v6b, fn)()
# v6 panels
v6.t1()
for pn, txt in [(105, 'B053 · zoom WAY out: the whole shaft; tips differ by ~3% of the length: one direction'),
                (106, 'B053 → B053.1 · zoom back IN at the tips: the small separation the far shot hid'),
                (110, 'B053.1 "As straight lines from the distant origin": far shot, one straight bundle'),
                (111, '"Or curving in toward a local origin": a ghosted origin marker splits off and glides up the shaft'),
                (113, '"We\'ll stay with the straight lines…": the marker slides back home, the fan collapses')]:
    v6.wrap_render(pn, 'p%d.jpg' % pn, txt)
json.dump(LOG, open(os.path.join(OUTD, '_drawn_text.json'), 'w'), indent=0, ensure_ascii=False)
print('composed into', OUTD, sorted(os.listdir(OUTD)))
