#!/usr/bin/env python3
"""SKEL ASR word check: transcribe each skeleton voice wav with faster-whisper (one model,
one worker, sequential) and compare to the beat narration. Read-only on scene JSON/assets.
Usage: asr-venv/bin/python skel_asr.py /tmp/skel_asr_list.json out_prefix"""
import json, re, sys, time, subprocess
import numpy as np
from faster_whisper import WhisperModel

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def num2w(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + num2w(n % 100))
    if n < 1000000: return num2w(n // 1000) + ' thousand' + ('' if n % 1000 == 0 else ' ' + num2w(n % 1000))
    return str(n)
STOP = set("a an the and or but of to in on at for with by from is are was were be been it its this that these those as so if then than there here we you i he she they them our your their his her my me us do does did not no yes can will would just also into out up down over about what which who how all any some one".split())
def norm(t):
    t = t.lower().replace('’', "'").replace('—', ' ').replace('–', ' ').replace('-', ' ')
    t = re.sub(r"(\d),(\d)", r"\1\2", t)
    t = re.sub(r"\d+", lambda m: ' ' + num2w(m.group()) + ' ', t)
    t = re.sub(r"'s\b", "s", t); t = t.replace("'", "")
    t = re.sub(r"[^a-z ]", " ", t)
    return t.split()

def align(ref, hyp):
    n, m = len(ref), len(hyp)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + (ref[i-1] != hyp[j-1]))
    i, j, miss, extra, sub = n, m, [], [], []
    while i or j:
        if i and j and D[i][j] == D[i-1][j-1] + (ref[i-1] != hyp[j-1]):
            if ref[i-1] != hyp[j-1]: sub.append((ref[i-1], hyp[j-1]))
            i, j = i-1, j-1
        elif i and D[i][j] == D[i-1][j] + 1: miss.append(ref[i-1]); i -= 1
        else: extra.append(hyp[j-1]); j -= 1
    return D[n][m], miss[::-1], extra[::-1], sub[::-1]

def load(wav):
    raw = subprocess.run(['ffmpeg','-nostdin','-v','error','-i',wav,'-ac','1','-ar','16000','-f','s16le','-'], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def main():
    items = json.load(open(sys.argv[1])); out = sys.argv[2]
    model = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else '/home/hatch/workspace/models/faster-whisper-small.en',
                         device='cpu', compute_type='int8', cpu_threads=1, num_workers=1)
    res = []
    for it in items:
        t0 = time.time()
        segs, _ = model.transcribe(load(it['wav']), language='en', beam_size=5, vad_filter=False, condition_on_previous_text=False)
        hyp_text = ' '.join(s.text.strip() for s in segs)
        ref, hyp = norm(it['text']), norm(hyp_text)
        dist, miss, extra, sub = align(ref, hyp)
        wer = dist / max(1, len(ref))
        missing_content = [w for w in miss if w not in STOP] + [r for r, h in sub if r not in STOP]
        r = dict(beat=it['beat'], batch=it['batch'], wer=round(wer, 4), ref_words=len(ref), errors=dist,
                 missing=miss, extra=extra, substitutions=sub, missing_content=missing_content,
                 ref=it['text'], asr=hyp_text, fail=bool(wer > 0.10 or missing_content), secs=round(time.time() - t0, 1))
        res.append(r); print(r['beat'], r['wer'], 'FAIL' if r['fail'] else 'ok', missing_content, flush=True)
        json.dump(res, open(out + '.json', 'w'), indent=1)
main()
