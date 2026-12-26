"""Build SKILLS-RIGHT-WAY-AUDIT.md: one row per instruction item of the 9 skills (pre-audit backups),
class right way / shortcut / outdated / duplicate with a one-line reason and the action taken.
Also proves every removed or rewritten item has a home that still carries its key phrase."""
import os, re, sys
from items import items

HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.path.expanduser('~/workspace/custom-skills')
OUT = os.path.join(os.path.dirname(HERE), 'SKILLS-RIGHT-WAY-AUDIT.md')
norm = lambda s: ' '.join(s.split())
STD = 'section_zero_standards'
RW = 'standards "Right way method"'

# (skill, item prefix) -> (class, reason, action, [(home_skill, phrase that must be in it)])
O = {}
def o(skill, prefix, cls, reason, action, homes=()):
    O[(skill, prefix)] = (cls, reason, action, list(homes))

# ---------- method-rule duplicates (one home: standards "Right way method") ----------
METHOD = [
    ('- Fix flow (Hadi, Dec 24, 2026 23:26)', 'Fix flow (Hadi, Dec 24, 2026 23:26)'),
    ('- Research on both sides (Hadi, Dec 24, 2026 23:31)', 'Research on both sides (Hadi, Dec 24, 2026 23:31)'),
    ('- One production method (Hadi, Dec 24, 2026 23:33)', 'One production method (Hadi, Dec 24, 2026 23:33)'),
    ('- Pre-render method audit (Hadi, Dec 24, 2026 23:47)', 'Pre-render method audit (Hadi, Dec 24, 2026 23:47)'),
    ('- No "unsure" verdict (Hadi, Dec 25, 2026 00:11)', 'No "unsure" verdict (Hadi, Dec 25, 2026 00:11)'),
    ('- Scene from code (Ravi, answering Hadi Dec 25, 2026 00:14', 'Scene from code (Ravi, answering Hadi Dec 25, 2026 00:14'),
    ('- No first drafts to Hadi (Hadi, Dec 25, 2026 16:48, H150)', 'No first drafts (Hadi, Dec 25, 2026 16:48, H150)'),
    ('- (Hadi, Dec 25, 2026 18:02) Right first time beats fast', 'Right first time (Hadi, Dec 25, 2026 18:02)'),
]
for sk in ['worker_build', 'worker_review', 'worker_ops', 'worker_research']:
    for pre, phrase in METHOD:
        o(sk, pre, 'duplicate', 'verbatim copy of a film-wide method rule also held in 3-4 other skills (drift risk)',
          'removed; pointer line to ' + RW, [(STD, phrase)])
o('worker_research', '- Pre-render method audit (Hadi, Dec 24, 2026 23:47)', 'duplicate',
  'verbatim copy of the audit rule', 'shortened to the research worker\'s part (write the item list) + pointer to ' + RW,
  [(STD, 'Pre-render method audit (Hadi, Dec 24, 2026 23:47)'), ('worker_research', 'the research worker writes the complete item list')])
o('worker_ops', '- Pre-render method audit (Hadi, Dec 24, 2026 23:47)', 'duplicate', 'verbatim copy of the audit rule',
  'replaced by one ops line naming fix flow / both sides / audit / no-unsure as register states, pointer to ' + RW,
  [(STD, 'Pre-render method audit (Hadi, Dec 24, 2026 23:47)'), ('worker_ops', 'a register state the dashboard reads')])
o('worker_review', '- No "unsure" verdict (Hadi, Dec 25, 2026 00:11)', 'duplicate', 'copy of the film-wide rule',
  'kept as the single reviewer pointer line naming all seven method rules and the reviewer-side duty', [(STD, 'No "unsure" verdict (Hadi, Dec 25, 2026 00:11)'), ('worker_review', 'Reviewer side: research until it decides')])
o('worker_ops', '- No "unsure" verdict (Hadi, Dec 25, 2026 00:11)', 'duplicate', 'copy of the film-wide rule', 'removed; folded into the ops pointer line', [(STD, 'No "unsure" verdict')])

# ---------- jobsdb write rule (home worker_ops) ----------
for sk in ['worker_build', 'worker_review', 'worker_research']:
    o(sk, '- Write jobs.json only through hidden_files/ops/jobsdb.py', 'duplicate', 'register-write rule; its home is worker_ops',
      'shortened to one line with "home: worker_ops"', [('worker_ops', 'Write jobs.json only through hidden_files/ops/jobsdb.py (locked atomic writes)')])

# ---------- cpu.lock (home worker_build "Heavy steps") ----------
CPU_HOME = [('worker_build', 'Heavy steps (one home for the cpu.lock rule'), ('worker_build', 'never wrap kit/ci.py'), ('worker_build', '5.3 -> ~9.4 s/frame')]
for sk in ['worker_review', 'worker_ops', 'worker_research', 'worker_build']:
    o(sk, '- (SYS-CPULOCK-BRIEF-SKILLS, Dec 25, 2026;', 'duplicate', 'cpu.lock rule copied in 4 skills', 'pointer to worker_build "Heavy steps" (measurements moved there)' if sk != 'worker_build' else 'folded into "Heavy steps" (measurements kept there)', CPU_HOME)
