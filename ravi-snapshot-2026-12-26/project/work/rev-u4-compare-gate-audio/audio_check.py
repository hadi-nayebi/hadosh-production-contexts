"""REV-U4-COMPARE-GATE-AUDIO independent audio checks on the real wavs (reviewer-written, not the builder's judge).
Run from PROJ with ~/workspace/tools/audioenv/bin/python3. Streams/partial reads only."""
import json, numpy as np, soundfile as sf
A = 'unit4-build/audio/'; SPF = 1600
REC = 'clean-music/src/workshop-score.f32.wav'
def rd(p, a=0, b=None): return sf.read(p, start=a, stop=b, dtype='float64', always_2d=True)[0]
def st(x): return np.repeat(x, 2, 1) if x.shape[1] == 1 else x
out = {}
for f in ['u4-gen.wav', 'u4-gen-retimed.wav', 'u4-gen-music-bed.wav', 'u4-gen-retimed-music-bed.wav',
          'units-01-04-joined.wav', 'units-01-04-retimed-joined.wav', 'units-01-03-u4c1-joined.wav', 'units-01-03-u4c1-retimed-joined.wav']:
    i = sf.info(A + f); out['len:' + f] = (i.frames, i.frames / SPF, i.subtype, i.channels)
# 1 bed continuity vs recording (in-point 8574735): ratio bed/rec must be smooth (volume only), no offset
P4 = 8574735
bed = rd(A + 'u4-gen-music-bed.wav'); bedr = rd(A + 'u4-gen-retimed-music-bed.wav')
rec = st(rd(REC, P4, P4 + len(bed)))
def lagcheck(b, r):
    seg = slice(48000, 48000 + 96000)
    best = None
    for lag in range(-3, 4):
        x = b[seg.start + lag:seg.stop + lag, 0]; y = r[seg, 0]
        c = float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-30))
        if best is None or c > best[1]: best = (lag, c)
    return best
out['bed_vs_rec_best_lag'] = lagcheck(bed, rec)
# volume-only: per 1600-sample block gain = <b,r>/<r,r>; residual after per-block gain
def resid(b, r):
    n = len(b) // SPF * SPF; B = b[:n].reshape(-1, SPF, 2); R = r[:n].reshape(-1, SPF, 2)
    g = (B * R).sum((1, 2)) / np.maximum((R * R).sum((1, 2)), 1e-20)
    res = np.abs(B - g[:, None, None] * R).max((1, 2)); return g, res
