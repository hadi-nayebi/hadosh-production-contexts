#!/usr/bin/env python3
"""U1-RENDER-PREP part C: assemble Unit 1 (GEN full render) and joined Units 1-2.

Run with the audio env (numpy + soundfile + PIL):
  ~/workspace/tools/audioenv/bin/python3 unit1-build/render/assemble_u1.py            # final: all 1356 frames
  ~/workspace/tools/audioenv/bin/python3 unit1-build/render/assemble_u1.py --last 7 --u2-frames 60 --out /tmp/u1asm-test
                                                                                      # partial proof

Steps (all through the kit, nothing hand-rolled):
 1. Frames: unit1-final/render-gen/f_0001..f_NNNN.png must ALL be complete renders: > 1 kB (the renderer's
    placeholders are 0 bytes), PIL verify() + full decode, 1280x720 RGB. Any bad frame -> stop, list them all.
 2. Unit 1 audio: kit/audio.build_unit_audio from the Unit 1 sources (same call as unit1-fix2/u1_audio_kit.py,
    U1-AUDIO-KIT reviewed right) and proved sample-identical to the shipped mix unit1-final/work/u1-final-mix.wav.
 3. Unit 1 movie: kit/encode.args (libx264 CRF 15, RGB->YUV with the BT.709 matrix, tagged BT.709, AAC 256k).
    PNG RGB -> YUV happens once; no YUV->RGB->YUV round trip.
 4. Joined Units 1-2: kit/encode.join on video-only parts. Unit 2 = the Cut 16 picture
    (cut16-build/out/Unit-02-FINAL-video.mp4, latest published, untagged BT.601) -> join() converts it once to
    tagged BT.709 (kit/encode.normalize). Before the concat copy, every part's codec/size/fps/pix_fmt/timebase/
    profile is asserted identical (join() itself only checks colour tags). Joined audio = the Cut 16 film mix
    (cut16-build/work/film-mix.wav) for 0..(N1+N2)/30 s: it carries the published continuous Unit 1->2 music
    join (Unit 2 score enters at 42.0 s with a 1 s crossfade); its first 42.0 s are proved equal to the kit
    Unit 1 mix, so Unit 1 sounds the same standalone and joined. The ~2.07 s of Unit 3 score at the end
    (from 134.733 s) is faded on the MUSIC STEM only (film-bed.wav, raised cosine to 0); the voice stem
    (film-voice.wav) is added back untouched (U1-FADE-STEM). Partial mode applies the same-length fade at its end
    and also checks the real full-length tail in memory.
 5. Verify: frame counts, durations (video/audio within 1 frame), BT.709 tags, nothing in the inputs changed.
 6. Loudness gate (EBU R128): per-unit integrated/TP/LRA, short-term either side of the join; join step > 1 LU
    FAILs unless the shipped Cut 16 already has it (FLAG). Report in assemble-report.json['loudness'].
Never writes FINAL/FIX1, never runs Blender, never takes the render lock.
"""
import argparse, hashlib, json, os, subprocess, sys, time

P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit')
import numpy as np, soundfile as sf
from PIL import Image
import audio as A
import encode as E

FPS, W, H, N1_FULL = 30, 1280, 720, 1356
FRAMES = P + 'unit1-final/render-gen/f_%04d.png'
U2_PIC = P + 'cut16-build/out/Unit-02-FINAL-video.mp4'
FILM_MIX = P + 'cut16-build/work/film-mix.wav'
FILM_BED = P + 'cut16-build/work/film-bed.wav'      # music stem of the Cut 16 film mix
FILM_VOICE = P + 'cut16-build/work/film-voice.wav'  # voice stem (mix == bed + voice within 6e-8)
SHIPPED = P + 'unit1-final/work/u1-final-mix.wav'
SRC = P + 'work/u1src/u1audio/'
LOG = P + 'unit1-final/logs/audio_final.json'
SR = 48000
# Cut 16 film mix: Unit 3's score enters at 134.733 s (REV-KIT-ENCODE2, measured); the joined Units 1-2 preview
# ends at 136.8 s, so its last ~2.07 s carry Unit 3 music. Volume-only fade of the MUSIC STEM over exactly that tail
# (music rule: never cut/loop/stretch inside a unit; only volume may change); voice untouched (U1-FADE-STEM).
U3_MUSIC_S = 134.733


def raised_cosine(n):
    """n gains from just below 1 down to exactly 0 at the last sample (volume only)."""
    return 0.5 * (1 + np.cos(np.pi * np.arange(1, n + 1) / n))


