#!/usr/bin/env python3
"""Reviewer census + unseen plants for REV-U4-MUSIC-AUDIT. Read-only."""
import importlib.util, json
from pathlib import Path
import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('audit', ROOT / 'work/u4-music-audit/audit.py')
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)

# Census: every file in the three candidate dirs, any extension, recursive.
dirs = ('clean-music', 'clean-music/units', 'unit4-ravi-v2/work/audio')
allfiles, globbed = [], []
for d in dirs:
    allfiles += sorted(str(p.relative_to(ROOT)) for p in (ROOT / d).rglob('*') if p.is_file())
    globbed += sorted(str(p.relative_to(ROOT)) for p in (ROOT / d).glob('*.wav'))
outside = [f for f in allfiles if f not in globbed]
print(f"census dirs {dirs}")
print(f"all files recursive {len(allfiles)} globbed wav {len(globbed)} count_outside {len(outside)}")
for f in outside:
    print(f"  outside {f}")

# Unseen spelling plants through classify_file (builder planted #2/CAPS/.bak).
for rel in ('clean-music/units/u4_clean_bed.wav', 'clean-music/units/u4-clean-bed.WAV',
            'clean-music/units/u4-clean-bed-2.wav', './clean-music/units/u4-clean-bed.wav',
            'clean-music/units/u4-clean-bed.wav ', 'clean-music/units/u4-clean-bed.flac'):
    print(f"PLANT classify {rel!r}: {A.classify_file(rel)[0]}")

# NaN plant through judge: a NaN residual row.
rows = [{'t_s': 0.0, 'resid_db': float('nan'), 'rms_db': float('nan')}]
flagged, low = A.judge(rows)
print(f"PLANT judge NaN row verdict {rows[0]['verdict']} flagged {len(flagged)}")

# Live bed dtype (can the live shape even hold NaN?).
sr, x = wavfile.read(str(A.U4_BED))
print(f"U4 bed dtype {x.dtype} sr {sr} shape {x.shape}")

# Join 4->5 crossfade: fit U5 head 1 s as a*rec[U5_P:] + b*rec[U4 end:] per channel.
plan = json.loads((ROOT / 'clean-music/logs/plan.json').read_text())
print(f"plan keys {sorted(plan)[:8]}")
print(f"plan xf mention: {[ (k, v) for k, v in plan.items() if 'xf' in str(k) or 'cross' in str(k) ]}")
_, rec = A.load(A.REC)
_, u5 = A.load(A.U5_BED)
n = 48000
for ch in range(2):
    M = np.column_stack([rec[A.U5_P:A.U5_P + n, ch], rec[11713935:11713935 + n, ch]])
    coef, *_ = np.linalg.lstsq(M, u5[:n, ch], rcond=None)
    resid = u5[:n, ch] - M @ coef
    print(f"U5 head ch{ch} coef_new {coef[0]:.4f} coef_u4tail {coef[1]:.4f} "
          f"resid_db {20*np.log10(np.sqrt(np.mean(resid**2))+1e-12):.1f}")
# Effects span covers segments t23.0 and t23.5; both bed verdicts from segments.csv logic.
_, bed = A.load(A.U4_BED)
rows = A.segments(bed, rec, A.U4_P); A.judge(rows)
for t in (23.0, 23.5):
    r = [r for r in rows if r['t_s'] == t][0]
    print(f"bed segment t {t} resid_db {r['resid_db']:.1f} verdict {r['verdict']}")
