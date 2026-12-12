#!/usr/bin/env python3
"""Atomic PLAN -> EXECUTE -> VERIFY rail (Hadi 2026-12-11 20:18). Run every cycle (idempotent).

  rail_scan.py            dry run
  rail_scan.py --write    apply

1. ATOM-* jobs (from atom_scan.py) become PLAN-ATOM jobs: one atomic unit, plan doc plans/plan/atoms/<id>.md
   (what, source rows, exact change, verify), then the PLAN job creates <id>-X (EXEC-ATOM), which creates <id>-V
   (VERIFY-ATOM: 390 px still + validator + ear check for audio).
2. Too little context -> status waiting-context + waiting_for: <row or gap> (+ the OBSERVE job that closes it):
   - PLAN-ATOM gated by an OPEN gap  -> waiting_for "gap:<beat>:<line>" ; OBSERVE job CTX-GAP-<beat>-<cat> created
     (decide the gap with a DECIDED line in ## STATE, or log why it needs Hadi)
   - LAYER picture jobs (gate plan_ready) -> waiting_for "rows:<needed_missing>" (OBSERVE/RECIPE jobs already exist)
3. Resume: waiting-context jobs whose row landed (completeness row True / gap line no longer OPEN) flip to pending.
"""
import os, re, sys, glob, json, datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from completeness import detail

P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
J = P + 'jobs/ctx/'
NOW = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M')
RAIL = ("\n\nRAIL (Hadi 20:18, atomic PLAN→EXECUTE→VERIFY): this is a PLAN-ATOM job. 1) Write plans/plan/atoms/{id}.md "
        "(what / source rows / exact JSON or asset change / how to verify) — ≤20 lines. 2) If the source rows are too thin, set "
        "status waiting-context + waiting_for: <missing row> and create the OBSERVE job for that row; stop. 3) Otherwise create "
        "{id}-X (family EXEC-ATOM, stage execute, tier T1, plan: plans/plan/atoms/{id}.md) and set this job done. "
        "EXEC-ATOM applies the one change on muse/sz-skeleton and creates {id}-V (family VERIFY-ATOM: 390 px still at the change + "
        "validator 0 errors + ear check if audio).")


def fm(t, k):
    m = re.search(rf'^{k}:\s*(.*)$', t, re.M)
    return m.group(1).strip().strip('"') if m else ''


def setfm(t, k, v):
    end = t.index('\n---', 3)
    head, rest = t[:end], t[end:]
    if re.search(rf'^{k}:', head, re.M):
        head = re.sub(rf'^{k}:.*$', f'{k}: {v}', head, count=1, flags=re.M)
    else:
        head += f'\n{k}: {v}'
    return head + rest


