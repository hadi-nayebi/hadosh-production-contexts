---
id: N-616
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
updated: "2026-12-11 18:09 EST"
branch: muse/sz-jobs
---
# N-616 DOC audit hard-FAIL voice list B001–B111 (14) evidence recheck (read-only grep JOB*.md in ravi-fix/, no project code run)

Source of the 14: N-497 (B001–B048, 12) + N-512 (B049–B111, 2) = 14/111, with
3/111 strict-provable (B007, B015, B106). Each beat below rechecked against its
own CODE JOB text, not just the census summaries.

## CLAIMS (3, 0 duplicates)
1. **The 14, verified beat-by-beat:** B002 (N-441: voice-02 "Hadi cloned-voice take as recorded in the cut"), B010 (N-449: sz-jobs `voices:{hadi:voice-10-revised, ravi:null}`), B036–B045 (N-475–N-484: every local fragment `audio.voice`="Hadi cloned-voice take as recorded in the cut", no `voices`/`voice_mode`/placed Ravi clip; B041–B045 state hard FAIL explicitly), B073 (N-333) + B075 (N-335) (`audio.voice: UNKNOWN_PLACED_CLIP_unmoved_shell`, no Ravi asset in audited copy). Count re-adds: 2+10+2=14; no beat double-counted, none missing from the census lists.
2. **"Hard-FAIL as written" ≠ 14 proven non-Ravi clips in the live film — three evidence grades must not be flattened:** (a) proven-Hadi-only in audited copy: B036–B045 shells (but N-475/N-477/N-478 record live/STABLE Ravi placeholders for B036/B038/B039 absent from local copy — copy conflict, live identity still placeholder-unproven); (b) stale-copy: B010 live 3f47149 already has `ravi-b010`, only sz-jobs copy fails; B002 is conditional ("if that voice-02 is what JSON places", N-441); (c) unknown-identity: B073/B075 shells prove no Ravi clip, not a non-Ravi one. All 14 fail Ravi-only zero *as written in the audited copy* (zero tolerance, never conditional pass), but only a root/player clip audit on the authoritative copy can say how many are live-film failures vs copy-sync defects.
3. **No later JOB in ravi-fix retires any of the 14:** grep of post-census DOC JOBs (N-513+) mentioning B002/B010/B036/B073/B075 returns only unrelated counter/provenance audits (N-610, N-612); no fix/sync/strict-lock evidence for these beats is recorded. Closure requires, per beat: authoritative copy named, placed `voices.ravi` with `hadi:null`, fail-closed selector, clip-level player audit — then Ravi re-census. Until then 14/111 stands as the audited-copy count. Reviewer ravi pending-review; never self-review; plan_ready no.

STATS: `N-616,ALL,DOC,18:08,18:09,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
