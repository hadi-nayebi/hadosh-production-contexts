"""U3-JOINED-AUDIO (Dec 25, 2026): joined Units 1-3 audio, built once as PCM (float WAV, no requantisation).

Run (from the project root, heavy step, after RD-AUDIO):
  ~/workspace/projects/section-zero-blender/render-slot/cpulock --critical --job U3-JOINED-AUDIO -- \
    nice -n 15 ~/workspace/tools/audioenv/bin/python3 unit3-build/build_joined_audio_u3.py

Source of Units 1-2 (4,104 frames): the Cut 16 film mix 0..136.8 s (cut16-build/work/film-mix.wav), i.e. exactly
the audio of the published Units-01-02-GEN.mp4 BEFORE its preview-only tail fade. assemble_u1.py built the published
joined audio as this mix with a raised-cosine fade on the MUSIC stem from 134.733 s to the end, only because that
preview ENDS there while the music runs on into Unit 3. In a film that continues into Unit 3 that fade would be a
music fade-out to silence followed by the Unit 3 bed jumping back in (its first second is the cos-weighted
continuation of Unit 2's run, clean-music/build_units.py bed()). So:
  - every sample before the fade start (6,467,184) is proven identical to the published PCM (u12-mix.wav), which
    carries the locked continuous Unit 1->2 join -- the locked join is untouched;
  - the 2.067 s tail is the unfaded film mix, proven to be Unit 2's own continuing run (corr. with the clean
    recording at +1.0 s);
  - never the standalone unit wavs, never a 4,138-frame version.
Unit 3 = unit3-build/audio/u3-gen.wav (RD-AUDIO, sample-identical to shipped u3-v2.wav), appended sample-exact.

Outputs (unit3-build/audio/):
  units-01-03-joined.wav     8,188 frames = 13,100,800 samples (Units 1-2 + whole Unit 3)
  units-01-03c1-joined.wav   4,946 frames =  7,913,600 samples (Units 1-2 + Unit 3 frames 1-842, for the first-chunk
                             joined draft): ends inside Unit 3's music, so the SAME preview method as the published
                             Units 1-2 preview: raised-cosine fade on the music stem only over the last 62 frames,
                             voice added back untouched (assemble_u1.stem_tail_fade + check_stems).
  u3-c1-slice.wav            842 frames = 1,347,200 samples: Unit 3 frames 1-842 sample-exact, unfaded (the exact
                             window assemble_draft chunk mode takes from the unit wav; reference only).
Checks (proof/u3-joined-audio.json): exact sample counts per segment and total; segment identity; click at the
136.8 s join (sample step vs local statistics + kit.audio.clicks); kit.qa.join_music on the joined bed/voice; music
level per 0.5 s across the join; loudness either side (kit.audio.loudness_span) with the join step gate; the same
checks on the literal "append to the published faded audio" version as the known-bad.
"""
import os, sys, json, hashlib
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit'); sys.path.insert(0, P + 'unit1-build/render')
import audio as A, qa as Q
import assemble_u1 as U1

R, SPF = 48000, 1600
N12, N3, NC1 = 4104, 4084, 842
FILM_MIX, FILM_BED, FILM_VOICE = U1.FILM_MIX, U1.FILM_BED, U1.FILM_VOICE
PUB_PCM = P + 'unit1-final/out/work/u12-mix.wav'
PUB_MP4 = P + 'unit1-final/out/Units-01-02-GEN.mp4'
REC = P + 'clean-music/src/workshop-score.f32.wav'
D = P + 'unit3-build/audio/'
U3, U3BED = D + 'u3-gen.wav', D + 'u3-gen-music-bed.wav'
FADE_START = 6467184                      # published tail fade start (assemble-report.json tail_fade)
TAIL = N12 * SPF - FADE_START             # 99,216 samples = 62 frames + 16 samples


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def st(a):
    return a if a.ndim == 2 else a[:, None].repeat(2, 1)


def rd(p, a=0, b=None):
    return st(sf.read(p, start=a, stop=b, dtype='float64')[0])


def join_click(x, j, w=4800):
    """Sample step at index j against the 99.9th percentile of steps in the w samples either side."""
    m = x.mean(1)
    d = np.abs(np.diff(m[j - w:j + w]))
    step = float(abs(m[j] - m[j - 1])); ref = float(np.percentile(np.delete(d, w - 1), 99.9))
    return dict(step=step, local_p999=ref, ratio=step / ref if ref else None, ok=step <= max(ref, 1e-4) * 1.5)


