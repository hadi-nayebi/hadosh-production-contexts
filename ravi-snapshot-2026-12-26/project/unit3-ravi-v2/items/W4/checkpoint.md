2026-12-23T09:36:39+00:00 start: reading brief, inspecting scene
2026-12-23T09:37:05+00:00 inspected: Arrowhead.005/.011 own their meshes (1 user each), share 'Map | <boat> | line' with shaft+pin; W3 glow_params.json absent
2026-12-23T09:37:06+00:00 saved Picture-03-W4.blend (peak 1.2)
2026-12-23T09:37:25+00:00 verify done
2026-12-23T09:37:46+00:00 re-saved with W3 peak 1.0, node 'Warm focus glow'
2026-12-23T09:37:50+00:00 verify pass (no existing fcurve changed; 16 copied curves identical; glow 0/1/1/0, no overshoot/blink)
2026-12-23T09:37:58+00:00 render start 2903-2931
2026-12-23T09:38:59+00:00 render done QUEUE_WAIT_S 10.1 RENDER_S 44.4
2026-12-23T09:41:29+00:00 CORRECTION received: no render; first render (done before correction, 10.1 s queue, 44.4 s render) showed glow invisible -> fast raster reads only Glow/Body/Bounce. Rewrote as apply.py folding amber into Bounce colour (W3 mechanism)
2026-12-23T09:41:35+00:00 apply.py run twice on fresh copy (idempotent) -> Picture-03-W4.blend
2026-12-23T09:42:34+00:00 delivered apply.py, touches.json, times.json, report.md
