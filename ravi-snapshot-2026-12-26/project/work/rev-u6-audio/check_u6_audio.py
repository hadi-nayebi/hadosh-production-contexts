#!/usr/bin/env python3
"""Independent review check for U6-AUDIO. Judges built WAVs, not builder log.
Run from PROJ: python3 work/rev-u6-audio/check_u6_audio.py"""
import json, hashlib
import numpy as np
from scipy.io import wavfile

P = "/home/hatch/workspace/projects/section-zero-blender/"
SPF = 1600  # samples per frame 48k/30
LSB24 = 2.0**-23

def load(p):
    sr, a = wavfile.read(P + p)
    assert sr == 48000, (p, sr)
    if a.dtype == np.int32:      # scipy s24 -> int32 left-justified? verify scale below
        a = a.astype(np.float64) / 2.0**31
    elif a.dtype == np.int16:
        a = a.astype(np.float64) / 2.0**15
    else:
        a = a.astype(np.float64)
    return a

src_voice = load("unit6-ravi-v2/music/qa/u6-voice-moved.wav")
voice = load("unit6-build/audio/u6-gen-voice.wav")
bed = load("unit6-build/audio/u6-gen-music-bed.wav")
mix = load("unit6-build/audio/u6-gen.wav")
rec = load("clean-music/src/workshop-score.f32.wav")
u5mix = load("unit5-build/audio/u5-gen.wav")
u5bed = load("unit5-build/audio/u5-gen-music-bed.wav")
env = np.load(P + "unit6-build/audio/u6-gen-envelope.npy").astype(np.float64)
env_src = np.load(P + "clean-music/units/u6-envelope.npy").astype(np.float64)
env_u5 = np.load(P + "unit5-build/audio/u5-gen-envelope.npy").astype(np.float64)
retime = json.load(open(P + "work/u6-gen-inputs/retime.json"))["map_B"]
findings = json.load(open(P + "work/u6-gen-inputs/findings.json"))["voice_gaps"]
sound = json.load(open(P + "unit6-build/audio/sound.json"))["mix"]
u5sound = json.load(open(P + "unit5-build/audio/sound.json"))["mix"]
IN = 8257864

cuts = [(c["remove"][0], c["remove"][1]) for c in retime["cuts"]]
inserts = [(i["insert_after"], i["frames"]) for i in retime["inserts"]]

def frame_db(a):
    n = len(a) // SPF
    fr = a[:n*SPF].reshape(n, SPF, -1)
    rms = np.sqrt((fr**2).mean(axis=(1, 2)))
    return 20*np.log10(np.maximum(rms, 1e-12))

def build_map():
    """gen sample index -> src sample index (-1 = inserted fill); also insert spans, fade spans."""
    removed = set()
    for a, b in cuts: removed.update(range(a, b+1))
    ins_after = dict(inserts)
    mp, spans, fades = [], [], []
    zero = {1533, 2192}
    for f in range(1, 2347):
        if f not in removed:
            mp.extend(range((f-1)*SPF, f*SPF))
        if f in ins_after:
            start = len(mp)
            mp.extend([-1]*(ins_after[f]*SPF))
            spans.append((f, start, len(mp)))
            if f in zero:
                fades.append((start-960, start)); fades.append((len(mp), len(mp)+960))
    return np.array(mp), spans, fades

MAP, SPANS, FADES = build_map()

