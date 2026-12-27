"""U4-COMPARE-GATE-AUDIO (Dec 26, 2026): Unit 4 GEN unit audio + joined Units 1-3 + Unit 4 C1 audio.
Port of unit3-build/build_u3_audio.py (RD-AUDIO) + unit3-build/build_joined_audio_u3.py (U3-JOINED-AUDIO).

Run (from PROJ, heavy step):
  render-slot/cpulock --job U4-COMPARE-GATE-AUDIO -- nice -n 15 ~/workspace/tools/audioenv/bin/python3 \
      unit4-build/build_u4_audio.py [--retime EDITS.json --label NAME]

Sources (each read, never typed from notes):
  voice   = the reviewed Unit 4 v2 voice (Hadi's all-yes rollout Dec 23 16:30, items 22/23): whole takes
            unit1-final/work/snd/04/B036..B048.wav at the v2 frames in unit4-ravi-v2/work/audio/u4-v2.json;
            B047 split in its own silence at take frame 45 (u4-v2.json 'split'), +28 f -- the two halves are
            written sample-exact to unit4-build/audio/takes/ (B047.wav, B047.1.wav; Unit 3's B035.1 pattern).
            Proof: voice stem == shipped unit4-ravi-v2/work/audio/u4-v2-voice.wav (24-bit, <= 2 LSB).
  music   = ONE continuous run of the clean recording clean-music/src/workshop-score.f32.wav from sample
            8,574,735 (178.640 s) = Unit 3's run end (plan.json units.3 p_sample 2,040,335 + 4084 x 1600), so
            the Unit 3 -> 4 join is seamless (clean-music/PLAN.md P2). bed = rec[p + n] x env[n], env =
            clean-music/units/u4-envelope.npy (volume only). 1962 f: the bed IS clean-music/units/u4-clean-bed.wav,
            proven equal to the formula (<= 1 LSB24). NOTE: the 118.59 s offset in the memory topic is the OLD Cut 16
            score's offset inside workshop-score.mp3 (FOUND.md); the clean re-cut (PLAN.md P2) replaced it.
  shutter = clean-music/units/shutter-x0346.wav (gain 0.346 baked) as its OWN effect, never in the bed, at
            sample (F - 1) x 1600 + 3243 with F = first full-scale frame of 'Flash' in the accepted v3 dump
            (f696 -> 1,115,243; the same relation as Unit 3: v6 Flash f2965 -> spec 4,745,643), equal to the
            shipped reviewed effects track u4-v2-effects.wav.
Retime by data (coordinator Dec 26 14:05: build + compare stay on 1962; the B036->B037 trim is a POST-compare
  retime [[P,-9]], P in the still stretch f97-133 chosen by U4-GEN-INPUTS-2): --retime FILE with
  {"edits": [[after_frame, delta], ...]} or a sound.json whose mix.pauses holds them, on the 1962 basis, same grammar as kit/retime_scene.py /
  clean-music/build_units.py order_from_pauses ((P,-n) drops P+1..P+n, (P,+d) holds P). Takes move by
  timing.remap_fn (the same list kit.audio.build_unit_audio applies); the music stays the same continuous run
  from the same in-point, only cut at the new length, with the volume envelope re-timed by the frame order so
  the duck stays under the moved voice. Every dropped frame must be silent in the voice and free of the
  shutter, else REFUSED by name (a trim never cuts a word).
Outputs (unit4-build/audio/): u4-gen[-LABEL].wav (+ -music-bed.wav, .json), proof/u4-audio[-LABEL].json;
  also units-01-03-u4c1[-LABEL]-joined.wav (C1 = new frames showing build f1-680; 1962 basis 8,868 f,
  retimed [[119,-9],[1290,-3]] 8,859 f: Units 1-3 joined unfaded + Unit 4 f1-680,
  preview-end music-stem fade over the last 62 f + 16 samples, assemble_u1.stem_tail_fade, voice untouched --
  the U3 C1 joined method) and units-01-04[-LABEL]-joined.wav (8188 + unit frames, unfaded, for later chunks).
Known-bads (each must be caught): one sample short, bed +4 LSB edit, music cut (bed spliced 1 frame),
  shutter mixed into the bed, take moved 1 frame, wrong in-point (restart instead of seamless).
"""
import argparse, hashlib, json, os, sys
import numpy as np, soundfile as sf

