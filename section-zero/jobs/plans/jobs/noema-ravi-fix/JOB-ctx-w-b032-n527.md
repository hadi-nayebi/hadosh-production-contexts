---
id: N-527
beat: B032
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:52 EST"
branch: muse/sz-jobs
---

# N-527 W B032 primary recheck (glaze)

Primary read (text/grep only, no project code run): `~/workspace/section-zero/assets-intake/glaze/{README.md,production-notes.md,checkpoint.json,spatial.py,assemble.py,source/make_map.py,scene/README.md}` + `sz-jobs/section-zero/jobs/plans/context/B032.md`. Dedup vs `JOB-ctx-w-b032-n249.md` (narration staging, computer pins/colours, 13-set membership — none repeated below).
ARC: no ARC id in sources read, not tagged. B032.md concept only: direction is a clue, not a definition; sets up B033–B034.

3 load-bearing claims, 0 duplicates:
1. **Flat-camera handoff constraint:** glaze production-notes.md:3 requires holding "the original flat camera on both vessels and every lateral trial" through Beat 37, and spatial.py:9 holds the B034 plan view "pixel-for-pixel" with B035 as the only camera move. B032's alike→opposite comparison must therefore resolve on the flat plan with no camera drift, or the B034 hold breaks continuity.
2. **New-tag typography spec:** production-notes.md:9 + checkpoint.json type block fix vessel tags at Noto Sans regular 32px, names singular and lower case, existing 2D label offsets kept, name-to-pin leaders verified. The numberless hovercraft entry (B032.md) must use that exact tag treatment, not a special callout style.
3. **Kayak label moved, canoe/hovercraft geometry not in glaze:** source/make_map.py:7 shifts only the kayak label (409,361)→(397,380) among B032 vessels; canoe/hovercraft positions are inherited from `/mnt/data/cut31/words.py` (make_map.py:4-6), absent from the glaze package, and grep finds no "hovercraft"/"B032" text in glaze. Opposite-arrow geometry cannot be verified from glaze alone — do not cite glaze for it.

Gaps: B032 picture/geometry authority still outside glaze; plan_ready=no; reviewer=ravi, pending-review, not self-reviewed.

STATS: `N-527,B032,W,17:51,17:52,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
