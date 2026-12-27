"""KIT-QA-JOIN-MUSIC-DEPTH probe: every join the job names, judged by kit qa.join_music.

Reads only +-4 s slices around each join (soundfile start/stop), never whole beds.
Run from PROJ: ~/workspace/tools/audioenv/bin/python3 work/kit-qa-join-music-depth/probe.py
"""
import os, sys, json
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit')
import qa as Q
R, SPF = 48000, 1600
N1, N12 = 1356 * SPF, 4104 * SPF
WIN = 4 * R


def rd(p, a, b):
    x = sf.read(p, start=max(a, 0), stop=b, dtype='float64')[0]
    return x if x.ndim == 2 else x[:, None].repeat(2, 1)


def slice_join(parts, join_sample):
    """parts: [(path, film_start_sample)] covering join_sample; returns (bed, voice, join_s_in_slice)
    built from the +-4 s window only. Voice parts use the same layout with voice paths."""
    lo, hi = join_sample - WIN, join_sample + WIN
    out = []
    for i, (path, start) in enumerate(parts):
        end = parts[i + 1][1] if i + 1 < len(parts) else hi
        a, b = max(lo, start), min(hi, end)
        if b <= a:
            continue
        seg = rd(path, a - start, b - start)
        out.append((a - lo, seg))
    n = hi - lo
    buf = np.zeros((n, 2))
    for off, seg in out:
        buf[off:off + len(seg)] += seg[:n - off]
    return buf


FB = P + 'cut16-build/work/film-bed.wav'
FV = P + 'cut16-build/work/film-voice.wav'
U3B = P + 'unit3-build/audio/u3-gen-music-bed.wav'
U3 = P + 'unit3-build/audio/u3-gen.wav'
PUB = P + 'unit1-final/out/work/u12-mix.wav'

# (name, bed parts, voice parts, join sample, required verdict)
# Cut 16 unit boundaries (frames): 0,1356,4104,8249,10157,13232,15572 (cut16 qa_audio B).
B = [f * SPF for f in (0, 1356, 4104, 8249, 10157, 13232, 15572)]
CASES = [
    ('cut16_1_2_locked', [(FB, 0)], [(FV, 0)], B[1], 'pass'),
    ('delivered_2_3', [(FB, 0), (U3B, N12)], [(FV, 0)], N12, 'pass'),
    ('cut16_2_3', [(FB, 0)], [(FV, 0)], B[2], 'pass'),
    ('cut16_3_4', [(FB, 0)], [(FV, 0)], B[3], 'pass'),
    ('cut16_4_5', [(FB, 0)], [(FV, 0)], B[4], 'pass'),
    # published faded Units 1-2 mix minus the (untouched) voice, then Unit 3 bed: REV-U3-AUDIO known-bad.
    ('published_faded_2_3', None, [(FV, 0)], N12, 'fail'),
    ('cut15_1_2', None, [(FV, 0)], B[1], 'fail'),
    ('cut16_5_6_dip', [(FB, 0)], [(FV, 0)], B[5], 'fail'),
]


def bed_for(name, parts, join):
    if name == 'published_faded_2_3':
        mix = slice_join([(PUB, 0), (U3, N12)], join)
        voi = slice_join([(FV, 0)], join)
        # after the join the delivered bed is the Unit 3 bed; before it, published mix minus voice
        bed = mix - voi
        bed[WIN:] = slice_join([(U3B, N12)], join)[WIN:]
        return bed
    if name == 'cut15_1_2':
        # Cut 15 mix (Mix-01+Mix-02 FLACs) minus Cut 16 voice (voice identical, cut16 qa_audio).
        m1 = P + 'work/cut15/Audio/Mix-01.flac'
        m2 = P + 'work/cut15/Audio/Mix-02.flac'
        n_m1 = sf.info(m1).frames
        mix = slice_join([(m1, 0), (m2, n_m1)], join)
        return mix - slice_join([(FV, 0)], join)
    return slice_join(parts, join)


def depth_stats(bed):
    b = bed.mean(1)
    lv = [float(20 * np.log10(np.sqrt((b[i:i + 4800] ** 2).mean()) + 1e-12))
          for i in range(0, len(b) - 4799, 4800)]
    def longest(thr):
        best = cur = 0
        for v in lv:
            cur = cur + 1 if v < thr else 0
            best = max(best, cur)
        return round(best * 0.1, 1)
    return dict(min_db_100ms=round(min(lv), 1), median_db_100ms=round(float(np.median(lv)), 1),
                longest_below_m55_s=longest(-55.0), longest_below_m65_s=longest(-65.0),
                drop_below_median_db=round(float(np.median(lv)) - min(lv), 1))


rows = []
for name, parts, vparts, join, want in CASES:
    bed = bed_for(name, parts, join)
    voi = slice_join(vparts, join)
    if name == 'delivered_2_3':
        # voice after join = u3 mix - u3 bed, only the +4 s half matters
        u3v = slice_join([(U3, N12)], join) - slice_join([(U3B, N12)], join)
        voi[WIN:] = u3v[WIN:]
    res = Q.join_music(bed, voi, R, WIN / R)
    row = dict(case=name, join_s=round(join / R, 3), required=want, verdict=res[1],
               evidence=res[2], **depth_stats(bed))
    row['ok'] = res[1] == want
    rows.append(row)
    print(json.dumps(row))
print('cases %d ok %d wrong %d' % (len(rows), sum(r['ok'] for r in rows), sum(not r['ok'] for r in rows)))
json.dump(rows, open(P + 'work/kit-qa-join-music-depth/cases.json', 'w'), indent=1)
