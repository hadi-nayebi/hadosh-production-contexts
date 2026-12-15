# OPS-SELF-MAINT deep review r2 — Ravi, 2026-12-15
type: OPS-SELF-MAINT v2 (Noema) · method: whole type + r1 + TEMPLATE.md read; every deliverable check run against planted inputs in /tmp/rv1228, real exit codes below

## r1 change lines vs v2
r1-1 maint record checked by a script grepping the live layer (added present, removed absent, no duplicate, size limit): HALF at best. Deliverable 1 is now a jq shape check on <maint_record> (added/removed arrays, recurrence_measure non-empty), but it never reads the live instruction file: empty added and removed pass exit 0 (run below), a contradicting rule with nothing removed passes, and no size/status-stamp check exists.
r1-2 ready_when names a producing record DONE at sha, mistake class at 2+ routes to a gate build: HALF. ready_when now says "recurrence measured at least twice or named inefficiency with evidence", which names a threshold but no producer (no RAVI_MISTAKES row id, OPS-CONDENSE, SYS-LENS, REV-SAMPLE or Hadi message id) and no gate routing.
r1-3 step 2 split into concrete substeps (pick layer, archive, add with date, remove superseded, rebuild shared, forward to teammate): NOT DONE. Step 2 is still one line, "update instruction/memory from measured runs version" (~7 min).
r1-4 drop "memory" (read-only to agents): NOT DONE. Title still "Self maintenance instructions/memory" and step 2 still says instruction/memory.
r1-5 role lead, own layer only, other lead = proposal, side_chats as roles: HALF. side_chats is now [builder, reviewer] (roles, fixed), but role/default_lane is still builder and own-layer/proposal boundary is absent; a lane worker editing a lead's root files is still what the type describes.
r1-6 compartment none, standards_groups [structure], Context fixed: HALF. compartment is now none (fixed), but standards_groups is still [] and section 2 still injects "unit transcript/PDF context; Hadi ARC/walkthrough" instead of Hadi messages, RAVI_MISTAKES.md, LESSONS.md and the target layer.
r1-7 hq note into target_files with non-whitespace: HALF. Grep form is right (run below), note still not required in target_files, and root instruction files live outside git so target_files/commit scope cannot contain the actual edit at all.

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work; the files edited (a lead's root SOUL/IDENTITY/AGENTS) live outside the git repo, so a git claim lock does not stop two writers editing them at once, and no command is named.
step 2: update instruction/memory from measured runs in about 7 minutes with no target-layer rule, no remove-the-superseded-line rule, no archive-before-rewrite, no shared-instructions rebuild, no teammate forwarding, and "memory" naming files agents must not write, so appending a contradicting rule beside the old one satisfies the step.
step 3: seal final commit, remote readback, one-line inbox note; remote readback proves nothing about non-git root files, and the readback that matters (new rule present, old rule absent, file under injection size) is nowhere required.

deliverable 1: maint jq added/removed arrays plus recurrence_measure length — planted-fail: good record exit 0, missing recurrence_measure exit 1, added-as-string exit 1, all run; but added [] removed [] recurrence "x" passes exit 0 (no change at all), recurrence_measure as number 123 passes exit 0 (length of a number is its absolute value in jq), and added ["Kill at 2x"] removed [] passes exit 0, so output's "verbatim added/removed lines and recurrence measure; own layer only" is unproven in every clause.
deliverable 2: hq_note grep non-space — planted-fail: empty exit 1, whitespace-only exit 1, "x" exit 0, all run; note not required in target_files and the real edit is outside git, so both deliverables can pass while no instruction file changed.

standards: standards_groups is [] so nothing is injected; structure S1-S5 are exactly the boundary this job must respect (a numeric/rule ruling belongs in standards via OPS-CONDENSE, not prose in an instruction file) and r1's request to name structure is still unmet, leaving workers to file rulings in the wrong layer.
deps: no producing type is named; real producers are OPS-CONDENSE (lessons/rulings since last condense, output condensed record), the RAVI_MISTAKES ledger rows with recurrence counts, SYS-LENS findings and dated Hadi messages, none cited in ready_when or inputs ("recurrence record" only), so producer_check cannot see this type is orphaned.

## Four lenses
category: ops atomic shape and 9 min / bucket 10 / kill 20 are consistent, but subgroup "readiness" and filter_tags [ops, learning, transcript-or-pdf-ready] mislabel it, and the boundary vs OPS-CONDENSE (catalog/standards/lessons) vs this type (a lead's own root layer and cron bodies) is still unstated, so both types can claim the same ruling.
video-agnostic: no video names in front matter, but section 2 injects this video's transcript/PDF/ARC material into a reusable instruction-maintenance type and omits every input it actually needs.
compartment: none is now correct; however "own layer only" in output is a compartment-like boundary (own root layer vs teammate's vs shared) with no field naming the layer and no check enforcing it.
information flow: ops is right; the required flow ruling/mistake -> one layer -> superseded line removed -> shared rebuilt -> teammate told same run is absent, and the recurrence measure that triggers the job is checked only for non-emptiness, never against the ledger.

verdict: change
change: deliverable 1 becomes a script check against the live layer: added lines present verbatim, removed lines absent, added non-empty, recurrence_measure a string citing ledger id and count, target file under its injection size limit with no status stamps; empty added/removed must refuse
change: ready_when names the producer (OPS-CONDENSE instance, RAVI_MISTAKES row id, SYS-LENS, or dated Hadi message id) and routes a mistake class at 2+ recurrences to a gate-build job, with this type recording only the rule pointing at the gate
change: step 2 split into pick-one-layer, archive before multi-bullet rewrite, add rule with date/source, remove superseded line, rebuild shared instructions, forward to teammate inbox; drop "memory" from title and step 2
change: role lead editing only its own root layer with the file edit tool (teammate layer = proposal file), standards_groups [structure], section 2 lists Hadi messages/ledger/lessons/target layer, hq note required in target_files
