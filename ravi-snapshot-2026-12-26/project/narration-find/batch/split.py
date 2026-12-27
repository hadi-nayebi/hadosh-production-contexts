#!/usr/bin/env python3
"""split.py — cut one combined Chatterbox take into per-beat WAVs.

Usage:
  split.py REQUEST.json TAKE.wav OUTDIR [--model base.en] [--threads 2]

REQUEST.json: {"request": "U07-R01", "beats": [{"beat": "B066", "text": "..."}, ...]}
              text = exact LOCKED text of each beat, in play order (what was sent,
              joined with one space, is the request text).

Steps
 1. Word timings: faster-whisper (local CPU, free) with word_timestamps.
 2. Map recognised words onto the locked words (difflib on normalised words).
    Every beat boundary needs the locked last word of beat i and first word of
    beat i+1 to be matched; otherwise the take FAILS (no guessing).
 3. Cut point = the quietest 20 ms inside the gap between those two words
    (RMS on 10 ms hops), which is the midpoint of the true silence; the gap is
    split there, so each beat keeps its own room tone on both sides.
    If the gap is shorter than MIN_GAP (120 ms) the cut is flagged: the model
    ran the sentences together and that beat needs a solo take.
 4. Write OUTDIR/<beat>.wav (source rate, 16-bit, no fades, no resampling,
    no time-stretch) and OUTDIR/<request>-split.json (cuts, gaps, checks).
 5. ASR check per beat: the words heard inside each cut; if that differs
    (or with --recheck) a fresh beam-5 transcription of the cut file alone,
    which must match. Words sitting on silence (<-50 dBFS) are dropped as
    recogniser hallucinations. Diffed
    against the locked text (normalised: case, punctuation, numbers as words
    are compared after the same normalisation). PASS only if identical.
Exit code 0 = every beat PASS; 1 = at least one FAIL/FLAG (see JSON).
"""
import argparse, json, os, re, subprocess, sys, difflib
import numpy as np
os.environ.setdefault("HF_HUB_OFFLINE", "1")  # model is cached; never block on the network

MIN_GAP = 0.12      # s; shorter gap between beats = run-together, flag
HOP = 0.010         # s; RMS hop
WIN = 0.020         # s; RMS window

def load(path):
    sr = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0',
         '-show_entries', 'stream=sample_rate', '-of', 'csv=p=0', path],
         capture_output=True, text=True).stdout.strip())
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-f', 'f32le', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy(), sr

def to16k(a, sr):
    if sr == 16000: return a
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-',
                        '-ar', '16000', '-f', 'f32le', '-'], input=a.tobytes(), capture_output=True)
    return np.frombuffer(p.stdout, np.float32)

def save(path, a, sr):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-',
                    '-c:a', 'pcm_s16le', path], input=a.astype(np.float32).tobytes(), check=True)

def norm(w):
    # apostrophes dropped: "its"/"it's" sound identical and cannot be told apart by ear or ASR
    return re.sub(r"[^a-z0-9]", '', w.lower())

def words_of(text):
    return [n for n in (norm(t) for t in text.split()) if n]

_model = None
def model(name, threads):
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(name, device='cpu', compute_type='int8', cpu_threads=threads)
    return _model

def transcribe(a16, name, threads, prompt=None, beam=1):
    # no initial_prompt: a prompt can make whisper 'hear' the locked text (it
    # biases toward the expected words, which defeats a word-for-word check)
    segs, _ = model(name, threads).transcribe(a16, beam_size=beam, word_timestamps=True,
                                              condition_on_previous_text=False, vad_filter=False)
    out = []
    for s in segs:
        for w in (s.words or []):
            n = norm(w.word)
            if n: out.append(dict(w=n, raw=w.word.strip(), start=w.start, end=w.end, p=w.probability))
    return out

def quietest(a, sr, t0, t1):
    """time of the quietest WIN window centre inside [t0, t1]"""
    i0, i1 = int(t0 * sr), int(t1 * sr)
    seg = a[i0:i1]
    hop, win = int(HOP * sr), int(WIN * sr)
    if len(seg) < win + hop: return (t0 + t1) / 2, None
    rms = np.array([np.sqrt(np.mean(seg[k:k + win] ** 2)) for k in range(0, len(seg) - win, hop)])
    # prefer the middle of the quietest stretch: among windows within 3 dB of the
    # minimum, take the one closest to the gap centre
    floor = rms.min(); ok = np.where(rms <= floor * 1.41 + 1e-9)[0]
    centre = (len(seg) - win) / 2 / hop
    k = ok[np.argmin(np.abs(ok - centre))]
    return t0 + (k * hop + win / 2) / sr, 20 * np.log10(floor + 1e-12)

