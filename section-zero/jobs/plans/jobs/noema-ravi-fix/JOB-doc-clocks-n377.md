---
id: N-377
row: DOC-CLOCKS
beat: B049-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:29 EST"
attempts: 1
report: JOB-doc-clocks-n377.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:26"
end: "17:29"
branch: muse/sz-jobs
---

# N-377 DOC clock-conflict inventory — fragment copy offsets (from CODE JOBs, read-only grep/read, no code run)

ARC: cross-beat; every offset below misplaces voice-keyed picture/cues if absolute times are copied between copies. Source = CODE job docs only (N-309…N-371 in this dir); no JSON re-read, no code/player run this job.

## Fragment copy offsets table

| Offset (copy B − copy A) | Beats / fragment | Copy A → Copy B | Evidence (CODE job) |
|---|---|---|---|
| **−6.547s** | B083–B085 `b083-086a.json` | J0118 work128/sc → J0125 `frag_new/` (same durations) | N-343 B083 589.345→582.798; N-344 B084 595.705→589.158; N-345 B085 602.985→596.438 |
| **−6.547s** | B087 `b086b-087.json` | J0118 → J0125 frag_new | N-347 B087 642.326→635.779 |
| **−6.547s** | B088–B089 `b088-092b.json` | J0118 → J0125 frag_new | N-348 B088 647.466→640.919; N-349 B089 652.506→645.959 |
| **−6.547s** | B093–B094h `b093-094d.json`+`b094e-094j.json` | J0118 → J0125 frag_new | N-353 B093 677.06→670.513; N-354 B094 685.659→679.112, B094e/h same shift |
| **−6.547s** | B095, B097 `b095-099.json` | J0118 → J0125 frag_new | N-355 B095 749.567→743.02; N-357 B097 763.526→756.979 |
| **−6.547s** | B102, B105, B107, B109 `b102-107.json` | J0118 → J0125 frag_new | N-362 B102 789.085→782.538; N-365 B105 797.743→791.196; N-367 B107 807.784→801.237; N-369 B109 822.778→816.231 |
| **+10.490s** | B059 `b056-060.json` | staged (N-144/N-202) 387.188 → J0118 397.678 | N-319 |
| **+10.490s** | B062–B064 `b061-065.json` | staged (N-147/148/149) → J0118 | N-322 B062 411.152→421.642; N-323 B063 418.129→428.619; N-324 B064 425.455→435.945 |
| **−10.49s** | B109 timeline | J0118 822.778 → J0107 timeline 812.288 | N-369 |
| **−2.1333s** (node/track only) | B050 v3 file | film time (beats/audio/cues) → NODE/TRACK = film−2.1333 | N-310 beat 320.891 vs node 318.7577 |
| **+2.703s** | B061 plan→JSON | B061-065.md scene 399.812 → brief-p074 JSON 402.515 | N-321 |
| **−11.7s** (stale note) | B052 `visual.notes` | JSON beat 347.078 vs note 5:35.35=335.35 | N-312 |
| **+3.816s / +3.88s** | B073 / B075 plan→inferred JSON | plan 470.345→474.161; 483.778→487.661 | N-333, N-335 |
| **~+10.8s** | B076 staged→sz-jobs | staged p076 498.361 → sz-jobs 509.201 | N-336 |
| **+21.911s / +27.566s / ~+49.6s** | B079 / B082 / B086 plan→JSON | plan 509.512→531.423; 532.678→560.244; 560.045→609.625 | N-339, N-342, N-346 |
| **+~9.85 to +10.43s** (final_script later) | B066, B071, B072, B080 | JSON start vs final_script start (460.1/479.3/486.2/553.16) | N-326, N-331, N-332, N-340 |
| **drifting +13.370→+13.639s** | B066–B071 scene→JSON | offset grows 0.269s across stretch; no B070 marker | N-330 |

3 load-bearing claims, 0 duplicates:
1. **One systematic copy offset dominates the back half: J0125 `frag_new/` = J0118 work128/sc −6.547s, same durations, B083–B109.** Every CODE job that diffed both copies (N-343–N-349, N-353–N-357, N-362, N-365, N-367, N-369) reports the identical −6.547s shift, and none names either copy authoritative; J0125 also adds `voices:{hadi:null,ravi:…}` where J0118 carries the hadi-variant `voice_mode` text. Decision: Ravi must name ONE authoritative copy/clock for B083–B109 before any PLAN/integrate; until then copying cues/nodes between copies misplaces whole stretches by 6.547s and may inherit the unlocked hadi-variant path (Ravi-only hard FAIL risk).
2. **A second systematic offset, +10.490s, separates staged fragments from the J0118 clock at B059–B064 — and reappears at B109.** N-319/N-322/N-323/N-324 all report staged→J0118 = +10.490s with beat length/voice offset preserved; N-369 finds J0107 timeline B109 exactly 10.49s before J0118. Decision: any staged picture/pulse/label imported into J0118-based fragments needs +10.490s rebase (or the reverse), verified per beat — never copy absolute times; pin canonical fragment+clock in each B0xx.md (currently absent, e.g. B062.md/B063.md per N-322/N-323).
3. **All other clock conflicts are heterogeneous — no single rebase constant exists outside claims 1–2.** Plan→JSON offsets range +2.703s (B061) through +3.8s (B073/B075), ~+10.8s (B076), +21.911s (B079), +27.566s (B082) to ~+49.6s (B086); final_script sits ~+9.85…+10.43s after JSON at B066–B080 but matches neither copy at B081/B083/B085; B050 hides a −2.1333s node/track-only dual clock inside one file; B052's note embeds a −11.7s cut-clock value; B066–B071 scene→JSON offset itself drifts 0.269s. Decision: integrators must re-anchor relatively to placed voice/cues per beat and state the conversion used; a global shift applied to plan/final_script times will silently break word-sync (e.g. B061 cruise entry, N-321).

Gaps: authoritative copy/clock ruling (Ravi), live-root clock comparison (not in CODE docs), placed-take word onsets to re-anchor against, plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-377,B049-B109,DOC,17:26,17:29,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
