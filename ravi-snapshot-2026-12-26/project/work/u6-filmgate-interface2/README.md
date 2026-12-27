# U6-FILMGATE-INTERFACE-2 — exact compare pin args template

Redo of the must-fix in work/rev-u6-filmgate-interface/README.md. Code-only, no
blender.lock, no live record rewritten (dry validation only). Heavy steps ran
under render-slot/cpulock with this job id, niced.

## Change

- draft/film_gate.py read_pin: the pin args template is exact, one shape per pin
  kind. Declared ref_dump_dir (split) requires
  {dump_dir} --gen {gen} --ref {ref_prefix} --out {out}; absent ref_dump_dir
  (one-folder) requires {dump_dir} --gen {gen} --ref {ref} --out {out}. Any
  duplicate, literal, reordered or extra arg refuses by name as not the exact
  split/one-folder template, naming the offending args. Unknown options and
  unknown placeholders still refuse by their own names first. This closes the
  hole where a second --ref with a literal GEN prefix won in the compare's
  argparse (last flag wins), judged GEN against GEN and recorded PASS.
- draft/pin_compare.py: mirrors film_gate.proof_problem — a PASS proof carrying
  fails/failures refuses (exit 4, no pin), not only verdict/n_fails/job.
- draft/selftest_draft.py test_split_ref_compare: duplicate-literal plants for
  split --ref (literal GEN prefix), split --gen, split --out and one-folder
  --ref (literal gen label), each proving refusal by name with no PASS written;
  plus a pin_compare plant where a PASS proof carrying failures is refused by
  name with the pin file unchanged.
- Builder-skill line landed in section_zero_unit_upgrade SKILL.md Lessons: pin
  args templates are exact, duplicate flags are a false-PASS hole.

## Proof (logs beside this file)

- Film-gate tests: from PROJ `python3 work/u6-filmgate-interface2/run_film_gate_tests.py`
  log film-gate-tests.log — ALL PASS: 265/265 film-gate checks, including the
  duplicate-literal plants and the pin_compare PASS-plus-failures plant.
- Live pins and record, dry: from PROJ `python3 work/u6-filmgate-interface2/live_pins_and_record.py`
  log live-pins-and-record.log — live pins OK 9, every args template canonical
  exact for its kind, script SHA true, u4 no-pin refusal unchanged; census
  source_count 9 judged_count 9 named_unjudged_count 0. Unit 6 c01 record
  still honest: verdict FAIL rc 1, proof FAIL n_fails 3 failures 3 frames
  [1, 702]; draft/u6/compare.json SHA-256
  fc59bf80baf81803b3e130675ebb33e79c321ce1e663ba34fd9a51c9f02d1402 and
  draft/u6/c01/film-checks.json SHA-256
  026292b975736da428c5f5a5997e8e349ff87a3c1b3537ebc0c8283fa1b81a53,
  identical before and after this job.
- Compare selftest: from PROJ `python3 unit6-build/compare_u6.py --selftest`
  log compare-u6-selftest.log — compare_u6 selftest PASS.

## Named limit

Split kind is decided by the declared ref_dump_dir key, the shape pin_compare
writes; a pin declaring ref_dump_dir equal to dump_dir must therefore use the
split template (which judges the same folder), and a one-folder pin may not use
{ref_prefix}. No live pin has either shape (census above: every live pin is
canonical for its declared kind), and pin_compare never writes either shape, so
no real input reaches the refused forms; disposition dropped with that reason,
no owner job. The full draft selftest beyond the film-gate subset was not run;
this job touches only film_gate pin validation, pin_compare proof refusal and
their plants, which the film-gate subset covers.
