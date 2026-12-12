---
id: N-628
beat: B038-B048
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:11 EST"
branch: muse/sz-jobs
---
# N-628 DOC audit: primary holes, B038-B048 packet (read-only grep JOB*.md, no project code run)

Scope: 11 CODE jobs N-477–N-487 + 22 W jobs (N-255–N-265, N-533–N-543) for B038–B048. Packet-level synthesis only; per-beat claims not restated.

## Claims (3, 0 duplicates)
1. **No beat in B038–B048 has live CODE + correct W primary together — the packet is context docs plus local shells, not primary-verified.** CODE: 11/11 `plan_ready: no`, 10/11 explicitly live fragment/root absent on host, live unbuilt, or not in live video (only J0118 local fragment copies read). W: correct primaries `flower/` (B039–B043) and `workshop/`/`pair/` (B043–B048) absent from assets-intake (computer/glaze/oned only; 13/22 W files state flower/workshop/pair/primary absent); the reachable substitutes are wrong-package — glaze ends at Beat 37 / frame 7298 (N-534, N-537, N-538) and computer numbering/picture conflicts with sz ordering at B045–B048 (N-541, N-542). Syncing flower+workshop and confirming live fragments on Ravi's head are prerequisites; more observe passes on substitutes cannot close this.
2. **Packet gate counts are unusable in both directions — do not sum or gate on them.** Cited `gaps_open` across B038–B048 context docs totals 103 (23,9,0,6,5,13,8,13,7,10,9), but B038's 23 contradicts its body (~2 open, CPT done; N-477), B040's 0 is false-clean against OPEN-1/2/3 (N-479), and B045's 13 contradicts 3 listed open gaps (N-540). A dashboard summing these simultaneously overstates B038/B045 and hides B040; recount from bodies (owner/reviewer) before any plan_ready promotion.
3. **Even after primary sync, execute is blocked packet-wide by voice/clock holes, not picture alone.** Ravi-only: B040 and B044 fragments name "Hadi cloned-voice take" with no placed Ravi take/strict selector (N-479, N-483 — hard FAIL in Ravi-only mode, never conditional), B048 voice_mode is free-text with a named Hadi take absent on host (N-487). Clock: fragment-vs-cut offsets grow ~14.3s (B040) to ~17s (B048) with no CLOCK reconciliation row (N-479, N-480, N-485–N-487), and B048's 4.496s slot cannot hold its 6.0s move + 0.90s hold. Retime + strict voice lock decisions must precede cue placement for the whole stretch.

gaps_closed=0, duplicates=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: `N-628,B038-B048,DOC,18:10,18:11,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
