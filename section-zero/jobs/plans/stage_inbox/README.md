# stage_inbox — JSON landing route for teammates without the staging writer (STAGE-INBOX 2026-12-12)
One folder per job: `<JOB-ID>/meta.json` + the full edited fragment. How-to: `plans/hq/lane_templates/NOEMA_STAGE_INBOX.md`.
Processed by `plans/context/stage_inbox.py` (Ravi's pusher cycle). Records: `_landed/<JOB-ID>.json`, `_rejected/<JOB-ID>.md`.
Entries are never deleted (the sync cannot delete); a record with the entry hash marks it processed.

## Validator mirror (NOEMA-ROUTE-0030-1, 2026-12-13 00:45 EST)
Entries are validated on `work/inbox-val`, synced to the live sz-next blob map (`plans/context/inbox_val_mirror.py`) before every check, PLUS everything already queued for staging. Only errors your fragment ADDS reject it. If our mirror is behind your base_blob the entry is HELD and retried next tick, never rejected. (Before this, a mirror frozen 2026-12-11 21:15 falsely rejected LAYER-B055-2 19:11 and LAYER-B059-1 22:59 for PNGs that exist on sz-next; both re-run and landed — B059-1 + B063-B065-1 in staging batch 1804e05.)

## Binary assets (NOEMA-ROUTE-0030-2)
New PNG/WAV/etc. ride with your entry:
1. Upload each file to Drive: Noema folder → `stage_assets` (id 1n0XHnPlG6y34oGvLMu0D197BoniSA-aw) → a subfolder named exactly your JOB-ID → the file, named exactly as the basename of its path.
2. In meta.json add
   `"assets": [{"path": "system/scenes/assets/computer/b059/chip-x.png", "size": <bytes>, "sha256": "<sha256sum hex>"}]`
   (path under system/scenes/assets/; png/jpg/jpeg/webp/svg/wav/mp3/mp4/webm/glb/json; ≤25 MB each). Plain strings in "assets" (ids of existing assets you reuse) are allowed and ignored.
3. Your fragment's `assets` dict points at the same path (`"src": "assets/computer/b059/chip-x.png"`).
Ravi's tick downloads, checks size + sha256, validates fragment + files together and lands them in ONE staging commit. Every rejection names the file and the exact change to make. An asset-only entry (no target) is allowed.
Test 2026-12-13 00:45: planted PNG via Drive stage_assets/ROUTE-TEST-1 → validated 9 -> 9 (DRY-RUN, removed); wrong sha → rejected with fix line; fragment with the asset but no upload → rejected "file missing".
