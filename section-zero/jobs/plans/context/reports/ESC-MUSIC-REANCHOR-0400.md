# ESC-MUSIC-REANCHOR-0400 — B066 music re-anchor proof (dispatcher worker, 2026-12-14 04:12 EST)

STATS: row 38157 claimed_by dispatcher dl04:30, flipped done-unreviewed 04:12 EST; files changed jobs/ctx/38157.md + this report; gaps_closed=0 json_writes=0 (writes credited to row 30552); no live push, no new staging enqueue.

CLAIMS:
- The re-anchor already landed on staging via row 30552 ESC-MUSIC-B066-2210 (done, review effective yes REV-0043-1214, stage_writer id 1797222579139-30552, spool!=base both files); re-enqueueing would duplicate it.
- Re-measured fresh on newest local staging tree work/38037-render (duration 1200.782607, beats 195): B066 lead 0.559687 / tail 0.549333 exact (beat start 501.019564, voice-b066 501.579251-508.419918).
- Music edits beat-ID anchored: at=[beat,offset] for all 10 edits (B078 edit at [B078,0.460716]); B078 anchor bar 45 cue anchor, err 0.0s (no worse than -1.185s, not +1.686s).
- consumer-check: `python3 tools/music_fill.py system/scenes/section-zero-b001-035.final.json --check` in work/38037-render -> edits current PASS, segments 10, min_fill_seam 0.415; `python3 tools/validate_compartments.py <root>` -> 0 errors / 15 warnings. Same PASS on work/34740-root.
- Ear ?t=B066 + live push stays lane:main row 19273.
