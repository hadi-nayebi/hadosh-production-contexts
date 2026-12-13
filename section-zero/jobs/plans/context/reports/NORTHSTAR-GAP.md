# NORTHSTAR-GAP — how far the system is from plans/hq/NORTH_STAR.md (measured 2026-12-13 17:10–17:20 EST)

Source tree: live mirror `work/audio-layer/live` (= v98 `f6ff596c`), root `section-zero-b001-035.final.json` + 19 fragments under `system/scenes/section-zero/`. Job rows: `plans/jobs/ctx/*.md` (6,330 files). Crons: goal `crons/` folder.

## (a) Traceability: does each JSON value point to its decision?
- **Beats:** 195 distinct beat IDs live. **155/195 (79%)** carry a *file-level* source, `layer.source: unit-NN/TRANSCRIPT_LOCKED.md` (the unit 04–14 audio compartments). **0/195** cite a specific transcript **line**. B001–B039 (40 beats) carry no source at all.
- **Visual layers:** 98 layers with visuals. **98/98** have a free-text `why`. **0/98** cite a PDF panel, a context row or a beat-file line.
- **A/B variants live:** 0.
- **Verdict:** line-level traceability is **0%**. You cannot ask "which decision made this value" and get a file answer.

## (b) Propagation: does an upstream change produce exactly the downstream rows?
- **Tools that mint rows:** `rowmint.py` (manual minting). `recipe_jobs.py`, `atom_scan.py` and `rail_scan.py` mint rows from *context gaps* (context → rows).
- **Checks that refuse drift but mint nothing:** `transcript_check.py`, `consolidation_check.py`, `sharedpack_check.py`.
- **`time_insert.py`** shifts absolute times; it is the cause of the v95–v97 drift.
- **No tool turns a transcript diff or a PDF panel diff into downstream rows.** Every TX/UPDF-APPLY/LAYER row today was minted by hand from a worker's or the main chat's reading.
- **Verdict:** propagation is **0% automated**.

## (c) Scrutiny coverage per layer

| Layer | State | Deterministic check |
|---|---|---|
| Transcript | 14/14 locked | sharedpack_check (198 lines, 0 differ), ASR per take |
| Unit PDFs | 1/14 approved (U1); 4/14 visuals stamped (U1–U4); 10/14 at or below 79–87, held | visual_gate, fresh panel check; no check that PDF balloons == locked transcript lines automatically except transcript_check per unit |
| JSON audio | 14/14 units live (v98) | validator ERRORs: narration overlap, early onset, mode divergence >0.35 s, compartment onset ≠ start+lead (41 errors on v97 → 0 on v98) |
| JSON background | units 1–3 only; 4–14 = 0 (held) | none specific |
| JSON elements | units 1–3 (B001–B035); 4–14 = 0 | none: visuals carry no beat key, so "layer inside its beat" is uncheckable (v98 report) |
| JSON animation | units 1–3 | none beat-relative; camera/track keyframes are absolute seconds (444 numeric time fields in live JSON) |
| PDF → JSON match | — | **none**: no check that a built layer matches its approved panel |

## (d) A/B
- `variants` objects in live JSON: **0**. The player has no variant handling (`player.js` 0 mentions; `live.js` 1 comment). The validator has 2 mentions.
- **Can a variant be added without touching other beats? No**, not until JSON-COMPARTMENTS lands. With absolute times, a longer option shifts every later beat. The design (JSON_COMPARTMENTS.md, REDTEAM classes 8/31) allows it once beat-local.

## (e) Engine vs episode
- **Player/compiler** (`system/compiler/v2/player.js`, `audio.js`, `live.js`): 0–1 Section-Zero references. **Engine-clean.**
- **`tools/validate_scene.py`**: 3 hard-coded `'section-zero'` path joins (lines 106–111, slates/built detection).
- **`tools/`**: **36/65** files are per-batch Section-Zero scripts (`assemble_b0xx`, `afit_b0xx`, `data_b0xx_*.json`, `convert_1d_opening`, `b009_retime`) mixed into the engine folder.
- **`plans/context/*.py`**: **51/59** reference Section Zero paths or units. **37/59** hard-code beat IDs. The job system itself is episode-bound.
- **Verdict:** the renderer is reusable. The tooling and job system would need a sweep before episode 2.

## (f) Overhead and sprawl
- **Crons:** 14 enabled, about 48 runs/h.
  - Queue consumers (ctx-review, learning, reviews, dispatch): **~18 runs/h (38%)**.
  - Report/dashboard/storage (tldr, manifesto, dash-refresh, dash-snapshot, dash-improve, storage ×2): **~20 runs/h (41%)**.
  - Communication/merge (converge, liaison, teamwork): **~10 runs/h (21%)**.
- **Rows done in the last 3 h (14:10–17:10): 126.**

| By layer | Rows | Share |
|---|---|---|
| Context (GAPCLOSE 24, STD 10, REF 5, GAP/CTX 4) | ~43 | 34% |
| Process (CONVERGE 8, TLDR 6, TEAMWORK 5, LEARN 4, MANIFESTO 3, ALLOC 2, HQ/SHARED 2) | ~30 | 24% |
| Scrutiny (REVIEW 8, VERIFY 3, CTXREV 3) | 14 | 11% |
| JSON/film (SKEL-U 3, AUDIO 3, LAYER* 5, ATOM 1, SKEL-FIX 1, ASSET 1) | ~14 | 11% |
| PDF (UPDF*, UPDF-APPLY) | ~11 | 9% |
| Transcript (TX) | 7 | 6% |
| Engine (FIX/TOOLS/OBSERVE) | ~5 | 4% |
| Unlabelled | 3 | — |

- **Families:** **150** distinct families across all rows, **38** among open rows. None carries a `layer:` field. Many are dead one-off prefixes (W/W2, S/S2, H/H2, J, R, N/N2, A/A2, HAND, CPT, RES, …).

## Biggest gaps (ranked by leverage toward the North Star)
1. No source links. Values can't be traced to decisions, so A/B and review can't say *why*.
2. No diff → rows. Upstream changes depend on someone remembering to mint the rows.
3. Visual layers have no beat key and no panel link, so PDF → JSON can't be checked. This folds into JSON-COMPARTMENTS.
4. A/B is not buildable until beat-local time lands.
5. Families have no `layer:` field, and 150 families is too many to route by layer.
6. Engine/episode mixing in `tools/` and `plans/context`.
7. Reporting is ~41% of cron runs.

Rows minted (NORTHSTAR-1213): 22783 NS-SOURCE-LINK (learning) · 22823 NS-DIFF-TO-ROWS (dispatcher) · 22910 NS-FAMILY-LAYER (teamwork) · 22950 NS-ENGINE-EPISODE (learning) · 22990 NS-AB-VARIANT-TEST (reviews, waiting_for JSON-COMPARTMENTS).
