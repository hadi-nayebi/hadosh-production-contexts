"""Assemble a Chapter 2 listening excerpt from continuous music and approved voice sources.

Times are chapter seconds. The final passage starts at 142.0 s including its first
sample and ends at 249.0 + SHIFT/30 exclusive. Source stems are kept unfaded.
"""
import csv
import hashlib
import json
from pathlib import Path
import subprocess as sp
import numpy as np
from script3 import R, sample, clip, decode, h

START = 142
ORIGINAL_END = 249
FPS = 30
SHIFT = 636
TAKES = Path("rev/takes")
OUT = Path("rev/sound")
OLD = Path("r3/sound")
BGM = Path("r2/sound/media/Bed.flac")
# (take, speech onset, pairs of natural low-energy centers and extra silence).
# No word, pause or score is stretched. The grouping order matters.
PLAN = [
    ("route",    161.63, [(3.22,.34), (4.75,.54), (6.50,.38)]),
    ("setup",    185.01, [(1.55,.35), (2.25,.39), (3.26,.40)]),
    ("weigh",    192.09, [(2.54,.20)]),
    ("blocks",   197.19, [(3.24,.26)]),
    ("split",    202.82, []),
    ("twins",    206.45, [(3.19,.30)]),
    ("heat",     211.68, [(1.98,.34)]),
    ("gather",   216.43, [(1.63,.29)]),
    ("cluster",  221.23, [(2.87,.40)]),
    ("wood",     227.34, []),
    ("estimate", 234.51, []),
    ("transfer", 240.73, [(1.37,.26)]),
    ("others",   247.05, []),
]


def write_flac(name, samples):
    target = OUT / (name + '.flac')
    tmp = target.with_suffix('.temp.flac')
    pcm = np.ascontiguousarray(samples, dtype='<i2').reshape(len(samples), -1)
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','s16le','-ar',str(R),'-ac',str(pcm.shape[1]),
            '-i','-','-c:a','flac','-compression_level','6',tmp], input=pcm.tobytes(), check=True)
    assert np.array_equal(pcm, decode(tmp, pcm.shape[1])), name
    tmp.replace(target)
    return h(pcm)


def make():
    assert R == 48000 and R % FPS == 0
    length = (ORIGINAL_END - START) * FPS + SHIFT
    n = length * (R // FPS)
    start = sample(START)
    end = start + n
    voice = np.zeros(n, '<i2')
    occupied = np.zeros(n, bool)
    records = {r['k']: r for source in ('first.json','extras.json')
               for r in json.loads((TAKES/source).read_text())}
    source = decode(OLD/'Voice-A.flac')[:,0]
    with open(OLD/'cues-A.csv', newline='') as stream:
        original = list(csv.DictReader(stream))
    cues = []
    for lo, hi, shift in [(142,161.25,0), (171.65,184.36,0), (229,249,SHIFT)]:
        a, b = sample(lo), sample(hi)
        off = shift * (R // FPS)
        segment = slice(a+off-start, b+off-start)
        assert not occupied[segment].any()
        assert not source[a:a+100].any() and not source[b-100:b].any()
        voice[segment] = source[a:b]
        occupied[segment] = True
        for row in original:
            i, j = int(row['start_sample']), int(row['stop_sample'])
            if row['kind']=='speech' and i < b and j > a:
                assert a <= i < j <= b
                cues.append(dict(name=row['source_id'],text=row['text'],start=(i+off)/R,end=(j+off)/R))
    for key, t, pauses in PLAN:
        take = TAKES/(key+'.wav')
        assert hashlib.sha256(take.read_bytes()).hexdigest() == records[key]['sha256'], key
        pcm, lead, duration = clip(take, pauses)
        pos = sample(t) - lead - start
        segment = slice(pos, pos+len(pcm))
        assert pos >= 0 and pos+len(pcm) <= n and not occupied[segment].any(), key
        voice[segment] = pcm
        occupied[segment] = True
        cues.append(dict(name=key, text=records[key]['text'], start=t, end=(sample(t)+duration)/R))
    cues.sort(key=lambda r:r['start'])
    last = START
    for row in cues:
        gap = row['start'] - last
        print(row['name'], row['start'], row['end'], round(gap, 4))
        assert .55 < gap < 1.65, row
        last = row['end']
    assert len(cues) == len(PLAN) + 10 and last < end / R
    (OUT.parent/'cues4.json').write_text(json.dumps(cues,indent=2,ensure_ascii=False)+'\n')
    (OUT.parent/'timing.json').write_text(json.dumps({'SHIFT':SHIFT,'fps':FPS,'frames':length,
                                                    'start':START,'end':end/R,'rate':R,'samples':n},indent=2)+'\n')
    music = decode(BGM, 2)[start:end]
    assert music.shape == (n, 2)
    mix = music.astype('i4') + voice[:,None]
    vrange = [int(mix.min()), int(mix.max())]
    assert np.abs(mix).max() < 32767, vrange
    fade = np.linspace(0,1,sample(.18))[:,None]
    edge = len(fade)
    mix[:edge] = np.rint(mix[:edge]*fade)
    mix[-edge:] = np.rint(mix[-edge:]*fade[::-1])
    assert np.array_equal(mix[edge:-edge]-voice[edge:-edge,None],music[edge:-edge])
    pcm = {}
    OUT.mkdir(exist_ok=True)
    for name, samples in [('Passage',mix),('Voice',voice),('Bed',music)]:
        pcm[name] = write_flac(name,samples)
    receipt = dict(pcm_sha256=pcm,unfaded_mix_range=vrange,edge_fade_samples=edge,
                   music_interval_48k=[start,end],voice_source='Voice-A.flac',
                   used=[r[0] for r in PLAN],pcm_equal_to_stems_away_from_edges=True)
    (OUT/'proof.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__ == '__main__':
    make()
