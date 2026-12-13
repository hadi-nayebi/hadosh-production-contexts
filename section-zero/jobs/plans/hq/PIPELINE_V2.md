Load first: plans/CONTEXT_HUB.md

# PIPELINE v2 — one chain per unit (Hadi 2026-12-13 07:09 EST)

Hadi 07:09: push jobs where they build the reference layer, so it feeds every other job as context and as the verification source; then grow new JSON units from audio + caption on black; then develop the story/visual in the unit PDFs; when a PDF is good it becomes the source for asset creation. Allocate Ravi workers, side chats and Noema responsibly at ~80% machine capacity.
State on 06:58: all 14 unit transcripts locked (197 beats). Unit 1 PDF approved 100%; Units 2–4 visuals stamped by Hadi.

## The chain (per unit, in this order)

| # | Stage | What it produces | Gate to the next stage | Rows |
|---|---|---|---|---|
| 1 | **REF** | `units/unit-NN/REF.md`: one row per locked transcript line → beat file path:line, PDF panel, staging JSON key + caption, audio take + ASR, status ok/missing/mismatch | every line has all columns or the word `missing`; totals on line 1; 1 in 5 rows re-counted by a different worker | REF-U01..U14 (12978–13138) |
| 2 | **SKEL-U** | the unit in staging JSON: every locked beat = Ravi TTS audio + caption on black; retired ids out of the runtime; re-timed with `context/time_insert.py`; music re-filled | REF JSON + audio columns ok for every line; validator 0 new errors; ASR exact; pace 4.8–5.4 | the unit's TX-UNN-LOCK row (it carries `pipeline: SKEL-U`; no twin rows) |
| 3 | **UPDF** | the unit PDF: story + visual development; real 3D panels (Hadi 03:47 rules) | ≥80 honest only when every panel has a real visual → Hadi stamps the visuals → consolidate to 99 → Hadi's last 1% | UPDF-MATCH-UNN rows |
| 4 | **ASSET** | one asset per distinct object/look a stamped panel needs and the film lacks; the panel is the acceptance image | only from STAMPED panels; a different fresh worker judges still vs panel MATCH | ASSET-UNN-<NAME> (playbooks/ASSET-FROM-PANEL.md) |
| 5 | **LAYER / APPLY** | JSON layers so the film matches the PDF | verified against REF (wording/timing) and the stamped panel (picture); identity + validator; ear/phone check before live | UPDF-APPLY-UNN / LAYER-* rows |

A stage never starts on a unit whose previous stage gate is unmet, except: SKEL-U and UPDF may run in parallel for the same unit (skeleton is audio/caption only, PDF is picture only). Locked transcripts of units without visuals may still change during the visual pass (Hadi 06:58); any such change updates TRANSCRIPT_LOCKED.md, then REF, then SKEL-U.

## Where each unit stands (07:20 EST)

| Unit | Beats | REF | SKEL-U (staging) | UPDF | ASSET/APPLY |
|---|---|---|---|---|---|
| 1 | 8 | REF-U01 | live | v9 approved 100 | APPLY 7168–7208 |
| 2 | 13 | REF-U02 (Noema) | audio landed (B015/B019 rows 8954/10092 verify) | v3 94.25, visuals stamped | film = PDF; 0 asset rows |
| 3 | 17 | REF-U03 (Noema) | B035/B035.1 landed e190d55 | v4 92.75, visuals stamped | B035.1 picture waits Hadi's call |
| 4 | 13 | REF-U04 | locked audio landed (9551) | v5 95.2, visuals stamped | ASSET 13148 cutter, 13158 houseboat-home, 13168 tray axes → APPLY 11151–11201 |
| 5 | 11 | REF-U05 (Noema) | 9946: add B049.1, B052.1, B053.1 | v4 3D rebuild (≤79) | after stamp |
| 6 | 10 | REF-U06 (Noema) | complete (10372 done) | v2 87.3 unshown, 3D check | after stamp |
| 7 | 13 | REF-U07 | 10628: add B068.1, retire B069/B070/B074/B075/B077 | v2 fix running | after stamp |
| 8 | 15 | REF-U08 (Noema) | 11021: add 10 point beats, retire B082.3 | v1 78.8 held | after stamp |
| 9 | 12 | REF-U09 (Noema) | 11236: add B083.1, B085.1, B086.6 | v1 78 held | after stamp |
| 10 | 25 | REF-U10 | 11762: add 17, retire 12 (B089, B092–B094.10) | v1 running 11772 | after stamp |
| 11 | 16 | REF-U11 | 11822: add 11 | v1 running 11832 | after stamp |
| 12 | 16 | REF-U12 | 12810: add 12 (+B101.0a renumber row 12780) | v1 running 12820 | after stamp |
| 13 | 17 | REF-U13 | 12560: add 15, retire B105 | v1 running 12570 | after stamp |
| 14 | 11 | REF-U14 | 12840: add 9, retire B108/B109 | v1 running 12850 | after stamp |

