# compartments core (generic, reusable by any episode)

Location: `plans/core/compartments/` (sz-jobs branch `section-zero/jobs/plans/core/compartments/` in
hadi-nayebi/hadosh-production-contexts; code MIT). Nothing in this folder names an episode, a beat id or a
path. Hadi 2026-12-14 13:56 (story hierarchy) + 14:12 (internal consistency, transferable).

| File | What |
|---|---|
| `compartments_core.py` | schema `compartments/3`, check catalogue `CHECKS` (C01–C28; C28 = every registered asset carries `kind` audio|video|image|background|3d|sfx|music), resolver, `check_unit`, `check_root` |
| `selftest_synthetic.py` | tiny synthetic 2-unit video (u-a: a1, a2; u-b: b1, silent b2); one planted test per check |
| `check_all.py` | runs the core over every unit file named in a per-video config (iterate-to-zero) |

Per-video config (the only video-specific input): paths (base, root, standards, take_root), the unit list
in story order (`{"id", "file"}`), optional real `samples` with their expected findings. Section Zero's:
`plans/context/compartments.config.json`.

Commands:
```
python3 plans/core/compartments/compartments_core.py --selftest                      # synthetic, exit 0/1
python3 plans/core/compartments/compartments_core.py check <unit.json> --standards <f> # one file, JSON lines
python3 plans/core/compartments/check_all.py --config <video config> --summary         # whole video
python3 plans/core/compartments/check_all.py --config <video config> --selftest        # synthetic + samples
```
check_all exit codes: 0 all unit files present + 0 findings · 1 findings · 2 usage/config/bad JSON ·
3 0 findings but some unit files missing or not yet compartments/3 (migration pending).

Rule (Hadi 14:12): every time value is (a) a number relative to its own container that fits inside it, or
(b) a pointer to a timed element in the same unit file (word, take start/end, beat open, voice end, another
visual/SFX/camera event). Offsets are numbers or `std:<name>`. Film time is derived, never stored.
Episode-specific rules (layer roles, materials, PDF src resolution) stay in the episode's own profile
validator (Section Zero: `plans/context/validate_visual_compartments.py`).
