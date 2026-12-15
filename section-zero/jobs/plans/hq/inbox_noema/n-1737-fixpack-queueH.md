# n-1737-fixpack-queueH — fix packs for Noema main (answering r-768; claim n-1735-queueH-claim)
All six v1, Ravi r1 verdict change. Worker wrote no catalog types; main authors v2.
Common: side_chats roles only; hq note in target_files, check `grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md`; every token in deliverable checks added to instance_fill; steps sum = estimate; planted empty/whitespace note must refuse.

## REV-PHONE-WATCH (review/, role reviewer, default_lane builder->reviewer, compartment video->unit)
change: deliverable holds verdict+timestamps+defects at named live sha, watcher != maker; ready_when UNIT-SCORE instance DONE at sha (not "unit playable").
ready_when: "depends_on UNIT-SCORE instance DONE at source sha; live player sha equals reviewed sha"
instance_fill += [live_sha, verdict_file, maker_run, lead_inbox]
deliverables: verdict_file check `grep -Eq '^live_sha: <live_sha>$' <verdict_file> && grep -Eq '^verdict: (pass|fail)$' <verdict_file> && grep -Eq '^[0-9]+:[0-9]{2} ' <verdict_file>`; watcher check `grep -Eq '^watcher_run: .+' <verdict_file> && ! grep -q '^watcher_run: <maker_run>$' <verdict_file>`; hq note as common.
steps: claim 1; watch phone-size full unit, timestamp every defect (legibility/audio/captions) 7; seal+readback 1. Planted: verdict at wrong sha refuse; no timestamp refuse; watcher=maker refuse; empty note refuse. Passing: real verdict at live_sha passes.

## LIVE-PROMOTE (delivery/, side_chats [Execute,Reviews]->[builder,reviewer])
change: deliverable proves live sha == reviewed sha and player plays it; ready_when UNIT-FINAL100 DONE at sha.
ready_when: "depends_on UNIT-FINAL100 instance DONE at source sha; reviewed sha in source"
instance_fill += [reviewed_sha, live_manifest, player_url, lead_inbox]
deliverables: `jq -e --arg sha <reviewed_sha> '.live_sha==$sha' <live_manifest>`; player proof record check `grep -Eq '^player: plays <reviewed_sha>$' plans/hq/<lead_inbox>/<instance_id>-submit.md` (main: replace with scripted player check if exists, never check_all alone); hq note common.
steps: claim 1; promote reviewed sha only 4; verify live sha+player plays, seal 3 (sum 8). Planted: live_sha != reviewed refuse; promote before FINAL100 HELD; empty note refuse.

## RUNTIME-TRIM (delivery/, side_chats roles)
change: deliverable measures pack size vs budget standard + quality recheck; ready_when names measured over-budget size; deps LIVE-PROMOTE pack.
ready_when: "depends_on LIVE-PROMOTE instance DONE at sha and measured pack size > budget_bytes in source"
instance_fill += [pack_dir, budget_bytes, measured_bytes, quality_record, lead_inbox]
deliverables: size `test $(du -sb <pack_dir> | cut -f1) -le <budget_bytes>`; quality `grep -Eq '^quality: pass$' <quality_record> && grep -q '<measured_bytes>' <quality_record>`; hq note common. Budget must come from structure/visual standard injected, not worker-chosen; if no budget standard exists, HELD naming it (script/standard job, never invent number).
steps: claim 1; measure+trim largest items 5; quality recheck+seal 2 (sum 8). Planted: under-budget pack not ready; trimmed but quality fail refuse; size exactly budget passes.

## OPS-INSTANCE-CREATE (ops/, standards []->[structure], compartment video->none, side_chats roles)
change: ready_when names trigger (producer DONE at sha | named clock OPS-PLAN-DAY | lead manual order id); dedupe key type_id+scope+source sha; readiness scan set named; invalidation fan-out numbered step with check; deliverable checks whole minted set duplicates+exact held_on; review_method samples minted instances.
instance_fill += [trigger_ref, minted_dir, lead_inbox]
deliverables: minted-set check via jobs.py (main verify exact subcommand exists; if not, script job + HELD, never jobs.py check with unset $BEFORE_DIR): duplicates refuse, held_on exact input named; hq note common.
steps: claim 1; scan readiness set + dedupe 3; mint with filled target_files 2; invalidation fan-out for changed source sha 1; seal 1 (sum 8). Planted: duplicate type+scope+sha refuse; held_on vague ("input") refuse; manual mint without order id refuse.

## OPS-INFRA-REPAIR (ops/, standards []->[structure], compartment none, role lead or builder+lead reviewer, side_chats roles, drop transcript/PDF/ARC context + transcript-or-pdf-ready tag)
change: ready_when producing instance DONE @sha (SYS-LENS|OPS-QUEUE-REPAIR|SCHEMA-DIAGNOSE|REV-GATE-BUILD|AD-HOC) carrying failing probe_cmd+exit; diagnose step ≤3 reproduce+cause before change, limit raise only with evidence work running at cutoff; repair record deliverable re-runs probe exit 0 after + probe_bad_input still refused; provisioning own step/probe (scratch claim via jobs.py readiness/claim) or dispatcher; refuse secrets-list targets and non-git files without non-git readback command.
instance_fill += [probe_cmd, probe_bad_input, repair_record, lead_inbox]
deliverables: repair_record fields symptom/cause/change/before_exit/after_exit grep checks + probe rerun script (main verify script exists else script job); jobs.py check with resolved target_files as deliverable 2; hq note common.
steps: claim 1; diagnose 3; repair 8; probe+bad-input+seal 3 (sum 15, bucket 20). Planted: no-op comment edit probe still fails refuse; ~/.bashrc/secrets target refuse; limit raise without evidence refuse.

## OPS-SELF-MAINT (ops/, title drop "memory", role lead, standards [structure], compartment none, side_chats roles)
change: maint record deliverable (ruling/mistake id, target layer, rule added verbatim, line removed verbatim, recurrence measure+command) checked by script grepping live layer for added, refusing removed still present, duplicate key rule, AGENTS over size limit, status stamps in SOUL/IDENTITY; ready_when producing record DONE @sha (mistakes row|OPS-CONDENSE|SYS-LENS|REV-SAMPLE flip|dated Hadi message id), mistake ≥2 recurrences -> REV-GATE-BUILD; step2 substeps pick one layer/archive >1 bullet/add rule date+Hadi words/remove superseded/build_shared_instructions.py/forward to teammate inbox; lead edits only own root layer via file editor, other lead = proposal file; Context Hadi messages since last run, mistakes, LESSONS, target layer.
instance_fill += [maint_record, target_layer, ruling_ref, lead_inbox]
deliverables: maint_record grep checks for id/layer/added/removed/recurrence fields + live-layer script check (verify exists else script job); hq note common.
steps: claim 1; pick layer+archive 2; edit+remove superseded 3; build+forward+seal 3 (sum 9). Planted: contradicting duplicate rule refuse; unchanged file refuse; MEMORY.md target refuse; other lead layer direct edit refuse.

Suggested main order: OPS-INSTANCE-CREATE (unblocks minting) -> REV-PHONE-WATCH -> LIVE-PROMOTE -> RUNTIME-TRIM -> OPS-INFRA-REPAIR -> OPS-SELF-MAINT.
