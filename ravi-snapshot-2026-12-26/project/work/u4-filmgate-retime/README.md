# U4-FILMGATE-RETIME evidence (Dec 26 2026)
Changed: draft/film_gate.py (retime_record, retime_order, retime_problem, source_span; compare_inputs, proof_problem,
required_problem, record extra), new draft/retime_record.py, draft/selftest_draft.py test_retime_record, DRAFT-METHOD.md
"Retimed chunks". Backups in backup/.
- from PROJ/draft `python3 selftest_draft.py` -> selftest_draft.log (ALL PASS 608/608, 291 s wall incl. cpulock wait)
- from PROJ/draft `python3 test_chunk_stills.py` -> test_chunk_stills.log (ALL PASS)
- from PROJ `python3 work/u4-filmgate-retime/u3_unchanged.py` -> u3_unchanged.log (live U3 c01-c06 required checks: old vs new film_gate SAME 12 DIFF 0)
- from PROJ `python3 work/u4-filmgate-retime/u4_span.py` -> u4-span.log (length 1950; draft 1 -> source 1, draft 671 -> source 680, = draft/u4/chunks.json c01 compare range 1-680)
Named limits: retime_record.py trusts the kit/retime_scene.py report for the src->out link (paths + mtime order: src not
modified after report, out not older than report); a byte-identical src replaced between retime and record is not
detectable without retime_scene.py hashing inside Blender (archive: between-units job to have retime_scene.py write
source/output SHA itself). Selftest wall time 291 s vs ci.py draft-selftest budget 300 s (budget starts after cpulock).
