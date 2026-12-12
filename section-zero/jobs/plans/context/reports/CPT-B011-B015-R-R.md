# CPT-B011-B015-R-R report (row 5695, redo of CPT-B011-B015-R row 4007)
Start 00:37 end 00:39 EST 2026-12-12. Cause addressed: previous attempt never fetched live fragment b011-015.json nor re-read Hadi chat, yet flipped done with gaps_closed=1 while the live-fragment gap line stayed open in B011–B015.

FETCH (zero GitHub): live fragment read locally from pipeline/wt/system/scenes/section-zero/b011-015.json (9,267 lines); mirror state pipeline/wt/.wt_state.json head 44ec499ce7d09c1ccd9f7226857a2153a864bfb1 branch muse/section-zero-polish; md5 52c234d8fab41c17f52710bcc815ca73, identical in work/alt-wt/system/scenes/section-zero/b011-015.json. Cue seconds resolved from same-mirror root pipeline/wt/system/scenes/section-zero-b001-035.final.json cues{}. Compared against push/section-zero/muse-polish/system/scenes/opening-1d-source-b011-015.json cites used by CPT-B011-B015-R. Grepped beat files first (49.33/tag-beautifully/72.05/arithmetic-anything absent; B013 fold-yacht 62.223 already recorded, not re-claimed as new).

NEW FACTS pasted FIRST into B011–B015.md ## GAPS, replacing the open live-fragment line in each (grep after: 0 remaining, 1 CLOSED line per file):
1. B011 tag-eye:2842 image asset name-tag-pierced-eye time [[tag-beautifully,0.24],closing-cut] = 49.333–120.467, opacity 0.13→1 by 49.493 — starts 1.479 s before B011 (50.812); identical to opening source :5397.
2. B012 station-canoe:4970 group has NO time field live (same opening :4050); per-child windows: illustrated-key-canoe [0,52.393], canoe-numeral [40.053,size-suppose+0.08], scan-ink-2 [53.993,+0.38], two-registration-tongue [63.713,120.467], withdraw-canoe [0,120.467].
3. B013 comparison-yacht:4377 group [fold-yacht 62.223,closing-cut 120.467], all 6 children same window; identical to opening :7033.
4. B014 arbitrary-name:8143 image [arithmetic-anything 72.053,closing-cut 120.467] — enters during B014; live asset anything-word-glazed DIVERGES from opening :8429 arithmetic-word-stone.
5. B015 eight-word-setter:7870 group [72.053,120.467] — starts 2.892 s before B015 (74.945); setting-tool/-shadow end arithmetic-eight+1.08=75.733; identical to opening :8163.
Companion stale lines fixed in same files: B011 ASSET live-vs-pipeline/wt unverified → CLOSED (mirror state above); B015 CTX-C live-unconfirmed + ASSET eight-word-setter-times-not-extracted → CLOSED; B014 CTX-C every-event-unknown → re-scoped OPEN for events other than arbitrary-name.

HADI: memory pointers re-read this pass (memory/2026-12-11.md:383 Hadi 02:29 quoted-"twice" token belongs to numbers not words; memory/2026-12-10.md:782 Hadi 22:21 values-vs-directions). Verbatim chat_read_messages quote NOT obtained, so the separate Hadi-verbatim gap lines in B011–B015 remain OPEN — not claimed closed.

FIX-2155: named live-fragment gap is now closed in all five beat files, so the fix's done-condition is met on that named gap (reviewer to mark effective; this job ends done-unreviewed, never done).
STATS new_items=8 sourced_items=8 events_added=0 gaps_closed=5 named (8 CLOSED lines incl. companions, 1 re-scoped) duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Live fragment identity/mirror head — src: pipeline/wt/.wt_state.json + md5 pipeline/wt/system/scenes/section-zero/b011-015.json
2. tag-eye 49.333–120.467 — src: pipeline/wt/system/scenes/section-zero/b011-015.json:2842 + section-zero-b001-035.final.json:9504,9652
3. station-canoe no time field, child windows — src: b011-015.json:4970 + final.json:9490,9510,9545,9652
4. comparison-yacht 62.223–120.467, 6 children — src: b011-015.json:4377 + final.json:9535,9652
5. arbitrary-name 72.053–120.467, asset divergence — src: b011-015.json:8143 + final.json:9564,9652 vs opening-1d-source-b011-015.json:8429
6. eight-word-setter 72.053–120.467, tool ends 75.733 — src: b011-015.json:7870 + final.json:9564,9652
Caveat: mirror .wt_state.json head 44ec499 (branch muse/section-zero-polish) vs Reviews 00:30 signal live cc698c6 — zero GitHub this job per dispatch, so head identity is per local mirror state only; fragment bytes are the canonical local copy (44 identical md5 copies).
