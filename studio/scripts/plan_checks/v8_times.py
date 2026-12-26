"""Revision 4: every script line's start and end on the film clock, from the
recorded v8 take (01-script/voice/Quadrillion-v8-take01-words.json).

Film clock = WAV clock + OFFSET. OFFSET = 1.600 s (48 frames): the WAV's sample
zero sits on frame 48, so "Did" starts at 0:01.733 (revision 3.1 planned 0:01.75).
Run: python3 v8_times.py [--words]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
WJ = os.path.join(HERE, '..', '..', '01-script', 'voice', 'Quadrillion-v8-take01-words.json')
OFFSET = 1.600
# first word index of each of the 40 script lines (script-v8.md), plus the end
FIRST = [0, 3, 12, 22, 32, 45, 51, 65, 73, 78, 95, 103, 109, 116, 124, 128, 133, 142,
         147, 154, 162, 168, 187, 200, 203, 227, 232, 242, 247, 264, 279, 290, 308,
         324, 334, 346, 356, 374, 384, 391, 405]
OLD = [(1.8, 2.5), (3.0, 6.2), (6.7, 8.9), (9.4, 12.8), (13.3, 17.0), (17.5, 19.8),
       (20.5, 24.9), (25.4, 27.5), (28.0, 29.0), (29.5, 36.0), (36.5, 39.2), (40.0, 41.0),
       (41.7, 43.1), (43.6, 45.5), (46.0, 47.2), (47.8, 49.7), (50.2, 52.9), (53.4, 54.6),
       (55.3, 57.5), (58.0, 60.5), (61.0, 62.4), (62.9, 68.6), (69.1, 74.3), (74.8, 75.5),
       (76.2, 85.6), (86.4, 87.6), (88.1, 90.6), (91.3, 92.7), (93.2, 98.6), (99.1, 102.9),
       (103.4, 106.4), (106.9, 111.8), (112.3, 117.1), (117.6, 120.5), (121.3, 125.1),
       (125.8, 129.2), (129.7, 135.2), (135.9, 138.1), (138.6, 140.4), (141.0, 145.0)]

def load():
    d = json.load(open(WJ))
    return d, [dict(word=w['word'], start=w['start']+OFFSET, end=w['end']+OFFSET) for w in d['words']]

def lines():
    d, W = load()
    out = []
    for i in range(40):
        a, b = FIRST[i], FIRST[i+1]-1
        out.append((i+1, W[a]['start'], W[b]['end'], ' '.join(w['word'] for w in W[a:b+1])))
    return out

def word(i):
    return load()[1][i]

def mmss(t):
    m = int(t//60); return f"{m}:{t-60*m:04.1f}"
def mmss2(t):
    m = int(t//60); return f"{m}:{t-60*m:05.2f}"

if __name__ == '__main__':
    d, W = load()
    L = lines()
    print(f"take {d['take']}: {d['duration']} s; offset {OFFSET} s; last word ends {mmss2(W[-1]['end'])}")
    for (n, s, e, txt), (os_, oe) in zip(L, OLD):
        gap = '' if n == 1 else f"gap {s-L[n-2][2]:.2f}"
        print(f"{n:2d} {mmss2(s)}-{mmss2(e)} ({e-s:4.2f} s)  old {mmss(os_)}-{mmss(oe)}  d {s-os_:+5.2f}/{e-oe:+5.2f}  {gap:9s} {txt[:60]}")
    if '--words' in sys.argv:
        for i, w in enumerate(W): print(i, w['word'], round(w['start'], 3), round(w['end'], 3))