def align(asr, beats):
    locked = []
    for bi, b in enumerate(beats):
        for wi, w in enumerate(words_of(b['text'])):
            locked.append((bi, wi, w))
    sm = difflib.SequenceMatcher(a=[l[2] for l in locked], b=[x['w'] for x in asr], autojunk=False)
    m = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): m[blk.a + k] = blk.b + k
    return locked, m

SIL_DB = -50.0      # dBFS; a "word" whose own span is quieter than this is a
                    # recogniser hallucination on silence (whisper's classic
                    # trailing "you" / "stay safe"), not speech

def drop_silent(asr, a, sr):
    keep, dropped = [], []
    for x in asr:
        seg = a[int(x['start'] * sr):max(int(x['end'] * sr), int(x['start'] * sr) + 1)]
        db = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)
        (keep if db > SIL_DB else dropped).append(x)
    return keep, dropped

def split(req, take, outdir, name='base.en', threads=2, recheck=False):
    os.makedirs(outdir, exist_ok=True)
    beats = req['beats']
    a, sr = load(take)
    asr, dropped = drop_silent(transcribe(to16k(a, sr), name, threads), a, sr)
    locked, m = align(asr, beats)
    first = {}; last = {}
    for idx, (bi, wi, w) in enumerate(locked):
        first.setdefault(bi, idx); last[bi] = idx
    report = dict(request=req.get('request'), take=os.path.basename(take), sr=sr,
                  asr_words=len(asr), locked_words=len(locked),
                  matched=len(m), dropped_silent=[x['raw'] for x in dropped], cuts=[], beats=[], ok=True)
    cuts = [0.0]
    for bi in range(len(beats) - 1):
        li, fi = last[bi], first[bi + 1]
        if li not in m or fi not in m:
            report['ok'] = False
            report['cuts'].append(dict(after=beats[bi]['beat'], status='FAIL',
                                       why='boundary word not recognised'))
            cuts.append(None); continue
        t_end, t_start = asr[m[li]]['end'], asr[m[fi]]['start']
        gap = t_start - t_end
        if gap < 0.03:  # whisper word edges can touch; search a small window
            t_end, t_start = t_end - 0.05, t_start + 0.05
        t, floor = quietest(a, sr, t_end, t_start)
        st = 'OK' if gap >= MIN_GAP else 'FLAG'
        if st != 'OK': report['ok'] = False
        report['cuts'].append(dict(after=beats[bi]['beat'], status=st, t=round(t, 3),
                                   gap=round(gap, 3), floor_db=None if floor is None else round(floor, 1)))
        cuts.append(t)
    cuts.append(len(a) / sr)
    for bi, b in enumerate(beats):
        t0, t1 = cuts[bi], cuts[bi + 1]
        row = dict(beat=b['beat'])
        if t0 is None or t1 is None:
            row.update(status='FAIL', why='no cut'); report['beats'].append(row); continue
        seg = a[int(t0 * sr):int(t1 * sr)]
        path = os.path.join(outdir, b['beat'] + '.wav'); save(path, seg, sr)
        want = words_of(b['text'])
        # pass 1: words the full-take pass heard inside this cut
        got = [x['w'] for x in asr if t0 <= (x['start'] + x['end']) / 2 < t1]
        diff = [d for d in difflib.ndiff(want, got) if d[0] in '+-']
        if recheck or diff:   # pass 2: the cut file alone, beam 5 (independent)
            g2, _ = drop_silent(transcribe(to16k(seg, sr), name, threads, beam=5), seg, sr)
            got2 = [x['w'] for x in g2]
            diff2 = [d for d in difflib.ndiff(want, got2) if d[0] in '+-']
            row['pass1'] = diff
            got, diff = got2, diff2   # a beat passes only if the independent pass agrees
        row.update(file=path, start=round(t0, 3), end=round(t1, 3), dur=round(t1 - t0, 3),
                   asr=' '.join(got), status='PASS' if not diff else 'FAIL', diff=diff)
        if diff: report['ok'] = False
        report['beats'].append(row)
    with open(os.path.join(outdir, (req.get('request') or 'take') + '-split.json'), 'w') as fh:
        json.dump(report, fh, indent=1, default=float)
    return report

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('request'); ap.add_argument('take'); ap.add_argument('outdir')
    ap.add_argument('--model', default='base.en'); ap.add_argument('--threads', type=int, default=2)
    ap.add_argument('--recheck', action='store_true', help='re-transcribe every cut alone (slower, independent)')
    a = ap.parse_args()
    r = split(json.load(open(a.request)), a.take, a.outdir, a.model, a.threads, a.recheck)
    for c in r['cuts']: print('cut', c)
    for b in r['beats']: print(b['beat'], b['status'], b.get('dur'), b.get('diff', ''))
    sys.exit(0 if r['ok'] else 1)
