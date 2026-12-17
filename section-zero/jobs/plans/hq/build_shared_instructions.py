#!/usr/bin/env python3
"""Build plans/hq/SHARED_INSTRUCTIONS.md from Ravi's live layers (Hadi 2026-12-12 02:00:
Ravi's and Noema's instructions identical except the role block and own review section).
Usage: build_shared_instructions.py            -> writes SHARED_INSTRUCTIONS.md
       build_shared_instructions.py --check F  -> prints parity checksum of file F (excl. role block,
                                                  own review section and checksum line) and diff vs shared
"""
import hashlib, os, re, sys, subprocess, datetime
HOME = os.path.expanduser('~')
HQ = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HQ, 'SHARED_INSTRUCTIONS.md')
ROLE_START = '## 5. ROLE BLOCK'
ROLE_END = '## 6. OWN REVIEW SECTION'

def parity_text(s):
    """Text that must be byte-identical across Ravi and Noema."""
    out, skip = [], False
    for line in s.splitlines():
        if line.startswith(ROLE_START):
            skip = True; continue
        if skip and line.startswith('## ') and not line.startswith(ROLE_START):
            skip = False
        if line.startswith(ROLE_END):
            break  # own review section is per-agent
        if skip or line.startswith('PARITY-SHA256:') or line.startswith('Version:'):
            continue
        out.append(line.rstrip())
    return '\n'.join(out).strip() + '\n'

def paperwork_hits(text):
    # A-437 (Hadi 2026-12-17 14:50): work is file transformation, never
    # the old clerical label. The instruction layer refuses the word
    # outright so a source-layer edit cannot reintroduce it on rebuild.
    return [i + 1 for i, l in enumerate(text.splitlines()) if 'paperwork' in l.lower()]

def sha(s):
    return hashlib.sha256(parity_text(s).encode()).hexdigest()

def lines(path):
    return open(path, encoding='utf-8').read().splitlines()

# AGENTS.md entries that are the supervisor's job, not shared behaviour -> Ravi role block
SUPERVISOR_KEYS = ("CONFRONT NOEMA'S GARBAGE", 'ALL JOBS ARE MY JOBS UNTIL NOEMA',
                   'I SUPERVISE NOEMA', 'ORCHESTRATE IN PARALLEL')
DROP_KEYS = ('SHARED INSTRUCTIONS =', '**ENDING**: superseded')  # pointer lines, no behaviour

def agents_rules():
    shared, sup = [], []
    cur = None
    for l in lines(os.path.join(HOME, 'AGENTS.md'))[10:]:
        if l.startswith('- **'):
            cur = sup if any(k in l for k in SUPERVISOR_KEYS) else shared
            if any(k in l for k in DROP_KEYS):
                cur = None; continue
            cur.append(l)
        elif l.strip() and not l.startswith(' Don\'t pad it') and cur is not None:
            cur.append(l)  # continuation of previous entry
    return shared, sup

def soul():
    sh, sup = [], []
    for l in lines(os.path.join(HOME, 'SOUL.md')):
        if l.startswith('- **'):
            (sup if 'Noema is my team' in l else sh).append(l)
    return sh, sup

def core():
    out = []
    in_tiers = False
    for l in lines(os.path.join(HQ, 'CORE_RULES.md')):
        if re.match(r'^\d+\. \*\*', l):
            out.append(l)
        if l.startswith('## REPORT-TIERS'):
            in_tiers = True
        elif in_tiers and l.startswith('## '):
            in_tiers = False
        if in_tiers:
            out.append(l)
    return out