for sk in ['worker_review', 'worker_ops', 'worker_research']:
    o(sk, '- (SYS-CPULOCK-PRIORITY, Dec 25 2026 20:24)', 'duplicate', 'cpu.lock priority wrapper copied in 4 skills', 'removed; home worker_build "Heavy steps"', CPU_HOME + [('worker_build', 'starved CI Dec 25 19:36')])
o('worker_build', '- Heavy steps: `render-slot/cpulock', 'right way', 'the cpu.lock rule (measured, Hadi-adopted lanes); chosen as its one home',
  'expanded into the single home: scope, exemptions, measured reasons from the folded copies', CPU_HOME)
o('worker_build', '- (Dec 25 02:37, Ravi) While the Blender render runs, CPU-heavy work is SERIAL', 'outdated', 'superseded by the cpulock priority wrapper (20:24) and its scope rule; serial note is history',
  'removed; measurement kept in "Heavy steps"', [('worker_build', '8.5 -> 13 s/frame')])
o('worker_build', '- Dec 25, 2026 02:37: while the Blender render runs, nice does NOT protect it', 'duplicate', 'second copy of the 02:37 rule in the same skill',
  'removed; measurement kept in "Heavy steps"', [('worker_build', 'nice alone does not protect the render')])
o('worker_ops', '- (Dec 25, 2026 05:39 process review) flock render-slot/cpu.lock only for CPU-heavy', 'outdated', 'self-marked SUPERSEDED (15:02 cpu.lock scope); raw flock replaced by cpulock',
  'removed; "reads never take cpu.lock" lives in "Heavy steps"', [('worker_build', 'reads and short probes (under ~5 s) never take cpu.lock')])
o('worker_ops', '- (SYS-CPULOCK-MIGRATE-CALLERS, Dec 25 2026 21:0x)', 'duplicate', 'lock-split rule copied; the cron-body note is ops-only',
  'kept only the ops-only cron/hook note + pointer', [('worker_ops', 'need Hadi\'s exact yes to edit'), ('worker_build', 'Blender sessions take render-slot/blender.lock ONLY')])

# ---------- render policy (home standards) ----------
for sk in ['worker_build', 'worker_ops']:
    o(sk, '- (Hadi, Dec 25, 2026 15:28-15:29, H145, "Yes, that\'s it. Go ahead") RENDER POLICY:', 'duplicate', 'render policy copied verbatim in 3 skills (drift risk, measured 21:31)',
      'replaced by a pointer + short form (ops keeps the register half as its home)', [(STD, 'RENDER POLICY: until a unit is locked')] + ([('worker_ops', 'drift_check._is_render_job is the one identity')] if sk == 'worker_ops' else []))

# ---------- blender_film_atomic_changes ----------
A = 'blender_film_atomic_changes'
o(A, '- Fixes never wait on Blender or on a render slot.', 'outdated', 'said "then gate, then render" per unit; chunks (21:03) and Blender-never-waits-on-code-tests (21:19) changed the order',
  'rewritten: per unit or chunk, then draft; film checks travel with the draft', [(A, 'Blender never waits on code tests')])
o(A, '- Research the professional method before building, and have the reviewer', 'duplicate', 'restates standards research-both-sides/no-unsure', 'shortened to a one-line pointer', [(STD, 'Research on both sides')])
o(A, '- A lower resolution preview before the full quality render is one option', 'shortcut', 'called the low-res preview "one option, not a standing step"; Hadi made drafts the standing step (15:29/16:31), so the wording licensed skipping drafts',
  'rewritten to the draft policy pointer', [(A, 'every render is a fast draft per chunk')])
o(A, '- Before a full unit renders, run the pre-render method audit', 'duplicate', 'restates the audit rule', 'shortened to a pointer, scoped to a unit\'s final render', [(STD, 'Pre-render method audit')])
o(A, '- For a unit rebuilt from a declarative spec, the atomic change', 'outdated', '"render only changed frames" predates drafts', 'kept; appended: before lock re-draw only the changed chunk', [])
o(A, '- Prove every check before it can stop work.', 'outdated', 'did not say which checks may stop work after 18:32 / 21:19', 'kept; appended: only viewer-facing checks stop film work, at delivery', [])

# ---------- narration ----------
N = 'section_zero_narration_fal'
o(N, '1. **Reuse before spending.**', 'right way', 'reuse-first (Hadi); expanded with the reuse order moved from standards', 'expanded (one home)', [(N, 'Order before generating anything')])

