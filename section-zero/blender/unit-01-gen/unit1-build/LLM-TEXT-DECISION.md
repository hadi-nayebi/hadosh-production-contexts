# U1-LLM-TEXT — does 'B001 | LLM' belong to the workshop set?

**Decision: no. It is a Unit 1 beat prop and leaves the set.** Unit 1 builds it locally, like `B007 | Google`.

## Evidence
- **Name and timing.** It is the `B001` beat word (beat 1 of Unit 1). In FIX1, action `Shader NodetreeAction.011` keys its phosphor shader: `Math` input 1 goes from −0.01 to 1.01 over f61–76 (types on), and `Math.001` input 1 goes from 1 to 0 over f736–745 (wipes off). Inventory rows A007 and A045 match this.
- **In the set it is invisible.** The set (`dump-set-after.json`) holds `Math` 1.01 and `Math.001` 0.0. That is exactly FIX1's post-wipe state at f1016, f1100 and f1356, and the locked film shows an empty screen there (proof sheet `proof/llm/u1-crt-300-1000-1340.png`: "LLM" at f300, fork diagram at f1000, blank at f1340).
- **No later unit shows it.** The joined-film frames from Units 2 and 3 with the CRT in view show a blank green screen (`proof/llm/joined-u2-u3-crt.png`). Units 2 and 3 only carry the object because their files were copied from Unit 1.
- **Same pattern as the beat graphics already removed.** Those 6 graphics sat in the set hidden at 1e-4 scale; this one is hidden by a shader threshold. In both cases it is a shot prop present but hidden in a shared library.

## Method (cited)
- **Blender Studio production pipeline (Shot Builder / asset libraries):** sets hold only the environment, and shot-specific props live in the shot file or their own asset. Already cited in `ASSET-METHOD.md`.
- **Blender 4.3 manual, Link & Append / Library Overrides:** a linked library is the shared, unchanging part. A unit-only animated element doesn't belong there. Keeping it in the set also forces a view-layer material parameter for one unit's animation, which is avoidable.

## Change
- **What gets removed.** `kit/workshop_set.blend` loses `B001 | LLM`, its curve, and its material `B001 | LLM | phosphor` (single user).
- **What the spec says after the session.** `sets.json` moves it to `groups.unit_local.B001_llm`, and `material_params` drops it, so the CRT view-layer params go from 7 to 6. Unit 1 keys its own material from the FIX1 action.
- **No picture change in any unit.** It renders nothing in the set, and Unit 1 rebuilds the same word with the same keys.

## Files
- `set_remove_llm.py` runs in Blender and refuses unless the object is FONT "LLM" on `CRT | glass` with no children and no object animation, and its material is single-user and in the wiped state.
- `set_remove_llm_compare.py` is the pure-Python compare: exactly that object gone, everything else identical, and materials gone only if they are the LLM material or zero-user orphans. Its self-test passes: a good edit gives 0 fails, a moved-object control gives 1 fail.
- `set_llm_spec.py` patches the spec, atomically, only after the compare passes. Tested on a copy.
- `run_u1_llm_session.sh` backs up the set, then removes the object, dumps, compares and patches the spec. On any failure it restores the backup. Not run yet; it needs Ravi's admission.