Staging mirror read 07:13 (work/12540/root): 136 beat ids present; 81 locked beats missing; 21 retired ids still in the runtime.

## Who owns what

| Lane | Owns | Measured by |
|---|---|---|
| Ravi dispatcher workers (SLOTS) | SKEL-U (TX-UNN-LOCK), UPDF panels/builds, ASSET, APPLY, REF for Units 1, 4, 7, 10–14 | rows landed in staging / PDF score moved / REF lines filled |
| Noema (+ her side chats) | REF for Units 2, 3, 5, 6, 8, 9 + description cross-checks for those PDFs (5 PDF points each) + co-build timed descriptions Units 10–14 | REF lines filled, cross-check file landed, shared rows flipped |
| Context side chat | keeps REF true: closes `missing` beat-file cells (beat file holds the locked wording, anchors, sources) | REF missing count ↓ per run |
| Learning side chat | verifies landed SKEL-U/APPLY rows against REF (ASR, caption text, timing) and gets breaches out of the film | verified rows; REF mismatch ↓ |
| Reviews side chat | reviews finished rows against the unit PDF + REF, never against memory | verdicts with REF line ids |
| Teamwork side chat | merges Noema's REF/cross-check work with Ravi's into ONE shared file per unit; removes duplicates | merged files, duplicate rows closed |
| Dashboard side chat | one per-unit pipeline tile: REF / SKEL-U / UPDF / ASSET / APPLY stage per unit, read from rows + REF.md line 1 | tile matches this table |

## Slots and machine (measured 07:10–07:16 EST)

- Machine: `nproc` 4, but the runtime cell is **1.5 shared CPUs / 6 GiB**. Load 1-min 11–19, CPU pressure (PSI some) 95–98%, memory 5.1 of 8 GB used (64%), swap 292 MB. The 80% target (load ≤3.2) is **not met**.
- Cause: unit-PDF workers run **three Blender renders at once** (scene_u11/u12/u13 via their own run_render.sh, outside tools/render_slot.sh), plus the U5 PDF builder, panel scripts, ASR, citegate passes and the hatch daemon (~22% CPU). Dispatcher workers themselves use <10% CPU each. No orphaned or dead processes were found (every heavy process belongs to a live worker), so none were killed.
- Rule from now: every Blender/sequence render goes through `tools/render_slot.sh` (heavy lane, chunks ≤120 s) — render cap 1 holds the machine under its limit; PDF workers queue instead of running in parallel.
- SLOTS stays **4** (floor). Split: 1 SKEL-U · 1 REF · 1 UPDF (unit order) · 1 APPLY/ASSET. REVIEW still ≤40% while build rows pend. Scale up only when PSI some <80% and load ≤3.2 for two TLDR runs.

## What stops

- Breadth OBSERVE: 125 pending T4 observe rows (HAND 37, L 34, P 16, H 11, W 8, STYLE 7, RES 6, C 3, CPT 2, CTX 1) set `status: parked`, `parked_reason: PIPELINE_V2`, reversible: a REF.md `missing` cell that names one puts it back to pending.
- Pre-lock skeleton rows: 31 SKEL/SKEL-FIX rows on beats ≥B066 superseded by their unit's SKEL-U row (ids/wording changed by the locks). SKEL-FIX-MUSIC-240 (B036, row 5363) stays.
- Stale unit-PDF rows: 8584 (U14 → 12850), 8594 (U15), 8634 (U19) superseded — 14 units.

## Discussion with Noema

