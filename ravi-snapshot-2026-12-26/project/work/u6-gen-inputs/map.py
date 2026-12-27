"""U6-GEN-INPUTS retime frame map. Plain Python, read-only.
Two maps, both voice-exact (picture and voice move together; music never moves):
  A. Cut 16 (2,340 f) -> v5g reference (2,346 f): the v1 pause edits, primary source
     unit6-ravi-v1/logs/pauses.json [[365,+17],[1613,-11]] (insert 17 after F365, remove F1614-1624).
  B. v5g reference -> GEN (proposed, must-fix): silences over the researched pause ceiling, measured on the
     v5b voice track by findings.py (findings.json voice_gaps.over), each cut to its ceiling from the MIDDLE
     of the silence; silences under the researched floor (voice_gaps.under, MF-REV1) get a voice-only
     room-tone insert to the floor, inserted mid-silence (just before the next word when there is no
     silence at all). Removed frames collapse onto the first kept frame after the cut.
Writes table.csv (Cut16 inventory rows U6-01..; v5g families; word onsets) and retime.json.
Run (cwd PROJ): render-slot/cpulock --job U6-GEN-INPUTS -- nice -n 15 python3 work/u6-gen-inputs/map.py
"""
import json, os, re, csv, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
PAUSES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, 'unit6-ravi-v1/logs/pauses.json')
FIND = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'findings.json')
INVMD = os.path.join(PROJ, 'unit6-inventory/unit6-inventory.md')
INV = os.path.join(HERE, 'inventory.json')
WORDS = os.path.join(PROJ, 'origin-grid/timing/words-u6.json')
CUT16, V5G = 2340, 2346


def refuse(m):
    print('REFUSE:', m); sys.exit(2)


edits = json.load(open(PAUSES))
if not (isinstance(edits, list) and all(isinstance(e, list) and len(e) == 2 and all(isinstance(x, int) for x in e) for e in edits)):
    refuse('pauses.json shape')
if CUT16 + sum(e[1] for e in edits) != V5G:
    refuse('Cut16 %d + edits %d != v5g %d' % (CUT16, sum(e[1] for e in edits), V5G))


def a_map(f):
    """Cut16 frame -> v5g frame. +n inserts n frames after F; -n removes F+1..F+n."""
    out = f
    for at, dl in edits:
        if dl > 0 and f > at:
            out += dl
        if dl < 0:
            if at < f <= at - dl:
                return None  # removed frame
            if f > at - dl:
                out += dl
    return out


fd = json.load(open(FIND))
over = fd['voice_gaps']['over']
cuts = []
for g in over:
    s0, s1 = g['silent_frames']; n = g['cut_to_ceiling_frames']
    if n <= 0 or n > (s1 - s0 + 1):
        refuse('bad cut %s' % g)
    mid = (s0 + s1) // 2
    c0 = mid - n // 2
    cuts.append(dict(remove=[c0, c0 + n - 1], frames=n, silence=[s0, s1], seconds_before=g['seconds'],
                     seconds_after=round((s1 - s0 + 1 - n) / 30, 2), after=g['after'], before=g['before']))
cuts.sort(key=lambda c: c['remove'][0])
inserts = []
for g in fd['voice_gaps'].get('under', []):
    s0, s1 = g['silent_frames']; n = g['insert_to_floor_frames']; length = max(0, s1 - s0 + 1)
    if n <= 0 or length + n < round(g['floor_s'] * 30):
        refuse('bad insert %s' % g)
    at = (s0 + s1) // 2 if length else s0 - 1  # inserted frames sit after v5g frame `at`
    inserts.append(dict(insert_after=at, frames=n, silence=[s0, s1], seconds_before=g['seconds'],
                        seconds_after=round((length + n) / 30, 2), after=g['after'], before=g['before'],
                        floor_s=g['floor_s']))
inserts.sort(key=lambda c: c['insert_after'])
GEN = V5G - sum(c['frames'] for c in cuts) + sum(c['frames'] for c in inserts)
# Camera swing to the houseboat: v5g f1322-1474 (CHANGES.md item 32, Hadi chose 'slow it'; dump: camera
# rotation first change 1322). A pure cut inside it would speed the swing back up, so rows touching it are
# CANNOT PLACE by this map: the build keeps the swing speed and lets it run under 'That little step...'.
SWING = (1322, 1474)


def note(v0, v1):
    if v0 is None or v1 is None:
        return 'removed in map A'
    if (SWING[0] <= v0 <= SWING[1] or SWING[0] <= v1 <= SWING[1]) and any(c['remove'][0] >= SWING[0] and c['remove'][1] <= SWING[1] for c in cuts):
        return 'CANNOT PLACE by cut: inside camera swing f1322-1474 (keep swing speed, run under narration)'
    return ''


def b_map(f):
    out = f
    for c in cuts:
        a, b = c['remove']
        if a <= f <= b:
            return b_map(b + 1) if b + 1 <= V5G else None
        if f > b:
            out -= c['frames']
    for c in inserts:
        if f > c['insert_after']:
            out += c['frames']
    return out


