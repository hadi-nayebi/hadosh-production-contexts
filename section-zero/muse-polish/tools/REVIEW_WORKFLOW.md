# Review workflow: fast proxy clips (two-minute iteration rule)

Hadi's rule (2026-12-10 14:25): one edit (swap an image asset, or change a value in the scene JSON)
plus a re-render of **that section** for review must take **under 2 minutes**. Review clips are
proxies, not finals. The full-quality render (`system/capture/capture2.py`) runs once, at the very end.

## The tools (generic, nothing Section-Zero-specific)
- `system/capture/review.py`: renders a proxy clip of one section of any scene JSON.
- `system/capture/review-overlay.js`: the burned-in review overlay (header + subtitles). It is **not**
  part of any scene. Only `review.py` injects it, so final renders are clean by construction.
- `player.js` / `player.html` were **not changed**.

## Proxy settings (standard proxy / dailies practice)
| setting | review default | final render |
|---|---|---|
| frame rate | 15 fps (`--fps`) | 30 fps |
| size | 640×360 (`--scale 0.5`; use `0.75` for 960×540) | 1280×720 |
| frames | JPEG q70 screenshots | PNG |
| encode | x264 `veryfast`, crf 26 | x264 crf 12–16 |
| audio | the same JSON mix (rendered by the player's audio.js), AAC 128k, cached | same mix |
| overlay | header + subtitles burned in | none |

## How it is fast
1. **Warm render server.** `review.py serve` keeps one headless browser open, with the player
   loaded and every image decoded in memory. Each job only re-reads the scene JSON. The scene JSON
   is served with each asset URL tagged by the file's modification time, so a swapped or remade
   image is picked up at once, and unchanged images come from memory.
2. **Section only.** `--section B021-B025`, `--section B009`, or `--time A B` (scene seconds).
   Beat times come from the scene JSON `beats[].start/end`.
3. **Proxy frames** as in the table above.
4. **Audio** is rendered once from the JSON by the player's `audio.js` (via `capture2.py --audio-only`), then cached under a hash
   of the audio, music and master sections plus the audio files' modification times. Visual-only
   edits reuse the cached mix. When audio changes, it re-mixes (about 30 s) in parallel with the
   frame capture.

## Use
```
cd section-zero/muse-polish
PY=~/workspace/tools/venv-capture/bin/python      # python with playwright
export CHROME_BIN=/opt/hatch/bin/hatch-chromium-sandbox
$PY system/capture/review.py serve &               # once; leave running
$PY system/capture/review.py system/scenes/<scene>.json --section B021-B022 \
    --words <word_times.json> --tag "final round" -o clip.mp4
# small before/after around one fix only (stacked, BEFORE on top):
$PY system/capture/review.py NEW.json --section B009 --before OLD.json -o b009_ba.mp4
# --section finds the beat in each scene (handles retimed timelines); with --time add --before-shift S
```
Without a running server, a job runs cold (about 35–45 s extra to start the browser and load assets).

## Review overlay (Hadi 14:26: every review clip has it, finals never do)
- **Header strip (top, small):** scene file name | `json <sha256 of the scene file, 7 chars>` |
  `--tag` text (fix round or commit) | render date and time (America/New_York; set with `MUSE_TZ`) |
  section (beat range + timecode range). Right side: current beat ID and title, plus a running
  timecode `HH:MM:SS:FF` (window burn, scene frames).
- **BEFORE / AFTER label** (red or green) on before/after clips.
- **Subtitles (bottom):** narration in a semi-opaque box. Standard subtitling limits: up to 2 lines
  of up to 42 characters, broken at sentence ends and pauses over 0.6 s, at least 1 s on screen.
  Timing comes from word times (`--words`, e.g. the Vosk alignment `word_times.json`) where a beat
  has them. Otherwise the beat's `written.narration` is spread across that beat's voice clips by
  word length.

## Measured (2026-12-10, a full-quality render was running at the same time on the 1.5-CPU VM)
| job | wall time |
|---|---|
| old way: capture2, full quality, 20 s | about 10 min |
| cold proxy, 15.7 s section (B021–B022) | 90 s (browser 6 s + asset load 47 s + frames 38 s) |
| warm proxy, same section | 52 s (scene reload 13 s + 235 frames 37 s) |
| warm proxy, 20 s section (2:20–2:40) | 54 s (reload 12 s + 300 frames 40 s) |
| **edit one JSON value → B021 clip (7.9 s)** | **34 s end to end** |
| **swap (remake) an image file → B021 clip** | **33 s end to end** |

Per frame: draw about 0.07–0.09 s, screenshot about 0.06 s at 640×360 (0.215 s at 1280×720).
Scene reload on a warm page: 12–16 s for the 1,259-asset scene (DOM rebuild and image decode).
Switching back and forth between two different scenes can be slower (up to about 38 s) when memory
is tight.

## Notes
- Before/after measured: 3 s stacked clip (final vs batch-7 JSON) = 66 s, because the server reloads a second scene. Keep before/after to small clips.
- Never put review clips in GitHub. They go to Drive `Section Zero/review-clips/`.
- The server holds one job at a time. Its port is in `/tmp/muse-review-server.json`.