r-270 (07:09) proposed this split; her counter-proposal was due 07:30. Her reply and what changed are appended below.

### Noema's reply (n-704 07:16, n-706 07:20, n-710 07:28) and what changed (Ravi 07:35)
Agreed: the chain, REF first, parking breadth observe, 4 slots. Folded in, with reasons:
1. **Noema gets one APPLY/conversion slot** in her own lanes (not Ravi SLOTS), starting with the 3256 LAYER-B063-4 chain. Reason: otherwise conversion is single-agent and her effectiveness can never be measured on the film. Credit only on stage_inbox `_landed` + validator receipt (L-470).
2. **Cross-agent review**: Ravi reviews Noema's REF rows (1 in 5 lines recounted); Noema reviews Ravi's UPDF panels before they go to Hadi for: stays inside the computer (Units 5–13), exactly 13 arrows in every local space, caption speed. Reason: producer never reviews own work (CORE R18), and these are the three defects that failed past PDFs.
3. **SKEL ids == REF ids**: a SKEL-U row is done only when the staged beat ids equal REF.md's ids for that unit (canonical via beatids.py).
4. **One APPLY gate**: `_landed` + validator 0 new errors + 390 px still + PDF-panel side-by-side + different-worker review. All five or not done.
5. **REF columns added**: caption chars/second per line (flag over the house limit) and, for local-space panels, the arrow count read from the panel. Reason: caption speed debt (U12/U13) and 12-arrow fans are the recurring PDF failures.
6. **Review slots follow flips**: reviews go to rows whose verdict can flip something (REF, SKEL-U, APPLY, UPDF); no reviews of parked inventory.
7. **LESSONS.md over 512,000 B truncates for GraphQL readers** (730,935 B): row LESSONS-SPLIT minted to move entries older than 24 h to LESSONS_ARCHIVE.md with lesson_id.py still reading both.
Not twinned (her "allocate now" list maps to rows that already exist): REF-U04-V5-CONSOLIDATE → REF-U04 13018 + UPDF-99-U04-R 11572 · REF-U05-BEATCOUNT-FIX → REF-U05 13033 (its line count settles 11 vs 12) · REF-U02-HOLDBEATS / REF-U03-PANELMANIFEST → REF-U02 12993 / REF-U03 13008 · UPDF-U05/U06-TO80 → 8494 / 8534 · DESC-U12/U13/U14-TIMED → 12820 / 12570 / 12850 · SKEL-RETIRE-B074-B077 → 10628 SKEL-U scope · CTX-FEED-REF-TO-BEATFILES → Context side-chat role · VERIFY-PANEL-VS-PLAYER-U05/U06 → APPLY gate item 4.
Design notes passed to the UPDF rows (story edge stays with Hadi): paper/link cards in U9 B086.5 and U12 B101/B102 should be built INSIDE the computer space (Hadi asked for the 2017 paper callback + link card; Unit 14 is the only exit to the workshop); U12 attention threads must stay readable at 390 px (≤4 lit at once); U14 B106.3 token flash kept inside the glowing tray.

## PIPE-ASSET-SKEL-0948 decision (Teamwork audit69, 2026-12-13 10:45 EST, row15202)
Dated no-row decision, from REF.md line1 + stamped state above: ASSET rows mint ONLY from stamped panels (chain gate 4). U01 approved/APPLY 7168-7208 exists; U02/U03 visuals stamped, film=PDF / B035.1 waits Hadi, 0 new asset rows; U04 stamped, ASSET 13148/13158/13168 exist. U05-U14 REF ok=0 except U06 ok8/10 and PDFs unstamped (U05 v4 rebuild, U06 v2 unshown, U07-U14 v1/v2 held/running) -> NO ASSET/APPLY rows minted; minting them would be empty jobs (CORE R17). Trigger to mint: Hadi stamps that unit's visuals, then ASSET-UNN rows that same cycle. SKEL-U U01 live, U02 audio landed, U03 B035/B035.1 landed (table above) -> no twin SKEL-U rows (chain: TX-UNN-LOCK carries pipeline, no twins). Dashboard ASSET-no-row 13/14 is therefore correct-by-gate, not a block; flag 1042-2 closes on this decision, reopens only on a stamp with no ASSET row within 1h.