# ---------- standards ----------
o(STD, '- Within the same environment, the shadow method and look must match', 'outdated', 'self-marked SUPERSEDED by One production method', 'rewritten as the current rule (one renderer, Cycles preset)', [(STD, 'film-wide there is one renderer: Cycles')])
o(STD, '- Axis names (and anything about an axis', 'outdated', 'old sizes (~24 px, 16 acceptable) contradicted Sizes B (16 px)', 'size now taken from Sizes B', [(STD, 'Sizes B (Hadi, Dec 23, 2026 16:30')])
o(STD, '- Boat names (and other item names): lowercase', 'outdated', 'old size (~16 px) contradicted Sizes B (20 px)', 'size now taken from Sizes B', [(STD, 'boat names 20 px lowercase')])
o(STD, '- How kit/arrows.py applies it', 'outdated', 'its "32-side cones / flat=False" sub-line was for the retired tray and light renderers; kit uses 24 sides, smooth (arrow_layer reviewed right way)',
  'sub-line rewritten (side count from the kit); other sub-lines unchanged', [(STD, 'kit/arrows.SEGMENTS_3D, 24')])
o(STD, '- The clone is Hadi\'s voice on fal', 'outdated', '"Hadi connects it when he chooses" is stale (fal connected Dec 23); recipe path pointed at unit7-prep', 'rewritten as principle + pointer to narration_fal (one home)', [(N, 'Right way (professional method)')])
o(STD, '- Order before generating anything: (1) reuse takes', 'duplicate', 'narration procedure split across two skills', 'moved to narration_fal rule 1', [(N, '(1) reuse takes already made')])
o(STD, '- fal only ever gets final locked text.', 'duplicate', 'narration procedure', 'moved to narration_fal rule 10', [(N, 'fal only ever gets final locked text')])
o(STD, '- Search results: projects/section-zero-blender/narration-find/FOUND.md.', 'duplicate', 'narration procedure', 'moved into narration_fal rule 1', [(N, 'narration-find/FOUND.md')])
o(STD, '- fal billing (verified Dec 23, 2026', 'duplicate', 'same fact as narration_fal rule 4', 'removed; narration_fal rule 4 holds it', [(N, '$0.025 per call up to 1,000 characters')])
o(STD, '- Placeholder (Ravi-voice) takes never ship as Hadi.', 'right way', 'Hadi rule; principle kept here and copied as narration_fal rule 11', 'kept', [(N, 'Placeholder (Ravi-voice) takes never ship as Hadi')])
o(STD, '- One render session per hour:', 'outdated', 'superseded by the draft/chunk render policy (15:29, 16:31) and chunks-for-building (21:03)', 'rewritten to point at the RENDER POLICY', [(STD, 'one render session per hour" rule is superseded')])
o(STD, '- Fixes never wait on Blender (Hadi, Dec 24, 2026 22:53)', 'outdated', '"one session per unit, then gate, then render" predates chunks (21:03)', 'rewritten: per unit or chunk, then the chunk drafts', [(STD, 'or per chunk (chunks apply to building too')])
o(STD, '- Pre-render method audit (Hadi, Dec 24, 2026 23:47)', 'shortcut', 'allowed verdict "right/shortcut/unsure", contradicting Hadi\'s 00:11 no-unsure rule', 'verdict wording fixed to right way or shortcut; moved into "Right way method"', [(STD, 'right way or shortcut (never unsure)')])
o(STD, '- Pipeline (Hadi, Dec 25, 2026 00:10)', 'outdated', '"renders only after code-complete" predates drafts and chunks', 'rewritten: finals after lock, drafts per chunk; moved into "Right way method"', [(STD, 'drafts render per chunk as soon as that chunk')])
o(STD, '- Dashes (Dec 25, 2026, REV-U1-DASH right way)', 'duplicate', 'second copy of the U1-DASH-METHOD line', 'merged into the U1-DASH-METHOD line (REV-U1-DASH confirmation noted)', [(STD, 'Confirmed right way by REV-U1-DASH')])
o(STD, '- One unit at a time (Hadi, Dec 25, 2026 00:06)', 'outdated', '"only Unit 1 jobs run" is stale since Unit 1 locked', 'kept; appended: read Unit 1 as the unit in focus', [])
o(STD, 'No more updates that don\'t produce the final version.', 'outdated', '"never an intermediate check" predates Hadi\'s draft policy', 'kept; appended: drafts are the intermediate picture, final rendering stays last', [])

# ---------- unit_upgrade ----------
U = 'section_zero_unit_upgrade'
o(U, '12. **No first drafts**', 'duplicate', 'restates the standards rule', 'kept with pointer to ' + RW, [(STD, 'No first drafts (Hadi, Dec 25, 2026 16:48')])
o(U, '10. **Scene from code.**', 'outdated', '"render only changed frames" predates drafts', 'kept; appended: before lock re-draw only the changed chunk', [])
for p in ['- Checks: `kit/test_arrow_layer.py` ALL PASS;', '- Checks before admission: film-tier CI fresh', '- Checks: `draft/film_gate.py draft <unit> <chunk>` admits', '- Known-bads: re-draw after a fix keeping old frames;']:
    o(U, p, 'outdated', 'inside "Checks by job type" (not mine to edit); updated live by another job during this audit (KIT-BUILD-NO-CI-GATE / reviewers)', 'none by me; the current text is right way (CI gate removed)', [])

