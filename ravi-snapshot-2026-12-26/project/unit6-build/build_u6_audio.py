"""U6-AUDIO (Dec 26, 2026): Unit 6 GEN audio -- voice-only retime, one continuous music run.

Run (from PROJ, heavy step):
  render-slot/cpulock --job U6-AUDIO -- nice -n 15 ~/workspace/tools/audioenv/bin/python3 unit6-build/build_u6_audio.py

Sources (each read, never typed from notes):
  voice   = unit6-ravi-v2/music/qa/u6-voice-moved.wav, the Unit 6 Hadi watched (v5b, 2346 f).
  retime  = work/u6-gen-inputs/retime.json map_B (reviewed right way, REV-U6-GEN-INPUTS-2):
            4 ceiling cuts inside silences (-93 f) + 5 floor inserts (+70 f to 0.70 s) = GEN 2323 f.
            Drum pause cut to the 1.50 s ceiling (Dec 24 rule; Hadi sees it in the C2 draft).
            Inserts inside a measured silence use the Unit 5 room-tone method, imported from
            unit5-build/build_u5_audio.py (quiet_tile/room_tone_fill, main-guarded; never a third
            copy -- REV-U5-AUDIO archive item). The two zero-pause inserts (apart.->Where,
            cluster.->The) sit at loud word boundaries, so their tile comes from the nearest
            measured silence on the same track, the fill is pure room tone, and the output voice
            crossfades 20 ms at each edge (tail fades out, onset fades in) instead of repeating
            20 ms of word; those 2x2 edge windows are the only kept voice samples changed, named
            in the proof. Cut joins are sample-exact inside silence (kept samples bit-identical).
  music   = clean-music/build_units.py (imported): ONE continuous run of the clean recording,
            continuing Unit 5 with NO restart: in-point read from unit5-build/audio/sound.json
            next_unit_in_sample (8,257,864 = Unit 5 GEN end; bound in the proof, so a Unit 5
            length change forces a rebuild). Envelope = clean-music/units/u6-envelope.npy (the
            watched v5 envelope, proven against v5-prep/u6-v5-bed.wav) re-timed by
            kit.audio.remap_envelope with the same cuts/inserts, so ducking stays under the moved
            voice; inserted pauses hold the ducked level (kit hold semantics). Volume only;
            no chimes, no effects in the bed (Unit 6 has no photo/shutter moment).
Outputs (unit6-build/audio/): u6-gen-voice.wav, u6-gen-music-bed.wav, u6-gen-envelope.npy,
  u6-gen.wav (mix), sound.json (spec layer), proof/u6-audio.json. Audio is pinned by sample
  hash (libsndfile FLOAT WAVs carry a PEAK-chunk write timestamp: identical samples, new file
  SHA each run -- REV-U5-AUDIO).
Known-bads (each must be caught by judge): one sample short, bed +4 LSB edit, music cut
  (1-frame splice), word segment moved 1 frame, wrong in-point, restart crossfade at 5->6,
  effect in bed, effect in mix, loud fill, voiced frame silenced, extra pause frame.
"""
import copy, hashlib, json, os, sys
import numpy as np, soundfile as sf

P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'clean-music'); sys.path.insert(0, P + 'kit'); sys.path.insert(0, P + 'unit5-build')
from build_u5_audio import quiet_tile, room_tone_fill, blk, XF_RT  # imported, never copied
R, SPF = 48000, 1600
LSB = 2.0 ** -23
VOICE = P + 'unit6-ravi-v2/music/qa/u6-voice-moved.wav'
BED5, MIX5 = P + 'unit6-ravi-v2/v5-prep/u6-v5-bed.wav', P + 'unit6-ravi-v2/v5-prep/u6-v5-mix.wav'
QA5 = P + 'unit6-ravi-v2/v5-prep/u6-v5-mix-QA.json'
ENV6 = P + 'clean-music/units/u6-envelope.npy'
RETIME, FINDINGS = P + 'work/u6-gen-inputs/retime.json', P + 'work/u6-gen-inputs/findings.json'
U5SOUND, U5MIX, U5ENV = P + 'unit5-build/audio/sound.json', P + 'unit5-build/audio/u5-gen.wav', P + 'unit5-build/audio/u5-gen-envelope.npy'
OUTD = P + 'unit6-build/audio/'
NV5 = 2346