P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit'); sys.path.insert(0, P + 'unit1-build/render')
import audio as A
from timing import remap_fn

R, SPF = 48000, 1600
N_U4 = 1962
V2 = P + 'unit4-ravi-v2/work/audio/'
V2LOG, V2VOICE, V2FX, V2MIX = V2 + 'u4-v2.json', V2 + 'u4-v2-voice.wav', V2 + 'u4-v2-effects.wav', V2 + 'u4-v2-mix.wav'
SND = P + 'unit1-final/work/snd/04/'
REC = P + 'clean-music/src/workshop-score.f32.wav'
PLAN = P + 'clean-music/logs/plan.json'
BED = P + 'clean-music/units/u4-clean-bed.wav'
ENV = P + 'clean-music/units/u4-envelope.npy'
ENV3 = P + 'clean-music/units/u3-envelope.npy'
SHUT = P + 'clean-music/units/shutter-x0346.wav'
DUMP = P + 'unit4-build/dump/v3'
OUTD = P + 'unit4-build/audio/'
LSB = 2.0 ** -23


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def st(a):
    return a if a.ndim == 2 else a[:, None].repeat(2, 1)


def rd(p, a=0, b=None):
    # float32 (exact for PCM_24 and FLOAT files): the VM shares memory with Blender sessions
    return st(sf.read(p, start=a, stop=b, dtype='float32')[0])


def order_from_pauses(n_orig, pauses):     # identical to kit/retime_scene.py and clean-music/build_units.py
    hold, drop, cur = {}, set(), {}
    for p, d in sorted(pauses):
        if d > 0:
            hold[p] = hold.get(p, 0) + d
        else:
            s = cur.get(p, p)
            for f in range(s + 1, s + 1 - d):
                drop.add(f)
            cur[p] = s - d
    o = []
    for f in range(1, n_orig + 1):
        if f in drop:
            continue
        o.append(f); o += [f] * hold.get(f, 0)
    return np.array(o), drop


def flash_frame():
    """First full-scale frame of 'Flash' in the accepted v3 dump."""
    h = json.load(open(DUMP + '.json'))
    NF, NO = h['n_frames'], len(h['keys'])
    i = h['keys'].index('Flash')
    mw = np.memmap(DUMP + '.mw.f32', '<f4', mode='r').reshape(NF, NO, 3, 4)
    pr = np.memmap(DUMP + '.pres.u8', 'u1', mode='r').reshape(NF, NO)
    sc = np.linalg.norm(np.asarray(mw[:, i, :, :3], dtype=np.float64), axis=1).max(1)
    full = np.nonzero((sc > 0.999) & (np.asarray(pr[:, i]) == 1))[0]
    if not full.size:
        raise SystemExit('REFUSED: Flash never full-scale in %s' % DUMP)
    return h['frames'][0] + int(full[0])


def takes_v2():
    """Whole takes at the v2 frames; B047 split in its silence (u4-v2.json 'split')."""
    log = json.load(open(V2LOG))
    if log.get('frames') != N_U4:
        raise SystemExit('REFUSED: u4-v2.json frames %r != %d' % (log.get('frames'), N_U4))
    if not log.get('split', '').startswith('B047 at take frame 45') or '+28 f' not in log['split']:
        raise SystemExit('REFUSED: u4-v2.json split %r is not the reviewed B047 split' % log.get('split'))
    os.makedirs(OUTD + 'takes', exist_ok=True)
    out, info = [], {}
    for t in log['takes']:
        path = SND + t['id'] + '.wav'
        f = int(t['v2_frame'])
        if t['id'] != 'B047':
            out.append((path, f)); continue
        x, r = sf.read(path, dtype='float64'); assert r == R
        mono = x if x.ndim == 1 else x.mean(1)
        sil = float(np.abs(mono[36 * SPF:55 * SPF]).max())   # samples 57,600-88,000 (frames 36-54 counted from 0) around the 72,000 split
        info['B047_silence_36_54_peak_dbfs'] = round(20 * np.log10(sil + 1e-12), 1)
        if sil > 10 ** (-50 / 20):
            raise SystemExit('REFUSED: B047 split region not silent (peak %.4f)' % sil)
        a, b = OUTD + 'takes/B047.wav', OUTD + 'takes/B047.1.wav'
        sub = sf.info(path).subtype
        sf.write(a, x[:45 * SPF], R, subtype=sub); sf.write(b, x[45 * SPF:], R, subtype=sub)
        ra, rb = sf.read(a, dtype='float64')[0], sf.read(b, dtype='float64')[0]
        if not (np.array_equal(np.concatenate([ra, rb]), x)):
            raise SystemExit('REFUSED: B047 halves do not rebuild the take sample-exact')
        out += [(a, f), (b, f + 45 + 28)]
        info['B047_split'] = dict(src=path, src_sha256=sha(path), at_sample=45 * SPF, frames=[f, f + 45 + 28])
    return out, info