g, res = resid(bed, rec); out['bed_volume_only_max_block_resid'] = float(res.max()); out['bed_gain_range'] = (float(g.min()), float(g.max()))
out['bed_gain_max_step_between_frames'] = float(np.abs(np.diff(g)).max())
gr, resr = resid(bedr, rec[:len(bedr)]); out['retimed_bed_volume_only_max_block_resid'] = float(resr.max())
out['retimed_bed_eq_1962_bed_prefix_maxabs'] = float(np.abs(bedr - bed[:len(bedr)]).max())
# 2 Unit 3 actual bed ends exactly where Unit 4 starts
u3b = 'unit3-build/audio/u3-gen-music-bed.wav'; n3 = sf.info(u3b).frames; out['u3_bed_len'] = (n3, n3 / SPF)
P3 = 2040335
t3 = rd(u3b, n3 - 96000, n3); r3 = st(rd(REC, P3 + n3 - 96000, P3 + n3))
g3, res3 = resid(t3, r3); out['u3_bed_tail_vs_rec_from_2040335_resid'] = float(res3.max()); out['u3_tail_gain_last'] = float(g3[-1]); out['u4_head_gain_first'] = float(g[0])
out['u3_end_sample_in_rec'] = P3 + n3
# 3 voice/shutter residual = mix - bed (1962): digital silence at cut spans; shutter where
mix = rd(A + 'u4-gen.wav'); v = mix - bed
shut = st(rd('clean-music/units/shutter-x0346.wav')); S0 = 1115243
vv = v.copy(); vv[S0:S0 + len(shut)] -= shut
out['shutter_residual_after_subtract_at_1115243'] = float(np.abs(v[S0:S0 + len(shut)] - shut).max())
out['shutter_residual_if_at_+1600'] = float(np.abs(v[S0 + 1600:S0 + 1600 + len(shut)] - shut).max())
sh_nz = np.nonzero(np.abs(shut).max(1) > 1e-6)[0]; pk = int(np.abs(shut).max(1).argmax())
out['shutter_wav_first_nonzero, peak_idx, len'] = (int(sh_nz[0]), pk, len(shut))
out['shutter_onset_frame, peak_frame'] = ((S0 + sh_nz[0]) // SPF + 1, (S0 + pk) // SPF + 1)
for a, b in [(190400, 204800), (2064000, 2068800)]:
    out['voice_maxabs_%d_%d' % (a, b)] = float(np.abs(vv[a:b]).max())
# 4 retimed mix: voice residual = 1962 voice with the spans removed
mixr = rd(A + 'u4-gen-retimed.wav'); vr = mixr - bedr
keep = np.ones(len(v), bool); keep[190400:204800] = False; keep[2064000:2068800] = False
vk = v[keep]; out['retimed_voice+shutter_vs_1962_minus_spans_maxabs'] = float(np.abs(vr - vk[:len(vr)]).max()) if len(vk) == len(vr) else ('len', len(vk), len(vr))
# 5 joined: tail == u4 mix, head == units-01-03-joined, join click
J = 'unit3-build/audio/units-01-03-joined.wav'; nJ = sf.info(J).frames; out['u123_len'] = (nJ, nJ / SPF)
for tag, jf, m in [('1962', 'units-01-04-joined.wav', mix), ('1950', 'units-01-04-retimed-joined.wav', mixr)]:
    n = sf.info(A + jf).frames
    out['joined_%s_len_ok' % tag] = n == nJ + len(m)
    out['joined_%s_u4_segment_maxabs' % tag] = float(np.abs(rd(A + jf, nJ, n) - m).max())
    hd = 0.0
    for a in range(0, nJ, 4800000): hd = max(hd, float(np.abs(rd(A + jf, a, min(a + 4800000, nJ)) - rd(J, a, min(a + 4800000, nJ))).max()))
    out['joined_%s_u123_segment_maxabs' % tag] = hd
    w = rd(A + jf, nJ - 4800, nJ + 4800); d2 = np.abs(np.diff(w, 2, axis=0)).max(1)
    out['joined_%s_join_2nd_diff_at_join, local_p999' % tag] = (float(d2[4798:4800].max()), float(np.quantile(d2, 0.999)))
# music stem across join: u3 bed tail -> u4 bed head as one continuous recording run
jm = np.concatenate([rd(u3b, n3 - 4800, n3), bed[:4800]]); jr = st(rd(REC, P4 - 4800, P4 + 4800))
gj, rj = resid(jm, jr); out['music_stem_across_join_volume_only_resid'] = float(rj.max()); out['gain_step_at_join'] = float(gj[3] - gj[2])
for k in ['units-01-03-u4c1-joined.wav', 'units-01-03-u4c1-retimed-joined.wav']:
    full = 'units-01-04-joined.wav' if 'retimed' not in k else 'units-01-04-retimed-joined.wav'
    n = sf.info(A + k).frames
    out['c1_%s_frames' % k] = n / SPF
    out['c1_%s_prefix_eq_full_before_last_62f' % k] = float(np.abs(rd(A + k, n - 200000, n - 100000) - rd(A + full, n - 200000, n - 100000)).max())
json.dump(out, open('work/rev-u4-compare-gate-audio/audio_check.json', 'w'), indent=1, default=str)
for k, x in out.items(): print(k, x)