def refuse(msg):
    raise SystemExit('REFUSED: ' + msg)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def sample_sha(x, dtype):
    return hashlib.sha256(np.ascontiguousarray(x, dtype=dtype).tobytes()).hexdigest()


def rd(p):
    x, r = sf.read(p, dtype='float64')
    if r != R: refuse('%s sample rate %d != %d' % (p, r, R))
    return x if x.ndim == 2 else x[:, None].repeat(2, 1)


ok = lambda v: isinstance(v, int) and not isinstance(v, bool)


def validate_retime(d):
    """Return (cuts, inserts) or refuse by name. cuts=[(a,b,silence)], inserts=[(after,d,silence)]."""
    if not isinstance(d, dict): refuse('retime.json is not an object')
    mb = d.get('map_B')
    if not isinstance(mb, dict): refuse('retime.map_B missing/not an object')
    if mb.get('v5g') != NV5: refuse('map_B.v5g %r != 2346' % (mb.get('v5g'),))
    cuts, inserts = mb.get('cuts'), mb.get('inserts')
    if not isinstance(cuts, list) or not cuts: refuse('map_B.cuts missing/empty/not a list')
    if not isinstance(inserts, list) or not inserts: refuse('map_B.inserts missing/empty/not a list')
    C = []
    for c in cuts:
        if not isinstance(c, dict): refuse('cut row malformed: %r' % (c,))
        rm, sil, fr = c.get('remove'), c.get('silence'), c.get('frames')
        if not (isinstance(rm, list) and len(rm) == 2 and all(ok(x) for x in rm) and 1 <= rm[0] <= rm[1] <= NV5):
            refuse('cut remove %r is not [first,last] inside 1..2346' % (rm,))
        if not (isinstance(sil, list) and len(sil) == 2 and all(ok(x) for x in sil) and sil[0] <= rm[0] and rm[1] <= sil[1]):
            refuse('cut %r not inside its silence %r' % (rm, sil))
        if not ok(fr) or fr != rm[1] - rm[0] + 1: refuse('cut frames %r != remove length' % (fr,))
        C.append((rm[0], rm[1], tuple(sil)))
    if len({c[0] for c in C}) != len(C): refuse('duplicate cut starts')
    I = []
    for i in inserts:
        if not isinstance(i, dict): refuse('insert row malformed: %r' % (i,))
        at, sil, fr = i.get('insert_after'), i.get('silence'), i.get('frames')
        if not (ok(at) and 1 <= at < NV5): refuse('insert_after %r not in 1..2345' % (at,))
        if not (isinstance(sil, list) and len(sil) == 2 and all(ok(x) for x in sil)):
            refuse('insert silence %r malformed' % (sil,))
        if not (ok(fr) and fr > 0): refuse('insert frames %r not positive int' % (fr,))
        if sil[0] <= sil[1]:   # inside a measured silence: insert point + edge room inside it
            if not (sil[0] - 1 <= at < sil[1]): refuse('insert at f%d not inside its silence %r' % (at, sil))
        elif not (sil[0] == sil[1] + 1 and at == sil[1]):   # zero pause: empty silence before next word
            refuse('zero-pause insert at f%d does not match empty silence %r' % (at, sil))
        I.append((at, fr, tuple(sil)))
    if len({i[0] for i in I}) != len(I): refuse('duplicate insert frames')
    gen = NV5 - sum(c[1] - c[0] + 1 for c in C) + sum(i[1] for i in I)
    if mb.get('gen') != gen: refuse('map_B.gen %r != 2346 - cuts + inserts = %d' % (mb.get('gen'), gen))
    return sorted(C), sorted(I), gen


def load_retime():
    try:
        d = json.load(open(RETIME))
    except (OSError, ValueError) as e:
        refuse('retime file unreadable: %s' % e)
    return d, validate_retime(d)


