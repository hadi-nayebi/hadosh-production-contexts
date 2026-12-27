"""U4-C1-ROWS-A shared readers: Blender-evaluated v3 dump (memmap), take-onset word frames, spec files.
Nothing here models Blender: every pose/colour comes from unit4-build/dump (v3) or the reviewed spec/takes."""
import json, os, wave
import numpy as np

PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
U4 = os.path.join(PROJ, 'unit4-build')
DUMP = os.path.join(U4, 'dump')
SPEC = os.path.join(U4, 'spec')
C1 = (1, 680)
W, H = 1280.0, 720.0
SAFE_X, SAFE_Y = 0.05 * W, 0.05 * H          # graphics-safe (same as U4-CAMERA-FRAMING-AUDIT)


class Refused(Exception):
    pass


def J(p):
    if not os.path.exists(p):
        raise Refused('missing input: %s' % p)
    try:
        return json.load(open(p))
    except ValueError as e:
        raise Refused('malformed JSON: %s (%s)' % (p, e))


def dump():
    m = J(os.path.join(DUMP, 'v3.json'))
    nf, nk = m['shapes']['pres.u8']
    mw = np.memmap(os.path.join(DUMP, 'v3.mw.f32'), dtype='<f4', mode='r').reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(DUMP, 'v3.pres.u8'), dtype='u1', mode='r').reshape(nf, nk)
    ch = np.memmap(os.path.join(DUMP, 'v3.ch.f32'), dtype='<f4', mode='r').reshape(tuple(m['shapes']['ch.f32']))
    return m, mw, pres, ch


def obj(m, name):
    if name not in m['keys']:
        raise Refused('object not in v3 dump: %r' % name)
    return m['keys'].index(name)


def chan(m, ch, name):
    if name not in m['channels']:
        raise Refused('channel not in v3 dump: %r' % name)
    return np.asarray(ch[:, m['channels'].index(name)], dtype=np.float64)


def m4(a):
    a = np.asarray(a, dtype=np.float64)
    out = np.zeros(a.shape[:-2] + (4, 4)); out[..., :3, :] = a; out[..., 3, 3] = 1.0
    return out


def camera(m, mw, ch, frame):
    cam = m4(mw[frame - 1, obj(m, m['camera_key_exact'])])
    lens = chan(m, ch, 'camera|lens')[frame - 1]; sensor = chan(m, ch, 'camera|sensor_width')[frame - 1]
    for c in ('shift_x', 'shift_y'):
        if chan(m, ch, 'camera|' + c)[frame - 1] != 0:
            raise Refused('nonzero camera %s at f%d' % (c, frame))
    return np.linalg.inv(cam), lens, sensor


def project(cam_inv, lens, sensor, pts):
    rel = pts @ cam_inv[:3, :3].T + cam_inv[:3, 3]
    depth = -rel[..., 2]
    f = lens / sensor * W
    return np.stack([W / 2 + f * rel[..., 0] / depth, H / 2 - f * rel[..., 1] / depth], -1), depth


# ---- word frames: locked word list (u4.json, original numbering) mapped onto the 1962 basis by take start;
# ---- the mapping is re-proved per beat from the take WAV's own sentence onsets (>= 6 silent frames before).
WORDS = os.path.join(PROJ, 'unit4-ravi-v2/work/project/opening/sound/u4.json')
TAKES = os.path.join(U4, 'audio/u4-gen.json')
ORIG_TAKE_START = None  # derived below from onsets, never typed


def take_env(path):
    w = wave.open(path); sw = w.getsampwidth(); nc = w.getnchannels(); sr = w.getframerate()
    raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.uint8)
    if sw != 3:
        raise Refused('take %s sample width %d (expected 24-bit)' % (path, sw))
    b = raw.reshape(-1, 3).astype(np.int32); v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
    v = np.where(v >= 1 << 23, v - (1 << 24), v).astype(np.float64).reshape(-1, nc).mean(1)
    spf = sr // 30; n = len(v) // spf
    return 20 * np.log10(np.sqrt((v[:n * spf].reshape(n, spf) ** 2).mean(1)) / (1 << 23) + 1e-12)


def onsets(e, thr=-40.0, gap=6):
    return [i for i in range(1, len(e)) if e[i] > thr and max(e[max(0, i - gap):i]) <= thr]


def word_frames(beats=('B036', 'B037', 'B038', 'B039')):
    """{beat: {'take_start': new, 'words': [(frame_1962, word), ...], 'proof': [...]}}"""
    wd = J(WORDS); tk = J(TAKES)
    starts = {os.path.basename(t['take']).split('.')[0]: (t['take'], t['new']) for t in tk['takes']}
    out = {}
    for b in wd['beats']:
        if b['id'] not in beats:
            continue
        path, new = starts[b['id']]
        on = onsets(take_env(path))
        # sentence-initial words in the locked list = words preceded by >= 6 frames of gap in the list itself
        ws = b['words']
        sent0 = [ws[0][0]] + [ws[i][0] for i in range(1, len(ws)) if ws[i - 1][1].rstrip()[-1:] in '.?!,' and ws[i][0] - ws[i - 1][0] >= 12]
        # original take start S: word frame = S + onset index; least-error S over the onsets
        cands = {}
        for o in on:
            for s0 in sent0:
                S = s0 - o
                err = sum(min(abs((S + oo) - x) for x in sent0) for oo in on)
                cands[S] = err
        S = min(cands, key=lambda k: (cands[k], k))
        resid = [min(abs((S + oo) - x) for x in sent0) for oo in on]
        if max(resid) > 2:
            raise Refused('%s: take onsets %s do not match the word list (residual %s)' % (b['id'], on, resid))
        out[b['id']] = dict(take=path, orig_take_start=S, take_start=new,
                            words=[(new + (f - S), w) for f, w in ws], onsets=on, residual=resid)
    missing = [b for b in beats if b not in out]
    if missing:
        raise Refused('beats missing from word list: %s' % missing)
    return out


def word(wf, beat, w, nth=1):
    hits = [f for f, x in wf[beat]['words'] if x.strip('.,?!').lower() == w.lower()]
    if len(hits) < nth:
        raise Refused('word %r (#%d) not in %s' % (w, nth, beat))
    return hits[nth - 1]


def grid_lines(m):
    """The speed grid's drawn lines: 36 'B037 | Parallel to ...' (U4-ORIGIN-GRID-PULSE-AUDIT census) + its two principal
    axis lines ('Principal measure' under B037 | Size, '.001' under B037 | History), all under B037 | Suspended XY."""
    par = sorted(n for n in m['keys'] if n.startswith('B037 | Parallel to '))
    if len(par) != 36:
        raise Refused('speed grid Parallel lines %d != 36' % len(par))
    ax = ['Principal measure', 'Principal measure.001']
    for n in ax:
        obj(m, n)
    return par + ax
