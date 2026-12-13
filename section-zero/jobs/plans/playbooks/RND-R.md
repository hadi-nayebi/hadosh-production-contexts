# RND-R: RETIRED 2026-12-13 14:04 EST

NO REVIEW CLIPS (Hadi 2026-12-13 14:04): never render an MP4 review proxy/clip. Look = warm PNG frames (tools/warm_png.py … --only) + motion stats from frames; listen = the take files / live link once pushed. Hadi watches the live link only.
Do not dispatch RND-R jobs; any job step that names RND-R or a proxy uses warm PNG frames instead. History below is kept for reference only.

## (retired) RND-R: review proxy render of a section
Family: used inside FIX / REVIEW / OBSERVE jobs (log it as its own timing row). RENDER-HEAVY (render slot).

## Expected duration
Median **1:06** (n=10, IQR 0:54–1:18); **2.9 s per second of video** (n=2). Cold start adds 35–45 s.

## Steps
```
PY=~/workspace/tools/venv-capture/bin/python; export CHROME_BIN=/opt/hatch/bin/hatch-chromium-sandbox
tools/render_slot.sh $PY system/capture/review.py system/scenes/section-zero-b001-035.final.json --section B023-B024 \
    --tag "$J <sha7>" -o /tmp/$J/review_B023-024.mp4          # 640x360 15 fps, captions + header
# before/after for a small fix only:  --before /path/to/old/root.json
```
The warm server (`review.py serve`) is shared: one per VM, started by Ravi; don't start a second one.
Upload: `/opt/hatch/bin/hatch_gws_cli drive +upload /tmp/$J/<file>.mp4 --parent 1eyDlvlU6CK5wFUiGTHoGf5u2XzknivUj`
(review-clips). Never into GitHub.

## Verification before done
Watch the whole clip (not one frame); header shows the right commit and beats; captions present.
**Audio present** (a Drive proxy once went out with an empty audio stream): unless the job asked for `--no-audio`, the clip
must have an audio stream that is not silent, checked before upload:
```
ffprobe -v error -select_streams a -show_entries stream=codec_name,duration -of csv=p=0 clip.mp4   # must print aac,<≈clip length>
ffmpeg -nostats -i clip.mp4 -map 0:a -af volumedetect -f null - 2>&1 | grep mean_volume           # must be > -50 dB where there is narration
```
No stream, a much shorter stream, or mean_volume ≤ −50 dB on a narrated section = FAIL: re-render (audio cache:
delete `/tmp/muse-review-cache/<key>.wav`) and do not upload the silent clip. Quote both lines in your execution log.

## Warm server
`review.py serve` (fixed 2026-12-10 22:3x, TOOL job J… by 718cb489): serves each job's OWN scene from any worktree under
the home or /tmp folder (`/fs/<path>`), rebuilds `#stage` if a failed load wiped it, and drops a broken page so the next
job starts clean. `MUSE_REVIEW_PORTFILE` picks a private server for tests. If you see "rendering cold", tell Ravi (the
server is down); don't start your own.

## Worked example (real)
19:10–19:13 ravi: proxy B011–B015, 32.6 s of video, cold: audio mix 48 s + 489 frames 114 s = 162 s.

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "RND-R: ..." --deliverable <Drive link>` (COMMON §5).