def formula_bed(p, env):
    rec = sf.read(REC, start=p, stop=p + len(env), dtype='float64')[0]
    rec = st(rec)
    if len(rec) != len(env):
        raise SystemExit('REFUSED: recording ends before the unit (run past end)')
    return (rec * env[:, None]).astype(np.float32)


def judge(mix, bed, ref_bed, voice_ref, shut, shut_off, frames, shipped_mix=None):
    bad = []
    n = frames * SPF
    if len(mix) != n: bad.append('mix length %d != %d' % (len(mix), n))
    if len(bed) != n: bad.append('bed length %d != %d' % (len(bed), n))
    m = min(len(bed), len(ref_bed))
    e = float(np.abs(bed[:m] - ref_bed[:m]).max()) if m else float('inf')
    if len(bed) != len(ref_bed) or not e <= 1.01 * LSB:
        bad.append('bed != continuous run rec[p+n] x env[n] (max %.2f LSB24): music cut, restart or edit' % (e / LSB))
    a, b = shut_off, shut_off + len(shut)
    if b <= m and float(np.abs(bed[a:b] - ref_bed[a:b]).max()) > 1.01 * LSB:
        bad.append('bed differs inside the shutter span (effect in music)')
    if len(mix) == n and len(bed) == n:
        fx = np.zeros_like(mix); fx[a:min(b, n)] = shut[:min(b, n) - a]
        v = mix - bed - fx
        ve = float(np.abs(v - voice_ref[:n]).max()) if len(voice_ref) >= n else float('inf')
        if not ve <= 3 * LSB:
            bad.append('voice stem != reviewed voice (max %.2f LSB24): a take moved, cut or missing' % (ve / LSB))
        if shipped_mix is not None:
            se = float(np.abs(mix - shipped_mix[:n]).max()) if len(shipped_mix) == n else float('inf')
            if not se <= 4 * LSB:
                bad.append('mix != shipped u4-v2-mix.wav (max %.2f LSB24)' % (se / LSB))
    return bad


