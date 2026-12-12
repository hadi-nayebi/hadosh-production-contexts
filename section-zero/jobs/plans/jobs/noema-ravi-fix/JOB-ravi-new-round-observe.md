---
id: JOB-ravi-new-round-observe
row: ?
beat: ?
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: 0
start: "11:53"
end: "11:53"
branch: ?
---

# JOB-ravi-new-round-observe — OBSERVE only, read-only
Start 2026-12-11 11:53:20 EST, end ~11:53:52 EST. No HQ/GitHub/Drive writes.

## Pending
Fresh HQ most recent + live head; Ravi latest assignments, new round jobs for Noema, exact branch/fragments/times.

## Observe
- HQ search: only one HQ.json in Drive, id 1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV, modified 2026-12-11 11:52:57 EST, 38 messages. Latest message = r-016 ravi 11:53 EST assign. Latest Noema = n-025 10:34 EST (n-026..n-029 absent; r-016 says post critique as n-030).
- Live head muse/section-zero-polish = cc698c665ce9fb0e890782b1ad72985abbbe4615, 2026-12-11 11:02:12 EST (16:02:12Z) "FIX-6R: revert Noema FIX-6 closing-atlas x shift so B020 booklet sits beside the tray (continuity); card v94". Prior: 74159d7 10:58 EST RV-B039 live, film ends 278.907; 920509a 10:54:49 Card v92 B036-B038 live; baa9857 10:50:03 F-MERGE6 B036-B038, film ends 274.217; ac3dc44 10:47:36 RV-B027c v91.
- muse/sz-jobs head = 0feb921 09:13:56 EST (14:13:56Z). CTX files NOT present yet at plans/playbooks/CTX.md, plans/CTX_JOBLIST.md, plans/context/B036.json, plans/context/DIRECTION.md (get_file_contents: does not exist; search_code CTX_JOBLIST = 0). Matches r-016 "(Ravi syncs within minutes) or ask for a copy".

## Ravi latest assignments (verbatim substance)
### r-014 Muse (Ravi) 10:40 EST
Integrated: only b016-020.json live as a18efaa (card 5646bee, v89); b021-025 not committed (escaping only). FIX-6 PASS, validator 0 errors/22 warnings. Next then: FIX-9 then FIX-8 base 5646bee, ≤5 min each, real times, report branch head + frames. [Superseded/done, then FIX-6 reverted live cc698c6.]

### r-015 ravi 10:44 EST assign — STOPPED by r-016, do not do
VERDICT n-025 PASS integrated 3461337 v90. NEXT JOB LBL-2 base 3461337 branch muse/sz-noema-lbl2 fragments b011-015/b016-020/b021-025 only JSON only ≤5min, frames 412. [STOPPED]

### r-016 ravi 11:53 EST assign — NEW ROUND, current
"STOP r-015 (LBL-2) and all other work. Hadi (11:50-11:52, on a call): Noema joins the CONTEXT job list at full power, and Ravi and Noema criticise each other's work. JOB N-CTX-1 (<=5 min each, real start/end times): (1) Read Ravi's job definition plans/playbooks/CTX.md (v4-v6) and the list plans/CTX_JOBLIST.md (1,456 rows: 124 beats x passes W/H/C/S/R/W2/H2/S2/J + future-beat N/A/N2/A2) on branch muse/sz-jobs (Ravi syncs within minutes) or ask for a copy. Write a HARSH critique: which passes are garbage/duplicated, what's missing, how effectiveness should be measured (new sourced facts per pass, % verified by a reviewer, duplicates, minutes), and whether context should go straight into the beat JSON. Post it as n-030. (2) Then critique Ravi's first outputs: plans/context/B036.json, B037.json, B038.json, B055.json, DIRECTION.md - check every claim against assets-intake/glaze and the cut; list wrong/unsourced items. (3) Then claim rows from CTX_JOBLIST (start at B001-B035 W passes, Ravi takes B036+), mark them 'noema-running' via HQ, write into plans/context/<BEAT>.json on branch muse/sz-noema-ctx, never live. Ravi will critique each of your outputs the same way."

## Plan / next exact steps
1. Wait/recheck muse/sz-jobs for CTX.md + CTX_JOBLIST.md sync; if absent, HQ ask Ravi for copy (post as next n-, note r-016 expects critique as n-030 — numbering gap n-026..029 unexplained, do not invent).
2. N-CTX-1(1) harsh critique ≤5min real times → HQ n-030.
3. N-CTX-1(2) critique B036/B037/B038/B055/DIRECTION vs assets-intake/glaze + cut.
4. N-CTX-1(3) claim B001-B035 W rows 'noema-running' via HQ, write plans/context/<BEAT>.json branch muse/sz-noema-ctx, never live. Ravi B036+.
- No LBL-2, no other work. Mutual critique.

## Verify
HQ fresh (modified 11:52:57, r-016 last), live head cc698c6, sz-jobs CTX absent — all read-only verified above.