# ---- rows
rows = []
txt = open(INVMD).read()
for m in re.finditer(r'^\|(U6-\d\d) \| ([^|]+)\|([^|]+)\| F(\d+)(?:-(\d+))? \|', txt, re.M):
    rid, cat, what, f0, f1 = m.group(1), m.group(2).strip(), m.group(3).strip(), int(m.group(4)), int(m.group(5) or m.group(4))
    v0, v1 = a_map(f0), a_map(f1)
    rows.append(dict(source='cut16-inventory', item=rid, what=(cat + ': ' + what)[:90], cut16_first=f0, cut16_last=f1,
                     v5g_first=v0, v5g_last=v1, gen_first=b_map(v0) if v0 else None, gen_last=b_map(v1) if v1 else None,
                     note=note(v0, v1), copy_verbatim_ok=(f0 == v0 == (b_map(v0) if v0 else None) and f1 == v1 == (b_map(v1) if v1 else None))))
n_inv = len(rows)
if n_inv < 40:
    refuse('parsed only %d Cut16 inventory rows' % n_inv)
inv = json.load(open(INV))
for g in inv['families']:
    rows.append(dict(source='v5g-family', item=g['coll'][:4].strip() + ' ' + g['family'], what='n=%d' % g['n'],
                     cut16_first=None, cut16_last=None, v5g_first=g['first'], v5g_last=g['last'],
                     gen_first=b_map(g['first']), gen_last=b_map(g['last']), note=note(g['first'], g['last']),
                     copy_verbatim_ok=(g['first'] == b_map(g['first']) and g['last'] == b_map(g['last']))))
words = json.load(open(WORDS))
for w in words:
    rows.append(dict(source='word', item=w['w'], what='', cut16_first=None, cut16_last=None, v5g_first=w['f0'],
                     v5g_last=w['f1'], gen_first=b_map(w['f0']), gen_last=b_map(w['f1']), note=note(w['f0'], w['f1']),
                     copy_verbatim_ok=w['f0'] == b_map(w['f0'])))
with open(os.path.join(HERE, 'table.csv'), 'w', newline='') as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)

# proofs
proof = []
# A: v1's own retime proof frames: Cut16 F365 hold -> v5g 365..382 are the hold, F366 -> 383
proof.append(('A Cut16 F366 -> v5g 383', a_map(366) == 383))
proof.append(('A Cut16 F1614 removed', a_map(1614) is None))
proof.append(('A Cut16 F1625 -> v5g 1631', a_map(1625) == 1625 + 17 - 11))
proof.append(('A Cut16 F2340 -> v5g 2346', a_map(2340) == 2346))
# B: no voice frame is removed (every cut lies inside a measured silence), word order preserved
vf = [w['f0'] for w in words]
proof.append(('B every cut inside its silence', all(c['silence'][0] <= c['remove'][0] and c['remove'][1] <= c['silence'][1] for c in cuts)))
gm = [b_map(f) for f in vf]
proof.append(('B word onsets keep order', all(a <= b for a, b in zip(gm, gm[1:]))))
proof.append(('B last frame -> GEN length', b_map(V5G) == GEN))
proof.append(('B each gap now within its ceiling', all(c['seconds_after'] <= (1.65 if c['after'] and c['after'].endswith('?') else 1.5) for c in cuts)))
proof.append(('B each under-floor gap now at its floor', all(c['seconds_after'] >= c['floor_s'] - 1e-9 for c in inserts)))
proof.append(('B inserts are voice-only (inside silence or at a zero-pause boundary)',
              all(c['silence'][0] - 1 <= c['insert_after'] <= c['silence'][1] for c in inserts)))
ok = all(p[1] for p in proof)
json.dump(dict(job='U6-GEN-INPUTS-2', map_A=dict(edits=edits, cut16=CUT16, v5g=V5G),
               map_B=dict(cuts=cuts, inserts=inserts, v5g=V5G, gen=GEN,
                          rule='new(f) = f - sum(frames of cuts ending before f) '
                               '+ sum(frames of inserts with insert_after < f); '
                               'a removed frame maps to the first kept frame after its cut'),
               proof=proof, rows=len(rows), inventory_rows=n_inv,
               verbatim_wrong=sum(1 for r in rows if not r['copy_verbatim_ok'])), open(os.path.join(HERE, 'retime.json'), 'w'), indent=1)
print('MAP A Cut16 -> v5g edits', edits)
print('MAP B v5g -> GEN cuts (proposed must-fix):')
for c in cuts:
    print('   remove f%d-%d (%d f) in silence f%d-%d after %r before %r: %.2fs -> %.2fs' % (
        c['remove'][0], c['remove'][1], c['frames'], c['silence'][0], c['silence'][1], c['after'], c['before'],
        c['seconds_before'], c['seconds_after']))
for c in inserts:
    print('   insert %d f after f%d in silence f%d-%d after %r before %r: %.2fs -> %.2fs (floor %.2fs)' % (
        c['frames'], c['insert_after'], c['silence'][0], c['silence'][1], c['after'], c['before'],
        c['seconds_before'], c['seconds_after'], c['floor_s']))
print('GEN length', GEN, 'frames =', round(GEN / 30, 2), 's (cuts -%d, inserts +%d)' % (
    sum(c['frames'] for c in cuts), sum(c['frames'] for c in inserts)))
for p in proof:
    print('PROOF', 'PASS' if p[1] else 'FAIL', p[0])
print('ROWS', len(rows), 'inventory rows', n_inv, 'verbatim copy wrong on', sum(1 for r in rows if not r['copy_verbatim_ok']),
      'of', len(rows), '(inventory rows wrong: %d of %d)' % (sum(1 for r in rows[:n_inv] if not r['copy_verbatim_ok']), n_inv))
print('CANNOT PLACE rows', sum(1 for r in rows if r['note'].startswith('CANNOT')))
print('MAP OK' if ok else 'MAP FAIL')
sys.exit(0 if ok else 1)
