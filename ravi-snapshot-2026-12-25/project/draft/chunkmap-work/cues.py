# Map locked-transcript cues (Words.csv) onto a delivered render's whisper words, then list clean boundary
# candidates (picture still over a window, voice silent) near each cue start.
import csv, json, re, sys, numpy as np, difflib
P = '/home/hatch/workspace/projects/section-zero-blender/'
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace('four', '4').replace('eight', '8').replace('two', '2'))


def cues_for(unit):
    rows = [r for r in csv.DictReader(open(P + 'work/cut16/Guide/Words.csv', encoding='utf-8-sig')) if r['Unit'] == unit]
    cues = {}
    for r in rows:
        cues.setdefault(r['Cue'], []).append(r['Word'])
    return cues


def align(unit, words):
    cues = cues_for(unit)
    ref = [(c, w) for c, ws in cues.items() for w in ws]
    a = [norm(w) for _, w in ref]
    b = [norm(x['w']) for x in words]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    amap = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            amap[blk.a + k] = blk.b + k
    out = []
    i = 0
    for c, ws in cues.items():
        idx = None
        for k in range(i, i + len(ws)):
            if k in amap:
                idx = (k - i, amap[k]); break
        if idx is None:
            out.append(dict(cue=c, f0=None, text=' '.join(ws)))
        else:
            off, j = idx
            # back off to cue start using whisper word positions before j (off words earlier)
            jj = max(0, j - off)
            out.append(dict(cue=c, f0=words[jj]['f0'], text=' '.join(ws)))
        i += len(ws)
    return out


def speaking(words, F):
    spk = np.zeros(F + 2, bool)
    for x in words:
        a = max(0, int(x['t0'] * 30) - 2); b = int(x['t1'] * 30) + 3
        spk[a:b] = True
    return spk


def candidates(dm, spk, f0, back=100, fwd=30, still=0.03, half=4):
    F = len(dm)
    best = None
    for f in range(max(half + 1, f0 - back), min(F - half, f0 + fwd)):
        # frame index 0-based i = film frame i+1; boundary: chunk starts at film frame f
        win = dm[f - 1 - half + 1: f - 1 + half + 1]  # diffs around the cut
        if (win <= still).all() and not spk[f - 2] and not spk[f - 1]:
            d = abs(f - f0) + (0 if f <= f0 else 15)
            if best is None or d < best[1]:
                best = (f, d)
    return best[0] if best else None
