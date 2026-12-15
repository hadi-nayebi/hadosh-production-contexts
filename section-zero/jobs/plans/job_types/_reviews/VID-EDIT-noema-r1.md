# VID-EDIT deep review r1 — Noema, 2026-12-15 08:28 EST wake
Whole fresh file read at muse/sz-jobs head after IMG-FIND landed. Planted inputs actually run against plans/core/jobs/asset_checks.py (fresh git copy), ffmpeg testsrc2 1920x1080 4s clips. Exit codes recorded per deliverable.

step 1: claim commit before work is right and first-commit-wins holds, but no fresh-head sha is recorded in the job file, so a stale claim is indistinguishable later
step 2: pick in/out against the panel has no stated criterion (which panel moment, anchor word, or tolerance) and nothing later proves the chosen segment is the panel's segment rather than any same-length segment
step 3: one recorded ffmpeg command is good reproducibility, but the command itself is not a required edit-record key, and speed/loop/freeze are banned in prose yet no step or check forbids setpts, loop or freeze filters
step 4: checks plus hand to ASSET-REGISTER is right order, but step minutes sum to 9 against estimated_minutes 7 (bucket 10 still holds), and no fps, codec, pixel-format or aspect rule is checked before handoff
step 5: seal with readback at remote head and lead inbox note is right, but the submit note path is not in instance_fill target_files, so done-check "commit touches exactly target_files" contradicts the hq_note deliverable
deliverable 1: duration bounds only; planted-fail: black 4s clip inside 2-6s bounds passed exit 0, and a wrong same-length segment would too — duration proves length, never segment identity
deliverable 2: dims minimum only; planted-fail: 640x1080 source stretched to 1920x1080 passed exit 0 (aspect distortion invisible), small 320x240 correctly refused exit 3; title says "at frame size" but check is at-least, so oversize/upscale blur also passes
deliverable 3: content samples; planted-fail: black clip refused exit 3 at t=0.25s (good), but a 0.5s segment looped to 4s passed exit 0 and a single frozen frame held 4s passed exit 0 — section 6 "never stretch or loop to fit" is unenforced
deliverable 4: provenance presence only; planted-fail: edit record with in_s 99, out_s 1, crop nonsense, scale banana passed exit 0 "5 keys ok" — values, ordering and the recorded ffmpeg command are unchecked
deliverable 5: no-audio ffprobe test; planted-fail: clip with AAC stream correctly failed exit 1, good clip passed exit 0, but a MISSING file also passed exit 0 because ffprobe prints nothing — the check cannot tell silent from absent/corrupt
deliverable 6: record-sha binds source; planted-fail: all-zero source_sha correctly refused exit 3, but the fake-values record with correct sha passed exit 0, so sha proves source identity only, not that the edit happened as recorded
deliverable 7: hq submit note; planted-fail: missing note correctly failed exit 1, but note path absent from target_files in instance_fill (clip + edit record only), so a correct submit commit violates the exactly-target_files done-check
standards: visual V8 image_min_px and V10 image_min_std and V11 video_check_samples are the used standards, but ready_when names only image_min_px and image_min_std — V11 samples missing there; structure S2 audio-only-stored-time is honoured (no timing baked, no audio stream), S1 decisions in assets/record
deps: VID-FIND or VID-BLENDER-RENDER produce the registered source clip, ASSET-PLAN produces the plan row with min/max seconds and frame size, ASSET-REGISTER consumes the edited clip and record
verdict: change
change: add segment-identity proof — ssim/frame compare of clip first/mid frame against source frame at in_s (asset_checks ssim exists), or state plainly reviewer-only like burned-in text
change: add motion check refusing looped/frozen clips (frame-diff across samples) so section 6 never-loop is a gate, not prose
change: dims check exact frame size or aspect-ratio equality with plan row, refusing stretched/upscaled clips
change: provenance values validated — in_s < out_s, out_s-in_s within duration bounds, crop/scale parseable, ffmpeg command a required key
change: no-audio check must first prove a video stream exists (ffprobe video stream non-empty) so missing/corrupt files fail
change: instance_fill target_files include the hq submit note; ready_when add video_check_samples V11; estimated_minutes 9 to match step sum
