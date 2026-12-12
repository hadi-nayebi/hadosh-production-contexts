---
id: N-256
row: CTX-W-B039
beat: B039
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:08 EST"
attempts: 1
report: JOB-ctx-w-b039-n256.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:06"
end: "17:08"
branch: muse/sz-jobs
---

# N-256 W B039 primary observe

ARC: ARC-4 (3D, approx B034/36–B048; camera above tabletop, background blur, focus centre above table) per `plans/context/HADI_ARC_20261211-1635.md` ARC table. 13-arrow check: NOT primary-verified this pass (see claim 1) — secondary record only.

Preflight: `~/workspace/section-zero/assets-intake/` contains only `computer/`, `glaze/`, `oned/` (+ tarballs/logs). No `flower/` anywhere under `~/workspace` (find for `flower` dir / `flower.py` / `vessels.json`: 0 hits). Read instead: `sz-jobs/.../plans/context/B039.md`, `plans/context/SOURCE_MAP.md`, `plans/context/CLOCK.md`, `plans/context/HADI_ARC_20261211-1635.md`, `sz-jobs/.../jobs/P062-full-video/final_script.json` B039. json_writes=0. plan_ready=no.

3 load-bearing claims, 0 duplicates vs B039.md:
1. **BLOCKED/SKIP — B039 primary package unreachable on this machine; 13-arrow count unverified.** SOURCE_MAP B039 row: authority = `flower/` (README.md, checkpoint38.json, flower.py, vessels.json, 38.wav, Beat-38.pdf), matched by speech INTAKE L225 flower/38.wav @259.900 ncc 0.997. That package is absent here, so this pass cannot primary-verify ray count, grow stagger, or offsets — no fake. Secondary B039.md says 2 carried (speedboat/houseboat) + 11 grow = 13 total, which would satisfy the THIRTEEN-ARROW RULE end-at-13 (HADI_ARC: "always end at 13", labels vary/arrows never), but it stays secondary until flower/ is synced. Sync flower/ before any PLAN relies on B039 numbers.
2. **final_script clock conflicts with live/CLOCK — do not use its start as a film cue.** final_script B039: kind:same src:cut start 279.12 dur 4.93 speech 3.8, "What would our map look like if we gave every vessel a number for speed?" CLOCK.md B039: cut voice 260.14–263.76, live 273.217/273.467, film−cut 13.08/13.33. B039.md live beat 273.217–278.907, voice 273.467–277.707 (4.24s). So final_script start 279.12 falls AFTER the live beat ends (+5.65 vs live voice start) and its dur 4.93 < live beat 5.69s. Three clocks (cut/live/final_script) disagree; per-beat voice-relative timing only, as CLOCK drift note already warns for B036–B039.
3. **ARC-4 look not evidenced in B039 record — blur/centre-focus is an open check, not a given.** ARC-4 requires camera above tabletop + background blur + centre focus. B039.md VISUAL/PICTURE: camera fixed `cam=s.camera(1)` end pose of B036 drop, no move in beat; no blur/focus entry anywhere in B039.md. Either B036 drop already delivers ARC-4 look (then B039 inherits it — needs player-frame proof) or live B039 misses ARC-4. PLAN must verify in player frames; do not add a camera move in B039 to fix it, primary recipe holds camera.

Gaps: flower/ primary absent (blocker for count/recipe verification), Beat-38.pdf unread, live screen positions/player frames not checked, ARC-4 blur/focus unverified, Hadi "13 new arrows" vs 11-new+2-carried conflict stays OPEN (B039 gaps[7]), plan_ready=no.

STATS: `N-256,B039,W,17:06,17:08,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,n`
