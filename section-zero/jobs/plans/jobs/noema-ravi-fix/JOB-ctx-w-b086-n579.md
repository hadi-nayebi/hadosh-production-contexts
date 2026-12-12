---
id: N-579
beat: B086
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:04 EST"
branch: muse/sz-jobs
---

# N-579 W B086 primary recheck (dedup vs JOB-ctx-w-b086-n283)

Primary reachable, read-only text/grep, no code run: `assets-intake/computer/language_space.py` (FAMILIES/LANGUAGES/MAP, `language_scene` beat 73), `Direction-section-transcript.txt:75-77`, `ending-revision.md:33-36`, `next-session.md:5`; `sz-jobs/section-zero/jobs/plans/context/B086.md` (not live, narration raw src:none, gaps C/H open). ARC: none newly sourced in this pass — no ARC tag added; N-283's ARC-12 stands unrepeated. OPEN items not resolved.

3 claims, 0 duplicates vs N-283 (claim 1 corrects it):

1. **CORRECTION to N-283 claim 2: the pull-back IS a zoom-out, just not in `shot_clock.py`.** `language_space.py` beat 73: `inward=1-ease(t,.12,.92)`, `zoom=1+1.05*inward` (2.05→1.0), `focus=blend(C, blend(tips[0],tips[1],.60), inward)` — focus travels from 60% toward Spanish back to frame centre (640,360), and `project()` applies zoom to every root/centre/tip. Frozen shot pose ≠ frozen camera. PLAN must stage a real ~2x zoom-out over most of the beat (t .12–.92) alongside the fade-up N-283 found; a hold-plus-fade rebuild would lose the beat's main motion.
2. **Language names do NOT clear at exit — only boat/barco do.** Beat 73 draws `label(im,name,...)` for all 12 languages with `identity=arrived` (no fade term; panel=0 at beat 73), while only the `boat`/`barco` callouts get `show=1-ease(t,.12,.54)`. So B086's "Now try it without either name" (per N-283) removes the word labels, not English/Spanish/etc. Exit frame = 12 named maps, equal weight, no boat words. Do not fade language headings to match a "names gone" reading.
3. **The shared-meaning claim is carried by exactly one unjittered arrow per map.** Each language map draws the 12 FAMILIES directions (natural 2 + made 3 + activity 3 + property 4) at `.13*zoom` scale; `local_tip`: `varied=1 if i==0 or n=='boatness' else 1+.18*sin(...)` — boatness alone keeps identical direction/length in every language, all other 11 arrows vary ±18% by language. PLAN: keep boatness pixel-parallel across sheets/maps and let neighbours jitter; jittering boatness or freezing all 12 both break the visual argument ("follow one meaning" = the one arrow that doesn't change).

Gaps: C cut frames unkeyed, H memory-only (B086.md gaps[1-2]), placed-voice onsets unmeasured, plan_ready=no, json_writes=0, reviewer ravi pending-review, never self-reviewed.

STATS: `N-579,B086,W,18:02,18:04,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
