---
id: N-674
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:18 EST"
branch: muse/sz-jobs
---
# N-674 DOC audit: on_screen governance packet (owed, not extant)

Read-only grep of `JOB*.md` in ravi-fix/ only (573 files at snapshot); no project code run. ARC-tag: pipeline-integrity / legibility inventory. Extends N-667 (contradiction census) with the decision-packet gap only — does not restate its empty-inventory or semantic-mismatch claims. Never self-review; reviewer ravi pending-review.

Census: `on_screen` 125/573 files, `on_screen_text` 129 mentions, `on_screen_text_note` 23 files, `draft: needs Hadi` 75, `not frame-verified` 40, `not inventoried` 18, `awaiting Hadi review` 17, `govern*` 8.

## CLAIMS (3, 0 duplicates)
1. **No on_screen governance packet exists to rule from.** `on_screen`+`packet` co-occur in only 5/573 files, and none is an on-screen decision packet: they are caption census (N-644), ending packets (N-388/N-406), validator packet (N-657), zero-box census (N-666). `govern*` appears in 8 files; the only beat-level governance ask is B004 "Draft-vs-locked cannot both govern a rebuild… Ravi/Hadi ruling needed on which status governs" (`JOB-ctx-code-b004-n443.md:24`), plus N-667 itself — the rest govern arrows/route/shift-list. So the ruling N-667 requests has no packet, owner, or queue entry in the corpus: 125 files of evidence, zero decision artifact. Owed packet (Ravi-owned, Hadi-ratified): one doc listing per-beat declared text, rendered label nodes, spoken term, and current state, with the single question "which field governs when note/status/picture disagree" answered once, not per beat.
2. **One free-text note conflates three separate approvals, so no approval can be recorded cleanly.** `on_screen_text_note`/draft-note variants bundle (a) wording approval — `draft: needs Hadi` in 75 files; (b) frame verification — `not frame-verified` in 40 files, with zero positive `frame-verified` records in the corpus (the 2 non-"not" hits are "cannot be frame-verified" B099 and a quoted note in N-409); (c) inventory completeness — `not inventoried` 18 files, `other labels not inventoried` 12. Suffixes vary freely ("labels read from the cut frames", "all-caps labels pulled from the Doc visual notes…", "read from the cut frames"), i.e. provenance, approval, and verification share one unparsed string with no enum. Hadi approving wording therefore cannot clear frame-verification, and a frame check cannot clear inventory — any single-field edit falsely implies all three. Packet must split state into three fields (wording: draft/approved; frame: unverified/verified+date; inventory: partial/complete) before any beat can move to plan_ready on text grounds.
3. **Approval scope is undefined: the same draft stamp covers purpose, visual, status, and text at once.** `awaiting Hadi review` in 17 files, `approved` 21, `locked` 128, but no file records a per-beat on-screen sign-off (approver + date + scope). Named: B009 "every field is flagged draft: needs Hadi" (`JOB-ctx-code-b009-n448.md`), B010 purpose/note/visual-why/status all draft/awaiting (`JOB-ctx-code-b010-n449.md`), B011 purpose/note/teaching-why all draft (`JOB-ctx-code-b011-n450.md`). If Hadi approves B009's text, nothing says whether purpose/visual/status clear with it or stay draft — workers must either reopen approved beats or silently clear unapproved fields (the N-667 trap, at packet level). Acceptance for Ravi: packet table with one row per beat (declared / rendered / spoken / three-state fields from claim 2 / approver / date), a stated default for beats Hadi does not rule on, and a rule that clearing one field never clears another. Until that packet is ruled, plan_ready=no for text governance film-wide.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-674,ALL,DOC,18:17,18:18,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
