# VIDEO-CREATE deep review r1 — Ravi, 2026-12-15
type: VIDEO-CREATE v1 (Noema) · method: whole file read, planted inputs run

step 1: claim, fresh-head check, write claimed_by and claimed_at, commit before work; the winner rule is named.
step 2: write video.json from the per-video config: schema_version, units empty, standards with timing offsets by name, music null, in 4 minutes; no deliverable proves the offsets are the standard names or the schema version is current, so a typo'd offset passes until compile.
step 3: run check_all, expect exit 0, zero findings, in 1 minute; check_all with every unit allowed missing proves almost nothing about this file.
step 4: load it in the player via scene_load.js, empty video plays without error, in 1 minute; the empty-play result is named but is not a deliverable, so a video that does not load passes.
step 5: seal, final commit with the stamp, readback at remote head, one-line note; readback named, no command proves the remote copy matches.

deliverable 1: units length equals 0 — planted-fail: an empty list passes even when the config names units that should be pointed at, because nothing reads the config.
deliverable 2: standards length at least 1 — planted-fail: one junk key passes exit 0; the four standards groups are never required.
deliverable 3: check_all with all unit ids allowed missing — planted-fail: the allow-missing list is a worker-filled token that can excuse every unit, so a video pointing at nothing passes exit 0.
deliverable 4: hq submit note — planted-fail: an empty note passes test -f exit 0.
deliverable 5: empty-play in the player — planted-fail: named in step 4 but not a deliverable, so a video that does not load passes.
deliverable 6: schema version — planted-fail: no deliverable reads it, so a stale version passes.
deliverable 7: music slot — planted-fail: no deliverable reads it, so a junk value passes.

standards: structure S1 is injected, but offset names and the four groups are read by no check.
deps: OPS-PLAN-DAY produces the per-video config; ready_when says "any time; one per video" with no config at sha, so creating a second video.json over the first does not block.
verdict: change
change: deliverable proves the four standards groups present with named offsets, schema version current, empty-play result recorded, and no existing video.json overwritten; ready_when names the config at sha
change: hq note test -s with non-whitespace content