def main():
    write = '--write' in sys.argv
    files = sorted(glob.glob(J + '*.md'))
    texts = {f: open(f, encoding='utf-8', errors='replace').read() for f in files}
    ids = {fm(t, 'id') for t in texts.values()}
    row = max([4999] + [int(os.path.basename(f)[:-3]) for f in files if os.path.basename(f)[:-3].isdigit() and 5000 <= int(os.path.basename(f)[:-3]) < 6000]) + 1
    det = {}
    def d(b):
        if b not in det:
            p = P + f'context/{b}.md'
            det[b] = detail(p) if os.path.exists(p) else None
        return det[b]
    changed, new, c = {}, [], {'plan_atom': 0, 'waiting_context': 0, 'resumed': 0, 'observe_created': 0, 'layer_waiting': 0}
    for f, t in texts.items():
        jid, fam, st, b = fm(t, 'id'), fm(t, 'family'), fm(t, 'status'), fm(t, 'beat')
        t0 = t
        if fam.startswith('ATOM-'):   # convert to PLAN-ATOM
            cat = fam[5:]
            t = setfm(t, 'family', f'PLAN-ATOM-{cat}'); t = setfm(t, 'stage', 'plan'); t = setfm(t, 'rail', 'PLAN-ATOM')
            t = t.rstrip('\n') + RAIL.format(id=jid) + '\n'
            fam = f'PLAN-ATOM-{cat}'; c['plan_atom'] += 1
            gate = fm(t, 'gate')
            if gate.startswith('open-gap') and st == 'pending':
                src = re.search(r'plans/context/(B\w+)\.md:(\d+)', t)
                ln = src.group(2) if src else '?'
                t = setfm(t, 'status', 'waiting-context'); t = setfm(t, 'waiting_for', f'"gap:{b}:{cat} (an OPEN line in plans/context/{b}.md touches this item; near line {ln})"')
                oid = f'CTX-GAP-{b}-{cat}'
                t = setfm(t, 'unblocked_by', oid); c['waiting_context'] += 1
                if oid not in ids:
                    ids.add(oid)
                    new.append((row, f"""---
id: {oid}
row: {row}
beat: "{b}"
family: GAP
stage: observe
status: pending
owner: ravi
updated: "{NOW}"
attempts: 0
tier: T2
unblocks: {jid}
report:
---

pending {NOW[11:]} RAIL waiting-context (Hadi 20:18): {jid} ({cat}) waits on an OPEN gap in plans/context/{b}.md. Read the OPEN lines about {cat} for {b}, its neighbours and the ARC step; decide the objectively correct answer yourself (cut + ChatGPT code + Hadi's words, never ask Hadi unless it is the story's leading edge) and write a `DECIDED ({cat}): … — src: … — pass: {oid}` line in ## STATE, or a `NEEDS HADI ({cat}): <one question>` line if it truly is the leading edge. Done when no OPEN line touches {cat} for {b}; rail_scan.py then resumes {jid}.
""")); row += 1; c['observe_created'] += 1
        elif fam.startswith('LAYER-') and fm(t, 'gate').startswith('plan_ready') and st == 'pending':
            dd = d(b)
            if dd and not dd['plan_ready']:
                t = setfm(t, 'status', 'waiting-context'); t = setfm(t, 'waiting_for', f'"rows:{",".join(dd["needed_missing"]) or "gaps"} (plan_ready {b}; RECIPE/family OBSERVE jobs exist, see QUEUE_TIERS T2)"')
                c['layer_waiting'] += 1
        if st == 'waiting-context' and t == t0:   # resume check
            wf = fm(t, 'waiting_for')
            ok = False
            if wf.startswith('rows:'):
                dd = d(b); ok = bool(dd and dd['plan_ready'])
            elif wf.startswith('gap:'):
                cat = fam.split('-')[-1]
                txt = open(P + f'context/{b}.md', encoding='utf-8', errors='replace').read()
                ok = not any(('OPEN' in l and cat in l.lower()) for l in txt.splitlines()) or re.search(rf'DECIDED \({cat}\)', txt) is not None
            if ok:
                t = setfm(t, 'status', 'pending'); t = setfm(t, 'resumed', f'"{NOW} context landed ({wf[:40]})"'); c['resumed'] += 1
        if t != t0:
            t = setfm(t, 'updated', f'"{NOW}"'); changed[f] = t
    if write:
        for f, t in changed.items():
            open(f, 'w', encoding='utf-8').write(t)
        for r, body in new:
            p = J + f'{r}.md'; assert not os.path.exists(p); open(p, 'w', encoding='utf-8').write(body)
        os.makedirs(P + 'plan/atoms', exist_ok=True)
    c['changed_files'] = len(changed); c['new_rows'] = [new[0][0], new[-1][0]] if new else None
    print(json.dumps(c))
    if write:
        open('/tmp/rail_changed.txt', 'w').write('\n'.join([os.path.relpath(f, P) for f in changed] + [f'jobs/ctx/{r}.md' for r, _ in new]))


if __name__ == '__main__':
    main()