# ---------- worker_build ----------
B = 'worker_build'
o(B, '- Dec 23, 2026: no unit-wide exit rule;', 'duplicate', 'same rule as this skill\'s own line 11 and the standards Exits section', 'removed', [(B, 'Choose each exit per asset')])
o(B, '- Dec 22, 2026: never lengthen a pause by repeating music;', 'duplicate', 'same as unit_upgrade rule 2 (no repeated beats) and rule 1 (pauses move voice)', 'removed', [(U, 'No cuts, loops, repeated beats')])
o(B, '- Dec 23, 2026: when replacing an exit/entrance, delete every later key', 'duplicate', 'same lesson in blender_film_atomic_changes ("audit what the old motion left behind") and unit_upgrade Lessons', 'removed', [(A, 'audit what the old motion left behind')])
o(B, '- Lesson (Dec 23, 2026): parallel item workers share one brief with the renderer\'s material contract', 'outdated', 'named the retired fast tabletop renderer as the current contract', 'rewritten for the Cycles kit materials; history kept', [(B, 'since-retired fast tabletop renderer')])
o(B, '- One Blender run at a time covers checks and proof frames', 'outdated', '"queue Blender work through the single slot" conflicts with the 23:35 slot-owner rule (no self-queueing)', 'rewritten: ask Ravi for the slot', [(B, 'ask Ravi for the slot')])
o(B, '- Every Blender entry point takes the one absolute render-slot lock', 'right way', 'true; lock now named (blender.lock)', 'kept, lock path named', [])
o(B, '- Dec 24, 2026: Queue for the render slot in critical-path order', 'outdated', 'self-queueing on the lock superseded by "Ravi is the only slot owner" (23:35)', 'removed; slot-owner line holds the ordering', [(B, 'Ravi is the only slot owner')])
o(B, '- A whole-unit render waits for open audit verdicts', 'outdated', 'read as holding drafts on verdicts; 21:19 says drafts never wait on code/audit verdicts', 'rewritten: applies to the final render; drafts carry film checks', [(B, 'Drafts do not wait on code or audit verdicts')])
o(B, '- Dec 24, 2026 (J1-checks): when reading an arrow\'s tail', 'right way', 'measured lesson (world extent); extractor merged it with the next unbulleted block', 'kept unchanged', [(B, 'pick the axis by WORLD extent')])
o(B, '1. Fixes are code.', 'duplicate', 'NEW METHOD block restated the standards 22:53 rule as a one-time order', 'condensed into one "Fixes are code" line with the measured cause', [(B, 'Fixes are code (Hadi, Dec 24, 2026 22:53')])
o(B, '2. Apply once:', 'outdated', '"one session per unit, then gate, then render" predates chunks and drafts', 'folded into the "Fixes are code" line (unit or chunk; film checks)', [(B, 'one Blender session per unit or chunk applies every verified script')])
o(B, '3. Kill any of your queued flock waiters now', 'outdated', 'a one-time order from Dec 24 22:53; slot is now owned by Ravi', 'removed', [(B, 'Ravi is the only slot owner')])
o(B, '4. No wait loops (while pgrep/sleep). Ever.', 'duplicate', 'wait-loop ban is in this skill (gate line) and AGENTS; reply-format and register fields were one-time', 'register fields kept in the "Fixes are code" line; wait-loop ban kept in the gate line', [(B, 'never sleep in a wait loop'), (B, 'Record verified_code (proof) and applied (session)')])
o(B, '- (SYS-CI-RUNNER, Dec 25 2026) Before any Blender session run', 'outdated', 'launchers refusing Blender unless CI is PASS contradicts Hadi\'s yes 21:19 (Blender never waits on code tests) and 18:32 change 1', 'rewritten: CI recorded, never refuses; CI lessons pointer to the ci.py docstring', [(B, 'never refuse on it: Blender never waits on code tests')])
for p, n in [('- (CI-CHECKS-COMPLETE, Dec 25 2026)', 'CI-CHECKS-COMPLETE'), ('- (CI-CHECKS-COMPLETE-2, Dec 25 2026)', 'CI-CHECKS-COMPLETE-2'), ('- (CI-FRESHNESS-EDGES, Dec 25, 2026)', 'CI-FRESHNESS-EDGES'), ('- (CI-FRESHNESS-EDGES-2, Dec 25 2026)', 'CI-FRESHNESS-EDGES-2'), ('- (CI-FRESHNESS-EDGES-3, Dec 25 2026)', 'CI-FRESHNESS-EDGES-3')]:
    o(B, p, 'duplicate', 'ci.py implementation history; the stated boundary lives in the kit/ci.py module docstring (and worker_ops keeps the review-side probe lessons)', 'condensed into the SYS-CI-RUNNER line pointing at the docstring', [(B, 'CI-CHECKS-COMPLETE 1–2, CI-FRESHNESS-EDGES 1–3')])

