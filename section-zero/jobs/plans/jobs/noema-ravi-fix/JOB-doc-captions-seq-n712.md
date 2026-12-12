---
id: N-712
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---
# N-712 DOC: captions wiring at root — ordered steps and verification

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run. Never self-review; reviewer ravi. Sequence synthesis of N-644/N-655/N-660/N-675/N-683 — the ordering/dependency claim is new, prior findings cited not repeated as claims.

## CLAIMS (3)

1. **Step order is decision-first, fragments-last — reversing it is what produced the current dead packet.** Sequence: (a) Ravi names render source (`written.caption` vs derived `written.narration`), per-clip timing/split rule, and beat range — undefined today (`JOB-doc-caption-wiring-n655.md` claim 2; B032=5 clips, B033=3 clips, one beat-level caption, `JOB-captions-b001-035.md` VERIFY/FAIL); (b) root declares that contract (source field + enabled/default + range) — no such root key exists, packet diff is fragments-only (`JOB-doc-captions-root-n683.md` claim 1; `JOB-v5-strict-captions.md:37`); (c) only then attach caption text to fragments. Doing (c) first already happened: 35/35 caption text exists in v4/v5 while live fragments have `written.caption=None` all beats (`JOB-live-3f47149-audit.md:45`) and no player render is recorded anywhere (`JOB-doc-caption-census-n644.md` claim 2). Any new fragment work before (a)+(b) repeats that waste.

2. **The root edit must be decoupled from the rejected strict-root bundle, and applied to current live — not cherry-picked from v4/v5 trees.** Caption-bearing trees bundle captions with root `order=["ravi"]`+`strict=true`+`audio.js` (`JOB-v5-strict-captions.md:26,30`), rejected per r-013 with strict/player reserved to Ravi (`JOB-doc-captions-root-n683.md` claim 2; `JOB-doc-caption-v5-n660.md` claim 3). Ordered route: (a) Ravi publishes attachment point — live root SHA/include list + who owns root edit; (b) take caption *text* only from v5 rebase (`caption==live narration` 35/35, `JOB-v5-strict-captions.md:35`), never v4 fragments (pre-expansion B027/B030, would silently revert wording, `JOB-doc-caption-wiring-n655.md` claim 1); (c) extend or explicitly scope-out B036+ — coverage stops at B035 (`JOB-doc-caption-census-n644.md` claim 1), so root declaration must state range or B036+ inherits caption-off silently; (d) generate caption manifest bound to that base (beat, caption+hash, take id+hash, locked line, base commit, fragment+sha) — none exists (`JOB-doc-caption-manifest-n675.md` claim 3).

3. **Verification runs fail-closed in four gates, in this order; identity/count checks are not gates.** (i) Root gate: validator fails if any root-included beat in declared range lacks non-null caption under root declaration — today root validator passes identically captions absent/present-unwired/present-wired (41/41 both ways, `JOB-doc-captions-root-n683.md` claim 3; `JOB-live-3f47149-audit.md:40,45`). (ii) Text gate on merged/live tree: caption == placed take text == locked script per voice mode — not caption count (v5 merge dropped to "captions 35", `JOB-doc-caption-wiring-n655.md` claims 1,3; B015 passed identity while caption≠spoken, `JOB-captions-b001-035.md` OBSERVE). (iii) Coverage gate: ear/ASR for B001–B010/B032–B035 (never checked, only narration==final_script) + re-check B027/B030 vs expanded placed takes + per-clip split for multi-clip beats (`JOB-doc-caption-wiring-n655.md` claim 3). (iv) Player gate last: one in-player render check (visible, timed to clips, phone legibility) — owed in every packet doc, done in none (`JOB-captions-b001-035.md` FAIL 1; `JOB-v5-strict-captions.md:39`). PASS requires all four; any gate failing = FAIL, no conditional pass. Hadi listen remains final gate (`JOB-live-3f47149-audit.md:52`).

## GAPS
- Current live root beyond `3f47149` not re-audited in corpus for a caption key (N-683 gap) — step 2(a) must confirm before editing.
- Whether player reads root config at all is undocumented; if it does not, step 1(b) root declaration is necessary but not sufficient — player change is Ravi's.
- B036–B109 caption text/timing source unknown; sequence above scopes them, does not create them.

gaps_closed=0, duplicates=0, plan_ready=no, json_writes=0, status=done-unreviewed, reviewer=ravi.
