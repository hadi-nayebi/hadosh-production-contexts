# REVIEW-S-B036-S-B037 — review of CTX-S-B036 + CTX-S-B037 (S passes)

Reviewer: REVIEW-S-B036-S-B037 · start 13:59 EST · end 14:00 EST. Hard 3-min cap.
Method: read both worker reports + B036.md / B037.md; verified each claim against the cited source
(B036.md STABLE/EVENTS/ASSETS, glaze/scene/scene.py lines, final_script.json, doc_comments.json,
glaze/checkpoint.json, CLOCK.md). json_writes=0 for both (no JSON/branch/asset write in either report).

## CTX-S-B036 (row 0408, done 13:53) — claims 5/5 OK on content, EFFECTIVE = no
1. OK — STORY narration quote matches B036.md STABLE audio_runs.audio-8[voice-b036] verbatim.
2. OK — B035 dissolve prim27 251.033–252.783 (STABLE), prim61 from film 258.6 (STABLE),
   B038 lift node film 265.515 = start of STABLE range 265.5–267.5.
3. OK — EVENTS camera rows: cut settles 243.1–243.6; live 21 spline keys film 250.733→255.503, then FIXED.
4. OK — History/Size labels, boat tags, origin→boat arrows missing live (STABLE/ASSETS);
   grid colour live rgb(148,142,120) vs cut (38,95,82) (ASSETS); flat-grid fade-out 244.0–244.6 +
   0.3–0.4 s bare-tray gap (EVENTS); scene.py:115 (fade), :144-147 (plaques), :157/:160/:162
   (arrows), :184 (label) all verified by direct read.
5. OK — wording diff matches B036.md PROPOSED narration bullet (spec.json beat 36) + STABLE narration.
BUT the deliverable did not land: B036.md has NO `## STORY` / `## VISUAL` sections and NO
CTX-S-B036 PASSES entry — only the plan_ready line was edited. The 11 claimed items exist only in
the worker report, not in the beat file. Sourced bullets carrying pass CTX-S-B036 in B036.md = 0.
Row 0408 was flipped done 13:53 while the STORY/VISUAL sections are absent — needs a closer/retry
to write them; do NOT re-flip done until they exist. No maturity edits possible (no S bullets in file).
CSV: CTX-S-B036,B036,S,13:51:40,13:53:00,1.3,0,0,5,0,0,0,no,REVIEW-S-B036-S-B037,0,0,0,no,n

## CTX-S-B037 (row 0409, done-partial 13:57) — claims 5/5 OK on content, EFFECTIVE = no
1. OK — final_script.json B037 line verified: "Let this grid mark a reference speed. The speedboat
   points above it. The slower houseboat points below." + CONCEPTS C036-039-1 in B037.md.
2. OK — visual-sequence times match B037.md EVENTS: grid lift 245.04–245.54, SPEED label
   245.54–246.04, brown arrow 247.04–248.04, chip 0→2→3 across 247.04–248.04, teal arrow
   248.04–249.54, houseboat drop 249.10–249.54.
3. OK — Hadi wave/ripple direction verified in doc_comments.json ("grid appears without any effect
   like a wave or ripple") and quoted in B037.md ## HADI, 2026-12-07T04:03:26Z.
4. OK (note) — brown arrow = speedboat origin→boat vector per scene.py:157,160 (orange (153,77,31));
   teal arrow = SPEED arrow growing down per EVENTS. NOTE: the teal arrow's src is spatial.py
   frame() (36,97,96), not scene.py:157,160 — citation imprecise, content right.
5. OK — checkpoint.json end_beat 37 verified; CLOCK.md B037 cut 244.04–249.82; EVENTS confirm
   speedboat lift missing in B037, live B038 265.515–267.515.
BUT as the worker's own report admits, the `## STORY` / `## VISUAL` sections were NOT written to
B037.md (done-partial). Sourced bullets carrying pass CTX-S-B037 in B037.md = 0; open_questions[2]
still sits unclosed in the file. The claimed gap closure exists only in the report. No maturity
edits possible (no S bullets in file). A closer must write the sections before the row goes done.
CSV: CTX-S-B037,B037,S,13:51:00,13:54:00,3.0,0,0,5,0,0,1,no,REVIEW-S-B036-S-B037,0,0,0,no,n

## Verdicts summary
- verified_ok 5 / verified_wrong 0 for both jobs (content); duplicates 0 both.
- effective no / no: sourced_items 0 < 3, events_added 0, gaps closed in-file 0, authority_read n
  (S synthesises C+W+H material; neither pass opened the SOURCE_MAP authority package fresh —
  B037 report states "no new source reads this pass").
- new_items counted in-file 0 / 0 (worker reports claimed 11 / 10 — those items are report-only).

## Playbook fix
- CTX.md v14 FAMILIES has no S-pass definition (format, effective test) — B037 worker flagged it
  (playbook_defects=1). Add an S section: `## STORY` + `## VISUAL` sourced bullets, effective test
  (sourced ≥3 in-file AND ≥1 gap closed in-file AND wrong ≤1 AND authority_read y/n per brief),
  and the rule that a row flips done ONLY after the beat-file sections exist (B036 shows a done
  flip with the sections missing).
