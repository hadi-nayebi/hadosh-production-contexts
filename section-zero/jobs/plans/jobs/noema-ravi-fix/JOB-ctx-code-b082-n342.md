---
id: N-342
row: CTX-CODE-B082
beat: B082
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:24 EST"
attempts: 1
report: JOB-ctx-code-b082-n342.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:21"
end: "17:24"
branch: muse/sz-jobs
---

# N-342 CODE B082 observe (read-only text, no code run)

ARC intended: ARC-10 sphere/families completing the four concept families (activity = patrol/sport/transport, "Things we do") before B082a steps/B083 language-space hinge; clusters observed, not built — 0px ray movement, neutral bracket+title, pulse on "people". Src: `sz-jobs/.../jobs/B081-086.md` §0.1, §0.4, §0.7, §1 B082 row, §4.3-4; `plans/context/B082.md`.

Preflight: PASS for text — B082.md read; JSON `jobs/J0118-values-merge/work128/sc/section-zero/b078-082.json` read whole as text (only b078-082 fragment in sz-jobs tree; no nodes-bearing scene JSON found). No code/player run; picture claims text-only, not frame-verified.

3 load-bearing claims, 0 duplicates vs B082.md/N-279 (W):
1. **JSON is a skeleton: the entire intended B082 picture is absent, and its neighbour note contradicts the no-move rule.** `nodes/signals/cues/tracks` are all `{}`, B082 `on_screen_text: []` — no patrol/sport/transport rays, no neutral `#F2EEF6` bracket arc, no "Things we do" title plaque, no P1 pulse cue (plan §4.3 arc 532.87–533.17/title 534.59–534.82, §0.7 P1 cue 536.98, old clock). Narration asserts "cluster together" while this fragment draws nothing; legibility depends wholly on an upstream pose/family gate (§0.1c) that is not referenced in the fragment. Worse, B081 `visual.notes` in the same JSON says "rotate the existing rays into families" — the exact swing §0.1c/§0a.2 forbids (D2, 26–78px/frame in cut). Decision: build arc/title/P1 in b078-082 and strike the rotate note before any builder follows it literally.
2. **Clock retains the un-tightened long hold; plan absolute times cannot be copied.** JSON B082 560.244–567.945 (7.701s), voice-b082 560.344–565.845, then 2.100s silence to B082a @567.945 (`b082a-082d.json`); timing note admits "line 5.50s + 2.20s gap". Plan §0.10 tightened B082 6.37→5.5s (holds only) and §1 clock was 532.678–539.045 — JSON is +27.566s shifted (inserts upstream) yet longer, so copying §4.3/§0.7 absolute arc/title/pulse times lands ~27.6s early, and with no P1 the 2.1s tail is the D7 static defect (~3.0s flow 0.0) unbroken. Decision: re-anchor relatively to placed Ravi onsets (arc ≈ patrol onset −0.30s, title ≈ cluster onset −0.23s, P1 cue = people onset −0.17s per §0.7) and either trim tail to the 5.5s tightening or record why B082a needs the 2.1s settle.
3. **Naming/frontmatter will mislead PLAN: title, motifs, and gap counts all disagree with intent.** JSON title/purpose = "Things people do — draft: needs Hadi", `motifs: []`; intended plaque text is "Things we do" (§0a.4, §5 P1) and §1 role is recurring-categories payoff completing four families — a builder taking JSON title verbatim breaks one-name consistency with the other three plaques. `B082.md` frontmatter says `gaps_open: 0, sources_read: 0, plan_ready: no` while listing gaps[0..2]+gaps[grounded] OPEN. Voice is correctly Ravi placeholder (`ravi-b082`, gain 0.861) but `voice_mode` notes a Hadi variant exists — in Ravi-only mode that variant must never be swapped in. Fix title/motifs/frontmatter counts before PLAN trusts either file.

Gaps: upstream pose/family-gate evidence, placed Ravi word onsets, player frames (bracket/title legibility, ≤4 labels, family contiguity), live/sz-jobs JSON sync, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-342,B082,CODE,17:21,17:24,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