def stem_tail_fade(bed, voice, mix, i0):
    """U1-FADE-STEM (replaces the whole-mix tail fade REV-U1-ASSEMBLE-FINISH ruled a shortcut: it faded Unit 2's last
    voice line at 135.54-136.6 s by ~10 dB). Music rule: only the music's volume may change. So the raised-cosine
    fade is applied to the MUSIC stem (film-bed) only, from sample i0 to the end; the voice stem (film-voice) is
    added back untouched. Before i0 the output is the published film mix itself, sample for sample.
    Returns (out, music_faded)."""
    n = len(bed) - i0
    music = np.array(bed, copy=True)
    if n > 0:
        music[i0:] = (bed[i0:].astype(np.float64) * raised_cosine(n)[:, None]).astype(bed.dtype)
    out = np.array(mix, copy=True)
    out[i0:] = (music[i0:].astype(np.float64) + voice[i0:].astype(np.float64)).astype(mix.dtype)
    return out, music


def check_stems(bed, voice, mix, out, music, i0, voice_used=None):
    """Asserts for the stem fade. Each one is proven to fail on a broken case in stem_fade_selfcheck()."""
    voice_used = voice if voice_used is None else voice_used
    assert out.shape == mix.shape and music.shape == bed.shape, 'length/shape changed'
    assert np.array_equal(voice_used, voice), 'voice stem not sample-identical'
    assert np.array_equal(music[:i0], bed[:i0]), 'music changed before the fade start'
    assert np.array_equal(out[:i0], mix[:i0]), 'output differs from the film mix before the fade start'
    assert float(np.abs(music[-1]).max()) == 0.0, 'music does not reach zero at the final sample'
    # voice is present unattenuated in the faded tail: out - music == voice (float32 sum rounding only)
    vres = float(np.abs(out[i0:].astype(np.float64) - music[i0:].astype(np.float64) - voice[i0:].astype(np.float64)).max()) if len(out) > i0 else 0.0
    assert vres < 1e-6, 'voice altered in the faded tail (max %.3g)' % vres
    return vres


def stem_fade_selfcheck(bed, voice, mix, i0):
    """Run check_stems on the real stems, then prove each assert fails on a broken case."""
    out, music = stem_tail_fade(bed, voice, mix, i0)
    vres = check_stems(bed, voice, mix, out, music, i0)
    broken = {}
    def expect_fail(name, fn):
        try:
            fn(); broken[name] = 'NOT CAUGHT'
        except AssertionError as e:
            broken[name] = 'caught: %s' % str(e).split(' (')[0]
    vb = voice.copy(); vb[i0:] = (vb[i0:] * raised_cosine(len(vb) - i0)[:, None]).astype(vb.dtype)   # old shortcut: voice faded
    expect_fail('voice faded (old whole-mix shortcut)', lambda: check_stems(bed, voice, mix, out, music, i0, voice_used=vb))
    e0 = i0 - SR // 2; oe, me = stem_tail_fade(bed, voice, mix, e0)                                     # fade starts 0.5 s early
    expect_fail('fade starts 0.5 s early', lambda: check_stems(bed, voice, mix, oe, me, i0))
    mz = music.copy(); mz[-1] = bed[-1]; mz[-1] += 1e-3                                                  # music not silent at end
    expect_fail('music final sample not zero', lambda: check_stems(bed, voice, mix, out, mz, i0))
    ow = out.copy(); ow[i0 + SR:] = (music[i0 + SR:] + 0.5 * voice[i0 + SR:]).astype(ow.dtype)          # voice ducked in tail
    expect_fail('voice ducked in faded tail', lambda: check_stems(bed, voice, mix, ow, music, i0))
    assert all(v.startswith('caught') for v in broken.values()), 'a stem-fade assert does not catch its broken case: %r' % broken
    r = lambda a: float(np.sqrt(np.mean(np.square(a.astype(np.float64))))) if len(a) else 0.0
    return out, dict(method='raised-cosine fade on music stem film-bed only; voice film-voice added back untouched',
                     fade_start_sample=int(i0), fade_start_s=round(i0 / SR, 4), fade_len_s=round((len(bed) - i0) / SR, 4),
                     samples_total=len(out), music_last_sample=0.0, voice_residual_max=vres,
                     rms_music_tail_before=round(r(bed[i0:]), 6), rms_music_tail_after=round(r(music[i0:]), 6),
                     rms_voice_tail=round(r(voice[i0:]), 6), broken_cases=broken)


