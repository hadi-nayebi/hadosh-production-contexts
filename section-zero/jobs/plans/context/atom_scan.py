#!/usr/bin/env python3
"""Lane C BUILD-NOW scan (Hadi 2026-12-11 20:07): find context items already checked/ready that can land atomically
on a beat's skeleton unit (muse/sz-next) without waiting for full plan-ready, and write one ATOM-<BEAT>-<n>
pending job per (beat, category). Re-run every loop: existing ATOM ids are never duplicated (idempotent).

  atom_scan.py           -> dry run (counts)
  atom_scan.py --write   -> job files in plans/jobs/ctx/ (rows continue the 3000-3999 layered range)
Categories (one ATOM per beat x category, best-sourced row):
  timing   pause before/after the voice measured in the cut (audio run time only)          not gated
  pulse    a pulse on a named object (signal on the skeleton, ≥0.5 s apart, 20 ms pre-onset)  not gated
  asset    an existing asset file (assets-intake / live assets) the beat's picture uses     gated if an OPEN gap names it
  space    background/space choice (table / void / window / sphere...)                       gated if an OPEN gap names it
  camera   a camera key measured in the cut                                                  gated if an OPEN gap names it
  text     on-screen text / label already decided                                            gated if an OPEN gap names it
"""
import os, re, sys, glob, json, collections, datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from completeness import num

P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
J = P + 'jobs/ctx/'
INTAKE = os.path.expanduser('~/workspace/section-zero/assets-intake/')
NOW = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
CAT = [
    ('timing', r'cut_gaps|silence before|pause before|gap before'),
    ('pulse', r'\bpulse'),
    ('camera', r'\bcamera\b.*\d{3}\.\d|\bcam(era)?[._ ](key|move|pose|path)'),
    ('space', r'\b(background|void|black space|sphere|window|tabletop|neon grid|local space|backdrop)\b'),
    ('text', r'on-screen text|\blabel\b|\bcaption\b|\btag\b'),
    ('asset', r'assets-intake/[\w./-]+\.(png|webp|jpg|mp4|webm|blend|glb|svg)'),
]
PICTURE = {'asset', 'space', 'camera', 'text'}
WHAT = {
    'timing': 'Set the pause before/after this beat\'s voice in its skeleton audio run to the cut-measured value (audio_runs time only; chain later beats by the same delta via build_skel.py, never time-stretch).',
    'pulse': 'Add one pulse signal for the named object on the skeleton (peak 20 ms before the stressed-syllable onset of the Ravi take, ≥0.5 s from any other pulse, only if the object is on screen).',
    'asset': 'Add the cited existing asset to the beat fragment (assets{} + one image/video node over the skeleton black, under the caption card), placed as the cited row says.',
    'space': 'Replace the skeleton black for this beat with the cited background/space (existing asset or the shared space3d), under the caption card.',
    'camera': 'Add the cited camera key (pose + time) for this beat to the JSON camera track of its picture node.',
    'text': 'Add the cited on-screen text/label as decided (asset image, handwritten style per the collection style sheet).',
}


def fm(t, k):
    m = re.search(rf'^{k}:\s*(.*)$', t, re.M)
    return m.group(1).strip().strip('"') if m else ''


def main():
    write = '--write' in sys.argv
    have = set()
    rows = [int(os.path.basename(f)[:-3]) for f in glob.glob(J + '[0-9]*.md') if os.path.basename(f)[:-3].isdigit()]
    for f in glob.glob(J + '*.md'):
        t = open(f, encoding='utf-8', errors='replace').read(3000)
        i = fm(t, 'id')
        if i.startswith('ATOM-'):
            have.add(fm(t, 'atom_key') or i)
    row = max([3000] + [r for r in rows if r < 4000]) + 1
    files = sorted((f for f in glob.glob(P + 'context/B*.md') if re.match(r'B\d', os.path.basename(f)) and '-ALT-' not in f),
                   key=lambda f: (num(os.path.basename(f)), os.path.basename(f)))
    out, per_cat, gated_n = [], collections.Counter(), 0
    for f in files:
        b = os.path.basename(f)[:-3]
        if num(b) < 40:
            continue   # B001-B039 are live builds: their picture goes through the vertical PLAN/EXECUTE path, not skeleton ATOMs
        L = open(f, encoding='utf-8', errors='replace').read().splitlines()
        opens = ' '.join(l.lower() for l in L if re.search(r'\bOPEN\b|BLOCKS PLAN|needs Hadi', l))
        n = 0
        for cat, rx in CAT:
            best = None
            for ln, l in enumerate(L, 1):
                if not re.search(r'maturity:\s*(checked|ready)', l) or 'OPEN' in l[:30]:
                    continue
                if not re.search(rx, l, re.I):
                    continue
                if cat == 'asset':
                    m = re.search(CAT[-1][1], l)
                    if not m or not os.path.exists(os.path.expanduser('~/workspace/section-zero/') + m.group(0)):
                        continue
                score = ('ready' in l) * 2 + ('reviewed' in l) + ('src:' in l)
                if not best or score > best[0]:
                    best = (score, ln, l)
            if not best:
                continue
            key = f'ATOM-{b}-{cat}'
            if key in have:
                continue
            words = set(re.findall(r'[a-z]{5,}', best[2].lower()[:200])) - {'maturity', 'checked', 'reviewed', 'source', 'ready'}
            gated = cat in PICTURE and any(w in opens for w in list(words)[:12])
            n += 1
            jid = f'ATOM-{b}-{n}'
            gated_n += gated
            per_cat[cat] += 1
            src = best[2].strip()[:600].replace('\n', ' ')
            body = f"""---
id: {jid}
atom_key: {key}
row: {row}
beat: "{b}"
family: ATOM-{cat}
stage: execute
status: pending
owner: ravi
updated: "{NOW}"
attempts: 0
tier: T1
gate: {'open-gap (check the OPEN line in the beat file; decide or leave)' if gated else 'none'}
branch: muse/sz-next
expected_min: 3
report:
---

pending {NOW[11:]} LAYERED Lane C BUILD-NOW (Hadi 20:07): one surgical change to {b}'s SKELETON unit on staging branch muse/sz-next (serialized: one video writer at a time, rebase on the current head, fragment files touch only their own beats), from context that is already {('ready' if 'ready' in best[2] else 'checked')}.
Requires: SKEL-{b} landed on muse/sz-next (check the fragment holds beat {b}); otherwise leave pending.
Change ({cat}): {WHAT[cat]}
Source (cite in the JSON `why`): plans/context/{b}.md:{best[1]} — {src}
Verify: tools/validate_scene.py 0 errors; render one still at 390 px wide at the change time (system/capture/review.py --time, --scale) and attach its path in report; identity render (2 renders, framemd5 equal) for picture changes. Everything in JSON/assets, nothing in the player; never edit b036-040.json. One commit on muse/sz-next under this id (Git Data API, ≤300 calls/h), then one jobcommit.py enqueue for this job file.
"""
            out.append((row, body)); row += 1
    if write:
        for r, body in out:
            p = J + f'{r}.md'
            assert not os.path.exists(p), p
            open(p, 'w', encoding='utf-8').write(body)
    print(json.dumps({'created' if write else 'would_create': len(out), 'rows': [out[0][0], out[-1][0]] if out else None,
                      'per_category': dict(per_cat), 'gated_by_open_gap': gated_n}))


if __name__ == '__main__':
    main()
