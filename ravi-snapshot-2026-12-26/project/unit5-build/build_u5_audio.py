"""U5-AUDIO (Dec 26, 2026): Unit 5 GEN audio -- voice-only retime, one continuous music run, sound.json layer.

Run (from PROJ, heavy step):
  render-slot/cpulock --job U5-AUDIO -- nice -n 15 ~/workspace/tools/audioenv/bin/python3 unit5-build/build_u5_audio.py

Sources (each read, never typed from notes):
  voice   = unit5-ravi-v2/work/audio/u5-v7A-voice.wav, the Unit 5 Hadi watched (3236 f), which carries the
            added line take A (build-recommended; the A/B/C pick stays Hadi's call -> flagged in sound.json).
  retime  = work/u5-gen-inputs/retime.json (reviewed right way, REV-U5-GEN-INPUTS): 17 inserts [after_frame, +d]
            on the v7A basis, hold convention of kit/retime_scene.py / clean-music/build_units.py: the fill starts
            at sample P*1600 (end of frame P); old frame P+1 lands at P+1+cum. Every source sample is kept
            bit-identical, only shifted. Each fill is the voice track's own room tone from the same silence
            (method of unit5-ravi-v2/scripts/build_u5_v7_audio.py, the reviewed v7 build: quietest steady run of
            the silence, tiles alternating direction, 20 ms equal-power crossfades, edge-continuous both ends).
            That script runs at import, so its two functions are restated below, same arithmetic.
  music   = clean-music/build_units.py (imported): ONE continuous run of clean-music/src/workshop-score.f32.wav
            from plan.json units.5 p_sample (2,849,864 = 59.372 s). Envelope = the v7A envelope (reproduced
            from plan pauses + the J03 holds of origin-grid/grammar/build_u5_v7_voice_mix.py and proven against
            the shipped u5-v7A-bed.wav) re-timed by kit.audio.remap_envelope with the same 17 inserts, so the
            duck stays under the moved voice and holds through each fill. Only the run's END extends (+144 f).
            Restart crossfade (1 s equal-power, plan rule P2 at 4->5) from the CURRENT Unit 4 run end, read from
            unit4-build/audio/u4-gen-retimed.json (p4 + next_unit_offset); bound in the proof inputs, so a Unit 4
            length change forces a rebuild.
  effects = none in Unit 5 (no photo is taken: inventory has no Flash/shutter object); nothing is in the bed.
Outputs (unit5-build/audio/): u5-gen-voice.wav, u5-gen-music-bed.wav, u5-gen-envelope.npy, u5-gen.wav (mix),
  sound.json (spec layer), proof/u5-audio.json.
Known-bads (each must be caught by judge): one sample short, bed +4 LSB edit, music cut (bed spliced 1 frame),
  word block moved 1 frame, wrong in-point, bed not extended (v7A-length run), effect mixed into the bed.
"""
import hashlib, json, os, sys
import numpy as np, soundfile as sf

P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'clean-music'); sys.path.insert(0, P + 'kit'); sys.path.insert(0, P + 'origin-grid/grammar')
R, SPF, XF_RT = 48000, 1600, 960
LSB = 2.0 ** -23
A5 = P + 'unit5-ravi-v2/work/audio/'
VOICE, BED7A, MIX7A = A5 + 'u5-v7A-voice.wav', A5 + 'u5-v7A-bed.wav', A5 + 'u5-v7A-mix.wav'
RETIME = P + 'work/u5-gen-inputs/retime.json'
U4LOG = P + 'unit4-build/audio/u4-gen-retimed.json'
U4MIX = P + 'unit4-build/audio/u4-gen-retimed.wav'
OUTD = P + 'unit5-build/audio/'
N7A = 3236
BOUNDS = {'sentence': (21, 28.5), 'rhetorical': (43.5, 52.5), 'idea': (33, 45)}   # frames: 0.70-0.95 s, 1.45-1.75 s, 1.10-1.50 s (pauses.py B)