def framemd5(path):
    out = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '2', '-i', path, '-map', '0:v:0',
                                   '-f', 'framemd5', '-'], text=True)
    return [ln.rsplit(',', 1)[1].strip() for ln in out.splitlines() if ln and not ln.startswith('#')]


def run(c):
    print('+', ' '.join(c)[:220], flush=True)
    subprocess.run(c, check=True)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def vprobe(p):
    s = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_frames',
        '-show_entries', 'stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,time_base,nb_read_frames,'
        'color_space,color_primaries,color_transfer,color_range', '-show_entries', 'format=duration', '-of', 'json', p]))
    st = s['streams'][0]; st['duration'] = float(s['format']['duration']); return st


def adur(p):
    s = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
        'stream=duration,sample_rate,codec_name', '-of', 'json', p]))['streams']
    return float(s[0]['duration']) if s else None


def check_frames(n):
    bad = []
    for f in range(1, n + 1):
        p = FRAMES % f
        try:
            if not os.path.isfile(p) or os.path.getsize(p) <= 1000:
                bad.append((f, 'missing or placeholder')); continue
            with Image.open(p) as im:
                im.verify()
            with Image.open(p) as im:
                im.load()
                if im.size != (W, H) or im.mode not in ('RGB', 'RGBA'):
                    bad.append((f, 'size/mode %s %s' % (im.size, im.mode)))
        except Exception as e:  # truncated / half-written file
            bad.append((f, 'unreadable: %s' % e))
    return bad


