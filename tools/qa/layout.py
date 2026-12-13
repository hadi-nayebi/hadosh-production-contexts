"""Layout check for one unit: readable labels never overlap each other while both are visible, and
never cover a subject outline (keepout polygons) while it is on screen (text printed on the subject
itself, marked `on`, is exempt). Camera drift is allowed for by
padding every box by `pad` px. Usage: layout.py u1 [pad]"""
import json, sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
u = sys.argv[1]; pad = float(sys.argv[2]) if len(sys.argv) > 2 else 12
d = json.load(open(os.path.join(ROOT, 'qa', f'labels-{u}.json')))
L, K = d['labels'], d['keepout']
INF = 1e9
def live(a, b):
    a0, a1 = a[0], a[1] if a[1] is not None else INF; b0, b1 = b[0], b[1] if b[1] is not None else INF
    return max(a0, b0) < min(a1, b1)
def boxhit(a, b): return not (a[2]+pad <= b[0] or b[2]+pad <= a[0] or a[3]+pad <= b[1] or b[3]+pad <= a[1])
def inpoly(x, y, P):
    c = False
    for i in range(len(P)):
        x1, y1 = P[i]; x2, y2 = P[(i+1) % len(P)]
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c = not c
    return c
def polyhit(b, P):
    xs = [b[0]-pad + i*(b[2]-b[0]+2*pad)/12 for i in range(13)]; ys = [b[1]-pad + j*(b[3]-b[1]+2*pad)/6 for j in range(7)]
    if any(inpoly(x, y, P) for x in xs for y in ys): return True
    return any(b[0]-pad <= x <= b[2]+pad and b[1]-pad <= y <= b[3]+pad for x, y in P)
bad = 0
for i in range(len(L)):
    for j in range(i+1, len(L)):
        if live(L[i]['t'], L[j]['t']) and any(boxhit(a, b) for a in L[i].get('parts', [L[i]['box']]) for b in L[j].get('parts', [L[j]['box']])):
            bad += 1; print('OVERLAP', L[i]['text'], '|', L[j]['text'])
    for k in K:
        if k['name'] in (L[i].get('on') or []): continue      # text printed on that subject itself
        if live(L[i]['t'], k['t']) and any(polyhit(a, k['poly']) for a in L[i].get('parts', [L[i]['box']])):
            bad += 1; print('COVERS', k['name'], '<-', L[i]['text'], L[i]['box'])
print(f'{u}: {len(L)} labels, {len(K)} subjects, {bad} problems (pad {pad}px)')
sys.exit(1 if bad else 0)