def check(voice, bed, mix, env):
    prob = []
    if len(voice) != 2323*SPF or len(bed) != len(voice) or len(mix) != len(voice):
        prob.append(f"length voice={len(voice)} bed={len(bed)} mix={len(mix)}")
        return prob
    # voice: kept samples identical outside fade windows
    kept = MAP >= 0
    diff = np.abs(voice[kept] - src_voice[MAP[kept]]).max(axis=1)
    gen_idx = np.nonzero(kept)[0]
    bad = gen_idx[diff > 0]
    in_fade = np.zeros(len(voice), bool)
    for a, b in FADES: in_fade[a:b] = True
    outside = bad[~in_fade[bad]]
    if len(outside): prob.append(f"kept voice changed outside fades: {len(outside)} samples first {outside[0]}")
    # fades only attenuate, same sign
    for i, (a, b) in enumerate(FADES):
        g, s = voice[a:b], src_voice[MAP[a:b]]
        # crossfade voice<->room tone: block RMS must move monotonically-ish
        # from voice level to room tone (even windows) or back (odd windows)
        blk = [np.sqrt((g[j:j+120]**2).mean()) for j in range(0, 960, 120)]
        srcblk = [np.sqrt((s[j:j+120]**2).mean()) for j in range(0, 960, 120)]
        if i % 2 == 0:  # fade out: last block far below source, first near source
            if blk[-1] > 0.35*srcblk[-1] or blk[0] < 0.7*srcblk[0]:
                prob.append(f"fade-out {a}-{b} block rms {blk} vs src {srcblk}")
        else:           # fade in
            if blk[0] > 0.35*srcblk[0] or blk[-1] < 0.7*srcblk[-1]:
                prob.append(f"fade-in {a}-{b} block rms {blk} vs src {srcblk}")
    # cuts inside silence, no voiced frame cut
    sdb = frame_db(src_voice)
    for a, b in cuts:
        if sdb[a-1:b].max() >= -50: prob.append(f"cut {a}-{b} not silence max {sdb[a-1:b].max():.1f} dB")
    # fills are room tone level
    for f, a, b in SPANS:
        rms = np.sqrt((voice[a:b]**2).mean()); peak = np.abs(voice[a:b]).max()
        if 20*np.log10(rms) > -55 or peak > 10**(-40/20):
            prob.append(f"fill after f{f} loud rms {20*np.log10(rms):.1f} peak {20*np.log10(peak):.1f}")
    # music: one continuous run rec[IN:IN+N] * envelope, s24 quantization only
    expect = rec[IN:IN+len(bed)] * env[:, None]
    d = np.abs(bed - expect).max() / LSB24
    if d > 1.0: prob.append(f"bed != recording run x envelope, max {d:.2f} LSB24")
    # envelope: kept = watched envelope mapped; inserts hold a constant
    if len(env) == len(voice):
        ed = np.abs(env[kept] - env_src[MAP[kept]]).max()
        if ed > 1e-6: prob.append(f"envelope kept differs from watched by {ed:g}")
        for f, a, b in SPANS:
            if env[a:b].max() - env[a:b].min() > 1e-6:
                prob.append(f"envelope not held during insert after f{f}")
    else:
        prob.append(f"envelope length {len(env)}")
    # mix = voice + bed
    md = np.abs(mix - (voice + bed)).max()
    if md > 1e-6: prob.append(f"mix != voice+bed max {md:g}")
    # pauses on built voice: silent runs >=9f at -50 dB
    vdb = frame_db(voice)
    silent = vdb < -50
    runs, i = [], 0
    while i < len(silent):
        if silent[i]:
            j = i
            while j < len(silent) and silent[j]: j += 1
            if j - i >= 9: runs.append((i+1, j))
            i = j
        else: i += 1
    interior = [r for r in runs if r[0] > 1 and r[1] < 2323]
    if len(interior) != 26: prob.append(f"interior silent runs {len(interior)} != 26: {interior}")
    # each findings gap, transformed, within bounds and matching a measured run
    def xf(f):  # source frame -> gen frame (first gen frame of that source frame)
        return f - sum(b-a+1 for a, b in cuts if b < f) + sum(n for af, n in inserts if af < f)
    for g in findings["gaps"]:
        a, b = g["silent_frames"]
        if b < a:  # zero pause: the insert itself is the gap
            ga = xf(a) - dict(inserts)[a-1]; gb = ga + dict(inserts)[a-1] - 1
        else:
            ga, gb = xf(a), xf(b)  # xf already subtracts cut frames before b
        secs = (gb-ga+1)/30
        lo, hi = g["floor_s"], g["ceiling_s"]
        if (lo and secs < lo-1e-9) or secs > hi+1e-9:
            prob.append(f"gap after {g['after']} {secs:.3f}s outside [{lo},{hi}]")
        if (ga, gb) not in interior:
            prob.append(f"gap after {g['after']} expected run {(ga,gb)} not measured")
    return prob