# ---------- worker_ops ----------
P = 'worker_ops'
o(P, '- Method quality (Hadi, Dec 24, 2026 23:24)', 'shortcut', 'counted "unsure" as its own bucket, against Hadi\'s 00:11 rule', 'rewritten: right way / shortcut / not yet reviewed; unsure counts as unreviewed', [(P, 'an "unsure" verdict counts as unreviewed')])
o(P, '- Minimum three workers needs a ready queue behind them;', 'outdated', 'written before the 01:55 WIP rule narrowed "minimum three"', 'kept; appended the 01:55 condition', [])
o(P, '- (Dec 25, 2026 05:39 process review) The third shortcut verdict', 'outdated', 'allowed a third round; 18:32 change 4 says redesign after two', 'kept as evidence; appended the tighter rule', [])
o(P, '- (Dec 25, 2026 18:00, H153 + REV-PRO-SCORECARD-2) A third review round', 'outdated', 'same: superseded in part by 18:32 change 4', 'kept; appended the tighter rule', [])

# ---------- worker_publish ----------
W = 'worker_publish'
o(W, '- A unit publishes only after Hadi has watched it and locked it', 'outdated', 'carried "PUB-U1-GEN held until his verdict"; Unit 1 locked 05:16 and published 05:22 (PR #82)', 'stale sentence removed; Hadi\'s lock gate kept', [(W, 'he locks only after watching')])
o(W, '- Locked/Cut 13 work is untouched:', 'outdated', 'carried current-state facts (latest cut = Cut 16; Cut 17 condition) that go stale in a skill', 'state moved to memory pointer; stacking rule kept', [(W, 'opened as a draft PR into it')])

# ---------- worker_research ----------
R = 'worker_research'
for k in range(1, 9):
    o(R, f'{k}. ', 'duplicate', 'builder-brief checklist copied from worker_build', 'replaced by one pointer line (home worker_build)', [(B, 'Builder-brief checklist (adopted Dec 25, 2026 18:41')])

# ---------- worker_review ----------
V = 'worker_review'
o(V, '- Dec 25, 2026 (AUDIT-FIXES-1, render_letters false font flag)', 'duplicate', 'same rule as the REV-U1-PROOF-LETTERS line above it', 'merged into that line', [(V, 'Found twice: REV-U1-PROOF-LETTERS and AUDIT-FIXES-1')])
o(V, '- (Dec 25, 2026 01:53, dashboard lesson) A review writes method_verdict', 'duplicate', 'overlaps the 02:00 `reviews`-field lesson that replaced it', 'kept (est_min note is unique); 02:00 line now names the overlap', [])
o(V, '- (Dec 25, 2026 02:00) Every review brief and register entry', 'right way', 'current mechanism (jobsdb copies verdicts)', 'kept; notes that it replaces the 01:53 hand-write', [(V, 'this replaces writing method_verdict by hand')])
o(V, '- (REV-CHUNK-MAP, Dec 25, 2026)', 'outdated', 'its example ("draft renders odd frames held twice, boundaries start odd") predates the step-3 grid (16:31)', 'rewritten: principle kept, grammar read from current draft_core', [(V, 'draft_core.DEFAULT_STEP = 3')])
o(V, '- (REV-SYS-DRAFT-FILM-GATE, Dec 25, 2026)', 'outdated', 'probed a pre-render refusal; since 21:19 the draft gate admits and delivery is the one refusal', 'kept; appended the delivery refusal', [])

CATS = {
    'right way': 0, 'shortcut': 0, 'outdated': 0, 'duplicate': 0}

# ---------- round 2 (SKILLS-RIGHT-WAY-AUDIT-2): no default class ----------
# Every item that has no round-1 override above, and every item of the LIVE skills that is not in the pre backup,
# needs an explicit judgment in round2/judgments/*.jsonl keyed by (skill, sha of its normalised text).
# A missing, stale (text changed) or generic judgment is a problem and the table refuses to write.
import hashlib, json, glob, collections
R2 = os.environ.get('SKILLS_AUDIT_R2', os.path.join(HERE, 'round2'))
SK = os.environ.get('SKILLS_AUDIT_SK', SK)
PRE = os.environ.get('SKILLS_AUDIT_PRE', os.path.join(HERE, 'pre'))
sha = lambda t: hashlib.sha1(norm(t).encode()).hexdigest()[:12]
ROUND1_DEFAULTS = ("Hadi's standard, current and not contradicted", 'measured or review-proven lesson (named job/evidence)',
                   'dated lesson from a real incident; still true', "method rule consistent with the skill's cited professional practice")
MAX_REASON_REUSE = 2

def match(skill, text):
    hit = [k for k in O if k[0] == skill and text.startswith(k[1])]
    hit.sort(key=lambda k: -len(k[1]))
    return O[hit[0]] if hit else None

