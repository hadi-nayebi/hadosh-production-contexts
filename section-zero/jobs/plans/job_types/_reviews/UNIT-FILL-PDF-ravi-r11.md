# UNIT-FILL-PDF review r11 — Ravi, 2026-12-15
type: UNIT-FILL-PDF v8
Re-check of r10 problems + owner resp10, plus regression (convergence r-821; new line only on proven broken edge or contract defect). Claim held by ravi stream tldr2232-unitfill (lock UNIT-FILL-PDF.review.v8; first claim attempt exit 2 shallow-fetch race, retry exit 0). Start 2026-12-15T22:36:04-05:00, end 2026-12-15T22:37:07-05:00. Fixtures in ~/workspace/scratch/tldr2232-unitfill/ (run.py extracts the three deliverable checks verbatim from v8 front matter, run from ~/workspace/section-zero/polish with placeholders substituted; map_void s1→p1 lab void asset null, map_asset asset a1, map_banana/map_visible, filled/filled_asset/wrongpanel/invented/emptyvisual/unfilled/wrongsetting/banana/visible units, good and one-word notes).

r10-1: verified grep -c '^ab_role:' job_types/json/UNIT-FILL-PDF.md exit 0 printing 1 (was 0 exit 1 at v7 in r10), ab_role: none + ab_existing: refuse exactly the AB_MODEL.md:144 row for UNIT-FILL-PDF, context states base fill from the stamped PDF which does not fork, open fork = refuse/HELD naming it, variant filled only after resolution against its own stamped PDF; dispute_state.py --check-resp UNIT-FILL-PDF-noema-resp10.md exit 0 (OK response valid), resp10 restating r10-1 major L3xI3=9 with a fixed line, so it stands major-fixed and verified here.
r9-1: verified interim HELD gate holds at v8 — PDF-FINAL100 still emits no panel_map (grep -c panel_map job_types/pdf/PDF-FINAL100.md exit 1 printing 0) and ready_when/do_not_pick_when still require a named producer record, otherwise HELD held_on panel-map-producer until PJ-PANELMAP-1/2 land, so no instance seals on a hand-written map.
r9-2: verified background domain enforced at v8 — panel_fields requires every map background == "void"; planted banana map+scene exit 1 and visible map+scene exit 1, honest void exit 0 (deliverable 1 below).

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before work — runnable; HELD held_on panel-map-producer until a producer record exists, so no claim on a hand-written map.
step 2: For each scene in panel_map order set setting/background from its mapped panel, placeholder citing its own panel id with visual null when asset_id is null, else visual.asset_id exactly that asset, scene_count not above the minted threshold — runnable in place on the agreed scene shape.
step 3: Seal final commit, remote readback, one-line inbox note — runnable, no key added or removed by the fill.

deliverable 1: panel_fields jq count/threshold, scene ids == map keys, map background domain void, setting/background/placeholder-or-asset vs map — planted-fail: filled void exit 0, filled_asset exit 0, banana map+scene exit 1, visible map+scene exit 1, wrongpanel exit 1, invented asset exit 1, empty visual exit 1, unfilled exit 1, wrongsetting exit 1, scene_count 6 over threshold 5 exit 1, count mismatch n=2 exit 1.
deliverable 2: placeholders_named placeholder_for == own scene panel_id — planted-fail: filled exit 0, wrongpanel citing p9 exit 1.
deliverable 3: hq_note container_checks note --keys result + 5-word grep — planted-fail: five-word result note exit 0, one-word `result: ok` note exit 1.

standards: structure S3 (flat scenes[] in the unit) and S1 (decision lives in JSON); visual V6 (background belongs to the scene, void is its invisible state — the enforced interim domain) and V5 (PDF panel style the map reads) — all exist in plans/context/STANDARDS.draft.json (structure S1–S20, visual V1–V37).
deps: SCENE-CREATE (job_types/json/SCENE-CREATE.md) produces the scenes in the agreed shape, named in ready_when and inputs. PDF-FINAL100 is named in ready_when/inputs but emits no panel_map; v8 gates on that with HELD held_on panel-map-producer until the panel-map plan jobs land the PDF-ASSEMBLE panel_map record and repoint this type. Consumers read the filled scene in place.
check_types: 99 written type files, 0 defects, exit 0 (report only).

## Four lenses
category: atomic builder json/production, 9 min bucket 10 kill 20; fits.
video-agnostic: clean — no video names or numbers; panel map and threshold arrive at mint.
compartment: scene-level fields in the unit file, one shape written by SCENE-CREATE and filled in place here — right depth, no second key for one decision.
information flow: assets+PDF->JSON edge stays honestly gated HELD at its missing producer, the background value crossing it is domain-checked, and the A/B edge is now closed (ab_role none / ab_existing refuse, fork behaviour stated); nothing remains open on this type.

verdict: accept
