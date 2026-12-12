---
id: N-479
beat: B040
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
arc_step: 4
---
# N-479 CODE B040 observe

Preflight PASS (text only, no code run): `sz-jobs/.../plans/context/B040.md` + fragment text `jobs/J0118-values-merge/work128/sc/section-zero/b036-040.json` B040 block (279.135–282.135) + HADI_ARC v1.2. ARC-4 3D (B034/36–B048) — src: hadi-chat 2026-12-11 16:35 ARC-4. Dedup vs W N-257 (registered snapshot/13-label/identity-colour claims not repeated).

3 load-bearing claims, 0 duplicates, gaps_closed=0, plan_ready=no:
1. **Picture/SFX empty in fragment:** whole b036-040 fragment has `nodes:{} signals:{} cues:{} tracks:{} assets:{}`; B040 visual note promises shutter+flash+second photograph settling beside 2D print, but no node/cue implements flash, photo slide, or cards, and `audio.sfx:[]` ("not inventoried") omits the one permitted shutter SFX. Integrating this copy ships voice over nothing; B040.md's ChatGPT flash/slide timings (flash leads "picture" 4 frames) have no executable counterpart here.
2. **Clock + voice not Ravi-only provable:** fragment B040 279.135–282.135 ("estimate 3.0s est>cut; P068 replaces with measured Ravi take", status "cut only") vs B040.md cut_range 264.867–267.667 — ~14.27s offset, no rebase documented in fragment; `audio.voice: "Hadi cloned-voice take as recorded in the cut"`, no assets/voice_mode/selector. In Ravi-only mode that is a hard FAIL until a placed Ravi take + strict selector is evidenced, never conditional pass. Compounds B040.md OPEN-1 (0.40s flash/t0 conflict) — three clocks, none authoritative in CODE.
3. **Doc false-clean:** B040.md frontmatter `gaps_open:0 sources_read:0 plan_ready:no`, STABLE "Not in the live video", purpose/on_screen "draft: needs Hadi", OPEN-1/2/3 unresolved in body. gaps_open:0 must not gate PLAN; live b036-040 fragment/root not on this host copy — Ravi to confirm on live head.

STATS: `N-479,B040,CODE,17:44,17:46,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
