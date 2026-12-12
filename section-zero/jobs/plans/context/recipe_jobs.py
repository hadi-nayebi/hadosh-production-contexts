#!/usr/bin/env python3
"""LAYERED-BUILD Lane A (Hadi 2026-12-11 20:00): create RECIPE-<row> job files for every beat's
exact missing plan-ready rows (completeness.py needed_missing), cheapest rows first.

  recipe_jobs.py            -> dry run, prints counts per ARC step / row / owner
  recipe_jobs.py --write    -> writes plans/jobs/ctx/<row>.md (rows from 3001 up, reserved range)

Skips a (beat,row) when a live job (pending/claimed/running/done-unreviewed) of the matching family
already exists for that beat. Style is per COLLECTION (one sheet per collection + cite in each beat).
Owner split follows NOEMA-5050-1906: noema owns B041-B048, chatgpt rows B004-B035 and B049-B068;
everything else ravi; then balanced toward 50/50 by alternating ravi-default rows on B069+.
"""
import os, re, sys, glob, json, collections, datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from completeness import detail, num

P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
J = P + 'jobs/ctx/'
NOW = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
FAM = {'clock': ('CLK',), 'cut': ('C',), 'frames': ('P',), 'live': ('L',), 'chatgpt': ('W', 'CODE'),
       'hadi': ('H', 'H2'), 'style': ('STYLE',), 'audio': ('AUD',), 'assets': ('ASSET',), 'handoff': ('HAND',)}
# measured median minutes per family (review.minutes, jobstats, 2026-12-11 20:05)
MIN = {'chatgpt': 1.4, 'assets': 1.6, 'style': 1.6, 'live': 1.7, 'clock': 2.0, 'handoff': 2.0,
       'hadi': 2.4, 'frames': 2.4, 'audio': 3.0, 'cut': 3.4}
ORDER = sorted(MIN, key=MIN.get)
LIVE = {'pending', 'claimed', 'running', 'done-unreviewed'}
HOW = {
 'clock': 'Add a ## CLOCK row citing CLOCK.md with the measured cut voice start/end (xxx.xx) for this beat. If CLOCK.md has no row for this beat, measure it first from the cut (faster-whisper word times, +0.10 s offset, method in CLOCK.md header) and append the CLOCK.md row in the same commit.',
 'cut': 'Fill ## EVENTS with >=5 table rows: what the cut shows every 0.5 s across this beat (review-cut-2e35928.mp4, aligned on voice start from CLOCK.md), each row time | what changes | src.',
 'frames': 'Add >=3 lines comparing OUR player frames (CTX-P- tag, ours@<film time>) with the cut at the same seconds (render with system/capture/review.py).',
 'live': 'Add >=3 ## STABLE rows citing the live JSON (fragment file, node/prim id, film time ddd.dd) of what this beat shows in the live film now.',
 'chatgpt': 'Add >=3 PROPOSED/PICTURE rows with src: pointing into ChatGPT intake (assets-intake/<package>/<file>.py:<line> or its json), mapped by NARRATION, never ChatGPT beat number.',
 'hadi': 'Write ## HADI rows: Hadi\'s own dated words about this beat (Doc comments via doc_comments.py, main-chat transcript, walkthrough 13:52, ARC 16:35/16:47/17:29) — or an explicit "none found" row with the searches you ran.',
 'style': 'Write context/<collection>.style.md for this collection (camera, arrows, labels, material stage, light, palette — measured from cut frames + ChatGPT code, copy the shape of b036-040.style.md) and add a cite line "style: <collection>.style.md" to every beat file in the collection.',
 'audio': 'Write ## AUDIO with >=3 rows: voice take (asset, duration, words timing), music/score bar position, pulses on spoken mentions (peak 20 ms before stressed syllable), SFX (none except shutter at photo moments).',
 'assets': 'Write ## ASSETS with >=3 rows: every asset the picture needs (existing file path in assets-intake / live assets, or MISSING + how to make it), material stage per MATERIAL_PROGRESSION.md.',
 'handoff': 'Write ## HANDOFF with >=2 rows: what this beat receives from the previous beat and passes to the next (props on screen, camera pose, colours), consistent with neighbour beat files.',
}


def fmval(t, k):
    m = re.search(rf'^{k}:\s*(.*)$', t, re.M)
    return m.group(1).strip().strip('"') if m else ''


def arc_of(beat):
    t = open(P + 'context/' + beat + '.md', encoding='utf-8', errors='replace').read()
    m = re.search(r'^arc:\s*(ARC-[\d.]+)', t, re.M) or re.search(r'\*\*arc\*\*:\s*(ARC-[\d.]+)', t) or re.search(r'\b(ARC-\d+)\b', t)
    return m.group(1) if m else 'ARC-?'


