# Render-slot queue (job SLOT, Dec 24, 2026)

One Blender at a time on the 1.5-core VM, always `-t 2`, through `render-slot/blender.lock`.
- Queue: `render-slot/queue.json`; runner: `render-slot/queue_runner.py` (background); logs: `render-slot/logs/<id>.log` (SLOT ACQUIRED / STEP END rc lines).
- Ravi appends steps to queue.json (status "pending", depends_on, optional after = order-only). The runner re-reads after every step.
- Failed step = rc != 0: kept outputs, failing lines in `note`, dependants skipped, never retried here.
- Over 2x est_min: the runner writes the measured evidence below.
- Renders are only appended by Ravi after audits pass.

## Event log

## Runner started 2026-12-24 15:54:03 EST (pid 16526)
- 2026-12-24 16:02:33 EST DONE K1p rc=0 work 8.4 min (est 6). 
- 2026-12-24 16:02:58 EST FAILED A00 rc=1 work 0.3 min (est 6). failing: Error: script failed, file: 'origin-grid/stability/atomic/a00_timed.py', exiting.
- 2026-12-24 16:02:58 EST SKIPPED A00-cam: dependency ['A00'] not done
- 2026-12-24 16:03:18 EST FAILED U6-b7b8b12 rc=1 work 0.3 min (est 3). failing: t = time.time(); r = mod.apply(sc); assert r['status'] == 'PASS', job; T[job] = round(time.time() - t, 1) || assert np.abs(d0 - lens_z).max() <= 1e-3, (role, 'not lens-pinned at 1.4', float(np.abs(d0 - lens_z).max())) || AssertionError: ('carrack | detail', 'not lens-pinned at 1.4', 1.3579753145274036) || Error: script failed, file: 'unit6-ravi-v2/v5-prep/atomic/run_b7_b8_b12.py', exiting.
- 2026-12-24 16:03:18 EST SKIPPED U6-b6b9b10: dependency ['U6-b7b8b12'] not done
- 2026-12-24 16:03:18 EST SKIPPED U6-b13: dependency ['U6-b6b9b10'] not done
- 2026-12-24 16:03:18 EST SKIPPED U6-b11: dependency ['U6-b13'] not done
- 2026-12-24 16:03:18 EST SKIPPED U6-bake: dependency ['U6-b13'] not done
- 2026-12-24 16:03:18 EST SKIPPED U6-audit: dependency ['U6-bake'] not done
- 2026-12-24 16:03:23 EST FAILED U4-c1b rc=1 work 0.0 min (est 1.5). failing: Traceback (most recent call last): || KeyError: 'None'
- 2026-12-24 16:03:23 EST SKIPPED U4-c2: dependency ['U4-c1b'] not done
- 2026-12-24 16:03:23 EST SKIPPED U4-c3: dependency ['U4-c2'] not done
- 2026-12-24 16:03:23 EST SKIPPED U4-c4: dependency ['U4-c3'] not done
- 2026-12-24 16:03:23 EST SKIPPED U4-c4p: dependency ['U4-c4'] not done
- 2026-12-24 16:03:23 EST SKIPPED U4-expose: dependency ['U4-c4p'] not done
- 2026-12-24 16:03:28 EST FAILED U3-c1 rc=1 work 0.0 min (est 1.5). failing: Traceback (most recent call last): || assert abs(O['Vector | ' + k].rotation_euler.z - atan2(NEW[k][1], NEW[k][0])) < 1e-5, ('angle', k) || AssertionError: ('angle', 'speedboat') || Error: script failed, file: 'origin-grid/stability/atomic/c1_u3_true_map_xy.py', exiting.
- 2026-12-24 16:03:28 EST SKIPPED U3-expose: dependency ['U3-c1'] not done
- 2026-12-24 16:03:28 EST SKIPPED U3-c4p: dependency ['U3-expose'] not done
- 2026-12-24 16:03:28 EST SKIPPED U3-c4: dependency ['U3-c4p'] not done
- 2026-12-24 16:03:28 EST SKIPPED U4-audit: dependency ['U4-expose'] not done
- 2026-12-24 16:03:28 EST SKIPPED U3-audit: dependency ['U3-c4'] not done

## Failure causes (SLOT worker, 16:06 EST) — not retried
- A00: a00_timed.py exec()s origin-grid/grammar/u5_timemap.py without `__file__` in its globals; u5_timemap.py line 14 uses `__file__` → NameError. Fix: set g['__file__']=SRC in a00_timed.py. Blender never got past load (0.3 min).
- U6-b7b8b12: B8 (b_u6_core.py:107 b8_vessel) asserts every fleet part sits at lens depth 1.4; 'carrack | detail' is off by 1.358 u, so that part is not lens-pinned the way B8 assumes (different parent/depth or already world). Fix belongs to B8's author: read 'carrack | detail' transform/parent in v5 and handle it. B6–B11, bake and audit skipped.
- U4-c1b: c1b imports kit/retime_scene.py (`from retime_scene import order_from_pauses`); that module runs `main()` at import (line 165, no __main__ guard), which parses c1b's argv → --unit None → KeyError 'None'. Fix: c1b copies order_from_pauses or kit retime_scene gets a __main__ guard (kit owner). Nothing saved.
- U3-c1: post-assert ('angle', 'speedboat'): 'Vector | speedboat' rotation_euler.z != atan2(NEW). Likely the speedboat vector's yaw is keyed (slide f3748–3893) and the assert reads the static value / current frame. Fix belongs to C1's author. Nothing saved.
- 2026-12-24 16:06:39 EST DONE A00 rc=0 work 1.8 min (est 6). 
- 2026-12-24 16:06:49 EST FAILED A00-cam rc=1 work 0.1 min (est 1). failing: FAIL camera still over A08 f2122-2539 (max step 5.76e-02) || RESULT FAIL || A00-cam: windows FAIL, stopping
- 2026-12-24 16:08:19 EST DONE A00-cam-r2 rc=0 work 0.4 min (est 1). 
## Runner stopped 2026-12-24 16:18:19 EST: no runnable step and no new step for 10 min
