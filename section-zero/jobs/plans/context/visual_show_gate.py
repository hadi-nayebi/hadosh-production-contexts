#!/usr/bin/env python3
"""visual_show_gate.py <image> [--selftest]
Refuses showing a visual to Hadi unless a CRITIQUE.md sits beside it (or in its folder) that:
 - names the image file,
 - gives it a score line 'score: N/10' with N >= 8,
 - is written by a reviewer other than the producer ('reviewer:' != 'producer:'),
 - cites >=1 reference image in a refs/ folder that exists.
PASS = the 8/10 CHECKPOINT where Hadi's feedback is required. REFUSED does NOT forbid showing: per Hadi 2026-12-14 18:18 every report on a visual attaches the image at any score as work-in-progress (score + critique, feedback optional, nothing waits).
Origin: Hadi 2026-12-14 14:56/14:59 - eight ugly mock-ups passed to him without aesthetic judgment (M-23)."""
import sys, os, re, tempfile
def check(img):
    d=os.path.dirname(os.path.abspath(img)); name=os.path.basename(img)
    crit=os.path.join(d,'CRITIQUE.md')
    if not os.path.exists(crit): return 'REFUSED: no CRITIQUE.md beside image'
    t=open(crit).read()
    if name not in t: return 'REFUSED: critique does not name '+name
    seg=t[t.index(name):].split('\n## ')[0]
    m=re.search(r'score:\s*(\d+(?:\.\d+)?)\s*/\s*10',seg)
    if not m: return 'REFUSED: no score for '+name
    if float(m.group(1))<8: return 'REFUSED: score %s<8'%m.group(1)
    p=re.search(r'producer:\s*(\S+)',t); r=re.search(r'reviewer:\s*(\S+)',t)
    if not p or not r or p.group(1)==r.group(1): return 'REFUSED: reviewer must differ from producer'
    refs=os.path.join(d,'refs')
    if not os.path.isdir(refs) or not os.listdir(refs): return 'REFUSED: no reference images in refs/'
    return 'PASS'
def selftest():
    td=tempfile.mkdtemp(); img=os.path.join(td,'a.png'); open(img,'w').write('x')
    assert check(img).startswith('REFUSED')
    os.mkdir(os.path.join(td,'refs')); open(os.path.join(td,'refs','r.jpg'),'w').write('x')
    open(os.path.join(td,'CRITIQUE.md'),'w').write('producer: w1\nreviewer: w1\n## a.png\nscore: 9/10\n')
    assert 'differ' in check(img)
    open(os.path.join(td,'CRITIQUE.md'),'w').write('producer: w1\nreviewer: w2\n## a.png\nscore: 6/10\n')
    assert '<8' in check(img)
    open(os.path.join(td,'CRITIQUE.md'),'w').write('producer: w1\nreviewer: w2\n## a.png\nscore: 8.5/10\n')
    assert check(img)=='PASS'
    print('selftest 3 planted refused + 1 pass OK')
if __name__=='__main__':
    if '--selftest' in sys.argv: selftest()
    else:
        r=check(sys.argv[1]); print(r); sys.exit(0 if r=='PASS' else 1)
