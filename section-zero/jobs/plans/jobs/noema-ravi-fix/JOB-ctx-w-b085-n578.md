---
id: N-578
beat: B085
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:02 EST"
branch: muse/sz-jobs
---

# N-578 W B085 primary recheck

ARC (sourced only): language-space translation step — src: `plans/context/B085.md` hadi_direction[3] LANG (look through another dimension to language space; first job translation, house→casa example). No OPEN item resolved.

Primary read (text/grep only, no project code run): `assets-intake/computer/Direction-review.srt` cues 84–86, `verify_language.py`, `ending-revision.md` edits 22–27 + closing note, `frame_review.py` Language space row; `plans/context/B085.md`. Deduped against JOB-ctx-w-b085-n282 (beat-72 mapping/narration-ahead, frozen camera + zoom/focus/dim values, identical boatness vector) — none repeated below.

3 load-bearing claims, 0 duplicates:
1. **Caption cue split gives recognition its own hold — do not merge B085's two clauses into one caption.** `Direction-review.srt`: cue 84 "Follow the boat direction from English into Spanish." 04:21.637–04:24.067, cue 85 "The word changes to barco." 04:24.437–04:25.977 (0.37s gap before it), cue 86 "We can still recognize what it means." 04:25.977–04:27.837 (1.86s, contiguous with cue 85). Decision: B085's final two clauses keep separate cues with the name-change cue ending exactly where the recognition cue begins; caption timing re-measured on placed Ravi take, not copied as absolute times.
2. **Acceptance gate: 'barco' label must be fully opaque by 3.95s into beat 72, and the proof frame is the settled state.** `verify_language.py` samples beat 72 at 3.95/duration and asserts `'barco' in record`, where `track()` only records labels with opacity>0.9 — a started-but-faint fade fails. `frame_review.py` proofs beat 72 at fraction 0.88 captioned 'Spanish boat direction'. Decision: PLAN/verify must check barco at full opacity at/before the spoken word (re-measured) and proof B085 near-settled (~0.88), not mid-travel.
3. **Both labels co-visible in one frame, and the correspondence is authored — never present it as measured.** `ending-revision.md` edits 22–25: lower magnification so both local maps share the frame, carry camera only partway between them, keep English 'boat' callout visible as Spanish word appears, separate English heading from its boat callout; closing note: "illustrative correspondence… positions and distances are authored for this film" (also `next-session.md`: schematic, not a measured similarity score). Decision: B085 must not crop/fade out the English chart to isolate barco, and no on-screen or narration wording may imply measured cross-language distance.

Gaps (unchanged, not closed): placed Ravi onsets unmeasured, C cut frames unkeyed (B085.md gaps[1]), plan_ready=no, json_writes=0. Reviewer ravi, pending-review; not self-reviewed.

STATS: `N-578,B085,W,18:00,18:02,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