def probe_retime(d):
    """Hostile shapes: each mutation must be refused by name."""
    def mut(fn):
        x = copy.deepcopy(d); fn(x); return x
    cases = {
        'retime not an object': [],
        'map_B missing': mut(lambda x: x.pop('map_B')),
        'v5g wrong': mut(lambda x: x['map_B'].__setitem__('v5g', 2340)),
        'cuts not a list': mut(lambda x: x['map_B'].__setitem__('cuts', {})),
        'cuts empty': mut(lambda x: x['map_B'].__setitem__('cuts', [])),
        'cut outside silence': mut(lambda x: x['map_B']['cuts'][0].__setitem__('remove', [600, 630])),
        'cut frames bool': mut(lambda x: x['map_B']['cuts'][0].__setitem__('frames', True)),
        'cut frames mismatch': mut(lambda x: x['map_B']['cuts'][0].__setitem__('frames', 30)),
        'insert frames zero': mut(lambda x: x['map_B']['inserts'][0].__setitem__('frames', 0)),
        'insert frames float': mut(lambda x: x['map_B']['inserts'][0].__setitem__('frames', 9.0)),
        'insert outside silence': mut(lambda x: x['map_B']['inserts'][0].__setitem__('insert_after', 100)),
        'zero-pause insert misplaced': mut(lambda x: x['map_B']['inserts'][3].__setitem__('insert_after', 1500)),
        'duplicate insert': mut(lambda x: x['map_B']['inserts'].append(dict(x['map_B']['inserts'][0]))),
        'gen mismatch': mut(lambda x: x['map_B'].__setitem__('gen', 2346)),
    }
    out = {}
    for name, x in cases.items():
        try:
            validate_retime(x); out[name] = 'MISSED'
        except SystemExit as e:
            out[name] = 'refused by name: ' + str(e)
    return out


def out_frame_map(cuts, inserts):
    """Output frame -> source frame (0 = inserted fill), and source frame -> output frame."""
    removed = {f for a, b, _ in cuts for f in range(a, b + 1)}
    ins = {at: d for at, d, _ in inserts}
    seq, src2out = [], {}
    for f in range(1, NV5 + 1):
        if f in removed: continue
        seq.append(f); src2out[f] = len(seq)
        seq += [0] * ins.get(f, 0)
    return seq, src2out


def build_voice(src, cuts, inserts, gaps):
    """Kept samples bit-identical except the named zero-pause edge windows."""
    events = []   # (sample_pos, kind, payload)
    for a, b, sil in cuts: events.append(((a - 1) * SPF, 'cut', (a, b, sil)))
    for at, d, sil in inserts: events.append((at * SPF, 'insert', (at, d, sil)))
    events.sort()
    parts, prev, fills, fade_windows = [], 0, [], []
    out_pos = 0   # samples emitted so far (for fade window positions in the output)
    for pos, kind, pl in events:
        parts.append(src[prev:pos]); out_pos += pos - prev
        if kind == 'cut':
            a, b, sil = pl; prev = b * SPF
            fills.append(dict(kind='cut', remove=[a, b], silence=list(sil),
                              join_step=float(np.abs(src[prev] - src[pos - 1]).max())))
            continue
        at, d, sil = pl; s, n = pos, d * SPF
        zero = sil[0] > sil[1]
        if zero:
            near = min((g for g in gaps if g['silent_frames'][1] - g['silent_frames'][0] >= 8),
                       key=lambda g: min(abs(g['silent_frames'][0] - at), abs(g['silent_frames'][1] - at)))
            ta, tz = near['silent_frames']
            tile, ti = quiet_tile(src, ta, tz, s)
            edge = src.copy()
            win = np.concatenate([tile, tile])[:2 * XF_RT]
            edge[s - XF_RT:s + XF_RT] = win
            f = room_tone_fill(edge, s, n, tile)
            fade_windows += [[out_pos - XF_RT, out_pos], [out_pos + n, out_pos + n + XF_RT]]
        else:
            a, z = sil
            if not ((a - 1) * SPF <= s - XF_RT and s + XF_RT <= z * SPF):
                refuse('insert at f%d not inside its silence %d-%d with edge room' % (at, a, z))
            tile, ti = quiet_tile(src, a, z, s)
            f = room_tone_fill(src, s, n, tile)
            ta, tz = a, z
        parts.append(f); out_pos += n; prev = s
        fills.append(dict(kind='insert_zero_pause' if zero else 'insert', after_frame=at, plus_frames=d,
                          silence=list(sil), tile_silence=[ta, tz], **ti,
                          fill_level_dB=round(blk(f), 1),
                          fill_peak_dBFS=round(20 * np.log10(np.abs(f).max() + 1e-12), 1)))
    parts.append(src[prev:])
    voice = np.concatenate(parts)
    # zero-pause edge crossfades on the output: tail fades to tone, onset fades in from tone
    th = np.linspace(0, np.pi / 2, XF_RT, endpoint=False); fin, fout = np.sin(th), np.cos(th)
    seq, _ = out_frame_map(cuts, inserts)
    for at, d, sil in inserts:
        if sil[0] <= sil[1]: continue
        s_out = (sum(1 for x in seq[:seq.index(at) + 1])) * SPF  # end of frame `at` in output
        n = d * SPF
        tone_head = voice[s_out:s_out + XF_RT].copy(); tone_tail = voice[s_out + n - XF_RT:s_out + n].copy()
        voice[s_out - XF_RT:s_out] = voice[s_out - XF_RT:s_out] * fout[:, None] + tone_head * fin[:, None]
        voice[s_out + n:s_out + n + XF_RT] = tone_tail * fout[:, None] + voice[s_out + n:s_out + n + XF_RT] * fin[:, None]
    return voice, fills, fade_windows