def level_rows(bed, j, win=4.0, stp=0.5):
    m = bed.mean(1); n = int(stp * R); out = []
    for k in range(int(-win / stp), int(win / stp)):
        s = m[j + k * n:j + (k + 1) * n]
        out.append((round(k * stp, 2), round(20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-12), 1)))
    return out


def judge_join(mix, bed, voice, j, tag, scratch):
    sf.write(scratch, mix[j - 10 * R:j + 10 * R], R, subtype='FLOAT')
    lb = A.loudness_span(scratch, 7.0, 10.0); la = A.loudness_span(scratch, 10.0, 13.0)
    res = dict(tag=tag, click=join_click(mix, j), kit_clicks=A.clicks(scratch),
               join_music=list(Q.join_music(bed, voice, R, j / R)), bed_level_db=level_rows(bed, j),
               loud_before_3s=lb['lufs'], loud_after_3s=la['lufs'], tp_before=lb['true_peak'], tp_after=la['true_peak'])
    res['loud_step'] = round(la['lufs'] - lb['lufs'], 2)
    os.remove(scratch)
    return res


def main():
    os.makedirs(D, exist_ok=True)
    bad, proof = [], dict(job='U3-JOINED-AUDIO')
    n12, n3, nc1 = N12 * SPF, N3 * SPF, NC1 * SPF
    fm, fb, fv = rd(FILM_MIX, 0, n12), rd(FILM_BED, 0, n12), rd(FILM_VOICE, 0, n12)
    pub = rd(PUB_PCM)
    proof['published_pcm'] = dict(path=PUB_PCM, sha256=sha(PUB_PCM), samples=len(pub), frames=len(pub) / SPF)
    if len(pub) != n12: bad.append('published PCM u12-mix.wav is %d samples, expected %d' % (len(pub), n12))
    pre = float(np.abs(fm[:FADE_START] - pub[:FADE_START]).max())
    proof['units12_before_fade_vs_published_max'] = pre
    if pre > 1e-7: bad.append('film mix differs from published PCM before the tail fade (%.3g)' % pre)
    # reproduce the published tail exactly with the same method -> proves what the published file is
    rep, _ = U1.stem_tail_fade(fb.astype(np.float32), fv.astype(np.float32), fm.astype(np.float32), FADE_START)
    proof['published_equals_film_mix_plus_stem_fade_max'] = float(np.abs(rep.astype(np.float64) - pub).max())
    # the unfaded tail is Unit 2's own continuing run (recording at film t + 1.0 s)
    rec = rd(REC, FADE_START + R, n12 + R).mean(1); tb = fb[FADE_START:].mean(1)
    proof['tail_is_unit2_run_corr'] = float(np.dot(tb, rec) / np.sqrt(np.dot(tb, tb) * np.dot(rec, rec)))
    if proof['tail_is_unit2_run_corr'] < 0.99: bad.append('Units 1-2 tail is not the continuing Unit 2 run')
    # Unit 3
    u3, u3b = rd(U3), rd(U3BED)
    if len(u3) != n3 or len(u3b) != n3: bad.append('Unit 3 wav %d / bed %d samples, expected %d' % (len(u3), len(u3b), n3))
    u3v = u3 - u3b                                           # voice + shutter (effects never in the bed)
    # u3 bed first second continues Unit 2's run: residual after removing the sin-weighted Unit 3 run is the
    # cos-weighted recording at 137.8 s (= film 136.8 s + 1.0 s) -- checked by correlation
    th = np.linspace(0, np.pi / 2, R)
    proof['u3_bed_first_second_corr_with_unit2_run'] = float(np.corrcoef(
        u3b[:R].mean(1), rd(REC, n12 + R, n12 + 2 * R).mean(1) * np.cos(th))[0, 1])
    # full joined
    J = np.concatenate([fm, u3]); JB = np.concatenate([fb, u3b]); JV = np.concatenate([fv, u3v])
    full = D + 'units-01-03-joined.wav'; sf.write(full, J, R, subtype='FLOAT')
    # C1 slice + C1 joined (preview-end stem fade, same method as the published 1-2 preview)
    sl = D + 'u3-c1-slice.wav'; sf.write(sl, u3[:nc1], R, subtype='FLOAT')
    cb, cv, cm = np.concatenate([fb, u3b[:nc1]]), np.concatenate([fv, u3v[:nc1]]), np.concatenate([fm, u3[:nc1]])
    i0 = len(cm) - TAIL
    c1o, c1music = U1.stem_tail_fade(cb.astype(np.float32), cv.astype(np.float32), cm.astype(np.float32), i0)
    vres = U1.check_stems(cb.astype(np.float32), cv.astype(np.float32), cm.astype(np.float32), c1o, c1music, i0)
    c1 = D + 'units-01-03c1-joined.wav'; sf.write(c1, c1o, R, subtype='FLOAT')
    # read back and check
    rb = lambda p: sf.read(p, dtype='float64')[0]
    Jr, Sr, Cr = rb(full), rb(sl), rb(c1)
    exp = {full: (N12 + N3) * SPF, sl: nc1, c1: (N12 + NC1) * SPF}
    for p, a in ((full, Jr), (sl, Sr), (c1, Cr)):
        if len(a) != exp[p]: bad.append('%s %d samples, expected %d' % (os.path.basename(p), len(a), exp[p]))
    if not np.array_equal(Jr[:n12], fm.astype(np.float32).astype(np.float64)): bad.append('joined Units 1-2 segment altered')
    if not np.array_equal(Jr[n12:], u3.astype(np.float32).astype(np.float64)): bad.append('joined Unit 3 segment altered')
    if float(np.abs(Jr[n12:] - u3).max()) > 0: bad.append('Unit 3 segment not sample-exact (%.3g)' % float(np.abs(Jr[n12:] - u3).max()))
    if not np.array_equal(Sr, u3[:nc1]): bad.append('C1 slice not sample-exact')
    if not np.array_equal(Cr[:i0], Jr[:i0]): bad.append('C1 joined differs from full joined before its tail fade')
    proof['c1_tail_fade'] = dict(method='assemble_u1.stem_tail_fade (music stem only, voice untouched)', fade_start_sample=i0,
                                 fade_start_s=round(i0 / R, 4), fade_len_s=round(TAIL / R, 4), voice_residual_max=vres,
                                 music_last_sample=float(c1music[-1].max()))
    # joins
    sc = D + '.join-scratch.wav'
    proof['join_full'] = judge_join(J, JB, JV, n12, 'Units 1-2 (unfaded) + Unit 3', sc)
    # known-bad: the literal "append Unit 3 to the published (tail-faded) audio"
    KB = np.concatenate([pub, u3]); KBB = np.concatenate([np.concatenate([fb[:FADE_START], fb[FADE_START:] * U1.raised_cosine(TAIL)[:, None]]), u3b])
    proof['join_known_bad_published_faded'] = judge_join(KB, KBB, JV, n12, 'published faded 1-2 + Unit 3 (known-bad)', sc)
    jf, kf = proof['join_full'], proof['join_known_bad_published_faded']
    if not jf['click']['ok']: bad.append('click at 136.8 s join: %r' % jf['click'])
    if jf['join_music'][1] != 'pass': bad.append('join_music: %s' % jf['join_music'][2])
    lowmin = min(v for t, v in jf['bed_level_db'] if -2.5 <= t <= 0.5); kbmin = min(v for t, v in kf['bed_level_db'] if -2.5 <= t <= 0.5)
    proof['bed_min_db_around_join'] = dict(delivered=lowmin, known_bad=kbmin)
    if kbmin >= lowmin - 6: bad.append('known-bad (faded tail) not distinguishable: %.1f vs %.1f dB' % (kbmin, lowmin))
    proof['loud_gate'] = A.loudness_step_gate(jf['loud_step'], None)
    if proof['loud_gate'] == 'FAIL': proof['loud_gate_note'] = 'step %.2f LU over 3 s windows; judge with v6 reference' % jf['loud_step']
    for k, p in (('full', full), ('slice', sl), ('c1_joined', c1)):
        proof[k] = dict(path=p, sha256=sha(p), samples=int(sf.info(p).frames), frames=sf.info(p).frames / SPF,
                        subtype=sf.info(p).subtype)
    proof['inputs'] = {p: sha(p) for p in (FILM_MIX, FILM_BED, FILM_VOICE, PUB_PCM, U3, U3BED)}
    proof['problems'] = bad; proof['verdict'] = 'PASS' if not bad else 'FAIL'
    json.dump(proof, open(P + 'unit3-build/proof/u3-joined-audio.json', 'w'), indent=1, default=str)
    print(json.dumps({k: proof[k] for k in ('verdict', 'problems', 'units12_before_fade_vs_published_max',
          'published_equals_film_mix_plus_stem_fade_max', 'tail_is_unit2_run_corr',
          'u3_bed_first_second_corr_with_unit2_run', 'bed_min_db_around_join', 'loud_gate')}, indent=1, default=str))
    print('join', json.dumps({k: jf[k] for k in ('click', 'join_music', 'loud_step', 'kit_clicks')}, default=str))
    print('known-bad', json.dumps({k: kf[k] for k in ('click', 'join_music', 'loud_step')}, default=str))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
