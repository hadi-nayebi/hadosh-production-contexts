---
id: N-378
row: DOC-RAVI-ONLY
beat: B011-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:30 EST"
attempts: 1
report: JOB-doc-ravi-only-n378.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:27"
end: "17:30"
branch: muse/sz-jobs
---

# N-378 DOC Ravi-only hazard inventory — Hadi takes/variants named in JOBs (read-only grep, no code run)

Scope: `hidden_files/ravi-fix/JOB*.md` (276 files; 231 mention Hadi). Rule: RAVI ONLY = zero Hadi clone, zero any other voice; one non-Ravi clip = hard FAIL, never rough/conditional pass. This inventories named hazards only — it does NOT audit live JSON/player, so it cannot PASS Ravi-only.

3 load-bearing claims, 0 duplicates:
1. **Early-film hazard was fallback-by-design, beats B011–B031 (+B015 named take).** `JOB-B011-015.md:26`: no `voices.ravi`, RAVI ONLY fell back to Hadi clone, order `[ravi,hadi,previous]`; `JOB-CONTEXT-ChatGPT-established.md:45`: 41 clips B001–B035, 20 Ravi, 21 missing B011–B031, root fallback = designed defect, fix `order=[ravi]` strict fail-closed. Named Hadi assets kept as `voices.hadi`: B016 `size-voice`, B017 `era-voice-17`, B018 `voice-18-revised`, B019 `recap-voice-19`, B020 `closing-voice-20` (`JOB-B016-020.md:33`); B015 `arithmetic-voice-15` (old wording; later `voices.hadi=null`, asset `ravi-b015`, `JOB-captions-b001-035.md:35,42,47`). Later JOBs claim strict/integrated (`JOB-VERIFY-ravi-zero.md:30` order `["ravi"]` strict; `JOB-v5-merge.md:26-27` live 41/41 Ravi by data but root fallback, v5 strict not shown live) — contradiction stays OPEN for Ravi: named takes remain selectable wherever a non-strict copy is authoritative.
2. **Mid/late hazard is advertised-but-unplaced Hadi variants + prose `voice_mode` (no `voices{}` lock), beats B050–B107.** JOBs naming a Hadi take/variant or `P063 adds the hadi variant`: B050 `voice46.wav`, B054 `voice49a.wav`, B056 `voice51`, B057 `voice52.wav`, B058 `assets-intake/computer/voice53.wav`, B062 `assets-intake/review/voice/62.wav` (numbering trap vs computer-55), B063 `voice56.wav`, B064, B066, B067 `voice60.wav`, B068 `assets-intake/comment/cont-takes/68.wav`, B071 `voice63.wav`, B074, B077 `voice65/66`, B079, B080, B082, B083, B085 `assets-intake/review/voice/85.wav`, B087, B088, B092, B093, B095, B097 `voice84.wav`, B102, B107 `assets-intake/grounded/takes/voice93.wav` (38 JOB files match hadi-take/variant/P063 pattern). Placed asset is `ravi-b0xx` in these JOBs, but B050/B057/B059–B061/B063–B065 explicitly have prose `voice_mode`, no `voices:{ravi,hadi}` dict, so selection depends on non-strict root fallback; B085/B102/B107 safer copy has `voices:{hadi:null,ravi:…}` while another copy advertises the variant and neither is named authoritative. Decision: exclude variant by construction (strict `order=[ravi]`, `voices.hadi=null` in authoritative copy); reviewer memory is not a control.
3. **Safe-by-text beats are narrow and must not be generalised.** B106: `voices:{hadi:null, ravi:"ravi-b106"}` despite Hadi take `grounded/takes/voice92.wav` existing — never swap in. B108/B109: no Hadi take of current wording, Ravi placeholder only (B109 wording itself unpicked A/B/C). B094e–g, B099: no Hadi take / Ravi placeholder. Absence of a named take in a JOB is not proof of absence in JSON/assets — beats not listed above (e.g. B001–B010, B032–B049, B051–B053, B055, B070, B072–B073, B075–B076, B078, B081, B084, B086, B089–B091, B094, B096, B098, B100–B101, B103–B105) are UNINVENTORIED here, not cleared. Gaps: live authoritative copy per beat, root strictness in player, clip-by-clip voice identity listen — all Ravi verify, plan_ready=no, json_writes=0, gaps_closed=0.

Never self-reviewed; reviewer ravi pending-review.

STATS: `N-378,RAVI-ONLY,DOC,17:27,17:30,3,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
