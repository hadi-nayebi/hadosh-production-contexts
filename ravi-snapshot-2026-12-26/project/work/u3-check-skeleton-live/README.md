# U3-CHECK-SKELETON-LIVE

Known-bad first (`before.log`, cpulock): live problems included
`photo.json not in INDEX order`, `photo.json: no _status`, stale INDEX counts
(anim_channels 610 vs len 594, static 411 vs 406), TODO manifest rows for
filled markers, intended ids extra 7; `mutants()` enumeration crashed
`IndexError` at `leaders.json more_items[0]` (empty since U3-NO-ZAXIS-LEADER).

Fixes:
- `unit3-build/spec/INDEX.json`: `photo` added to `order` (after boats_map)
  + `new_layers_vs_u2.photo` note (post-build, kit/photo_apply.py reads it,
  not a build_unit layer); counts.anim_channels 610->594, counts.static
  411->406 (derived: len(anim.json.channels/static)).
- `unit3-build/spec/check_skeleton.py`: declaration note accepts `_note`
  where the consumer exact key set forbids `_status` (photo.json:
  kit/photo_apply.py SPEC_KEYS; photo.json itself untouched — its SHA is
  bound in the c05 photo-apply record beside the C5 delivery); IDS gains
  the 7 post-skeleton intended ids + bead-on-arrow (declared live by
  U3-BEAD-ON-ARROW during this job); dead-era mutant plants an appended
  more_items entry instead of indexing [0]; new mutant photo _note emptied;
  leaders items/more_items container + row shape refuse by name
  (probe found `more_items={}` passed silently).
- `unit3-build/spec/TODO-FILL.tsv`: 19->3 rows; every deleted row's marker
  is filled live (marker gone, row deleted, FILL.md process). Remaining
  markers: arrows overlap_episodes, camera proof.worst_px,
  u3-hide-render intended_diff_frames.
- Chunk copies retired: 7 generated `spec-chunk-*/check_skeleton.py`
  deleted (chunk dirs are copytree output of spec/; the copies were stale
  and meaningless against scoped rows); `kit/chunk_scope.py` copytree now
  ignores check_skeleton.py so they do not return.
- `unit3-build/proof/spec_fill_mutants.py`: same more_items[0] crash fixed
  the same way.

Boundary held: intended-differences.json, photo.json, chunk pins/manifests/
delivery files untouched. intended-differences.json is a pinned compare
input (c01-c05 + unit) and photo.json SHA is bound in the c05 photo-apply
record, so the remaining live failures cannot be fixed beside the C5
delivery: 11 problems, all `known_bad missing` / `pattern missing` on
post-skeleton intended entries (workshop-sign-linked, emphasis-on-word,
exit-shrink-14f, text-face-constraint, leader-rig-ends,
z-axis-not-introduced, leader-only-when-needed, bead-on-arrow).
Owner: U3-INTENDED-DIFF-FIELDS (depends DAILY-U3-C5; edit + re-pin +
live PASS + catalogue rerun).

Proof (`probe.py`/`probe.log`, cpulock, re-run right before code-done):
live problems = the 11 owned field gaps plus sibling in-flight
consumer-scan drift partitioned in the log (488 total at the 05:25 EST
re-run: kit/sparse_keys.py edited 05:25 EST beside this job, new read
sites expect containers at camera rig ipo/h1/h2; not this job's diff); mutants enumerate without
crash, 68/68 caught with a problem beyond the live set; hostile 11/11
(photo order/file/_note shapes, INDEX _status, stale counts, leaders
containers/row, invented intended id). Dry run C1 PASS (`dryrun-c1.log`).
`kit/test_chunk_scope.py`: 56 PASS then TypeError at line 269
(arrows.arrow_children rows) — sibling U3-BEAD-ON-ARROW in-flight spec/kit
edit, not this job's copytree ignore (cs-write-* PASS; diff in README
scope). Named limit: known-bad catalogue (catalogue_u3.py, 4776 mutants)
needs a passing live base; blocked by the owned field gaps, rerun is in
the owner job. check_skeleton.py main() still exits 1 on live (the 11)
and its mutant verdicts require a clean live spec, so main() prints
SURVIVED until the owner job lands; probe.py attribution is the proof here.
