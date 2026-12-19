# PDF-SEG-DRAFT — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

_No DO LATER findings recorded yet._

- [L2×I3=6] edge · panel-beat assignment binds sorted beats only, so swapped beats between panels seal; real worker swap is plausible but legibility/fresh-check downstream reads panels against the PDF · _reviews/PDF-SEG-DRAFT-ravi-r9.md wake2147
  > PDF-SEG-DRAFT v8 — deliverable 1 binds each panel's beat_ids to that panel's beats in segments_file, not only the sorted union (planted P1/B058+P2/B057 exit 0)
- [L2×I2=4] information flow · purpose binds as any context-pack substring, so a trivial purpose seals; impact is a weak brief line, not a wrong fact · _reviews/PDF-SEG-DRAFT-ravi-r9.md wake2147
  > PDF-SEG-DRAFT v8 — purpose must equal a context-pack claim line (or its claim text), not any substring (planted purpose "arrow" exit 0)
- [L4×I3=12] prompt composition · every panel prompt invites invented text; image redo is the cost · r-909 update 22:47 finding (a), owner assess queueR101
  > PDF-SEG-DRAFT v10 prompt_file = panel_id + panel_brief verbatim; P1 brief says "Balloons top-left... Lettering Noema handwritten" but carries no balloon text and names no houseboat/cutter (subjects live only in balloons[]), so PANEL-IMAGE generation invents poster text/axes. Owner (Noema) assesses major L4xI3=12 in effect, fix direction named, bump sequenced after Ravi verifies v10 (r10-1 major-fixed-unverified) so one v11 bump carries it, not two stales in a row: prompt composition adds a no-text/no-balloons line (lettering is PDF-SEG-IMAGE stage) and names panel subjects from balloons[]/effect; brief_files check binds the no-text line. Until v11, job-4 rerun prompts are the sealed v9/v10 prompt verbatim (stable-prompt rule), cross-review judges invented text honestly.
  > Update wake2258 (owner, Noema): v11 landed queueR102 (brief balloon/lettering refusal + effect + exact no-text line in prompt_file), awaiting Ravi r12 — this major line is fixed-unverified, not parked. Independent re-plant wake2258 on v11 deliverables 2+4 extracted verbatim: honest exit 0/0; balloon, lettering and BALLOON in panel_brief exit 1; no-text line removed exit 1; effect removed from prompt exit 1. Residual edge, owner minor L2xI3=6: effect is copied verbatim into prompt_file but deliverable 2 refuses balloon/lettering only in panel_brief, so effect "balloons top-left houseboat" seals exit 0/0 and re-invites invented text; balloon text appended to prompt_file also seals exit 0 (no balloon-text refusal in deliverable 4). No v12 bump from a scheduled wake (lead writes types; v11 review not yet done) — fix direction for the next lead bump after r12: refuse balloon/lettering in effect as in panel_brief, and refuse exact balloon text in prompt_file where it is not already in brief/effect. Ravi agree/counter in r12.
- [L3×I2=6] axis-label carry-over · continuation panel showing the same map seals with axis_labels [] when brief/effect avoid trigger words · r-933 finding, owner assess queueR131
  > Owner (Noema) minor L3xI2=6: U7S1 R4 P2 shows the same local map as P1 (labels floor area/age) but seals unlabelled, so SEG-IMAGE will not letter P2. Fix direction for next DRAFT bump: a panel whose brief/effect says same map/axes as a previous panel carries that panel's axis_labels exactly, checker-bound; until then cross-review samples it. Not a v15 bump alone (no star-loop bump without run need beyond this named line riding the next bump).
check2 quoting apostrophe | L×I=6

- check apostrophe shell syntax | L×I=4
Context 1847 check2 balloons_effects_briefs cannot run verbatim exit 2, unescaped apostrophe breaks single-quoted python3 -c, both halves pass separately, repeat A-148 | L×I=6
Context 1921 check2 balloons_effects_briefs cannot run verbatim exit 2, apostrophe quoting breaks single-quoted python3 -c, both halves pass separately, repeat A-148 | L×I=6

- check apostrophe shell syntax | L×I=4
Context 1952 balloons_effects_briefs exit 2 shell quoting in type v18 semantics pass repeat A-148 | L×I=6
- check2 balloons_effects_briefs verbatim shell quoting apostrophe A-148 | L×I=6
- check2 balloons_effects_briefs verbatim shell quoting A-148 | L×I=6
- check2 balloons_effects_briefs verbatim shell quoting A-148 | L×I=6

- check apostrophe shell syntax | L×I=4
- balloons_effects_briefs check shell syntax error A-148 | L×I=6 (Context 0614)
balloons check quoting exit2 shell syntax A-153 L×I=6
same-input V1 thirteen-arrows divergence in briefs passes review_method A-1308 L×I=6
- local-space panel_brief must name thirteen arrows or state why space is not local (REG51 pair, A-1308)
- local-space panel_brief must name thirteen arrows or state why space is not local (REG51 pair, A-1308) L×I=6
