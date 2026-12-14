# AUDIO-VALIDATOR-BEATSTART-REDO producer report (row 33258, 2026-12-14 01:08 EST)
STATS: new_items=3 sourced_items=3 gaps_closed=0 json_writes=0
CLAIMS:
1. tools/validate_compartments.py (beat-local form validate_scene.py runs) ERRORs per
   voice mode picked take on clip starting before its named beat and on >0.05s speech
   past window; silent tail >0.15s WARN; held takes WARN. tools/validate_scene.py
   generic voice check same split, skipped for sequence films. Planted cases in
   tools/test_compartments.py. Enqueued staging 1797228530143-AUDIO-VALIDATOR-BEATSTART-REDO
   3 files spool!=base 3/3 (base = queued AUDIO-PULSE-ANCHOR-REDO copies).
2. Staging tree work/33258-root validate_scene --no-smooth: before exit 0 0 errors/
   47 warnings -> after exit 1, 17 errors/43 warnings, 195 beats. Early: B003/B006/
   B007/B009/B010/B012 playable takes; B022/B023/B031 held-only WARN. Speech-cut:
   B006 hadi, B018 ravi, B032-01..04, B060 ravi; B005 audit cut fixed, no error.
3. consumer-check: test_compartments.py 46/46 planted/positive pass (incl. 33258
   early-start, speech-cut, silent-tail WARN-only); audio_anchor_check --selftest PASS 7/7.
4. Remainder: 17 errors are the fix list (next row); stage_writer JSON enqueues refuse
   once landed until fixed. Section in plans/context/reports/AUDIO-BASE-100.md row 33258.
