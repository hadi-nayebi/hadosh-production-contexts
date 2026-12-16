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