def load_judgments():
    J, dup = {}, []
    for f in sorted(glob.glob(os.path.join(R2, 'judgments', '*.jsonl'))):
        skill = os.path.basename(f).split('.')[0]
        for n, l in enumerate(open(f, encoding='utf-8'), 1):
            if not l.strip():
                continue
            j = json.loads(l); j['_file'] = f'{os.path.basename(f)}:{n}'
            k = (j.get('skill', skill), j['sha'])
            if k in J and J[k]['class'] != j['class']:
                dup.append(f'{skill} sha {j["sha"]}: conflicting judgments {J[k]["_file"]} vs {j["_file"]}')
            J[k] = j
    A = {}
    ap = os.path.join(R2, 'applied.json')
    if os.path.exists(ap):
        for r in json.load(open(ap, encoding='utf-8')):
            A[(r['skill'], r['sha'])] = r
    return J, A, dup

def open_owner(job_id):
    # an item inside a section owned by another job may stay verbatim only while that job is registered and not finished
    if not job_id:
        return False
    try:
        d = json.load(open(os.environ.get('SKILLS_AUDIT_JOBS', os.path.join(os.path.dirname(HERE), 'jobs.json'))))
    except Exception:
        return False
    st = {j['id']: j.get('status') for j in d.get('jobs', [])}
    return st.get(job_id) in ('scheduled', 'running', 'held', 'code-done', 'waiting_blender_admission')

def judge_problems(s, line, t, j, A, live_text):
    p = []
    where = f'{s} L{line}'
    if j is None:
        return [f'{where}: NO EXPLICIT JUDGMENT: {t[:80]}']
    if j.get('class') not in CATS:
        p.append(f'{where}: class {j.get("class")!r} not one of {list(CATS)} (no unsure)')
    r = (j.get('reason') or '').strip()
    if len(r.split()) < 8:
        p.append(f'{where}: reason too short to be item-specific: {r!r}')
    if any(d.lower() in r.lower() for d in ROUND1_DEFAULTS):
        p.append(f'{where}: reason is a round-1 keyword default')
    if j.get('class') in ('shortcut', 'outdated', 'duplicate'):
        a = A.get((s, j['sha']))
        if a is None:
            p.append(f'{where}: {j["class"]} with no applied action in round2/applied.json')
        else:
            for hs, ph in a.get('homes', []):
                if norm(ph) not in norm(live_text(hs)):
                    p.append(f'{where}: home {hs} lacks phrase {ph!r}')
            if j['class'] in ('shortcut', 'outdated') and norm(t) in norm(live_text(s)) and not a.get('homes') and not open_owner(a.get('handed_to')):
                p.append(f'{where}: {j["class"]} text still verbatim in the live skill and no correcting home phrase recorded')
    return p

def main():
    rows, counts, problems, used = {}, {}, [], set()
    J, A, dup = load_judgments(); problems += dup
    cache = {}
    def live_text(s):
        if s not in cache:
            cache[s] = open(f'{SK}/{s}/SKILL.md', encoding='utf-8').read()
        return cache[s]
    reasons = collections.Counter()
    seen = set()
    skills = sorted(f[:-3] for f in os.listdir(PRE))
    for s in skills:
        new = norm(live_text(s))
        c = dict(CATS); r = []
        pre_items = items(os.path.join(PRE, s + '.md'))
        preset = {norm(i['text']) for i in pre_items}
        for idx, it in enumerate(pre_items):
            t = norm(it['text'])
            m = match(s, t)
            present = t in new
            if m:
                cls, reason, action, homes = m
                used.add(next(k for k in O if O[k] is m)); src = 'round 1'
            else:
                j = J.get((s, sha(t))); seen.add((s, sha(t)))
                pr = judge_problems(s, it['line'], t, j, A, live_text); problems += pr
                if j is None or j.get('class') not in CATS:
                    continue
                cls, reason = j['class'], j['reason']; reasons[norm(reason)] += 1
                a = A.get((s, j['sha'])); homes = a.get('homes', []) if a else []
                action = a['action'] if a else ('kept unchanged' if present else 'CHANGED BY ANOTHER JOB')
                if cls == 'right way' and not present:
                    # text changed after judging: judgment is stale unless the change is recorded
                    if not a:
                        problems.append(f'{s} L{it["line"]}: judged right way but text no longer in live skill (stale judgment)')
                src = 'round 2'
            for hs, ph in homes:
                if norm(ph) not in norm(live_text(hs)):
                    problems.append(f'{s} L{it["line"]}: home {hs} lacks phrase {ph!r}')
            if 'hadi' in t.lower() and not present and not homes and cls != 'outdated':
                problems.append(f'{s} L{it["line"]}: Hadi line changed without a recorded home')
            c[cls] += 1
            r.append(('pre', idx, it['line'], it['sec'], t, cls, reason, action, src))
        cl = dict(CATS)
        for it in items(f'{SK}/{s}/SKILL.md'):
            t = norm(it['text'])
            if t in preset:
                continue
            j = J.get((s, sha(t))); seen.add((s, sha(t)))
            pr = judge_problems(s, it['line'], t, j, A, live_text); problems += pr
            if j is None or j.get('class') not in CATS:
                continue
            reasons[norm(j['reason'])] += 1
            a = A.get((s, j['sha']))
            cl[j['class']] += 1
            r.append(('live-new', '', it['line'], it['sec'], t, j['class'], j['reason'], a['action'] if a else 'kept', 'round 2'))
        rows[s] = r; counts[s] = (c, cl)
    for k, v in reasons.items():
        if v > MAX_REASON_REUSE:
            problems.append(f'reason reused on {v} items (generic, not item-specific): {k[:90]}')
    unused = [k for k in O if k not in used]
    return rows, counts, problems, unused