def refuse(msg):
    raise SystemExit('REFUSED: ' + msg)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def rd(p):
    x, r = sf.read(p, dtype='float64')
    if r != R: refuse('%s sample rate %d != %d' % (p, r, R))
    return x if x.ndim == 2 else x[:, None].repeat(2, 1)


blk = lambda x: float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12))


def load_retime():
    try:
        d = json.load(open(RETIME))
    except (OSError, ValueError) as e:
        refuse('retime file unreadable: %s' % e)
    if not isinstance(d, dict): refuse('retime.json is not an object')
    if d.get('basis') != 'v7A 3236 f': refuse('retime basis %r != "v7A 3236 f"' % (d.get('basis'),))
    E, PZ = d.get('edits'), d.get('pauses')
    if not isinstance(E, list) or not E: refuse('retime.edits missing/empty/not a list')
    if not isinstance(PZ, list) or not PZ: refuse('retime.pauses missing/empty/not a list')
    ok = lambda v: isinstance(v, int) and not isinstance(v, bool)
    for e in E:
        if not (isinstance(e, list) and len(e) == 2 and ok(e[0]) and ok(e[1]) and 1 <= e[0] < N7A and e[1] > 0):
            refuse('retime edit %r is not [after_frame in 1..3235, positive int]' % (e,))
    if len({e[0] for e in E}) != len(E): refuse('duplicate edit frames in retime.edits')
    if not ok(d.get('total_new')) or d['total_new'] != N7A + sum(e[1] for e in E):
        refuse('retime.total_new %r != 3236 + sum(edits)' % (d.get('total_new'),))
    rows = {}
    for r in PZ:
        if not isinstance(r, dict) or not all(ok(r.get(k)) for k in ('first', 'last', 'frames', 'delta')):
            refuse('retime pause row malformed: %r' % (r,))
        if r.get('edit_at') is not None:
            if not ok(r['edit_at']): refuse('edit_at %r not int' % (r['edit_at'],))
            rows[r['edit_at']] = r
    for at, dd in E:
        r = rows.get(at)
        if r is None: refuse('edit at %d has no pause row' % at)
        if r['delta'] != dd: refuse('edit at %d delta %d != row delta %d' % (at, dd, r['delta']))
    return d, sorted(E)


def quiet_tile(src, a, z, s):
    """build_u5_v7_audio.quiet_tile: frames of silence a..z within 4 dB of its quietest frame; longest run
    (tie: nearest the insert), capped at 12 frames around its middle. Minimum 2 frames (a tile must be longer
    than its two 20 ms crossfades); the v7 floor of 4 is not reachable in 9-frame silences."""
    fl = {f: blk(src[(f - 1) * SPF:f * SPF]) for f in range(a, z + 1)}; fmin = min(fl.values())
    runs = []; f = a
    while f <= z:
        if fl[f] <= fmin + 4:
            g = f
            while g + 1 <= z and fl[g + 1] <= fmin + 4: g += 1
            runs.append((f, g)); f = g + 1
        else:
            f += 1
    p = s // SPF; f0, f1 = max(runs, key=lambda r: (r[1] - r[0], -abs((r[0] + r[1]) / 2 - p)))
    if f1 - f0 + 1 < 2: refuse('silence %d-%d has no steady room-tone run of 2 frames' % (a, z))
    L = min(12, f1 - f0 + 1); f0 = f0 + (f1 - f0 + 1 - L) // 2
    return src[(f0 - 1) * SPF:(f0 - 1 + L) * SPF], dict(tile_frames=[f0, f0 + L - 1], window_floor_dB=round(fmin, 1),
                                                         tile_max_frame_dB=round(max(fl[x] for x in range(f0, f0 + L)), 1))