def join_click(x, j, w=4800):
    m = x.mean(1); d = np.abs(np.diff(m[j - w:j + w]))
    step = float(abs(m[j] - m[j - 1])); ref = float(np.percentile(np.delete(d, w - 1), 99.9))
    return dict(step=step, local_p999=ref, ok=step <= max(ref, 1e-4) * 1.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--retime', help='JSON {"edits": [[after_frame, delta], ...]} on the 1962 basis')
    ap.add_argument('--label', default=None)
    a = ap.parse_args()
    edits = []
    if a.retime:
        spec = json.load(open(a.retime))
        # either {"edits": [...]} or a spec sound.json whose mix.pauses carries the post-compare retime
        if isinstance(spec, dict) and 'edits' in spec:
            edits = spec['edits']
        elif isinstance(spec, dict) and isinstance(spec.get('mix'), dict) and 'pauses' in spec['mix']:
            edits = spec['mix']['pauses']
        else:
            edits = None
        if not (isinstance(edits, list) and edits and all(
                isinstance(e, list) and len(e) == 2 and all(isinstance(v, int) and not isinstance(v, bool) for v in e)
                and 1 <= e[0] < N_U4 and e[1] != 0 for e in edits)):
            raise SystemExit('REFUSED: --retime edits %r are not [[after_frame, nonzero int delta], ...]' % (edits,))
        if not a.label or not all(c.isalnum() or c == '-' for c in a.label):
            raise SystemExit('REFUSED: --retime needs --label (letters, digits, dashes)')
    tag = ('-' + a.label) if a.retime else ''
    os.makedirs(OUTD, exist_ok=True); os.makedirs(P + 'unit4-build/proof', exist_ok=True)
    bad, proof = [], dict(job='U4-COMPARE-GATE-AUDIO', retime_edits=edits)
    order, drop = order_from_pauses(N_U4, edits)
    frames = len(order); W = remap_fn(edits)
    proof['frames'] = frames; proof['frame_delta_vs_1962'] = frames - N_U4
    # in-point: seamless continuation of Unit 3's run
    plan = json.load(open(PLAN))['units']
    p3, n3 = plan['3']['p_sample'], plan['3']['frames']
    p = plan['4']['p_sample']
    proof['in_point'] = dict(p_sample=p, p_s=round(p / R, 4), unit3_run_end=p3 + n3 * SPF, seamless=p == p3 + n3 * SPF)
    if p != p3 + n3 * SPF: bad.append('Unit 4 in-point %d != Unit 3 run end %d (not seamless)' % (p, p3 + n3 * SPF))
    env0 = np.load(ENV)
    if len(env0) != N_U4 * SPF: bad.append('u4-envelope.npy %d samples != %d' % (len(env0), N_U4 * SPF))
    idx = ((order[:, None] - 1) * SPF + np.arange(SPF)[None, :]).ravel()
    env = env0[idx]
    ref_bed = formula_bed(p, env)
    # voice reference: the reviewed shipped voice, re-timed by the same frame order
    v0 = rd(V2VOICE)
    voice_ref = v0[idx]
    # shutter
    F = flash_frame(); shut = rd(SHUT)
    off0 = (F - 1) * SPF + 3243
    fx0 = rd(V2FX); nzf = np.nonzero(np.abs(fx0).max(1))[0]
    proof['shutter'] = dict(flash_full_frame_v3=F, offset_1962=off0, shipped_effects_first_sample=int(nzf[0]),
                            shipped_effects_match=bool(int(nzf[0]) == off0 and
                                                       float(np.abs(fx0[off0:off0 + len(shut)] - shut).max()) <= LSB))
    if not proof['shutter']['shipped_effects_match']: bad.append('shutter offset/sound != shipped effects track')
    # dropped frames must be silent and shutter-free
    if drop:
        dl = sorted(drop)
        dsamp = np.concatenate([np.arange((f - 1) * SPF, f * SPF) for f in dl])
        vpk = float(np.abs(v0[dsamp]).max())
        spans, a0 = [], dl[0]
        for x, y in zip(dl, dl[1:] + [None]):
            if y != x + 1:
                spans.append([(a0 - 1) * SPF, x * SPF]); a0 = y
        proof['dropped_frames'] = dict(frames=dl, voice_cut_sample_spans=spans, voice_cut_samples=int(len(dsamp)),
                                       voice_peak_dbfs=round(20 * np.log10(vpk + 1e-12), 1))
        if vpk > 10 ** (-60 / 20):
            raise SystemExit('REFUSED: retime drops frames %s where the voice is not silent (peak %.5f)' % (dl, vpk))
        if np.any((dsamp >= off0) & (dsamp < off0 + len(shut))):     # per sample (spans may straddle the shutter)
            raise SystemExit('REFUSED: retime drops frames inside the shutter sound')
    shut_off = (W(F) - 1) * SPF + 3243
    takes, tinfo = takes_v2(); proof['takes_info'] = tinfo
    # score for the kit: the PLAN bed for 1962, a rebuilt formula bed (same run, re-timed volume) for a retime
    if edits:
        score = OUTD + 'u4-bed-src%s.wav' % tag
        sf.write(score, ref_bed, R, subtype='PCM_24')
    else:
        score = BED
        cb = rd(BED); e = float(np.abs(cb - ref_bed).max()) if len(cb) == len(ref_bed) else float('inf')
        proof['clean_bed_vs_formula_lsb24'] = round(e / LSB, 3)
        if not e <= 1.01 * LSB: bad.append('clean-music u4-clean-bed.wav != formula (%.2f LSB)' % (e / LSB))
    out = OUTD + 'u4-gen%s.wav' % tag
    log = A.build_unit_audio(score, takes, frames, out, pauses=[tuple(x) for x in edits], score_offset=0,
                             gain=1.0, effects=[(SHUT, shut_off)], end_fade='inclusive')
    if log['end_fade']:
        bad.append('kit applied an end fade (score longer than unit): bed not exactly unit length')
    mix, bed = rd(out), rd(out.replace('.wav', '-music-bed.wav'))
    shipped = rd(V2MIX) if not edits else None
    bad += judge(mix, bed, ref_bed, voice_ref, shut, shut_off, frames, shipped)
    # seamless 3 -> 4 join: Unit 3 bed tail + this bed head, sample step vs local statistics; envelope step
    u3b = rd(P + 'unit3-build/audio/u3-gen-music-bed.wav')
    jc = join_click(np.concatenate([u3b[-R:], bed[:R]]), R)
    e3 = np.load(ENV3)
    proof['join_3_4'] = dict(click=jc, env_step_db=round(20 * np.log10(env[0] / e3[-1]), 3),
                             recording_contiguous=p == p3 + n3 * SPF)
    if not jc['ok']: bad.append('click at the Unit 3 -> 4 join: %r' % jc)
    # known-bads
    kb = {}
    def expect(name, args):
        kb[name] = 'caught' if judge(*args) else 'MISSED'
    base = (mix, bed, ref_bed, voice_ref, shut, shut_off, frames, shipped)
    expect('one sample short', (mix[:-1], bed[:-1]) + base[2:])
    b1 = bed.copy(); b1[123456, 0] += 4 * LSB
    expect('bed +4 LSB edit', (mix, b1) + base[2:])
    b2 = bed.copy(); h = len(b2) // 2; b2[h:] = np.concatenate([b2[h + SPF:], b2[-SPF:]])
    expect('music cut (bed spliced 1 frame)', (mix, b2) + base[2:])
    b3 = bed.copy(); b3[shut_off:shut_off + len(shut)] += shut[:len(b3) - shut_off]
    expect('shutter mixed into bed', (mix, b3) + base[2:])
    tk = rd(takes[3][0]).mean(1); s0 = (W(takes[3][1]) - 1) * SPF
    m3 = mix.copy(); m3[s0:s0 + len(tk)] -= tk[:, None]; m3[s0 + SPF:s0 + SPF + len(tk)] += tk[:len(m3) - s0 - SPF, None]
    expect('take %s moved 1 frame' % os.path.basename(takes[3][0]), (m3,) + base[1:])
    wrong = formula_bed(p - 48000, env)
    expect('wrong in-point (1 s earlier run)', (mix, wrong) + base[2:])
    if any(v != 'caught' for v in kb.values()): bad.append('known-bad missed: %r' % kb)
    proof.update(out=out, out_sha256=sha(out), bed=out.replace('.wav', '-music-bed.wav'),
                 bed_sha256=sha(out.replace('.wav', '-music-bed.wav')), score=score, score_sha256=sha(score),
                 samples=len(mix), takes=log['takes'], known_bads=kb,
                 inputs={x: sha(x) for x in (V2LOG, V2VOICE, V2FX, V2MIX, REC, PLAN, BED, ENV, SHUT, P + 'kit/audio.py')})
    try:
        proof['loudness'] = A.loudness(out)
    except Exception as e:
        proof['loudness'] = 'error: %s' % e
    # joined Units 1-3 + Unit 4 (C1 end = last new frame showing build frame <= 680)
    proof['joined'] = joined(mix, bed, shut, shut_off, bad, int((order <= 680).sum()), frames, tag)
    proof['problems'] = bad; proof['verdict'] = 'PASS' if not bad else 'FAIL'
    json.dump(proof, open(P + 'unit4-build/proof/u4-audio%s.json' % tag, 'w'), indent=1, default=str)
    print(json.dumps({k: proof.get(k) for k in ('verdict', 'problems', 'frames', 'frame_delta_vs_1962', 'samples',
                                                 'in_point', 'clean_bed_vs_formula_lsb24', 'shutter', 'join_3_4',
                                                 'known_bads', 'loudness', 'out_sha256')}, indent=1, default=str))
    if proof.get('joined'):
        print('joined', json.dumps(proof['joined'], indent=1, default=str))
    return 0 if not bad else 1


def joined(mix, bed, shut, shut_off, bad, NC1=680, N4=N_U4, tag=''):
    """Units 1-3 joined (unfaded, U3-JOINED-AUDIO) + Unit 4: full, and C1 preview with the U3 C1 tail method.
    Streams: only the tail window is held as stems (memory); the stem fade math is assemble_u1's, run on the
    window with its own i0 (identical arithmetic per sample)."""
    import assemble_u1 as U1
    N123, n12 = 8188, 4104 * SPF
    TAIL = 4104 * SPF - 6467184                     # 62 f + 16 samples, the U3 C1 joined preview tail
    JP = P + 'unit3-build/audio/units-01-03-joined.wav'
    U3, U3B = P + 'unit3-build/audio/u3-gen.wav', P + 'unit3-build/audio/u3-gen-music-bed.wav'
    res = {}
    if sf.info(JP).frames != N123 * SPF: bad.append('units-01-03-joined.wav %d samples != %d' % (sf.info(JP).frames, N123 * SPF))
    # identity of the Units 1-3 joined source, blockwise (Units 1-2 = film mix, Unit 3 = u3-gen.wav)
    B = 960000; okA = okB = True
    for a in range(0, n12, B):
        b = min(a + B, n12)
        okA &= np.array_equal(rd(JP, a, b), rd(U1.FILM_MIX, a, b))
    for a in range(0, sf.info(U3).frames, B):
        b = min(a + B, sf.info(U3).frames)
        okB &= np.array_equal(rd(JP, n12 + a, n12 + b), rd(U3, a, b))
    if not okA: bad.append('joined 1-3: Units 1-2 segment != film mix')
    if not okB: bad.append('joined 1-3: Unit 3 segment != u3-gen.wav')
    res['joined_1_3_segments_identical'] = dict(units_1_2_vs_film_mix=bool(okA), unit3_vs_u3_gen=bool(okB))
    u4v = mix - bed
    fp, cp = OUTD + 'units-01-04%s-joined.wav' % tag, OUTD + 'units-01-03-u4c1%s-joined.wav' % tag
    nc1 = NC1 * SPF
    # C1 tail window: the last TAIL samples are inside Unit 4 (TAIL < nc1), stems = U4 bed / U4 voice
    i0 = (N123 * SPF + nc1) - TAIL
    w0 = nc1 - TAIL - SPF                           # window start inside Unit 4 (one frame of untouched lead-in)
    wb, wv, wm = bed[w0:nc1].copy(), u4v[w0:nc1].copy(), mix[w0:nc1].copy()
    wo, wmus = U1.stem_tail_fade(wb, wv, wm, SPF)
    vres = U1.check_stems(wb, wv, wm, wo, wmus, SPF)
    with sf.SoundFile(fp, 'w', R, 2, 'FLOAT') as F_, sf.SoundFile(cp, 'w', R, 2, 'FLOAT') as C_:
        for a in range(0, N123 * SPF, B):
            blk = rd(JP, a, min(a + B, N123 * SPF)); F_.write(blk); C_.write(blk)
        F_.write(mix); C_.write(mix[:w0]); C_.write(wo)
    want = {fp: (N123 + N4) * SPF, cp: (N123 + NC1) * SPF}
    for pth, n in want.items():
        if sf.info(pth).frames != n: bad.append('%s %d samples != %d' % (os.path.basename(pth), sf.info(pth).frames, n))
    same4 = np.array_equal(rd(fp, N123 * SPF), mix)
    if not same4: bad.append('joined 1-4: Unit 4 segment altered')
    pre = True
    for a in range(0, i0, B):
        b = min(a + B, i0); pre &= np.array_equal(rd(cp, a, b), rd(fp, a, b))
    if not pre: bad.append('C1 joined differs from full joined before its tail fade')
    tail = rd(cp, i0)
    music_end = float(np.abs(wmus[-1]).max())
    jw = rd(fp, N123 * SPF - R, N123 * SPF + R)
    jc = join_click(jw, R)
    if not jc['ok']: bad.append('click at the joined 3->4 join: %r' % jc)
    for k, pth in (('full_1_4', fp), ('c1_joined', cp)):
        i = sf.info(pth); res[k] = dict(path=pth, sha256=sha(pth), samples=int(i.frames), frames=i.frames / SPF, subtype=i.subtype)
    res['c1_tail_fade'] = dict(method='assemble_u1.stem_tail_fade on the tail window (music stem only, voice untouched)',
                               fade_start_sample=int(i0), fade_len_samples=int(TAIL), voice_residual_max=vres,
                               music_last_sample_abs=music_end, tail_len=len(tail))
    res['unit4_segment_identical'] = bool(same4); res['c1_equals_full_before_fade'] = bool(pre)
    res['join_3_4_click'] = jc
    res['inputs'] = {x: sha(x) for x in (JP, U3, U3B, U1.FILM_MIX)}
    return res


if __name__ == '__main__':
    sys.exit(main())
