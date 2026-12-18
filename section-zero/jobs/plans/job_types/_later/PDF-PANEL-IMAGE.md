# PDF-PANEL-IMAGE — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [3x2=6] engine/binary-route · sealing binary + instance in separate landings leaves a mid-landing broken read; jobcommit binary route is the standing fix (n-2017), interim agent-layer put-file counted as engine debt · r-944 F1, r-948 parked agreement, queueR143
  At the next PDF-PANEL-IMAGE bump (not star-loop): one line in the type — binary deliverable and instance seal in ONE commit, image_sha named in the submit note; until jobcommit gains the binary route, the lane TLDR names binary files and the agent layer lands them, never a hand landing by a lead each round.
- [5x2=10] type/count-unchecked · brief-named counts (thirteen arrows) are in no deliverable check and generators do not count: R5 both sides sealed ~18 arrows, caught only by reviewer pixel count · tldr0308 cross-review R5
  Skill line added (count heads, retry once, record count in submit note); at next bump consider submit-note count key so review samples it mechanically. Owner to score.
- [2x2=4] prompt/seam · U11S1P1 (n-2100): vertical seam at ~20% width reads as a split-panel edge the brief never named; within <=1/5 pass bar, parked per r-1010 ruling — a second panel with the same seam promotes it to a prompt-line finding at next bump, not a one-off · tldr0632
- OWNER-REQUEST lane worker stall, no output, no session log in git: PDF-PANEL-IMAGE-U7S2P3-noema-REG1 CLAIMED Reviews-0238 2026-12-17T08:12:50Z, KILLED past kill_at 08:34:44Z; ravi copy sealed own 3.8 min vs 20-min kill, budget is not the fault · A-252, proposal job_types/_writer/proposal-noema-kill-sweep-stall.json · owner scores first
house cluster at arrow tail not centre | L×I=6
arrow direction and glyph marks diverge same input | L×I=6
arrow heads outward vs into origin same input | L×I=6

count thirteen heads before seal held first try L×I=6
cinematic water vs void anchor | L×I=6
style anchor partner divergence | L×I=6
icon cluster blank surface | L×I=6

- plus signs between token chips symbol vs no-text | L×I=4

- horizon seam style gap | L×I=4
Context 1854 approved-panel overlay ink box clipped SPEED up-arrow glyph; widen label ink box and threshold before compositing, then view final at full size | L×I=6 | run_evidence: PDF-PANEL-IMAGE-u4p2-P4-noema-CAL2
- unreadable fm scan | L×I=4
composition check vacuous for draft_brief, truth rests on visual review only | L×I=6
mint_critique audit must verify sha pins are sha256 of file bytes, not git oids: REG12 audit clean with composition_ref_sha 263ee387/standards_sha 02ed877b git oids vs sha256 a2e3b609/f7d81770 | L×I=9 | run_evidence: PDF-PANEL-IMAGE-U6S1P1-noema-REG12 Context1643
OWNER-REQUEST mint_critique audit clean verdict misses git-oid sha pins, audit must hash file bytes | L×I=9 | run_evidence: PDF-PANEL-IMAGE-U6S1P1-noema-REG12 Context1643