def room_tone_fill(src, s, n, tile):
    """build_u5_v7_audio.room_tone_fill, same arithmetic."""
    th = np.linspace(0, np.pi / 2, XF_RT, endpoint=False); fin, fout = np.sin(th), np.cos(th)
    T = len(tile); step = T - XF_RT; tone = np.zeros((n + T, 2)); pos = 0; k = 0
    while pos < n:
        t = tile.copy() if k % 2 == 0 else tile[::-1].copy()
        if pos > 0: t[:XF_RT] *= fin[:, None]
        t[-XF_RT:] *= fout[:, None]
        tone[pos:pos + T] += t; pos += step; k += 1
    fill = tone[:n].copy()
    fill[:XF_RT] = src[s:s + XF_RT] * fout[:, None] + fill[:XF_RT] * fin[:, None]
    fill[-XF_RT:] = fill[-XF_RT:] * fout[:, None] + src[s - XF_RT:s] * fin[:, None]
    return fill


def build_voice(src, edits, rows):
    parts, prev, cum, fills = [], 0, 0, []
    for at, d in edits:
        r = rows[at]; a, z = r['first'], r['last']; s = at * SPF
        # the fill and both 20 ms edge crossfades lie wholly inside the measured silence
        if not ((a - 1) * SPF <= s - XF_RT and s + XF_RT <= z * SPF):
            refuse('insert at f%d (sample %d) is not inside its silence %d-%d with edge room' % (at, s, a, z))
        tile, ti = quiet_tile(src, a, z, s)
        f = room_tone_fill(src, s, d * SPF, tile)
        parts += [src[prev:s], f]; prev = s; cum += d
        fills.append(dict(v7a_frame=at, plus_frames=d, cum_frames=cum, silence=[a, z], kind=r.get('kind'), **ti,
                          level_dB_before=round(blk(src[s - SPF:s]), 1), level_dB_after=round(blk(src[s:s + SPF]), 1),
                          fill_level_dB=round(blk(f), 1), fill_peak_dBFS=round(20 * np.log10(np.abs(f).max() + 1e-12), 1),
                          edge_step_in=float(np.abs(f[0] - src[s - 1]).max()), edge_step_out=float(np.abs(src[s] - f[-1]).max())))
    parts.append(src[prev:])
    return np.concatenate(parts), fills


def new_frame(f, edits):
    return f + sum(d for at, d in edits if at < f)


def voiced_blocks(x, n):
    fl = np.array([blk(x[i * SPF:(i + 1) * SPF]) for i in range(n)]); vo = fl > -40
    out, i = [], 0
    while i < n:
        if vo[i]:
            j = i
            while j < n and vo[j]: j += 1
            out.append((i + 1, j)); i = j
        else:
            i += 1
    return out


def judge(voice, bed, mix, src, edits, ref_bed, frames):
    """Every problem by name; [] = PASS."""
    bad, n = [], frames * SPF
    for nm, x in (('voice', voice), ('bed', bed), ('mix', mix)):
        if len(x) != n: bad.append('%s length %d != %d' % (nm, len(x), n))
    if bad: return bad
    e = float(np.abs(bed - ref_bed).max())
    if not e <= 1.01 * LSB:
        bad.append('bed != one continuous run rec[p+n] x env[n] (max %.2f LSB24): music cut, edit, restart or not extended' % (e / LSB))
    em = float(np.abs(mix - (voice + bed)).max())
    if not em <= 1e-6: bad.append('mix != voice + bed (max %.3g): effect or gain inside' % em)
    # every source sample kept, only shifted (segments between inserts)
    cuts = [0] + [at * SPF for at, _ in edits] + [len(src)]
    offs = np.cumsum([0] + [d for _, d in edits]) * SPF
    for i in range(len(cuts) - 1):
        a, b, o = cuts[i], cuts[i + 1], int(offs[i])
        if not np.array_equal(voice[a + o:b + o], src[a:b]):
            bad.append('voice segment %d-%d not bit-identical at shift %d' % (a, b, o)); break
    return bad


