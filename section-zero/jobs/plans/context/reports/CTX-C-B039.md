# CTX-C-B039 — report (RETRY; previous attempt killed 13:20 with no report; frames reused)

Job: CTX-C-B039, row 0287, beat B039, pass C (cut frames every 0.5 s).
Start 13:23:35, end 13:27:xx (real clock, America/New_York). Previous attempt had
already extracted 12 frames plans/jobs/CTX-C-B039/c_01..c_12.jpg (cut 259.6–265.1,
every 0.5 s); this pass reused them, no new ffmpeg extraction.

## What was added to plans/context/B039.md
- Beat-38.pdf read: frames 7298–7516, "Transfer the two ceramic vessels to word
  tags; add ten familiar vectors and the cutter, sharing the original origin."
  Closes gaps[2]. New PROPOSED bullet beat38-pdf.
- Live fragment re-verified from the local worktree copy
  pipeline/wt/system/scenes/section-zero/b036-040.json: beats[id=B039] start
  273.217, end 278.907, narration matches STABLE. The gh.py 404 in gaps[5] was a
  remote-path issue, not a live-data problem. Closes gaps[5].
- Plate spacing measured from flower.py:17 locations{}: closest centre pairs
  canoe–coracle 61.7 px, longship–hovercraft 59.5 px; plate height ~32 px
  (NotoSans 32 + padding) gives edge gaps ~26/~25 px ≈ 1.1 cap heights —
  CLUTTER rule 5 PASSES, narrowly. Closes gaps[6]. New PROPOSED bullet.
- 2 new EVENTS rows from frames actually opened: c_03 @260.6 doubled speedboat
  tag (ghost old tag above new plate; both ceramic boats still visible);
  c_06 @262.1 both ceramic boats gone, 5 rays visible, kayak chip ghost.
  Confirms the prior L-pass fade/tag rows; no contradiction.
- SOURCES READ table updated (this pass): live fragment y (local wt copy),
  cut frames y (c_03, c_06 opened; all 12 exist), authority flower/ y
  (Beat-38.pdf + flower.py:17,29,32), frag_log y (74159d7 RV-B039),
  doc_comments y ("every vessel": 0 B039-specific of 33), Hadi chat n this
  pass (prior H passes: none found; H2 still pending).

## Gaps closed: 3 (gaps[2] Beat-38.pdf, gaps[5] live re-verify, gaps[6] plate spacing)
## Gaps still open
- gaps[3]: Hadi chat db verification (H2 pending; prior H passes found none).
- gaps[4]: live JSON keys vs flower recipe numbers (R/S pass).
- plan_ready stays no — missing: live screen positions (player frames), Hadi
  chat db verification.

## Playbook defects
- None new. Note: gh.py GET of the fragment 404s while a local worktree copy
  exists and verifies — workers should try the local wt copy as fallback
  before recording authority_read=n (already noted as GH.PY FALLBACK 13:07).

STATS new_items=4 sourced_items=4 events_added=2 gaps_closed=3 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Beat-38.pdf says frames 7298–7516 and "Transfer the two ceramic vessels to word tags; add ten familiar vectors and the cutter, sharing the original origin." — src: flower/Beat-38.pdf
2. Local worktree fragment beats[id=B039] start 273.217, end 278.907, narration "What would our map look like if we gave every vessel a number for speed?" — src: pipeline/wt/system/scenes/section-zero/b036-040.json
3. Closest plate-centre pairs are canoe–coracle 61.7 px and longship–hovercraft 59.5 px; with ~32 px plate height the edge gaps are ~26/~25 px, about 1.1 cap heights for the 32 px font, so CLUTTER rule 5 passes narrowly. — src: flower/flower.py:17 locations; plans/knowledge/CLUTTER.md rule 5
4. Cut frame @260.6 shows the speedboat tag doubled (ghost old tag above the new plate) and both ceramic boats still visible. — src: plans/jobs/CTX-C-B039/c_03.jpg (cut@260.6)
5. Cut frame @262.1 shows both ceramic boats gone, five rays visible (speedboat, houseboat, canoe, galleon, yacht) and the kayak chip as a ghost. — src: plans/jobs/CTX-C-B039/c_06.jpg (cut@262.1)