def judge(voice, bed, mix, src, cuts, inserts, ref_bed, frames, fade_windows):
    """Every problem by name; [] = PASS."""
    bad, n = [], frames * SPF
    for nm, x in (('voice', voice), ('bed', bed), ('mix', mix)):
        if len(x) != n: bad.append('%s length %d != %d' % (nm, len(x), n))
    if bad: return bad
    e = float(np.abs(bed - ref_bed).max())
    if not e <= 1.01 * LSB:
        bad.append('bed != one continuous run rec[p+n] x env[n] (max %.2f LSB24): music cut, edit, restart or wrong in-point' % (e / LSB))
    em = float(np.abs(mix - (voice + bed)).max())
    if not em <= 1e-6: bad.append('mix != voice + bed (max %.3g): effect or gain inside' % em)
    # kept source segments bit-identical at their output place, except named fade windows
    seq, src2out = out_frame_map(cuts, inserts)
    fade = np.zeros(n, bool)
    for a, b in fade_windows: fade[a:b] = True
    for f in range(1, NV5 + 1):
        if f not in src2out: continue
        o = (src2out[f] - 1) * SPF
        keep = ~fade[o:o + SPF]
        if not np.array_equal(voice[o:o + SPF][keep], src[(f - 1) * SPF:f * SPF][keep]):
            bad.append('kept frame %d not bit-identical at output frame %d' % (f, src2out[f])); break
    # no voiced frame removed: every cut frame is below the -50 dB silence threshold
    mono = src.mean(1)
    for a, b, _ in cuts:
        for f in range(a, b + 1):
            if blk(mono[(f - 1) * SPF:f * SPF][:, None]) >= -50:
                bad.append('cut removes voiced frame %d' % f); break
    # fills are room tone, not loud: fill RMS at or below -50 dB
    for at, d, sil in inserts:
        o = src2out[at] * SPF
        if blk(voice[o:o + d * SPF]) >= -50: bad.append('fill after f%d is loud (%.1f dB)' % (at, blk(voice[o:o + d * SPF])))
    return bad