SOURCES = """## Sources (all fetched via web search on Dec 25, 2026; cited in each skill's Right way section)
- Google eng-practices, What to look for in a code review: https://google.github.io/eng-practices/review/reviewer/looking-for.html
- Google SRE book, Postmortem culture: https://sre.google/sre-book/postmortem-culture/
- SRE book summary (toil, monitoring, blameless postmortems): https://synchronium.github.io/software-architecture-wiki/sources/site-reliability-engineering.html
- Actionable alerting notes: https://yingjie.dev/en/reading/google-sre ; https://orofold.com/en/notes/monitoring-and-alerts-small-product/
- Theory of Constraints: https://en.wikipedia.org/wiki/Theory_of_Constraints ; https://sqrbok.github.io/content/organization/03-process/06-theory-of-constraints.html
- VFX review process: https://skilldb.dev/skills/vfx-production-skills/vfx-review-process
- VFX pipeline overview: https://skilldb.dev/skills/vfx-production-skills/vfx-pipeline-overview
- VFX pipeline workflow (notes anchored to frame and version): https://frooty.ai/blog/vfx-pipeline-workflow-guide
- Never overwrite a published file: https://owllaxe.github.io/OpenUSD-First-Steps/ ; studios version every publish: https://www.sidefx.com/forum/topic/74506/lofi/
- Reproducible builds definition: https://reproducible-builds.org/events/berlin2016/reproduciblebuildsdefinitionII/ ; checksums vs signatures: https://studiomarzaduri.com/en/open-source/reproducible-builds-signed-releases/
- Post-production delivery pipeline (versions, approval chain, loudness spec): https://setstuff.com/en/help/post-production-pipeline
- Blender manual, Library Overrides: https://docs.blender.org/manual/en/3.2/files/linked_libraries/library_overrides.html
- EBU R 128 loudness: https://tech.ebu.ch/docs/r/r128.pdf
- Voice-over/ADR take and alignment workflow: https://github.com/kmgrassi/popcornready/blob/HEAD/docs/research/voiceover-adr-data-models.md
- Montreal Forced Aligner tutorial: https://eleanorchodroff.com/mfa_tutorial.html
"""

PATTERNS = [r'splice', r'changed frames|frames (it|that) change|affected frames', r'provisional', r'superseded',
            r'code (and the baked data )?(already )?proves?', r'then gate, then render|gate, then render',
            r'ci\.py --require|CI (is )?(fresh|PASS) before|before any Blender session', r'\bunsure\b', r'one render session']

def pattern_hits(rows):
    out = []
    for s in rows:
        for st, idx, line, sec, t, cls, reason, action, src in rows[s]:
            for pat in PATTERNS:
                if re.search(pat, t, re.I):
                    out.append((pat, s, st, line, cls, t, reason)); break
    return out

