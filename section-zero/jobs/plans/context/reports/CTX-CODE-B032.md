# CTX-CODE-B032 — report (2026-12-11 15:39–15:41 EST, OBSERVE only)

B032 (cut ~193–212 s): "The canoe and kayak pointed almost the same way… Now look at the canoe and the hovercraft. Their arrows point almost opposite ways. Yet both are boats." No B032-specific ChatGPT script exists in the authority packages; the visual is the B031 twelve-vessel flower carried over, and the question it poses is recorded in the spatial storyboard.

STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS
1. No script in glaze/ or spatial/ renders B032 itself: glaze/spatial.py frame() covers only B034 (i<167, plan view held pixel-for-pixel) and B035 (i≥167, first camera move) — src: assets-intake/glaze/spatial.py:8-17.
2. B032's cut wording is MISSING from every ChatGPT package (all wav/mp3/oga checked); only the older radial insert wording exists — src: assets-intake/INTAKE.md:131.
3. Five new cloned-voice takes now exist in codex-delivery-2026-12-10/ as B032-01..05_voice.wav — src: assets-intake/codex-delivery-2026-12-10/ listing.
4. The visual B032 poses over is the B031 flower of twelve vessel arrows, with the carry-forward question "How can vessels point in opposite directions if they are all boats?" — src: assets-intake/spatial/Boatness-storyboard.md:6.
5. The opposite-direction pair is the flower's petals: "its petals can look opposite while all examples are boats" — src: assets-intake/spatial/HANDOFF.md:50; hull leaders keep hulls on opposite sides of endpoints — src: assets-intake/glaze/scene/scene.py:178.

## SOURCES READ
- assets-intake/INTAKE.md:131 (B032 voice gap row)
- assets-intake/glaze/spatial.py (26 lines, whole file)
- assets-intake/glaze/production-notes.md (11 lines, whole file)
- assets-intake/spatial/HANDOFF.md (54 lines, whole file)
- assets-intake/spatial/Boatness-storyboard.md (13 lines, whole file)
- assets-intake/glaze/scene/scene.py:170-185 (hull/leader render)
- plans/context/SOURCE_MAP.md:11 (B032–B035 authority package row)
- plans/context/B032.md (existing file, gaps noted)

---

# Retry 15:49–15:51 (job CTX-CODE-B032, row 2136, attempts 2)

Prior attempt's report above stands; this retry re-verified from the beat file and adds live-fragment checks.

## SOURCES READ (retry)
- Live fragment `pipeline/wt/system/scenes/section-zero/b031-035.json` L82–130 (B032 beat), L2043–2060 (capsules-alike), L2354 (capsules-opposite) — `wc -l` 23659.
- `assets-intake/INTAKE.md` L131–135; `assets-intake/spatial/HANDOFF.md` L13, L31; `assets-intake/glaze/spatial.py` (26 lines); `assets-intake/glaze/README.md` (1 line); `assets-intake/codex-delivery-2026-12-10/` listing.
- `context/CLOCK.md` — covers B036–B050 only; no B032 clock exists there.

## FINDINGS (retry)
- Live fragment B032 start 209.135, end 220.368; five voice runs audio-7 span 209.155–221.28 — live is ~16 s later than the cut window (~193–212), film−cut ≈ +16 s.
- Live word-map: canoe/kayak rays light as green capsules (capsules-alike 197.03–203.1, capsule-canoe path M 687.95 489.20 L 505.22 396.09), then canoe/hovercraft opposite (capsules-opposite, L2354).
- CONFLICT (OPEN gap): spatial/HANDOFF.md L31 describes B32 as houseboat/speedboat "arrows point almost the same way" — superseded wording vs final canoe/kayak/hovercraft narration. Code cannot verify the capsules; C pass must check against the cut.
- HADI_WALKTHROUGH not quoted: B032 predates B036, walkthrough starts at the grid lift.

STATS new_items=5 sourced_items=5 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

## CLAIMS (retry)
1. The live fragment puts B032 at 209.135–220.368 with five voice runs 209.155–221.28 — src: b031-035.json L82–86, audio_runs audio-7.
2. Live word-map lights canoe/kayak green capsules 197.03–203.1 (capsule-canoe path M 687.95 489.20 L 505.22 396.09) — src: b031-035.json L2043–2052.
3. The canoe/hovercraft opposite pair is the capsules-opposite group — src: b031-035.json L2354.
4. spatial/HANDOFF.md L31 describes B32 as houseboat/speedboat, conflicting with the final narration — src: assets-intake/spatial/HANDOFF.md L31.
5. No B032 clock exists in CLOCK.md (B036–B050 only); cut window ~193–212 comes from INTAKE only — src: context/CLOCK.md L1, assets-intake/INTAKE.md L131–135.