SAME_PARAMS = ('codec_name', 'profile', 'width', 'height', 'pix_fmt', 'r_frame_rate', 'time_base',
               'color_space', 'color_primaries', 'color_transfer', 'color_range')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--last', type=int, default=N1_FULL, help='last Unit 1 frame (partial proof only)')
    ap.add_argument('--u2-frames', type=int, default=0, help='limit Unit 2 frames (partial proof only)')
    ap.add_argument('--out', default=P + 'unit1-final/out')
    a = ap.parse_args()
    final = a.last == N1_FULL and a.u2_frames == 0
    out = a.out; work = os.path.join(out, 'work'); os.makedirs(work, exist_ok=True)
    rep = dict(job='U1-RENDER-PREP C', final=final, started=time.strftime('%Y-%m-%d %H:%M:%S %Z'))
    inputs = [U2_PIC, FILM_MIX, SHIPPED]
    in_sha = {p: sha(p) for p in inputs}

    # 1. frames
    n1 = a.last
    bad = check_frames(n1)
    if bad:
        print('STOP: %d bad frames:' % len(bad), bad, flush=True); sys.exit(2)
    print('FRAMES OK 1-%d complete' % n1, flush=True)

    # 2. Unit 1 audio through the kit, proved equal to the shipped mix
    log = json.load(open(LOG))
    takes = [(SRC + 'takes/%s.wav' % t['beat'], t['final_frame']) for t in log['takes']]
    kit_wav = os.path.join(work, 'u1-kit-mix.wav')
    A.build_unit_audio(SRC + 'score.wav', takes, log['frames'], kit_wav, pauses=(), score_offset=0, gain=1.0)
    k, r1 = sf.read(kit_wav, dtype='int32'); s, r2 = sf.read(SHIPPED, dtype='int32')
    assert r1 == r2 == SR and k.shape == s.shape and np.array_equal(k, s), 'kit Unit 1 mix != shipped mix'
    print('AUDIO kit mix == shipped Unit 1 mix (sample-exact, %d samples)' % len(k), flush=True)
    u1_wav = kit_wav
    if not final:
        u1_wav = os.path.join(work, 'u1-mix-cut.wav'); sf.write(u1_wav, k[:round(n1 * SR / FPS)] / 2**31, SR, subtype='PCM_24')

    # 3. Unit 1 movie (kit encode preset, tagged BT.709)
    u1 = os.path.join(out, 'Unit-01-GEN.mp4' if final else 'Unit-01-GEN-partial.mp4')
    c = E.args(FRAMES, u1_wav, u1)
    i = c.index('-i'); c[i:i] = ['-start_number', '1']
    c[c.index(u1):c.index(u1)] = ['-frames:v', str(n1)]
    run(c)
    ok, tags = E.check(u1); assert ok, tags
    v1 = vprobe(u1); d1 = adur(u1)
    assert int(v1['nb_read_frames']) == n1, v1
    assert abs(v1['duration'] - n1 / FPS) < 1.5 / FPS and abs(d1 - n1 / FPS) < 1.5 / FPS, (v1['duration'], d1)
    print('UNIT1 OK %s frames %s video %.3f s audio %.3f s BT.709' % (u1, v1['nb_read_frames'], v1['duration'], d1), flush=True)

    # 4. joined Units 1-2: video-only parts -> kit join (normalizes untagged Unit 2 once)
    u1v = os.path.join(work, 'u1-video.mp4'); run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', u1, '-map', '0:v', '-c', 'copy', u1v])
    u2src = U2_PIC
    if a.u2_frames:
        u2src = os.path.join(work, 'u2-head.mp4')
        run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', U2_PIC, '-map', '0:v', '-frames:v', str(a.u2_frames), '-c', 'copy', u2src])
    print('UNIT2 source colour class:', E.classify(u2src), flush=True)
    # normalize first so params can be compared before the concat copy
    parts = [u1v]
    if E.classify(u2src) == 'bt709':
        parts.append(u2src)
    else:
        q = os.path.join(work, 'u2-709.mp4'); E.normalize(u2src, q); parts.append(q)
    pp = [vprobe(p) for p in parts]
    diff = {k_: [x.get(k_) for x in pp] for k_ in SAME_PARAMS if len({str(x.get(k_)) for x in pp}) > 1}
    assert not diff, 'parts differ, concat copy unsafe: %r' % diff
    n2 = int(pp[1]['nb_read_frames'])
    if final:
        assert n2 == 2748, 'Unit 2 must be 2748 frames, got %d' % n2
    # colour guard: converted Unit 2 must keep its brightness (decode both with accurate swscale)
    def _dec(path, n, m):
        b = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-vf', 'select=eq(n\\,%d),scale=in_color_matrix=%s:'
            'in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+bitexact,format=rgb24' % (n, m),
            '-vframes', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        return np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float64)
    for n in sorted({0, min(10, n2 - 2), max(0, n2 // 2), max(0, n2 - 2)}):
        bias = (_dec(parts[1], n, 'bt709') - _dec(U2_PIC, n, 'bt601')).mean((0, 1))
        assert np.abs(bias).max() < 0.5, 'Unit 2 brightness shifted by conversion at frame %d: %s' % (n, bias)
    print('UNIT2 colour kept (bias < 0.5 level) at sampled frames', flush=True)
    jv = os.path.join(work, 'u12-video.mp4')
    E.join(parts, jv, os.path.join(work, 'join'), copy_only=True)   # all parts already tagged 709
    # per-part identity: the joined film's frames must be bit-identical to each part decoded alone
    hj, h1, h2 = framemd5(jv), framemd5(parts[0]), framemd5(parts[1])
    assert len(hj) == len(h1) + len(h2), 'joined %d frames != %d + %d' % (len(hj), len(h1), len(h2))
    bad1 = [i + 1 for i, (x, y) in enumerate(zip(hj[:len(h1)], h1)) if x != y]
    bad2 = [i + 1 for i, (x, y) in enumerate(zip(hj[len(h1):], h2)) if x != y]
    assert not bad1 and not bad2, 'join not bit-identical: Unit 1 frames %s, Unit 2 frames %s' % (bad1[:20], bad2[:20])
    rep['join_identity'] = dict(method='framemd5 per decoded frame', unit1_frames=len(h1), unit2_frames=len(h2), mismatches=0)
    print('JOIN IDENTITY OK: Unit 1 %d + Unit 2 %d frames bit-identical to parts decoded alone' % (len(h1), len(h2)), flush=True)
    # joined audio: Cut 16 film mix slice, first 42.0 s proved equal to the kit Unit 1 mix
    fm, rf = sf.read(FILM_MIX, dtype='float32'); assert rf == SR
    m = round(42.0 * SR); kf = k[:m].astype(np.float64) / 2**31
    err = float(np.abs(fm[:m].astype(np.float64) - kf).max())
    assert err < 2e-6, 'film mix first 42 s != Unit 1 mix (max %.3g)' % err
    print('AUDIO Cut 16 film mix == Unit 1 mix for 0-42.0 s (max %.2g)' % err, flush=True)
    jn = n1 + n2
    jw = os.path.join(work, 'u12-mix.wav')
    bed, rb = sf.read(FILM_BED, dtype='float32'); voice, rv = sf.read(FILM_VOICE, dtype='float32')
    assert rb == rv == SR and bed.shape == voice.shape == fm.shape, 'stems do not match the film mix layout'
    if final:   # joined audio = film mix 0..136.8 s, music stem faded from the Unit 3 score entry to the end
        L_ = round(jn * SR / FPS); i0 = int(np.ceil(U3_MUSIC_S * SR))
        jb, jvo, jm = bed[:L_], voice[:L_], fm[:L_]
    else:       # partial: each unit's own audio span; the fade is applied with the SAME tail length at the file end
        a1 = round(n1 * SR / FPS); b0 = round(N1_FULL * SR / FPS); b1 = round((N1_FULL + n2) * SR / FPS)
        cat = lambda x: np.concatenate([x[:a1], x[b0:b1]])
        jb, jvo, jm = cat(bed), cat(voice), cat(fm)
        L_ = len(jm); i0 = L_ - (round((N1_FULL + 2748) * SR / FPS) - int(np.ceil(U3_MUSIC_S * SR)))
    out_a, fade = stem_fade_selfcheck(jb, jvo, jm, i0)
    print('FADE (music stem only) self-check OK: fade %.3f s from sample %d, voice residual %.2g, music last sample 0; '
          'broken cases %s' % (fade['fade_len_s'], i0, fade['voice_residual_max'], fade['broken_cases']), flush=True)
    rep['tail_fade'] = fade
    if not final:   # also prove the real full-length tail (Unit 2's last voice line at 135.54-136.6 s), in memory
        Lf = round((N1_FULL + 2748) * SR / FPS); ifull = int(np.ceil(U3_MUSIC_S * SR))
        _, ff = stem_fade_selfcheck(bed[:Lf], voice[:Lf], fm[:Lf], ifull)
        rep['tail_fade_full_length_check'] = ff
        print('FADE full-length real tail check OK: voice tail rms %.4f untouched, music tail rms %.4f -> %.4f' % (
            ff['rms_voice_tail'], ff['rms_music_tail_before'], ff['rms_music_tail_after']), flush=True)
    sf.write(jw, out_a, SR, subtype='FLOAT')
    j = os.path.join(out, 'Units-01-02-GEN.mp4' if final else 'Units-01-02-GEN-partial.mp4')
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', jv, '-i', jw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
         *E.AUDIO, '-shortest', *E.MUX, j])
    ok, tags = E.check(j); assert ok, tags
    vj = vprobe(j); dj = adur(j)
    assert int(vj['nb_read_frames']) == jn, (vj, jn)
    assert abs(vj['duration'] - jn / FPS) < 1.5 / FPS and abs(dj - jn / FPS) < 1.5 / FPS, (vj['duration'], dj)
    # join step (Unit 1 full Cycles -> Unit 2 C++ fast-compositor route): colour-normalised compare in the
    # delivered joined film (both decoded BT.709 with accurate swscale), with in-unit frame-to-frame change as scale
    def _jf(n):
        return _dec(j, n, 'bt709')
    a1, a0, b0, b1 = _jf(n1 - 1), _jf(n1 - 2), _jf(n1), _jf(n1 + 1)
    def _st(x, y):
        dd = x - y; ly = lambda im: im @ np.array([0.2126, 0.7152, 0.0722])
        return dict(mean_abs=round(float(np.abs(dd).mean()), 3), signed_rgb=[round(float(v), 3) for v in dd.mean((0, 1))],
                    luma_signed=round(float((ly(x) - ly(y)).mean()), 3), px_over_16=int((np.abs(dd).max(2) > 16).sum()))
    step = dict(u1_last_to_u2_first=_st(b0, a1), u1_inside=_st(a1, a0), u2_inside=_st(b1, b0),
                frames=dict(u1_last=n1, u2_first=1, joined_index=n1))
    rep['join_step'] = step
    print('JOIN STEP U1 f%d -> U2 f1: %s | scale: U1 last two frames %s, U2 first two %s' % (
        n1, step['u1_last_to_u2_first'], step['u1_inside'], step['u2_inside']), flush=True)
    print('JOINED OK %s frames %d (U1 %d + U2 %d) video %.3f s audio %.3f s BT.709' % (j, jn, n1, n2, vj['duration'], dj), flush=True)

    # 6. Loudness gate (ASM-LOUDNESS-GATE, EBU R128 / ITU-R BS.1770-4 via kit.audio.loudness_span): each unit's
    # integrated loudness, true peak and LRA, plus a window across the join with short-term (3 s) values either side.
    # Gate: integrated step Unit 1 -> Unit 2 in the DELIVERED joined film over 1 LU = FAIL, unless the shipped Cut 16
    # film mix already has the same step (then FLAG for Hadi: music rule, only volume may change, he judges).
    t1 = n1 / FPS; tj = jn / FPS
    u2_end = min(tj, U3_MUSIC_S) if final else tj - fade['fade_len_s']   # faded Unit 3 music tail is not Unit 2
    ref_t1 = N1_FULL / FPS
    def _lu(path, a_, b_):
        r = A.loudness_span(path, a_, b_); ser = r.pop('short_term')
        return r, ser
    L = dict(method='ffmpeg ebur128 (EBU R128, BS.1770-4), atrim sample-accurate spans', target_lufs=A.LOUDNESS_TARGET,
             target_tol=A.LOUDNESS_TOL, true_peak_max=A.TRUE_PEAK_MAX)
    L['unit1_file'], _ = _lu(u1, None, None)
    L['joined_u1'], _ = _lu(j, 0, t1)
    L['joined_u2'], _ = _lu(j, t1, u2_end)
    w0 = max(0.0, t1 - 10); w1 = min(u2_end, t1 + 10)
    L['joined_window'], ser = _lu(j, w0, w1)
    def _s_at(series, t):
        c = [S for tt, S in series if abs(tt - t) < 0.051]
        return c[0] if c else None
    L['short_term_at_join'] = dict(u1_last_3s=_s_at(ser, t1 - w0), u2_first_3s=_s_at(ser, min(t1 + 3, w1) - w0))
    L['ref_u1'], _ = _lu(FILM_MIX, 0, ref_t1)
    L['ref_u2'], _ = _lu(FILM_MIX, ref_t1, U3_MUSIC_S)
    step_d = round(L['joined_u2']['lufs'] - L['joined_u1']['lufs'], 2)
    step_r = round(L['ref_u2']['lufs'] - L['ref_u1']['lufs'], 2)
    gateable = (u2_end - t1) >= 3.0 and t1 >= 3.0           # R128 integrated needs at least one 3 s short-term block
    verdict = A.loudness_step_gate(step_d, step_r) if gateable else 'NOT GATED (partial: a span is under 3 s)'
    L['join_step'] = dict(delivered_lu=step_d, shipped_cut16_lu=step_r, limit_lu=1.0, verdict=verdict,
                          shipped_verdict=A.loudness_step_gate(step_r, None))
    flags = []
    for k_ in ('unit1_file', 'joined_u2', 'ref_u2'):
        r = L[k_]
        if abs(r['lufs'] - A.LOUDNESS_TARGET) > A.LOUDNESS_TOL or r['true_peak'] > A.TRUE_PEAK_MAX:
            flags.append('%s off target: %.1f LUFS, TP %.1f dBTP' % (k_, r['lufs'], r['true_peak']))
    if verdict == 'FLAG':
        flags.append('join step %.2f LU over 1 LU, same as shipped Cut 16 (%.2f LU): Hadi judges' % (step_d, step_r))
    L['flags'] = flags
    rep['loudness'] = L
    print('LOUDNESS U1 %.1f LUFS (TP %.1f) | joined U1 %.1f, U2 %.1f -> step %+.2f LU (shipped %+.2f) %s | S at join %s | flags %s' % (
        L['unit1_file']['lufs'], L['unit1_file']['true_peak'], L['joined_u1']['lufs'], L['joined_u2']['lufs'], step_d, step_r,
        verdict, L['short_term_at_join'], flags or 'none'), flush=True)
    if verdict == 'FAIL':
        json.dump(rep, open(os.path.join(out, 'assemble-report.json'), 'w'), indent=1)
        print('STOP LOUDNESS: join step %+.2f LU > 1 LU and not in shipped Cut 16 (%+.2f LU)' % (step_d, step_r), flush=True)
        sys.exit(3)

    assert all(sha(p) == in_sha[p] for p in inputs), 'an input changed'
    rep.update(unit1=u1, unit1_frames=n1, unit1_video_s=v1['duration'], unit1_audio_s=d1, joined=j,
               joined_frames=jn, unit2_frames=n2, joined_video_s=vj['duration'], joined_audio_s=dj,
               film_mix_vs_kit_max=err, unit2_source=U2_PIC, finished=time.strftime('%Y-%m-%d %H:%M:%S %Z'))
    json.dump(rep, open(os.path.join(out, 'assemble-report.json'), 'w'), indent=1)
    print('ASSEMBLE OK', 'FINAL' if final else 'PARTIAL', flush=True)


if __name__ == '__main__':
    main()
