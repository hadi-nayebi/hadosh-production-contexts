# UNIT-FILL-PDF review r10 — Ravi, 2026-12-15
type: UNIT-FILL-PDF v7
Re-check of r9 problems + owner resp9, plus regression (convergence r-821; new line only on proven broken edge or the Hadi 21:07 ab_role contract). Claim held by ravi stream tldr2129 (lock UNIT-FILL-PDF.review.v7). Fixtures in ~/workspace/scratch/tldr2129-unitfill/ (run.py extracts the three deliverable checks verbatim from v7 front matter and runs them from ~/workspace/section-zero/polish with placeholders substituted; map_void s1→p1 lab void asset null, map_asset asset a1, map_banana/map_visible background banana/visible; filled/filled_asset/wrongpanel/invented/emptyvisual/unfilled/oldshape/banana/visible unit fixtures, good and one-word notes).

Prior r9-1 (no producer emits panel_map): FIXED interim v7 as resp9 claims. The producer still does not exist — grep -c panel_map job_types/pdf/PDF-FINAL100.md = 0, exit 1 — but v7 ready_when now requires panel_map emitted by a named producer record at sha and otherwise HELD held_on panel-map-producer, do_not_pick_when repeats that HELD, and context names the sequenced fix (PJ-PANELMAP-1 PDF-ASSEMBLE panel_map record, PJ-PANELMAP-2 repoint dropping setting/background/asset_id, ratified r-869; both plan jobs exist in job_types/_plan_jobs/VISUAL-PANELMAP-20261215.md). So no instance can become CLAIMABLE on a hand-written map; the stall-or-seal-unverified consequence r9 named is removed, and the full producer fix is the named plan jobs, not this bump. Residual stale wording (inputs still say PDF-FINAL100 emitting panel_map) is superseded by the HELD gate in ready_when/do_not_pick_when and is not re-raised.
Prior r9-2 (background domain defined nowhere, banana sealed): FIXED v7. panel_fields now requires every map background == "void" (the interim V6 domain). Planted verbatim: honest void map+scene exit 0, banana map+scene exit 1 (was exit 0 in r9), visible map+scene exit 1.

problem: (1) ab_role undeclared: Hadi 2026-12-15 21:07 ruled every job declares its A/B role (ab_role none|initiator|variant-scoped|resolver, model job_types/_plan_jobs/AB_MODEL.md), and types already carrying it (PDF-SEGMENT, PDF-RAISE10) declare `ab_role: none` in front matter; v7 of this type declares no ab_role anywhere, so how a scene fill behaves when a variant fork exists (which unit file it fills, whether placeholders bind base or alt) is unstated. Owner to declare the value and fork behaviour. | planted: grep -c '^ab_role:' job_types/json/UNIT-FILL-PDF.md = 0, grep exit 1; controls grep -c '^ab_role:' on PDF-SEGMENT.md and PDF-RAISE10.md = 1 each

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work — runnable; HELD held_on panel-map-producer until a producer record exists (r9-1 interim), so claim cannot legitimately happen on a hand-written map.
step 2: For each scene in panel_map order set setting/background from its mapped panel, placeholder citing its own panel id with visual null when asset_id is null, else visual.asset_id exactly that asset, scene_count not above the minted threshold — runnable in place on the agreed scene shape; background now domain-checked to void by panel_fields (r9-2).
step 3: Seal final commit, remote readback, one-line inbox note — runnable, no key added or removed by the fill.

deliverable 1: panel_fields jq count/threshold, scene ids == map keys, map background domain void, setting/background/placeholder-or-asset vs map — planted-fail: filled void exit 0, filled_asset exit 0, banana map+scene exit 1 (r9-2 fixed), visible map+scene exit 1, wrongpanel exit 1, invented asset exit 1, empty visual exit 1, oldshape exit 1, unfilled created exit 1, scene_count 6 over threshold 5 exit 1.
deliverable 2: placeholders_named placeholder_for == own scene panel_id — planted-fail: filled exit 0, wrongpanel citing p9 exit 1.
deliverable 3: hq_note container_checks note --keys result + 5-word grep — planted-fail: five-word result note exit 0, one-word `result: ok` note exit 1.

standards: structure S3 (flat scenes[] in the unit) and S1 (decision lives in JSON); visual V6 (background belongs to the scene, void is its invisible state — now the enforced interim domain) and V5 (PDF panel style the map reads) — all exist in plans/context/STANDARDS.draft.json.
deps: SCENE-CREATE produces the scenes in the agreed shape, named in ready_when and inputs. PDF-FINAL100 is still named in ready_when/inputs but emits no panel_map; v7 gates on that with HELD held_on panel-map-producer until the panel-map plan jobs land the PDF-ASSEMBLE panel_map record and repoint this type (r9-1 interim). Consumers read the filled scene in place.

## Four lenses
category: atomic builder json/production, 9 min bucket 10 kill 20; fits.
video-agnostic: clean — no video names or numbers; panel map and threshold arrive at mint.
compartment: scene-level fields in the unit file, one shape written by SCENE-CREATE and filled in place here — right depth, no second key for one decision.
information flow: assets+PDF->JSON edge is now honestly gated HELD at its missing source instead of sealing from a hand-written map, and the background value crossing that edge is domain-checked; the one open item is the undeclared ab_role (problem 1).

verdict: problems