def main():
    write = '--write' in sys.argv
    live = collections.defaultdict(set)   # beat -> families with live jobs
    for f in glob.glob(J + '*.md'):
        t = open(f, encoding='utf-8', errors='replace').read()
        if not t.startswith('---'):
            continue
        st, fam, beat = fmval(t, 'status'), fmval(t, 'family'), fmval(t, 'beat')
        if st in LIVE:
            for b in re.findall(r'B\d{3}[a-z]?', beat) or [beat]:
                live[b].add(fam)
            m = re.match(r'B(\d{3})-B?(\d{3})$', beat)
            if m:
                for n in range(int(m.group(1)), int(m.group(2)) + 1):
                    live['B%03d' % n].add(fam)
    files = sorted((f for f in glob.glob(P + 'context/B*.md') if re.match(r'B\d', os.path.basename(f)) and '-ALT-' not in f),
                   key=lambda f: (num(os.path.basename(f)), os.path.basename(f)))
    todo, skipped, style_coll = [], collections.Counter(), collections.defaultdict(list)
    for f in files:
        d = detail(f)
        if d['plan_ready']:
            continue
        for row in d['needed_missing']:
            if any(x in live[d['beat']] for x in FAM[row]) or 'RECIPE-' + row in live[d['beat']]:
                skipped[row] += 1
                continue
            if row == 'style':
                style_coll[d['collection'] or 'none'].append(d['beat'])
                continue
            todo.append((d['beat'], row, arc_of(d['beat'])))
    for coll, beats in style_coll.items():
        todo.append(('%s-%s' % (beats[0], beats[-1]) if len(beats) > 1 else beats[0], 'style', arc_of(beats[0]), coll, beats))
    todo.sort(key=lambda x: (ORDER.index(x[1]), num(x[0])))

    def owner(beat, row, i):
        n = num(beat)
        if 41 <= n <= 48 or (row == 'chatgpt' and (4 <= n <= 35 or 49 <= n <= 68)):
            return 'noema'
        if n >= 49 and i % 2:
            return 'noema'
        return 'ravi'
    row_no = max([3000] + [int(os.path.basename(f)[:-3]) for f in glob.glob(J + '[0-9]*.md') if os.path.basename(f)[:-3].isdigit()]) + 1
    out, per_arc, per_row, per_owner = [], collections.Counter(), collections.Counter(), collections.Counter()
    for i, t in enumerate(todo):
        beat, row, arc = t[0], t[1], t[2]
        own = owner(beat, row, i)
        jid = 'RECIPE-%s-%s' % (row.upper(), beat)
        extra = ''
        if row == 'style':
            extra = '\ncollection: %s\nbeats: [%s]' % (t[3], ', '.join(t[4]))
        body = f"""---
id: {jid}
row: {row_no}
beat: "{beat}"
family: RECIPE-{row}
stage: observe
status: pending
owner: {own}
updated: "{NOW}"
attempts: 0
arc: {arc}
expected_min: {MIN[row]}
report: {extra}
---

pending {NOW[11:]} LAYERED-RECIPE (Hadi 20:00: copy the B036–B040 plan-ready recipe to every beat). Recipe: plans/context/PLAN_READY_RECIPE.md.

Objective: close the missing `{row}` row for {beat} so completeness.py counts it (needed for plan-ready). {HOW[row]}
Done when: `python3 plans/context/completeness.py` detail({beat}) shows {row}=True. OBSERVE only — never the scene JSON. Read neighbours (previous/next beat + ARC-step siblings); a mismatch is an OPEN GAP in both files. Every row carries src: + pass: {jid} + maturity: raw. One jobcommit.py call at the end (enqueue only), --files the beat file(s) + any sheet you wrote.
"""
        out.append((row_no, body))
        per_arc[arc] += 1; per_row[row] += 1; per_owner[own] += 1
        row_no += 1
    if write:
        for r, b in out:
            p = J + '%d.md' % r
            assert not os.path.exists(p), p
            open(p, 'w', encoding='utf-8').write(b)
    print(json.dumps({'created' if write else 'would_create': len(out), 'first_row': out[0][0] if out else None,
                      'last_row': out[-1][0] if out else None, 'per_row': dict(per_row), 'per_owner': dict(per_owner),
                      'per_arc': dict(sorted(per_arc.items(), key=lambda kv: (len(kv[0]), kv[0]))),
                      'skipped_existing_live_job': dict(skipped)}, indent=1))


if __name__ == '__main__':
    main()
