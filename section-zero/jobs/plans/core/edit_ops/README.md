# plans/core/edit_ops: atomic JSON edit operations (generic, any unit, any video)

Hadi 2026-12-21 00:43 EST (`plans/_hadi_feedback/HADI-CODEX-EDITOPS-SKILLS-20261221-0043.md`): these atomic operations are the tools for building the rest of the video, on the same structure as Units 1–4.

- **Contract:** [VIDEO_AGNOSTIC.md](VIDEO_AGNOSTIC.md) separates what is generic from what belongs to one video.
- **Evidence:** [EVIDENCE-codex-20261221.md](EVIDENCE-codex-20261221.md) holds ChatGPT/Codex's six reproductions, verified on 12b3cd29891.
- **Route:** every op runs as one train row under `plans/core/CHANGE_STANDARD.md`.

| Op | Skill | Planted test (Units 1–4) | Blocked by |
|---|---|---|---|
| add unit | [skills/add_unit.md](skills/add_unit.md) | PASS | (root 14 refs per full unit → Phase B one-line include) |
| add scene with beats | [skills/add_scene.md](skills/add_scene.md) | PASS | |
| insert beat | [skills/insert_beat.md](skills/insert_beat.md) | refusal PASS | Phase B legacy→layers |
| split beat (+ audio) | [skills/split_beat.md](skills/split_beat.md) | refusal PASS | Phase B legacy→layers + times→anchors; Ravi take regenerated |
| move beat between scenes | [skills/move_beat.md](skills/move_beat.md) | PASS | |
| reorder beats | [skills/reorder_beats.md](skills/reorder_beats.md) | PASS | |
| delete beat | [skills/delete_beat.md](skills/delete_beat.md) | PASS (consumer refusal) | |
| swap asset | [skills/swap_asset.md](skills/swap_asset.md) | PASS ×4 | |
| add asset | [skills/add_asset.md](skills/add_asset.md) | PASS ×4 | |
| add object | [skills/add_object.md](skills/add_object.md) | PASS ×2 | OBJ rows for the 4 inline objects |
| object state | [skills/add_object_state.md](skills/add_object_state.md) | PASS ×3 | OBJ rows |
| retime to word | [skills/retime_to_word.md](skills/retime_to_word.md) | PASS ×2 | word anchors on any node (Phase B) |
| camera key | [skills/camera_key.md](skills/camera_key.md) | BLOCKED | Phase B B0.4 |
| gate: keys ascend | [skills/keys_check.md](skills/keys_check.md) | PASS | layers only; root tree covered by check_edit. Wire into train after validator |
| gate: verify edit (dangling refs + root-tree key order + voice-window len) | [skills/verify_edit.md](skills/verify_edit.md) | PASS ×4 (`tests/test_check_edit.py`) | warn-mode train wiring after the origin-dot-lifted fix lands |

**Tests:**
- `python3 edit_ops/tests/run_tests.py` covers the structural ops (12 PASS, 2 BLOCKED).
- `python3 edit_ops/tests/test_content_ops.py` covers the content ops (15 PASS, 1 BLOCKED).
- Both run on a fresh copy of the live tree.
- `python3 edit_ops/tests/test_check_edit.py` covers `check_edit.mjs` (4 PASS on c4a1be6a853: deleted signal caught, missing object reported, origin-dot-lifted descending keys caught on current live, baseline compare).
- Ids come from `plans/context/edit_ops_cases.json` and `plans/context/edit_ops_content_cases.json`.

**Open:**
- Route split and insert writes through `editlib.read`/`write`, so they keep working once a unit is canonical.
- Retime needs a refresh step after an audio swap.
- No cascade on delete, on purpose.
- Wire `keys_check` and a consumer-refs check into the train gates.

**ChatGPT/Codex skill drafts:** send them as PRs against `muse/sz-jobs` touching this folder. They are reviewed against this contract and folded into these scripts, so there are never parallel versions.