def main():
    import build_units as bu
    from audio import remap_envelope, loudness
    os.makedirs(OUTD, exist_ok=True); os.makedirs(P + 'unit6-build/proof', exist_ok=True)
    proof = dict(job='U6-AUDIO'); bad = []
    rt, (cuts, inserts, frames) = load_retime()
    proof['frames'] = frames; proof['cuts'] = [list(c[:2]) for c in cuts]
    proof['inserts'] = [[at, d] for at, d, _ in inserts]
    proof['cut_frames'] = sum(b - a + 1 for a, b, _ in cuts)
    proof['insert_frames'] = sum(d for _, d, _ in inserts)
    probes = probe_retime(rt); proof['retime_probes'] = probes
    if any(v == 'MISSED' for v in probes.values()): bad.append('retime probe missed: %r' % probes)
    try:
        gaps = json.load(open(FINDINGS))['voice_gaps']['gaps']
    except (OSError, ValueError, KeyError, TypeError) as e:
        refuse('findings voice_gaps unreadable: %s' % e)
    if not isinstance(gaps, list) or not gaps: refuse('findings gaps missing/empty')
    src = rd(VOICE)
    if len(src) != NV5 * SPF: refuse('u6 voice %d samples != 2346 f' % len(src))
    # ---- watched v5 envelope proven against the bed Hadi heard
    env0 = np.load(ENV6)
    if len(env0) != NV5 * SPF: refuse('u6 envelope %d samples != 2346 f' % len(env0))
    qa5 = json.load(open(QA5)); p_old = qa5.get('music_in_sample')
    if not ok(p_old): refuse('v5 QA music_in_sample %r not int' % (p_old,))
    b5 = rd(BED5); r5 = bu.bed(p_old, env0, None)
    e5 = float(np.abs(b5 - r5).max()) if len(b5) == len(r5) else float('inf')
    proof['v5_envelope_vs_shipped_bed_lsb24'] = round(e5 / LSB, 3)
    if not e5 <= 1.01 * LSB: refuse('u6 envelope does not rebuild u6-v5-bed.wav (%.2f LSB)' % (e5 / LSB))
    # ---- GEN envelope: same automation, re-timed by cuts+inserts (kit)
    pauses = [(at, d) for at, d, _ in inserts] + [(a - 1, -(b - a + 1)) for a, b, _ in cuts]
    env = remap_envelope(env0, pauses, NV5)
    if len(env) != frames * SPF: refuse('GEN envelope %d samples != %d' % (len(env), frames * SPF))
    seq, src2out = out_frame_map(cuts, inserts)
    if len(seq) != frames: refuse('frame map %d != GEN %d' % (len(seq), frames))
    envf, env0f = env.reshape(frames, SPF), env0.reshape(NV5, SPF)
    for o, f in enumerate(seq, 1):
        if f and not np.array_equal(envf[o - 1], env0f[f - 1]):
            bad.append('envelope output frame %d != source frame %d' % (o, f)); break
    # ---- music in-point = Unit 5 GEN end, read from its sound.json (seamless, no restart)
    try:
        u5 = json.load(open(U5SOUND))['mix']
    except (OSError, ValueError, KeyError, TypeError) as e:
        refuse('Unit 5 sound.json unreadable: %s' % e)
    p6, u5_frames = u5.get('next_unit_in_sample'), u5.get('frames')
    if not (ok(p6) and ok(u5_frames)): refuse('Unit 5 sound.json lacks int next_unit_in_sample/frames')
    p5 = bu.PLAN['units']['5']['p_sample']
    if p6 != p5 + u5_frames * SPF: refuse('Unit 6 in-point %d != Unit 5 run end %d' % (p6, p5 + u5_frames * SPF))
    proof['music'] = dict(recording='clean-music/src/workshop-score.f32.wav', in_sample=p6,
                          in_s=round(p6 / R, 3), out_sample=p6 + frames * SPF,
                          out_s=round((p6 + frames * SPF) / R, 3), unit5_frames=u5_frames,
                          restart='none (seamless continuation of Unit 5 run)',
                          recording_samples=len(bu.REC),
                          margin_to_recording_end_s=round((len(bu.REC) - p6 - frames * SPF) / R, 3),
                          next_unit_in_sample=p6 + frames * SPF)
    if p6 + frames * SPF > len(bu.REC): refuse('run passes the recording end')
    bed = bu.bed(p6, env, None).astype(np.float32).astype(np.float64)
    ref_bed = bu.bed(p6, env, None)
    e1 = float(np.abs(bed - bu.REC[p6:p6 + frames * SPF] * env[:, None]).max())
    proof['music']['one_run_lsb24'] = round(e1 / LSB, 3)
    if not e1 <= 1.01 * LSB: bad.append('bed is not rec[p6+n] x env[n] (%.2f LSB)' % (e1 / LSB))
    # ---- voice
    voice, fills, fade_windows = build_voice(src, cuts, inserts, gaps)
    proof['voice_edits'] = fills; proof['fade_windows_samples'] = fade_windows
    if len(voice) != frames * SPF: bad.append('built voice %d samples != %d' % (len(voice), frames * SPF))
    mix = voice + bed
    bad += judge(voice, bed, mix, src, cuts, inserts, ref_bed, frames, fade_windows)
    # ---- pause check on the BUILT voice: findings method (-50 dB, >=9 f), every gap judged
    mono = voice.mean(1)
    db = np.array([blk(mono[i * SPF:(i + 1) * SPF][:, None]) for i in range(frames)])
    quiet = db < -50
    runs, i = [], 0
    while i < frames:
        if quiet[i]:
            j = i
            while j < frames and quiet[j]: j += 1
            if j - i >= 9: runs.append((i + 1, j))
            i = j
        else:
            i += 1
    ins = {at: d for at, d, _ in inserts}
    checks, expected = [], set()
    for g in gaps:
        a, b = g['silent_frames']
        if a <= b:
            kept = [src2out[f] for f in range(a, b + 1) if f in src2out]
            fill_o = [src2out[at] + k for at, d, sil in inserts if a <= at < b for k in range(1, d + 1)]
            span = sorted(kept + fill_o)
        else:
            at = b; span = [src2out[at] + k for k in range(1, ins[at] + 1)]
        if not span or span != list(range(span[0], span[-1] + 1)):
            bad.append('gap %s-%s GEN span not contiguous: %r' % (a, b, span[:3])); continue
        L = len(span); expected.add((span[0], span[-1]))
        lo = g['floor_s'] * 30 if g['floor_s'] else 0
        hi = g['ceiling_s'] * 30
        verdict = 'IN' if lo - 1e-9 <= L <= hi + 1e-9 else 'OUT'
        checks.append(dict(v5=[a, b], gen=[span[0], span[-1]], frames=L, seconds=round(L / 30, 3),
                           kind=g['kind'], after=g['after'], before=g['before'],
                           measured_on_built_voice=(span[0], span[-1]) in runs, verdict=verdict))
        if (span[0], span[-1]) not in runs:
            bad.append('gap v5 %d-%d not re-measured at GEN %d-%d on built voice' % (a, b, span[0], span[-1]))
        if verdict == 'OUT': bad.append('pause GEN %d-%d %d f (%s) outside floor/ceiling' % (span[0], span[-1], L, g['kind']))
    extra = sorted(set(runs) - expected)
    head_tail = [r for r in extra if r[0] == 1 or r[1] == frames]
    if set(extra) - set(head_tail): bad.append('built voice has silences not in findings gaps: %r' % extra)
    from collections import Counter
    proof['pause_check'] = dict(threshold_db=-50, gaps=len(gaps), silences_measured=len(runs),
                                head_tail_runs=head_tail,
                                verdicts=dict(Counter(c['verdict'] for c in checks)), rows_detail=checks)
    # ---- known-bads (each must be caught by judge)
    kb = {}
    def expect(name, args):
        kb[name] = 'caught' if judge(*args) else 'MISSED'
    base = (voice, bed, mix, src, cuts, inserts, ref_bed, frames, fade_windows)
    expect('one sample short', (voice[:-1], bed[:-1], mix[:-1]) + base[3:])
    b1 = bed.copy(); b1[123456, 0] += 4 * LSB
    expect('bed +4 LSB edit', (voice, b1, voice + b1) + base[3:])
    b2 = bed.copy(); h = len(b2) // 2; b2[h:] = np.concatenate([b2[h + SPF:], b2[-SPF:]])
    expect('music cut (bed spliced 1 frame)', (voice, b2, voice + b2) + base[3:])
    v3 = voice.copy(); o = (src2out[1000] - 1) * SPF
    seg = voice[o:o + SPF].copy(); v3[o:o + SPF] = 0; v3[o + SPF:o + 2 * SPF] = seg
    expect('word segment moved 1 frame', (v3, bed, v3 + bed) + base[3:])
    wrong = bu.bed(p6 - R, env, None)
    expect('wrong in-point (1 s earlier run)', (voice, wrong, voice + wrong) + base[3:])
    stale = bu.bed(p6 - SPF, env, None)
    expect('stale Unit 5 end (in-point 1 frame early)', (voice, stale, voice + stale) + base[3:])
    restart = bu.bed(p6, env, p6 - R)
    expect('restart crossfade at 5->6', (voice, restart, voice + restart) + base[3:])
    fx = np.zeros_like(bed); fx[200000:201000] = 0.1
    expect('effect mixed into the bed', (voice, bed + fx, voice + bed + fx) + base[3:])
    expect('effect mixed into the mix', (voice, bed, mix + fx) + base[3:])
    v4 = voice.copy(); at0, d0, _ = inserts[0]; o0 = src2out[at0] * SPF
    v4[o0:o0 + d0 * SPF] *= 100
    expect('loud fill (x100)', (v4, bed, v4 + bed) + base[3:])
    v5 = voice.copy(); o5 = (src2out[1000] - 1) * SPF; v5[o5:o5 + SPF] = 0
    expect('voiced frame silenced', (v5, bed, v5 + bed) + base[3:])
    v6 = np.concatenate([voice[:o0], np.zeros((SPF, 2)), voice[o0:-SPF]])
    expect('extra pause frame', (v6, bed, v6 + bed) + base[3:])
    proof['known_bads'] = kb
    if any(v != 'caught' for v in kb.values()): bad.append('known-bad missed: %r' % kb)
    # ---- 5 -> 6 join: click and envelope step on the mixes
    m5 = rd(U5MIX); env5 = np.load(U5ENV)
    jw = np.concatenate([m5[-R:], mix[:R]]).mean(1); dj = np.abs(np.diff(jw))
    step = float(abs(jw[R] - jw[R - 1])); p999 = float(np.percentile(np.delete(dj, R - 1), 99.9))
    proof['join_5_6'] = dict(step=step, local_p999=p999, ok=step <= max(p999, 1e-4) * 1.5,
                             env_step_db=round(float(20 * np.log10(env[0] / env5[-1])), 3),
                             bed_first_1s_dB=round(blk(bed[:R]), 1))
    if not proof['join_5_6']['ok']: bad.append('click at the 5->6 join')
    if abs(proof['join_5_6']['env_step_db']) > 0.01: bad.append('envelope step at 5->6 join')
    # ---- write (pin by samples, not file SHA)
    vp, bp, mp = OUTD + 'u6-gen-voice.wav', OUTD + 'u6-gen-music-bed.wav', OUTD + 'u6-gen.wav'
    sf.write(vp, voice.astype('float32'), R, subtype='FLOAT')
    sf.write(bp, ref_bed, R, subtype='PCM_24')
    np.save(OUTD + 'u6-gen-envelope.npy', env)
    bed_back = rd(bp)
    if not float(np.abs(bed_back - ref_bed).max()) <= 1.01 * LSB: bad.append('written bed differs from formula')
    sf.write(mp, (rd(vp) + bed_back).astype('float32'), R, subtype='FLOAT')
    try:
        proof['loudness'] = loudness(mp)
    except Exception as e:
        proof['loudness'] = 'error: %s' % e; bad.append('loudness not measured')
    if isinstance(proof['loudness'], dict) and not proof['loudness'].get('ok'):
        bad.append('loudness outside -14.5+-0.5 LUFS / TP<=-1')
    proof['loudness_v5'] = loudness(MIX5)
    ins_files = [RETIME, FINDINGS, VOICE, BED5, MIX5, QA5, ENV6, U5SOUND, U5MIX, U5ENV,
                 P + 'clean-music/src/workshop-score.f32.wav', P + 'clean-music/logs/plan.json',
                 P + 'clean-music/build_units.py', P + 'kit/audio.py',
                 P + 'unit5-build/build_u5_audio.py', os.path.abspath(__file__)]
    proof['inputs'] = {x: sha(x) for x in ins_files}
    proof['outputs_file_sha256'] = {x: sha(x) for x in (vp, bp, mp, OUTD + 'u6-gen-envelope.npy')}
    proof['outputs_sample_sha256'] = {
        vp: sample_sha(rd(vp).astype('float32'), 'float32'),
        bp: sample_sha(np.round(bed_back * 2 ** 23).astype('int32'), 'int32'),
        mp: sample_sha(rd(mp).astype('float32'), 'float32'),
        OUTD + 'u6-gen-envelope.npy': sample_sha(env, 'float64')}
    proof['samples'] = frames * SPF
    proof['problems'] = bad; proof['verdict'] = 'PASS' if not bad else 'FAIL'
    json.dump(proof, open(P + 'unit6-build/proof/u6-audio.json', 'w'), indent=1, default=str)
    sound = {
        "_source": "U6-AUDIO Dec 26 2026: written by unit6-build/build_u6_audio.py (proof unit6-build/proof/u6-audio.json, verdict %s)" % proof['verdict'],
        "layer": 7,
        "strips": [],
        "mix": {
            "built_by": "unit6-build/build_u6_audio.py",
            "frames": frames,
            "samples": frames * SPF,
            "voice": vp, "voice_sample_sha256": proof['outputs_sample_sha256'][vp],
            "voice_source": VOICE + " (v5b, 2346 f) + map_B cuts/inserts from work/u6-gen-inputs/retime.json",
            "score": bp, "score_sample_sha256": proof['outputs_sample_sha256'][bp],
            "score_offset": 0, "gain": 1.0, "end_fade": "none (envelope fade ends on GEN frame 2323)",
            "music_run": {"recording": "clean-music/src/workshop-score.f32.wav", "in_sample": p6,
                          "out_sample": p6 + frames * SPF, "restart": "none, seamless continuation of Unit 5 GEN run",
                          "in_point_from": "unit5-build/audio/sound.json next_unit_in_sample (Unit 5 GEN %d f); a Unit 5 length change forces a rebuild" % u5_frames},
            "pauses": [],
            "pauses_note": "empty on purpose: voice and envelope are already retimed by map_B; a pause map here would retime them twice",
            "retime_cuts_applied": proof['cuts'], "retime_inserts_applied": proof['inserts'],
            "drum_pause_note": "HADI SEES IN C2 DRAFT: drum pause cut 2.53 s -> 1.50 s ceiling per Dec 24 rule (Dec 23 package kept it)",
            "shutter": [],
            "effects_note": "none in Unit 6 (no photo is taken on screen); effects would be their own strips, never in the bed",
            "mix_wav": mp, "mix_sample_sha256": proof['outputs_sample_sha256'][mp],
            "proof": "unit6-build/proof/u6-audio.json",
            "next_unit_in_sample": p6 + frames * SPF,
        }
    }
    json.dump(sound, open(OUTD + 'sound.json', 'w'), indent=1)
    print(json.dumps({k: proof.get(k) for k in ('verdict', 'problems', 'frames', 'samples', 'cut_frames',
                                                 'insert_frames', 'cuts', 'inserts',
                                                 'v5_envelope_vs_shipped_bed_lsb24', 'music',
                                                 'known_bads', 'join_5_6', 'loudness', 'loudness_v5')},
                     indent=1, default=str))
    print('retime_probes', len(probes), 'refused', sum(1 for v in probes.values() if v != 'MISSED'))
    print('pause_check', json.dumps({k: v for k, v in proof['pause_check'].items() if k != 'rows_detail'}))
    for c in checks:
        print('  v5 %5d-%5d -> GEN %5d-%5d %3d f %.3f s %-12s %s measured=%s' % (
            c['v5'][0], c['v5'][1], c['gen'][0], c['gen'][1], c['frames'], c['seconds'],
            c['kind'], c['verdict'], c['measured_on_built_voice']))
    for f in fills:
        print('  %s' % json.dumps(f, default=str))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
