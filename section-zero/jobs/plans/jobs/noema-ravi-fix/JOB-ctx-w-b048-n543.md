---
id: N-543
beat: B048
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:56 EST"
branch: muse/sz-jobs
---

# N-543 W B048 primary recheck

Preflight PASS (not SKIP): `~/workspace/section-zero/assets-intake/computer/` present and `sz-jobs/section-zero/jobs/plans/context/B048.md` present. Read-only text/grep only; no project code run. Dedup vs JOB-ctx-w-b048-n265 (workshop-absent, final_script third clock, computer numbering/13-tips): none repeated below.

ARC (sourced): computer local-space entry — transcript opens "Let's step inside the computer and look at our map another way" (computer/Direction-section-transcript.txt:1) and README:3 frames Beats 45–76 as following "the two photographs into local boat space."

3 claims, 0 duplicates:
1. **7-second entry lead-in is primary-anchored, not just B048.md narration timing.** Transcript: B048 line at 0:00, next line ("Remember this photograph?") at 0:07 (Direction-section-transcript.txt:1-3); README:5: review "includes the established seven-second lead-in and starts its photographic growth 68 frames before the lock in the review copy," legacy splice uses that overlap. PLAN: B048 picture must budget the full ~7s lead-in + 68-frame pre-lock growth overlap; cutting on narration end alone truncates the handoff into the photograph.
2. **Locked-cut handoff frame is a hard boundary constraint.** README:5: "Before a cumulative export, resolve the handoff at frame 9137 and verify all 9137 approved frames"; README:23: "Do not combine the complete movie until the locked cut can be preserved through frame 9136 inclusive," and "Keep the same workshop lead-in on each review" (README:5). PLAN/verify must preserve frames ≤9136 byte-/frame-identical and resolve 9137 explicitly — B048 entry cannot be re-timed in isolation.
3. **Inside-map must be source-registered, no screen-space substitutes.** README:8: keep `pins.json`/`world.json` "byte-identical to those sources," "No screen-space replacement endpoint tables are permitted for the workshop poses," test "both complete named sets, every tip and both origins before releasing any overlay." So the map that reappears inside (post-dot/photograph) must land in the registered pose from those files; a hand-placed endpoint table is a defect even if tip count looks right.

Gaps remain: plan_ready=no (B048.md: picture-vs-narration clock, 0.5s event/C pass, CPT owed; live B048 unbuilt). gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-543,B048,W,17:55,17:56,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
