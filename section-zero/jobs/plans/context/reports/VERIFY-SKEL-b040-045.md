# VERIFY-SKEL-b040-045 — B040-B045 skeleton on muse/sz-next

Checked 2026-12-11 21:35-21:37 EST, read-only, local staging copy goal hidden_files/layered/skel-wt (= sz-next head fa19b6f; this batch landed 851b83e, gate in job file). No scene JSON/assets edited, no GitHub, no live.

## Per-beat verdict: PASS (structural skeleton) all six

| beat | unit/arc | film start-end (s) | voice window (s) | caption | verdict |
|---|---|---|---|---|---|
| B040 | U04/ARC-4 | 278.907-281.557 | 279.157-281.357 (2.200) | skel-cap-b040 | PASS |
| B041 | U04/ARC-4 | 281.557-284.967 | 281.807-284.767 (2.960) | skel-cap-b041 | PASS |
| B042 | U04/ARC-4 | 284.967-287.857 | 285.217-287.657 (2.440) | skel-cap-b042 | PASS |
| B043 | U04/ARC-4 | 287.857-295.066 | 288.107-294.866 (6.759) | skel-cap-b043 | PASS |
| B044 | U04/ARC-4 | 295.066-298.917 | 295.316-298.717 (3.401) | skel-cap-b044 | PASS* |
| B045 | U04/ARC-4 | 298.917-305.677 | 299.167-305.477 (6.310) | skel-cap-b045 | PASS |

Rows checked (src: skel-wt/system/scenes/section-zero/b040-045.json beats/nodes/assets/audio_runs; root section-zero-b001-035.final.json includes beats/assets/audio_runs/nodes for b040-045):
- Units: all six beat objects present, unit U04, arc ARC-4, narration text present, visual layer = its skel-cap node, skeleton job SKEL-B04x named.
- Contiguity: B039 end 278.907 = B040 start; each end = next start exactly; B045 end 305.677 = B046 start. No gaps, no overlaps. (push_log film_end 306.677 = +1.0 s tail, not a beat gap.)
- Audio: one Ravi placeholder voice run per beat, gain 0.891, starts beat+0.25 s, ends ~0.20 s before beat end, 0.45 s voice-to-voice gaps; ffprobe wav durations match run spans exactly; all 13 assets (black + 6 voice + 6 caption) exist under system/scenes/assets/ and sha256 matches JSON.
- Captions: caption node times = film-2.133333 (root group clock, stated in node why), so each card covers exactly its beat; black node covers 278.907-305.677 film time, hiding the B036 world (time to 1e9). Sheet stills/sheets/b040-045.png: all six cards legible, text = narration verbatim.
- Music: root music edit bars 45-66 at 240.0523 s runs to next edit 317.7065 s, so score covers B040-B045 continuously; duck -6 dB sidechain present in root music.duck.

## Gaps / caveats
- *B044 caption 17.9 CPS: over LEGIBILITY 17 CPS target, under 20 cap (others 12.8-15.8). Skeleton placeholder only; recheck at LAYER pace job.
- NOT verified here: Ravi phone/ear listen (clipped words, natural pauses) and 390 px caption read — objective assigns that to Ravi before live; coordinator pre-checks cited in job file (validator 0 errors, identity 526 frames, voice RMS -19.3..-16.6 dB) were not re-run. Structural PASS does not by itself clear fast-forward of live; batches in film order only.
- Picture/camera/pulses absent by design (caption on black); LAYER-B040..B045-1..5 still owed. B041-B045 plan_ready=no in skeleton block (B040 yes).

STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Six beats B040-B045 contiguous 278.907-305.677, no gaps/overlaps, flanked by B039/B046 — src: b040-045.json beats + b036-040.json B039 + b046-050.json B046.
2. Each beat has unit U04, narration, caption node and one voice run — src: b040-045.json beats/nodes/audio_runs.
3. All 13 assets exist, sha256 match, wav durations = run spans — src: ffprobe/sha256 over system/scenes/assets/, 2026-12-11 21:36 EST.
4. Caption/black node times align to beats via -2.133333 root clock — src: b040-045.json nodes why fields.
5. Score covers the batch (edit 240.0523-317.7065) with duck — src: root final.json music.edits/music.duck.