if __name__ == '__main__':
    rows, counts, problems, unused = main()
    print('overrides with no matching item (loop entries for skills that never had the line):', len(unused))
    if problems:
        print(f'PROBLEMS ({len(problems)}):'); [print(' ', p) for p in problems[:200]]; sys.exit(1)
    md = ['# SKILLS-RIGHT-WAY-AUDIT (Dec 25, 2026; round 2 SKILLS-RIGHT-WAY-AUDIT-2)', '',
          'Hadi, 21:31 EST: "Are all the skills for the workers have a right way principle so all of the skills are the right way to do their jobs or there are shortcuts in the skills?"', '',
          'Round 1 classified only the items it changed and stamped the other 707 "right way" by a keyword default; the reviewer called that a shortcut. '
          'Round 2 has NO default: every pre-audit item without a round-1 decision, and every item added to the live skills since the backup, carries an explicit judgment '
          '(class + item-specific reason) in `skills-audit/round2/judgments/*.jsonl`, keyed by the SHA-1 of the item text. `skills-audit/table.py` refuses to write this file when any item has no judgment, '
          'a stale judgment (text changed), a round-1 default reason, a reason reused on more than 2 items, a non-right-way class with no applied action, or a home phrase missing. '
          'Proof of the refusal: `skills-audit/round2/test_table_r2.py` (planted unjudged item, planted default reason, planted reused reason, planted unfixed outdated item).', '',
          '- **right way**: matches the cited professional method and current Hadi rules; kept.',
          '- **shortcut**: wording that permits a shortcut; rewritten.',
          '- **outdated**: true once, overtaken by a newer Hadi rule or the current kit, or self-marked superseded; rewritten, qualified, or removed with its true part kept.',
          '- **duplicate**: the same rule held in another skill (or twice in one); folded to one home.', '',
          '## Counts per skill (pre-audit items; live items added since)', '',
          '| skill | pre items | right way | shortcut | outdated | duplicate | live-new items | right way | shortcut | outdated | duplicate |', '|---|---|---|---|---|---|---|---|---|---|---|']
    tot = dict(CATS); totl = dict(CATS); n = nl = 0
    for s in rows:
        c, cl = counts[s]; k = sum(c.values()); kl = sum(cl.values()); n += k; nl += kl
        for x in tot: tot[x] += c[x]; totl[x] += cl[x]
        md.append(f'| {s} | {k} | {c["right way"]} | {c["shortcut"]} | {c["outdated"]} | {c["duplicate"]} | {kl} | {cl["right way"]} | {cl["shortcut"]} | {cl["outdated"]} | {cl["duplicate"]} |')
    md.append(f'| **total** | **{n}** | **{tot["right way"]}** | **{tot["shortcut"]}** | **{tot["outdated"]}** | **{tot["duplicate"]}** | **{nl}** | **{totl["right way"]}** | **{totl["shortcut"]}** | **{totl["outdated"]}** | **{totl["duplicate"]}** |')
    r1 = sum(1 for s in rows for x in rows[s] if x[8] == 'round 1'); r2 = sum(1 for s in rows for x in rows[s] if x[8] == 'round 2')
    md += ['', f'Judgment source: {r1} items decided in round 1 (explicit override, unchanged), {r2} items judged explicitly in round 2.', '']
    md += ['## Pattern sweep (every pattern fixed anywhere, searched in every item)', '', '| pattern | skill | set | line | class | item (first 90) | reason |', '|---|---|---|---|---|---|---|']
    esc = lambda x: str(x).replace('|', '\\|')
    for pat, s, st, line, cls, t, reason in pattern_hits(rows):
        md.append(f'| `{esc(pat)}` | {s} | {st} | {line} | {cls} | {esc(t[:90])} | {esc(reason)} |')
    md += ['', 'Homes chosen: film-wide method rules and the RENDER POLICY text -> section_zero_standards ("Right way method"); register rules -> worker_ops; cpu.lock -> worker_build "Heavy steps"; builder-brief checklist -> worker_build; narration generation -> section_zero_narration_fal.', '',
           'Not edited here: section_zero_unit_upgrade "Checks by job type" (owned by SKILL-CHECKS-IN-SKILLS-2); its items are judged, and any change is handed to that job.', '']
    md += ['## Round 2 notes (SKILLS-RIGHT-WAY-AUDIT-2)', '',
           '- Judging: 6 judge workers each read every assigned item against BRIEF.md (Hadi decisions 21:19, 21:03, 18:32, 16:48, 15:29/16:31, film_gate deliver, no unsure) and wrote class + item-specific reason + fix; Ravi applied fixes (round2/apply_r2.py) and judged every rewritten line (judgments/ravi.fixes.jsonl).',
           '- The five named lines (atomic changes "re-render and splice", worker_build Hadi 15:31, worker_ops Hadi 15:24, worker_review "provisional", worker_review self-marked superseded) were rewritten to the draft/chunk policy keeping Hadi\'s atomic-fix meaning.',
           '- Overruled judge: worker_review "No unsure verdict ... reviewer side" pointer kept (judge said duplicate): it is round 1\'s single reviewer pointer and carries the reviewer-side duty.',
           '- Handed to SKILL-CHECKS-IN-SKILLS-2 (owner of unit_upgrade "Checks by job type", not edited here): spec-fill reconcile path (`unit3-build/proof/spec_fill_reconcile.py`), draft-chunk render-policy copy -> pointer, film-check count "31" frozen (ci.film_checks() now 32). table.py allows these to stay verbatim only while that job is open.',
           '- Repair during apply: two judge fixes were edit instructions, not replacement text (standards grid opening, RENDER POLICY Unit 2 sentence); the first apply wrote the instruction text and swallowed the following grid/pause paragraphs; restored from the pre-apply copy and applied by hand; table, render-policy test and skills-watch markers re-run after.',
           '- Borderline calls left right way, for Ravi/Hadi: worker_build CHECK-SELFTEST-REF (build_unit still stops on selftest_checks, ~4 s code test before Blender; queued as KIT-SELFTEST-CHECKS-OFF-BLENDER); worker_ops preflight-before-admission and claim_proof on code jobs.', '']
    md.append(SOURCES)
    for s in rows:
        md += [f'## {s}', '', '| set | # | line | section | item (first 100 chars) | class | reason | action / home | by |', '|---|---|---|---|---|---|---|---|---|']
        for st, idx, line, sec, t, cls, reason, action, src in rows[s]:
            md.append(f'| {st} | {idx} | {line} | {esc(sec[:30])} | {esc(t[:100])} | {cls} | {esc(reason)} | {esc(action)} | {src} |')
        md.append('')
    out = os.environ.get('SKILLS_AUDIT_OUT', OUT)
    open(out, 'w', encoding='utf-8').write('\n'.join(md))
    print('wrote', out); print('pre', n, tot, 'live-new', nl, totl)
