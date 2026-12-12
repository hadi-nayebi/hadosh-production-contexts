---
id: N-638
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
updated: "2026-12-11 18:13 EST"
branch: muse/sz-jobs
---
# N-638 DOC audit: numbering-trap census (beat vs package numbering)

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run. Snapshot during live concurrent writes (538 files at census count, 544 moments later; treat as snapshot, not ledger). ARC-tag: pipeline-integrity. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Computer-package offset is not constant — it drifts +4 → +13, so no arithmetic mapping is safe.** Census: 56/538 files mention `numbering`, 24 say `numbering trap`, 185 mention computer package, 122 cite `voiceNN`. Extracting explicit `film Bxxx = computer NN` statements (dropping one false parse B036/B048 and the superseded B058=52, corrected to 53 by N-201) gives 28 mappings over B052–B086: B052=48, B054=49a, B055=50, B056=51, B057=52, B058=53, B059=53a, B060=54, B061=54a, B062=55, B063=56, B064=57, B065=58, B066=59, B067=60, B071=63, B073=64, B074=65, B075=65a, B076=66, B077=66a, B078=67, B080=67b, B081=68, B082=69, B084=72, B085=72, B086=73. Offset distribution: +4×1, +5×5, +6×3, +7×7, +8×1, +9×2, +10×2, +11×2, +12×1, +13×5 (B084/B085 both citing computer 72 — barco material spanning the seam, per N-280 — needs Ravi ruling on the split). Six mappings land on letter-suffixed package beats (49a/53a/54a/65a/66a/67b) — splits, not renumbers. Any worker computing `voice(B-7).wav` or similar is right only in the B061–B067 window and wrong everywhere else; match by narration, never number (only 3 files state that rule explicitly).
2. **The trap is multi-package, not just computer.** Documented classes in-corpus: (a) pre-entry collision — computer 45/46/47 are post-B048 local-space material, not B045/B046/B047 (voice46.wav = B050); (b) oned folder numbering — `direction/beat-05/` ≠ B005, different sentence; (c) review/comment takes use film numbers while computer uses its own — B062's `review/voice/62.wav` vs computer-55, B087 = comment take 87, not computer 74/voice74 (man→woman offsets); (d) phantom ids — B069/B070 are zero-length placeholders that must not be renumbered away, while computer 69/70 are real language-space beats (= B082/B083 region); (e) id collision — B108 means both this video's ending beat and the parked next-video attention beat (N-368). Package co-occurrence with numbering/trap language: oned 31 files, grounded 24, glaze 18, comment 17, workshop 16 — every intake package carries the hazard, so a per-package rule ("computer is offset, others are direct") is false.
3. **No machine-readable mapping exists in the JOB corpus — the census above had to be prose-mined.** 0 files carry a frontmatter package/source-beat field (`package:`, `source_beat:`, `computer_beat:`); 58 files reference SOURCE_MAP/INTAKE_MAP by name but the mapping itself lives outside the JOB docs, and the 28 mappings in claim 1 are scattered as prose across ~24 trap files with one stale value (B058=52) and one seam double-claim (computer 72 → B084 and B085) still unruled. Until Ravi ratifies a single beat↔package table (or a frontmatter field) that workers must cite, every new W/CODE job re-derives the mapping and can silently import wrong-beat audio/picture; plan_ready stays no on numbering grounds alone for any beat whose package source is cited by bare number.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-638,ALL,DOC,18:12,18:13,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