problems = check(voice, bed, mix, env)
print("main problems:", problems)

# join 5->6
step = np.abs(mix[0] - u5mix[-1]).max()
local = np.abs(np.diff(np.vstack([u5mix[-48000:], mix[:48000]]), axis=0)).max(axis=1)
print(f"join step {step:.6f} local p999 {np.percentile(local,99.9):.6f} max {local.max():.6f}")
print(f"env u5 last {env_u5[-1]:.6f} u6 first {env[0]:.6f} step dB {20*np.log10(env[0]/env_u5[-1]):.3f}")
print(f"u5 next_unit_in_sample {u5sound['next_unit_in_sample']} u6 in {sound['music_run']['in_sample']} out {sound['music_run']['out_sample']}")
# music level 0.5s windows across join (beds)
both = np.vstack([u5bed[-48000*4:], bed[:48000*4]])
lv = [20*np.log10(np.sqrt((both[i:i+24000]**2).mean())) for i in range(0, len(both)-24000, 24000)]
print("bed 0.5s levels across join dB:", [round(x,1) for x in lv])
print("drum flag:", sound.get("drum_pause_note"))
print("lengths frames:", len(voice)//SPF, "src", len(src_voice)//SPF, "env", len(env), "env_src", len(env_src))
print("fade windows:", FADES)
kept = MAP >= 0
diff = np.abs(voice[kept] - src_voice[MAP[kept]]).max(axis=1)
print("kept samples changed:", int((diff>0).sum()), "of", int(kept.sum()))
for f,a,b in SPANS:
    print(f"fill after f{f}: rms {20*np.log10(np.sqrt((voice[a:b]**2).mean())):.1f} dB peak {20*np.log10(np.abs(voice[a:b]).max()):.1f} dBFS")
expect = rec[IN:IN+len(bed)] * env[:,None]
print("bed vs run x env max LSB24:", np.abs(bed-expect).max()/LSB24)
print("mix-(voice+bed) max:", np.abs(mix-(voice+bed)).max())
print("peak mix dBFS:", 20*np.log10(np.abs(mix).max()))

# known-bads (in-memory copies only)
def plant(name, v, b, m, e):
    p = check(v, b, m, e)
    print(f"plant {name}: {'CAUGHT' if p else 'MISSED'} {p[:2]}")
v,b,m,e = voice.copy(), bed.copy(), mix.copy(), env.copy()
b2 = b.copy(); b2[1000000:] = b2[1000000-SPF:-SPF] if False else np.roll(b2[1000000:], SPF); plant("bed splice 1f", v, b2, v+b2, e)
b3 = b.copy(); t = np.linspace(0,1,48000)[:,None]; b3[:48000] = b3[:48000]*(1-t) + (rec[IN-48000:IN]*e[:48000,None])*t; plant("restart xfade", v, b3, v+b3, e)
v4 = voice.copy(); a = SPANS[0][1]; v4[a:SPANS[0][2]] *= 100; plant("loud fill x100", v4, b, v4+b, e)
v5 = voice.copy(); v5[160000:161600] = 0; plant("voiced frame silenced", v5, b, v5+b, e)
plant("extra pause frame", np.vstack([voice[:100000], np.zeros((SPF,2)), voice[100000:]]), b, m, e)
b6 = rec[IN-SPF:IN-SPF+len(bed)] * e[:,None]; plant("stale in-point 1f early", v, b6, v+b6, e)
m7 = mix.copy(); m7[2000000:2001000] += 0.1; plant("effect in mix", v, b, m7, e)
b8 = bed.copy(); b8[2000000:2001000] += 0.05; plant("effect in bed", v, b8, v+b8, e)
v9 = voice.copy(); a,bnd = SPANS[3][1], SPANS[3][2]; v9[a:bnd] = src_voice[MAP[a-21*SPF:a]] if False else 0.01; plant("zero-pause fill replaced loud", v9, b, v9+b, e)
e10 = env.copy(); e10[:48000] *= np.linspace(0.5,1,48000); plant("envelope restart dip", v, b, m, e10)
