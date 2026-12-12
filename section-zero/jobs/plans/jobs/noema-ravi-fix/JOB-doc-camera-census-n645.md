---
id: N-645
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
updated: "2026-12-11 18:14 EST"
branch: muse/sz-jobs
---
# N-645 DOC audit camera/motion defects census (read-only grep of JOB*.md in ravi-fix/, no project code run)

Method: 546 `JOB*.md`; case-insensitive `camera`/`\bmotion\b` file counts; defect-context lines (camera/motion on same line as defect/fail/broken/wrong/missing/jump/snap/jitter/stutter/drift/shake/abrupt/discontinuity/teleport/clip/occlusion/off-screen); regex defect categories; per-beat filename census B001–B110 (`JOB*-bNNN*`) with same-line beat+camera/motion cross-check; `^STATS` presence. Bounds: mention ≠ defect and ≠ compliance; category regexes overlap and can hit standards text (e.g. CONTEXT "no still >3s, camera ≤6px/f peak"), so counts are a triage census, not proven live-film defects.

## CLAIMS (3, 0 duplicates)
1. **Camera/motion coverage is a minority of the corpus, with almost no dedicated docs:** 172/546 JOB docs mention camera or motion (camera 147, motion 56, both 31, camera-only 116, motion-only 25, neither 374). Move vocabulary is thinner still: pan 23 files, zoom 10, dolly 10, tilt 37 (tilt ambiguous — also the 2D-plane concept). Only 1 filename-dedicated doc exists (`JOB-music-motion-b001-035.md`, music-led), so there is no camera/motion owner doc; findings are scattered inside per-beat ctx docs.
2. **The recorded defect shape is stillness, not bad camera moves:** 60 defect-context camera/motion lines across 54 files. By category: still/static/no-move 42 files, camera-speed/px-per-frame 11, missing/absent camera node 8, jump/snap/pop/stop-start 7, motion-unverifiable-from-fragment 5, offscreen entry/exit 1. Named instances match: B053 entry defect (x-motion starts 348.8667 with canoe at x=1360, offscreen right of 1280), B054 still-image risk (only opacity keys in-window, fan tracks=null), B059 stillness D9 (fan ray tracks hold 386.427–392.767, 6.34s), B062 static picture with still-gap 411.07–414.38 >3s candidate FAIL. Fix queue should audit still-gaps/static holds first; whip/jump hunting is the smaller class.
3. **34 beats are camera/motion-blind in their own beat files, 21 blind everywhere — concentrated late:** B006, B007, B010, B011, B012, B014, B018, B028, B029, B031, B044, B045, B049, B069, B075, B087, B088, B090, B091, B092, B094–B105, B108, B110 have zero camera/motion mention in all their beat-named files. Same-line cross-check rescues 13 (B007/B010/B011/B014/B018/B028/B031/B049/B069/B087/B095/B105/B108 have ≥1 beat+camera/motion line somewhere), leaving 21 with no explicit line at all: B006, B012, B029, B044, B045, B075, B088, B090, B091, B092, B094, B096, B097, B098, B099, B100, B101, B102, B103, B104, B110 — the B088–B110 tail is effectively unaudited for camera/motion. Ingestion is not the blocker: only 8/172 camera/motion docs lack a `^STATS` line (vs 37/546 overall), but 161/172 sit at done-unreviewed, so none of this is verified. Reviewer ravi pending-review; never self-review; plan_ready no.

STATS: `N-645,ALL,DOC,18:13,18:14,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