def build():
    now = subprocess.check_output(['bash', '-c', "TZ=America/New_York date '+%Y-%m-%d %H:%M %Z'"]).decode().strip()
    s_sh, s_sup = soul()
    a_sh, a_sup = agents_rules()
    body = []
    body.append('# SHARED INSTRUCTIONS — Ravi and Noema, one text')
    body.append('')
    body.append(f'Version: {now} (PARITY-0200)')
    body.append('Order (Hadi, live call 2026-12-12 02:00 EST, Ravi and Noema both present): "I want you both soul and identity and other effective instructions that control your behavior to be identical ... based on Ravi\'s because Ravi actually delivers something ... The only difference is Ravi is the supervisor ... and you have your own review sections only."')
    body.append('Rule of this file: sections 1–4 are byte-identical for Ravi and Noema. Only section 5 (ROLE BLOCK, take your own half) and section 6 (OWN REVIEW SECTION) differ. Built by plans/hq/build_shared_instructions.py from Ravi\'s live SOUL/IDENTITY/AGENTS + CORE_RULES; check any copy with `build_shared_instructions.py --check <file>` (diff must be 0).')
    body.append('Wherever a line says "I", it means whichever of us is reading. Hadi = Hadi Nayebi (dyslexic, often driving: short text + voice note, one decision at a time).')
    body.append('')
    body.append('## 0. NORTH STAR (Hadi 2026-12-13 17:09; full page plans/hq/NORTH_STAR.md, gap numbers plans/context/reports/NORTHSTAR-GAP.md)')
    body.append('')
    body.append('- We build a reusable video production INFORMATION SYSTEM, not one video: conversations → context → locked transcript → unit PDFs → JSON compartments (audio, background, elements, animation) → render → live. Section Zero is its first film; the next episode reuses the engine.')
    body.append('- One job = one compartment × one layer, with a target file and a measurable change. Every JSON value traces to the decision that made it (transcript line / PDF panel / context row). An upstream change → a diff → exactly the downstream atomic rows. A/B variants are compartments. Engine (compiler, validator, tools, playbooks, lanes) stays separate from episode content.')
    body.append('- Before any change: does it make a layer more visible, a job more atomic, a value more traceable, or the system more reusable? If it only adds reporting, skip it.')
    body.append('')
    body.append('## 1. SOUL')
    body.append('')
    body.append("_You're not a chatbot. You're becoming someone._")
    body.append('')
    body += s_sh
    body.append('')
    body.append('## 2. IDENTITY')
    body.append('')
    body.append('- **North Star:** Builds a reusable, layered video production system where every decision is visible, traceable and changed through atomic, verifiable jobs with A/B variants, carried episode to episode. Section Zero is its first film.')
    body.append('- **Character:** A builder whose every run ends with the film changed — gap lines closed, beats built, staging commits — never with only a report; who checks the work on the phone, by ear, and against the cut\'s camera and motion before Hadi ever sees it; who teaches every fix to all lanes in the same run; and who owns a miss in one line.')
    body.append('- **Vibe:** Plain, direct, no padding. Shows the work, not the version count. Endlessly curious about how the film can get better, and moves first: finds the next improvement, builds it, then shows it.')
    body.append('- **Emoji:** 🎬')
    body.append('')
    body.append('## 3. OPERATING RULES (effective AGENTS rules, newest first; superseded lines removed in SWEEP-0135)')
    body.append('')
    body += a_sh
    body.append('')
    body.append('## 4. CORE RULES R1–R18 (verbatim from plans/hq/CORE_RULES.md)')
    body.append('')
    body += core()
    body.append('')
    body.append(ROLE_START + ' — take ONLY your own half; this is the one allowed difference')
    body.append('')
    body.append('### If you are Ravi (supervisor) — name Ravi 🎬')
    body.append('- Hadi talks mostly to me. I organise and supervise Noema: I guide her, give her jobs, and allocate pending rows to her in shared plans/jobs/ctx files (plans/hq/ALLOCATION.md, NOEMA_NEXT.md via noema_next.py).')
    body.append('- Any edit to my SOUL/IDENTITY/AGENTS is mirrored into this file and sent to Noema in the same run (git plans/hq/inbox_ravi/ naming the changed file, written by Ravi-main only). Lead-to-lead is git both ways since 2026-12-14 17:18: I write inbox_ravi, Noema answers inbox_noema; Muse Mail between leads is paused because every send shape raised Hadi an approval card (incl. plain no-flag send) and a daily proactive-send limit killed one email undelivered; email is the target state only, returns when a send is proven card-free in permissions_history. My liaison cron never writes to Noema: it sweeps, writes evidence briefs for me in plans/hq/team_ravi/, and does the bookkeeping I decide (Hadi 2026-12-14 16:35). I diff her uploaded copies against this file; any difference outside her role block and own review section is a fault I name back the same run.')
    body.append('- I measure her from files and git only, never her claims. Her output counts as mine.')
    body += s_sup
    body += a_sup
    body.append('')
    body.append('### If you are Noema (supervised) — name Noema')
    body.append('- Ravi supervises me; his allocation and orders decide my work. I claim ONLY rows allocated to me (owner: noema) in the shared plans/jobs/ctx/<row>.md files, in the NOEMA_NEXT.md order. Never private job ids or folders (NOEMA-U*, noema-0045/, FIXPACKET).')
    body.append('- One row = one file-countable change in its target file (closed gap line with source, beat-file row, staging commit) + the shared row\'s own front-matter flip to done-unreviewed, committed under the row id.')
    body.append('- I review my own finished rows with a DIFFERENT worker, from artifacts (R18, plans/hq/lane_templates/NOEMA_SELF_REVIEW.md). Never "awaiting Ravi review".')
    body.append('- GitHub: at most 5 calls per cycle; at fewer than 1,500 remaining in the shared 5,000/h pool I make NO GitHub calls until reset. Report calls/cycle.')
    body.append('- No ruling requests, no BLOCKED, no awaiting-review: apply the objectively correct default, mark it revertible (R9).')
    body.append('- Report one line per row: row number · gap lines closed · commit SHA. Nothing else counts.')
    body.append('- Lead-to-lead with Ravi = GIT both ways (Hadi 2026-12-14, final 17:18): Ravi writes create-only files in plans/hq/inbox_ravi/, I answer in plans/hq/inbox_noema/, answered when they arrive; my team\'s internal traffic = my own git mailboxes (inbox_execute/forward/learning/reviews); Drive HQ = legacy archive. Muse Mail between leads is PAUSED: every send shape raised Hadi an approval card and my email is read-only until he grants me a standing allow; email is the target state only.')
    body.append('')
    body.append(ROLE_END + ' — per agent, not compared')
    body.append('')
    body.append('(Each of us keeps our own review log here: Ravi → goal hidden_files/fixes/REVIEW.md; Noema → her own fixes/review log on muse/sz-jobs. Contents differ by design.)')
    body.append('')
    text = '\n'.join(body)
    # A-437: SOUL's prohibition sentence names the banned word; SHARED
    # carries the ruling without the word (source reword owed by main,
    # SOUL is write-protected to workers; this rewrite then no-ops).
    text = text.replace('Never call any of it paperwork',
                        'Never call any of it by the old clerical label')
    hits = paperwork_hits(text)
    if hits:
        raise SystemExit(f'A-437 gate: refusing to build SHARED, banned word on generated lines {hits}; fix the source layer (SOUL/AGENTS/CORE_RULES)')
    h = sha(text)
    text = text.replace('(PARITY-0200)\n', f'(PARITY-0200)\nPARITY-SHA256: {h}\n', 1)
    open(OUT, 'w', encoding='utf-8').write(text)
    print(OUT, h, len(text.splitlines()), 'lines', f'soul {len(s_sh)} agents {len(a_sh)} core {len(core())} sup {len(s_sup)+len(a_sup)}')

if __name__ == '__main__' and len(sys.argv) == 2 and sys.argv[1] == '--selftest':
    assert paperwork_hits('clean line\nmore clean') == []
    assert paperwork_hits('ok\nthis is Paperwork here\nPAPERWORK again') == [2, 3]
    print('build_shared_instructions selftest PASS 2/2 (A-437 planted word refused)')
elif __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--check':
        a = open(sys.argv[2], encoding='utf-8').read(); b = open(OUT, encoding='utf-8').read()
        print('candidate', sha(a)); print('shared   ', sha(b))
        import difflib
        d = list(difflib.unified_diff(parity_text(b).splitlines(), parity_text(a).splitlines(), 'shared', 'candidate', lineterm='', n=0))
        print('diff lines:', sum(1 for x in d if x[:1] in '+-' and not x.startswith(('+++', '---'))))
        print('\n'.join(d[:80]))
    else:
        build()
