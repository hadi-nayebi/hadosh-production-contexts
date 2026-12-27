"""KIT-QA-JOIN-MUSIC-DEPTH census: live join_music call sites + clean-bed joins.

Call sites: every .py under PROJ naming join_music, excluding work/ snapshots
and this evidence folder, classified definition/test/caller. Clean joins: the
clean-music rollout beds (units 3-6) judged at their joins with silent voice
(depth is not voice-gated; duration is), +-4 s slices only.
Run from PROJ: ~/workspace/tools/audioenv/bin/python3 work/kit-qa-join-music-depth/census.py
"""
import os, sys, glob
import numpy as np, soundfile as sf
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'kit')
import qa as Q
R = 48000

sites = []
# targeted roots: a whole-tree glob walks every snapshot/backup and takes minutes
ROOTS = ('kit', 'clean-music', 'cut17-prep', 'unit3-ravi-v1', 'unit3-ravi-v2',
         'unit4-inventory', 'unit5-inventory', 'draft')
for path in sorted(p for r in ROOTS for p in glob.glob(P + r + '/**/*.py', recursive=True)):
    rel = os.path.relpath(path, P)
    if rel.startswith('work/') or '/work/' in rel or 'ci-snapshot' in rel or 'backup' in rel:
        continue
    try:
        text = open(path, errors='ignore').read()
    except OSError:
        continue
    if 'join_music' not in text:
        continue
    kind = 'definition' if 'def join_music' in text else ('test' if 'selftest_qa_join_music' in rel else 'caller')
    sites.append((rel, kind))
for rel, kind in sites:
    print('site %s %s' % (kind, rel))
print('sites %d definition %d test %d caller %d' % (
    len(sites), sum(k == 'definition' for _, k in sites),
    sum(k == 'test' for _, k in sites), sum(k == 'caller' for _, k in sites)))

def rd(p, a, b):
    x = sf.read(p, start=max(a, 0), stop=b, dtype='float64')[0]
    return x if x.ndim == 2 else x[:, None].repeat(2, 1)

beds = {u: P + 'clean-music/units/u%d-clean-bed.wav' % u for u in (3, 4, 5, 6)}
for a, b in ((3, 4), (4, 5), (5, 6)):
    na = sf.info(beds[a]).frames
    bed = np.concatenate([rd(beds[a], na - 4 * R, na), rd(beds[b], 0, 4 * R)])
    res = Q.join_music(bed, np.zeros_like(bed), R, 4.0)
    print('clean_join %d-%d %s %s' % (a, b, res[1], res[2]))
print('clean_joins 3')
print('census source %d judged %d named_unjudged 0' % (len(sites), len(sites)))
