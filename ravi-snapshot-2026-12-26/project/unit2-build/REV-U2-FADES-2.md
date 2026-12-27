# REV-U2-FADES-2: re-review of the fades redo (Dec 25 2026, about 02:55 EST)

This was a review only. No Blender, no Blender lock, no ffmpeg and no full CI were used. The light tests ran one at a time under `render-slot/cpu.lock`, niced.

**Sources:**
- Blender 4.3 manual: Attribute node (Instancer), Mix Shader / Transparent BSDF, and the F-curve handle types (Free vs Auto Clamped).
- The cubic Bezier Bernstein form.
- Blender compositor behaviour: removing a node drops its links.
- CI practice (Humble & Farley): isolated per-run workspaces and exclusive locks.
- The FIX1 originals: `opening/dissolve.py` (compositor topology: plate → mix[1], clean → mix[2], mix → Composite) and `motifs.fade()`.

## Verdicts

| Job | Verdict |
|---|---|
| U2-FADES-KIT | **right way**: both REV-U2-FADES faults are fixed (see below). The mechanism is unchanged. |
| U2-FADES-EXPORT | **right way**: it writes the measured per-frame FIX1 alpha and the start/end levels, and fits the handle from that measurement. |
| U2-FADES-C2-MEASURED | **shortcut**, one targeted item. Everything else in this job is right way. The defect is in `strip_old_dissolve` (below). |
| CI-COMPARE-741 | **right way**: the cause is proven, and both fixes are in place and tested both ways. |

## Checked and right

- **C2 compares against the measured curve.**
  - The reference is FIX1's evaluated per-frame object-colour alpha, which is what the fast renderer drew.
  - A faded object with no measured curve fails C2, and so does a partial-amplitude fade.
  - The tolerance is 0.01 on every span frame.
- **Known-bad: FIX1 auto-clamped-like (h 0.3904) vs GEN built as exact smoothstep.** C2 fails, off by up to about 0.018 (for example f425: 0.926 vs 0.938). With the handle fitted from the measured curve (0.3904 recovered within 2e-3), it passes.
- **`bezier_flat` math checked by hand.**
  - x control points are 0, h, 1−h, 1 and y control points are 0, 0, 1, 1, so y = 3u²−2u³, and h = 1/3 is exactly smoothstep.
  - With h ≤ 0.5, x is monotonic, so Blender's handle correction never moves these handles.
  - Two Blender auto-clamped keys have flat handles of about span/2.5614 ≈ 0.39, which is inside this curve family. So the family can represent FIX1's real shape, and the actual value is fitted from data, never assumed.
- **`fit_handle`** uses a grid search then a golden-section refine of the max error. It is derived from samples, not from notes.
- **`key_fade(handle=)`** writes FREE flat handles at h·span and re-sets them after `fc.update()`. Per-event handles are stored in `sz_fade_handles`. On the fake Blender's own Bezier evaluator, the written curve matches `bezier_flat` within 1e-6.
- **Two same-kind fades in a row** on one control are refused in `check_spec`, `key_fade` and the check_fades SPEC check.
- **The tests use an independent evaluator.** `check_fades.indep_flat_bezier` samples the cubic densely with numpy interpolation, separate from `fades.bezier_flat`. The measured fixtures come from it, and GEN comes from the code under test, so the positive control has an independent anchor.
- **The `handle` keyword** on `exits.exit_dissolve` and `labels.animate_leader` defaults to 1/3 and passes straight through to `key_fade`.
- **The `selftest_leader_fade` fixture** adds measured curves (h 1/3) from the independent evaluator. That is legitimate, because C2 now fails by design when no measured curve exists.
- **CI-COMPARE-741.**
  - `ci.py` gives each run its own scratch folder: `work/ci-scratch/compare-<pid>`.
  - `selftest_compare_gen.py` takes an exclusive non-blocking fcntl lock on its folder and exits 2 with "SCRATCH DIR IN USE".
  - I reran `test_lock.py`: a locked folder is refused in 0.7 s with nothing written, and a free folder is admitted.

## Shortcut found (redo U2-STRIP-BYPASS, about 5 min, then REV-U2-STRIP)

`strip_old_dissolve` now removes only the mix nodes fed by a removed layer. But it deletes such a mix even when the mix feeds another node, and nothing reconnects the kept layer past it.

- The selftest's own fixture has exactly this topology: RL keep + RL dead → dissolve mix → grade mix → Composite.
- After stripping, the grade mix has no image input and Composite is still linked to it. So the kept layer never reaches the output, and the render would be black or wrong.
- The selftest passes because it asserts only the names of the surviving nodes.
- Probe: `unit2-build/scratch/revfades2/probe_strip.py`. Its fake drops links on node removal, as Blender does.
  - FIX1's direct topology (mix → Composite): the kept layer reaches Composite, **True**.
  - The fixture topology: **False**.
- **Right way:** before removing a dead-layer mix, relink the source of its kept-side input to every socket the mix fed (a bypass). The test asserts that the kept Render Layers reaches Composite in both topologies.
- **Impact today:** none on the build path. `build_unit` makes a fresh scene, where this function does nothing, and FIX1's real topology is handled correctly. But a test that passes on a broken graph is a check without proof, so it gets redone.

## Flags (no verdict change)

1. **jobsdb copy flaw.** `_copy_review_verdicts` copies a review's single `method_verdict` onto every listed job, again on every write.
   - REV-U2-FADES had mixed outcomes, and its "right way" had overwritten the shortcut verdicts on U2-FADES-KIT and U2-FADES-EXPORT.
   - I wrote per-job verdicts directly, with `reviewed_by` set to REV-U2-FADES-2, and left no `method_verdict` on this review job, so nothing can clobber them.
   - Fix: support a `per_job_verdicts` map in jobsdb, and refuse a single verdict on a mixed review.
2. **Renderer transfer.** C2 matches the fade parameter, not pixels. The fast renderer blended by coverage, while Cycles mixes in Transparent in linear light, so the same alpha can look different. On the U2-BENCH fade frame, measure the walnut roll's mid-fade opacity in pixels against the shipped frame.
3. **`fit_group`** fits the handle on the first member and only reports the pooled worst residual. C2 still catches any member that falls outside 0.01. Making the draft refuse a residual above 0.01 would be cleaner.
4. **The leader and exit default handle of 1/3** is a design choice for new fades. A reproduced FIX1 fade must pass its measured handle through the spec.
5. **`kit/ci-last.json` is stale** after these kit edits. Run `python3 kit/ci.py` after the Unit 1 render, before the Unit 2 dump session.

## Tests (02:50–02:52 EST, one at a time, about 13 s total)

| Test | Result |
|---|---|
| kit/selftest_fades.py | 36/36 |
| kit/selftest_leader_fade.py | 10/10 |
| check_fades.py --selftest | 20/20 |
| export_fades_input.py --selftest | 16/16 |
| selftest_presence.py --old-dir kit/selftest_fixtures/pre-presence | 16/16 |
| ci741/test_lock.py | 2/2 |

**Deferred until the render is done:** the full `kit/ci.py` suite and `selftest_compare_gen.py`.
