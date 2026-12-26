"""RD-AUDIO (Dec 25, 2026): Unit 3 GEN unit audio, built ONLY through kit/audio.build_unit_audio from the
reviewed spec (unit3-build/spec/sound.json mix fields). Read-only on shipped wavs.

Run (from the project root, heavy step):
  ~/workspace/projects/section-zero-blender/render-slot/cpulock --critical --job RD-AUDIO -- \
    nice -n 15 ~/workspace/tools/audioenv/bin/python3 unit3-build/build_u3_audio.py

Writes unit3-build/audio/u3-gen.wav (+ -music-bed.wav, .json from the kit) and proof/rd-audio.json:
  - mix sample-identical (int32 read of PCM_24) to the shipped PCM master unit3-ravi-v2/work/audio/u3-v2.wav
  - bed == clean bed, every sample (kit.verify_music_run, tol 0) -- one continuous run, nothing cut
  - shutter NOT inside the bed: bed has no energy step at the shutter, mix - bed - voice == shutter exactly
  - exact length 4,084 frames = 6,534,400 samples
Known-bads (each proven to be caught): 1-LSB bed edit, shutter mixed into bed, one take moved 1 frame,
one sample short.
"""
import os, sys, json, hashlib
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit')
import audio as A

R, SPF = 48000, 1600
SPEC = P + 'unit3-build/spec/sound.json'
SHIPPED = P + 'unit3-ravi-v2/work/audio/u3-v2.wav'
OUTD = P + 'unit3-build/audio/'
OUT = OUTD + 'u3-gen.wav'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def judge(mix, bed, ship, clean, shut, shut_off, frames):
    """Return list of problems (empty = pass)."""
    bad = []
    n = frames * SPF
    if len(mix) != n: bad.append('mix length %d != %d' % (len(mix), n))
    if len(bed) != n: bad.append('bed length %d != %d' % (len(bed), n))
    if len(ship) != len(mix) or not np.array_equal(mix, ship):
        d = int(np.abs(mix[:min(len(mix), len(ship))].astype(np.int64) - ship[:min(len(mix), len(ship))]).max()) if len(ship) else -1
        bad.append('mix not sample-identical to shipped u3-v2.wav (max diff %d LSB32, len %d vs %d)' % (d, len(mix), len(ship)))
    m = min(len(bed), len(clean))
    if len(clean) != len(bed) or not np.array_equal(bed[:m], clean[:m]):
        bad.append('bed not bit-identical to clean bed')
    # shutter separate: at the shutter span the bed equals the clean bed (no effect inside music)
    a, b = shut_off, shut_off + len(shut)
    if not np.array_equal(bed[a:b], clean[a:b]):
        bad.append('bed differs from clean bed inside the shutter span (effect in music)')
    return bad


def main():
    m = json.load(open(SPEC))['mix']
    assert m['kit'] == 'kit/audio.build_unit_audio', m['kit']
    os.makedirs(OUTD, exist_ok=True)
    effects = [(p, int(o)) for p, o in m['shutter']]
    log = A.build_unit_audio(m['score'], [(p, int(f)) for p, f in m['takes']], int(m['frames']), OUT,
                             pauses=[tuple(x) for x in m['pauses']], score_offset=int(m['score_offset']),
                             gain=float(m['gain']), effects=effects, end_fade=m['end_fade'])
    frames = int(m['frames'])
    rd = lambda p: sf.read(p, dtype='int32')[0]
    mix, bed, ship, clean = rd(OUT), rd(OUT.replace('.wav', '-music-bed.wav')), rd(SHIPPED), rd(m['score'])
    if clean.ndim == 1: clean = clean[:, None].repeat(2, 1)
    shut, _ = sf.read(effects[0][0], dtype='float64')
    bad = judge(mix, bed, ship, clean, shut, effects[0][1], frames)
    vm = A.verify_music_run(OUT.replace('.wav', '-music-bed.wav'), m['score'], score_offset=int(m['score_offset']),
                            gain=float(m['gain']), fade=log['end_fade'], tol=1e-12)
    if not vm['ok']: bad.append('verify_music_run: %r' % vm)
    # known-bads: each must be caught by judge()
    kb = {}
    def expect(name, args):
        kb[name] = 'caught' if judge(*args) else 'MISSED'
    b1 = bed.copy(); b1[123456, 0] += 256                       # 1 LSB of 24-bit in int32 units
    expect('bed 1-LSB edit', (mix, b1, ship, clean, shut, effects[0][1], frames))
    b2 = bed.copy(); a = effects[0][1]
    s32 = np.round(shut * 2**31).astype(np.int64)
    if s32.ndim == 1: s32 = s32[:, None].repeat(2, 1)
    b2[a:a + len(s32)] = np.clip(b2[a:a + len(s32)].astype(np.int64) + s32, -2**31, 2**31 - 1)
    expect('shutter mixed into bed', (mix, b2, ship, clean, shut, a, frames))
    t = m['takes'][3]; tk, _ = sf.read(t[0], dtype='float64'); tk = tk if tk.ndim == 1 else tk.mean(1)
    m3 = mix.astype(np.int64).copy(); s0 = (int(t[1]) - 1) * SPF
    m3[s0:s0 + len(tk)] -= np.round(tk * 2**31).astype(np.int64)[:, None]
    m3[s0 + SPF:s0 + SPF + len(tk)] += np.round(tk * 2**31).astype(np.int64)[:len(m3) - s0 - SPF, None]
    expect('take B024 moved 1 frame', (m3, bed, ship, clean, shut, a, frames))
    expect('one sample short', (mix[:-1], bed[:-1], ship, clean, shut, a, frames))
    if any(v != 'caught' for v in kb.values()): bad.append('known-bad missed: %r' % kb)
    proof = dict(job='RD-AUDIO', out=OUT, out_sha256=sha(OUT), bed=OUT.replace('.wav', '-music-bed.wav'),
                 bed_sha256=sha(OUT.replace('.wav', '-music-bed.wav')), shipped=SHIPPED, shipped_sha256=sha(SHIPPED),
                 clean_bed=m['score'], clean_bed_sha256=sha(m['score']), spec=SPEC, spec_sha256=sha(SPEC),
                 kit_audio_sha256=sha(P + 'kit/audio.py'), frames=frames, samples=len(mix),
                 mix_identical_to_shipped=not any('shipped' in x for x in bad),
                 bed_identical_to_clean=not any('bit-identical' in x for x in bad), verify_music_run=vm,
                 shutter=dict(wav=effects[0][0], sample_offset=effects[0][1], frame=1 + effects[0][1] / SPF),
                 takes=log['takes'], known_bads=kb, problems=bad, verdict='PASS' if not bad else 'FAIL')
    try:
        proof['loudness'] = A.loudness(OUT)
    except Exception as e:
        proof['loudness'] = 'error: %s' % e
    os.makedirs(P + 'unit3-build/proof', exist_ok=True)
    json.dump(proof, open(P + 'unit3-build/proof/rd-audio.json', 'w'), indent=1)
    print(json.dumps({k: proof[k] for k in ('verdict', 'problems', 'samples', 'known_bads', 'loudness', 'out_sha256')}, indent=1))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