def main():
    import build_units as bu
    import build_u5_v7_voice_mix as J03
    from audio import remap_envelope, loudness
    os.makedirs(OUTD, exist_ok=True); os.makedirs(P + 'unit5-build/proof', exist_ok=True)
    proof = dict(job='U5-AUDIO'); bad = []
    rt, edits = load_retime(); rows = {r['edit_at']: r for r in rt['pauses'] if r.get('edit_at') is not None}
    frames = rt['total_new']; proof['frames'] = frames; proof['edits'] = edits
    src = rd(VOICE)
    if len(src) != N7A * SPF: refuse('u5-v7A-voice.wav %d samples != 3236 f' % len(src))
    # ---- v7A envelope, reproduced and proven against the bed Hadi heard
    c = bu.PLAN['units']['5']; p5 = c['p_sample']
    order_v2 = bu.order_from_pauses(c['orig_frames'], c['pauses'])
    holds = [(1610, 95)] + [(f, d) for f, d, _, _ in J03.INS]
    new_p = [[int(order_v2[p - 1]), d] for p, d in holds]
    env7, order7, _ = bu.unit_env(5, c['orig_frames'], c['pauses'] + new_p)
    if len(order7) != N7A: refuse('v7A envelope order %d != 3236' % len(order7))
    b7 = rd(BED7A); r7 = bu.bed(p5, env7, c['xf_from_sample'])
    e7 = float(np.abs(b7 - r7).max()) if len(b7) == len(r7) else float('inf')
    proof['v7a_envelope_vs_shipped_bed_lsb24'] = round(e7 / LSB, 3)
    if not e7 <= 1.01 * LSB: refuse('reproduced v7A envelope does not rebuild u5-v7A-bed.wav (%.2f LSB)' % (e7 / LSB))
    # ---- GEN envelope: same automation, re-timed by the 17 inserts (kit)
    env = remap_envelope(env7, [tuple(e) for e in edits], N7A)
    if len(env) != frames * SPF: refuse('GEN envelope %d samples != %d' % (len(env), frames * SPF))
    # ---- restart crossfade source = current Unit 4 run end
    try:
        u4 = json.load(open(U4LOG))
    except (OSError, ValueError) as e:
        refuse('Unit 4 audio log unreadable: %s' % e)
    p4 = bu.PLAN['units']['4']['p_sample']
    if not isinstance(u4, dict) or not isinstance(u4.get('next_unit_offset'), int) or isinstance(u4.get('next_unit_offset'), bool) \
            or u4.get('offset') != 0 or u4.get('covers_unit') is not True:
        refuse('Unit 4 audio log lacks int next_unit_offset / offset 0 / covers_unit true')
    xf = p4 + u4['next_unit_offset']
    proof['music'] = dict(recording='clean-music/src/workshop-score.f32.wav', in_sample=p5, in_s=round(p5 / R, 3),
                          out_sample=p5 + frames * SPF, out_s=round((p5 + frames * SPF) / R, 3),
                          v7a_out_sample=p5 + N7A * SPF, end_extension_samples=(frames - N7A) * SPF,
                          end_extension_s=round((frames - N7A) * SPF / R, 3),
                          restart_xfade_from_sample=xf, unit4_frames=u4.get('frames'),
                          plan_xf_from_sample=c['xf_from_sample'],
                          recording_samples=len(bu.REC), margin_to_recording_end_s=round((len(bu.REC) - p5 - frames * SPF) / R, 3),
                          unit6_in_sample_next=p5 + frames * SPF)
    if p5 + frames * SPF > len(bu.REC): refuse('run passes the recording end')
    bed = bu.bed(p5, env, xf).astype(np.float32).astype(np.float64)
    ref_bed = bu.bed(p5, env, xf)
    # one-run proof from 1 s on directly against the recording (independent of bu.bed)
    e1 = float(np.abs(bed[R:] - bu.REC[p5 + R:p5 + frames * SPF] * env[R:, None]).max())
    proof['music']['one_run_from_1s_lsb24'] = round(e1 / LSB, 3)
    if not e1 <= 1.01 * LSB: bad.append('bed is not rec[p5+n] x env[n] after the crossfade (%.2f LSB)' % (e1 / LSB))
    s1 = edits[0][0] * SPF
    proof['music']['bed_equals_v7a_from_1s_to_first_insert'] = bool(np.abs(bed[R:s1] - b7[R:s1]).max() <= 1.01 * LSB)
    if not proof['music']['bed_equals_v7a_from_1s_to_first_insert']: bad.append('bed differs from v7A before the first insert')
    # ---- voice
    voice, fills = build_voice(src, edits, rows)
    proof['voice_fills'] = fills
    blocks = voiced_blocks(src, N7A); moved = []
    for a, b in blocks:
        na = new_frame(a, edits)
        if new_frame(b, edits) - na != b - a: bad.append('word block f%d-%d crosses an insert' % (a, b))
        if not np.array_equal(voice[(na - 1) * SPF:(na - 1 + b - a + 1) * SPF], src[(a - 1) * SPF:b * SPF]):
            moved.append([a, b])
    proof['word_blocks'] = dict(count=len(blocks), identical=len(blocks) - len(moved), not_identical=moved)
    if moved: bad.append('word blocks not bit-identical at their new place: %r' % moved[:5])
    mix = voice + bed
    bad += judge(voice, bed, mix, src, edits, ref_bed, frames)
    # ---- pause check on the BUILT voice: re-measure with pauses.py's method, map every v7A silence
    W = voice.mean(1); a16 = np.round(np.clip(W, -1, 1) * 32767)   # pauses.py reads s16 mono via ffmpeg
    nf = len(W) // SPF
    db = np.array([20 * np.log10(np.sqrt(np.mean(a16[i * SPF:(i + 1) * SPF] ** 2) + 1e-12) / 32768.0) for i in range(nf)])
    TH = np.percentile(db[db > -60], 75) - 30; sil = db < TH
    runs, i = [], 0
    while i < nf:
        if sil[i]:
            j = i
            while j < nf and sil[j]: j += 1
            if j - i >= 9: runs.append((i + 1, j))
            i = j
        else:
            i += 1
    got = {r: True for r in runs}; checks = []
    KEEP_OVER = {(240, 350), (1086, 1177), (2088, 2129), (2952, 2984)}
    for r in rt['pauses']:
        a, z = r['first'], r['last']; na = new_frame(a, edits)
        nz = z + sum(d for at, d in edits if at < z)   # an insert inside the silence (a <= at < z) lengthens it
        L = nz - na + 1
        found = (na, nz) in got
        kind = r.get('kind'); lo_hi = BOUNDS.get(kind)
        if (a, z) in {(2088, 2129), (2952, 2984)}: lo_hi = BOUNDS['idea']
        if kind in ('head', 'tail', 'mid') or lo_hi is None:
            verdict = 'n/a'
        elif lo_hi[0] - 1e-9 <= L <= lo_hi[1] + 1e-9:
            verdict = 'IN'
        elif (a, z) in KEEP_OVER and L > lo_hi[1]:
            verdict = 'KEPT-OVER (named: %s)' % r.get('reason')
        else:
            verdict = 'OUT'
        checks.append(dict(v7a=[a, z], gen=[na, nz], frames=L, seconds=round(L / 30, 3), kind=kind,
                           measured_on_built_voice=found, verdict=verdict))
        if not found: bad.append('silence v7A %d-%d not re-measured at GEN %d-%d on the built voice' % (a, z, na, nz))
        if verdict == 'OUT': bad.append('pause GEN %d-%d %d f (%s) outside bounds %r' % (na, nz, L, kind, lo_hi))
    extra = sorted(set(runs) - {(c_['gen'][0], c_['gen'][1]) for c_ in checks})
    if extra: bad.append('built voice has silences not in the v7A list: %r' % extra)
    from collections import Counter
    proof['pause_check'] = dict(threshold_db=round(float(TH), 2), silences_measured=len(runs), rows=len(checks),
                                verdicts=dict(Counter(c_['verdict'].split(' ')[0] for c_ in checks)), rows_detail=checks)
    # ---- known-bads (each must be caught by judge)
    kb = {}
    def expect(name, args):
        kb[name] = 'caught' if judge(*args) else 'MISSED'
    base = (voice, bed, mix, src, edits, ref_bed, frames)
    expect('one sample short', (voice[:-1], bed[:-1], mix[:-1]) + base[3:])
    b1 = bed.copy(); b1[123456, 0] += 4 * LSB
    expect('bed +4 LSB edit', (voice, b1, voice + b1) + base[3:])
    b2 = bed.copy(); h = len(b2) // 2; b2[h:] = np.concatenate([b2[h + SPF:], b2[-SPF:]])
    expect('music cut (bed spliced 1 frame)', (voice, b2, voice + b2) + base[3:])
    v3 = voice.copy(); a, b = blocks[40]; na = new_frame(a, edits); L_ = (b - a + 1) * SPF
    seg = voice[(na - 1) * SPF:(na - 1) * SPF + L_].copy(); v3[(na - 1) * SPF:(na - 1) * SPF + L_] = 0
    v3[na * SPF:na * SPF + L_] = seg
    expect('word block moved 1 frame', (v3, bed, v3 + bed) + base[3:])
    wrong = bu.bed(p5 - R, env, xf)
    expect('wrong in-point (1 s earlier run)', (voice, wrong, voice + wrong) + base[3:])
    short = np.zeros_like(bed); short[:N7A * SPF] = bu.bed(p5, env[:N7A * SPF], xf)
    expect('bed not extended (v7A-length run, silent end)', (voice, short, voice + short) + base[3:])
    fx = np.zeros_like(bed); fx[200000:201000] = 0.1
    expect('effect mixed into the bed', (voice, bed + fx, voice + bed + fx) + base[3:])
    expect('effect mixed into the mix', (voice, bed, mix + fx) + base[3:])
    proof['known_bads'] = kb
    if any(v != 'caught' for v in kb.values()): bad.append('known-bad missed: %r' % kb)
    # ---- 4 -> 5 restart: click and level at the join, on the mixes
    m4 = rd(U4MIX)
    jw = np.concatenate([m4[-R:], mix[:R]]).mean(1); d_ = np.abs(np.diff(jw))
    step = float(abs(jw[R] - jw[R - 1])); p999 = float(np.percentile(np.delete(d_, R - 1), 99.9))
    proof['join_4_5'] = dict(step=step, local_p999=p999, ok=step <= max(p999, 1e-4) * 1.5,
                             bed_first_1s_dB=round(blk(bed[:R]), 1))
    if not proof['join_4_5']['ok']: bad.append('click at the 4->5 join')
    # ---- write
    vp, bp, mp = OUTD + 'u5-gen-voice.wav', OUTD + 'u5-gen-music-bed.wav', OUTD + 'u5-gen.wav'
    sf.write(vp, voice.astype('float32'), R, subtype='FLOAT')
    sf.write(bp, ref_bed, R, subtype='PCM_24')
    np.save(OUTD + 'u5-gen-envelope.npy', env)
    bed_back = rd(bp)
    if not float(np.abs(bed_back - ref_bed).max()) <= 1.01 * LSB: bad.append('written bed differs from formula')
    sf.write(mp, (rd(vp) + bed_back).astype('float32'), R, subtype='FLOAT')
    try:
        proof['loudness'] = loudness(mp)
    except Exception as e:  # named, never silent
        proof['loudness'] = 'error: %s' % e; bad.append('loudness not measured')
    if isinstance(proof['loudness'], dict) and not proof['loudness'].get('ok'): bad.append('loudness outside -14.5+-0.5 LUFS / TP<=-1')
    proof['loudness_v7a'] = loudness(MIX7A)
    ins = [RETIME, VOICE, BED7A, MIX7A, U4LOG, U4MIX, P + 'clean-music/src/workshop-score.f32.wav', P + 'clean-music/logs/plan.json',
           P + 'clean-music/build_units.py', P + 'origin-grid/grammar/build_u5_v7_voice_mix.py', P + 'kit/audio.py', os.path.abspath(__file__)]
    proof['inputs'] = {x: sha(x) for x in ins}
    proof['outputs'] = {x: sha(x) for x in (vp, bp, mp, OUTD + 'u5-gen-envelope.npy')}
    proof['samples'] = frames * SPF
    proof['problems'] = bad; proof['verdict'] = 'PASS' if not bad else 'FAIL'
    json.dump(proof, open(P + 'unit5-build/proof/u5-audio.json', 'w'), indent=1, default=str)
    # ---- sound.json layer (spec consumes it; kit L7 reads strips, the audio build reads mix)
    sound = {
        "_source": "U5-AUDIO Dec 26 2026: written by unit5-build/build_u5_audio.py (proof unit5-build/proof/u5-audio.json, verdict %s)" % proof['verdict'],
        "layer": 7,
        "strips": [],
        "mix": {
            "built_by": "unit5-build/build_u5_audio.py",
            "frames": frames,
            "samples": frames * SPF,
            "voice": vp, "voice_sha256": proof['outputs'][vp],
            "voice_source": VOICE + " (v7A, 3236 f) + 17 room-tone inserts from work/u5-gen-inputs/retime.json",
            "line_take": "A",
            "line_take_flag": "HADI'S CALL: the added line in B053.1 is take A (build-recommended: 'That way, every arrow carries the long part they all have in common.'); B/C remain his pick after watching (U5-ABC-REBUILD).",
            "score": bp, "score_sha256": proof['outputs'][bp],
            "score_offset": 0, "gain": 1.0, "end_fade": "none (bed is exactly unit length)",
            "music_run": {"recording": "clean-music/src/workshop-score.f32.wav", "in_sample": p5,
                          "out_sample": p5 + frames * SPF, "end_extension_samples": (frames - N7A) * SPF,
                          "restart_xfade_from_sample": xf, "restart_xfade_from": "Unit 4 run end, unit4-build/audio/u4-gen-retimed.json"},
            "pauses": [],
            "pauses_note": "empty on purpose: the voice and envelope are already retimed by the 17 inserts; a pause map here would retime them twice",
            "retime_edits_applied": edits,
            "shutter": [],
            "effects_note": "none in Unit 5 (no photo is taken on screen); effects would be their own strips, never in the bed",
            "mix_wav": mp, "mix_sha256": proof['outputs'][mp],
            "proof": "unit5-build/proof/u5-audio.json",
            "next_unit_in_sample": p5 + frames * SPF,
        }
    }
    json.dump(sound, open(OUTD + 'sound.json', 'w'), indent=1)
    print(json.dumps({k: proof.get(k) for k in ('verdict', 'problems', 'frames', 'samples', 'v7a_envelope_vs_shipped_bed_lsb24',
                                                 'music', 'word_blocks', 'known_bads', 'join_4_5', 'loudness', 'loudness_v7a')},
                     indent=1, default=str))
    print('pause_check', json.dumps({k: v for k, v in proof['pause_check'].items() if k != 'rows_detail'}))
    for c_ in proof['pause_check']['rows_detail']:
        print('  v7A %5d-%5d -> GEN %5d-%5d %3d f %.3f s %-10s %s measured=%s' % (c_['v7a'][0], c_['v7a'][1], c_['gen'][0], c_['gen'][1],
              c_['frames'], c_['seconds'], c_['kind'], c_['verdict'], c_['measured_on_built_voice']))
    for f in fills:
        print('  fill f%d +%d tile %s fill %.1f dB peak %.1f dBFS edge in %.5f out %.5f' % (f['v7a_frame'], f['plus_frames'], f['tile_frames'],
              f['fill_level_dB'], f['fill_peak_dBFS'], f['edge_step_in'], f['edge_step_out']))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
