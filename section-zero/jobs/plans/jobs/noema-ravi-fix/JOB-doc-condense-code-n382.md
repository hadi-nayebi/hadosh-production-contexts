---
id: N-382
row: DOC-CONDENSE-CODE
beat: B049-B109
family: DOC
stage: condense
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:30 EST"
attempts: 1
report: JOB-doc-condense-code-n382.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:28"
end: "17:30"
branch: muse/sz-jobs
---

# N-382 DOC condense CODE-lane lessons — empty fragments / clocks → checks

ARC: cross-beat. Read-only grep/read of CODE job docs (N-309…N-371) + N-377 in this dir; no code run, no JSON writes. Max 3 checks; each is a hard gate, not advice. Never self-review; reviewer ravi, pending-review.

## The 3 checks (apply before PLAN/integrate, every beat)

1. **EMPTY-FRAGMENT GATE — voice + visual note + `nodes:{} signals:{} cues:{} tracks:{}` = FAIL, do not integrate.**
   - Evidence: 27 CODE docs report literal `nodes:{}` (grep over `JOB-ctx-code-*-n3*.md`), e.g. N-314 B054 metadata-only copy, N-319 B059 audio-only (note requires holding three axes/properties, nothing declares hold/clear), N-362 B102 voice over nothing (note dangles from cut B100/B101/B103/B104 insets).
   - Pass only if ONE is declared in the job doc: (a) picture authored in this fragment, (b) inherited subtree named + hold/clear explicitly stated (no undeclared cross-fragment persistence), or (c) beat cut per ARC-LOCK with a readme line saying so (cf. N-363: range names like `b102-107` otherwise invite false revival of cut B103/B104). Otherwise `plan_ready=no`.

2. **CLOCK/COPY IDENTITY GATE — never copy absolute times between copies; declare copy + clock + rebase, or re-anchor relatively to placed voice.**
   - Known systematic rebases (N-377): J0125 `frag_new/` = J0118 work128/sc **−6.547s**, same durations, B083–B109; staged → J0118 **+10.490s** at B059–B064 (reappears B109 vs J0107 timeline). Neither copy is yet ruled authoritative — Ravi must name one canonical copy/clock per stretch; until then state which copy every imported node/cue/track came from and the exact shift applied, verified per beat.
   - Copying also imports voice fields: J0125 adds `voices:{hadi:null,ravi:…}` where J0118 carries hadi-variant `voice_mode` text (N-377 claim 1) — in RAVI ONLY mode one non-Ravi clip is a hard FAIL, so the gate includes checking voice identity of the source copy, not just its times.

3. **NO-GLOBAL-SHIFT GATE — outside check 2's two constants, conversions are per-beat or they are wrong.**
   - Evidence (N-377 claim 3): plan→JSON offsets +2.703s (B061) to ~+49.6s (B086); final_script ~+9.85…+10.43s after JSON at B066–B080 but matches neither copy at B081/B083/B085; B050 dual clock (node/track = film −2.1333s inside one file, N-310); B052 note embeds −11.7s cut-clock value (N-312); B066–B071 scene→JSON offset drifts 0.269s (N-330).
   - Pass only if the job doc states, per beat: source clock, conversion used, and anchor (placed voice/cue onset). A single global shift applied to plan/final_script/note times, or an unstated conversion, = FAIL / `plan_ready=no`.

Gaps: authoritative copy/clock ruling (Ravi), live-root clock comparison, placed-take word onsets for re-anchoring — all still open per N-377; these checks block integration until closed, they do not close them. plan_ready=no, json_writes=0.

STATS: `N-382,B049-B109,DOC,17:28,17:30,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
