# Joined-film + Cut 17 delivery check (prepared Dec 23, 2026, ~21:50 EST)

Run this the moment Units 4/5/6 finals land and pass review. Sources:
`hidden_files/ops/delivery-checklist.md`, `watch-all/README.md`,
`cut17-prep/CHECKLIST.md`, `cut17-prep/rollout/fast-patch-prep/APPLY.md`,
`cut17-prep/REHEARSAL.md`. Project root below:
`~/workspace/projects/section-zero-blender/` (call it `$P`).

## 0. Tonight's decisions — already made, do not re-ask

Hadi, Dec 23 21:29 EST, "Build as recommended" on the grid proof sheet:
- **Unit 4 fade A/B/C adopted:** A lines keep width through the fade
  (outer grid slightly heavier); B outer lines dim twice (grid reads
  smaller/dimmer); C B040 photo re-taken + ~1,726-frame Unit 4 range
  re-render.
- **D:** build all five grid moments (U5 A1/A2/B/C, U6 D2) as shown.
- **E:** accept U5 A1/A2 faint edge-on grids (brighten only if Hadi
  objects after watching).
- **F:** shrink U5 C to ~85% so line ends dissolve inside the picture
  (not cropped at the left edge, ring no longer buried).
- **G:** dashed Z-ruler ticks stay blunt (option A).
- Earlier, still standing: grid is an event (opens, one pulse peaking
  4 frames after the naming word, fades); common origin glow only, no
  grid; house-map grid first at Unit 7 start.
- Kit gates added after the checklist was written: soft-edge selftest
  on final kit **PASS** (worst step 1.75/255 vs 2 limit, worst end
  0.03/255 vs 3); `INNER_SEGS` 4→12 so the worst label/head mask step
  drops 0.41→~0.14 of peak; `origin-grid/review-kit-final/check_masks.py`
  must pass **≤0.15 step** on both baked U5/U6 scenes before renders.
  Real builds use the final kit only; never render U5 from the 20:44 bake.

## 1. Preconditions before assembling (all must be true)

- [ ] Finals exist and passed review: U3 v5, U4 v4 (fade), U5 v5 (grid),
      U6 v4 (grid). Frame counts unchanged: **U1–2 4,104; U3 4,084;
      U4 1,962; U5 3,095; U6 2,346** (U6 length must not change — its
      music ending has zero margin; any length/fade change fails).
- [ ] B040 re-exposed from the faded U4 scene (capture f697, shutter
      peak −4) and packed into **both** U4 v4 inset and U5 photo 02
      **before** their renders. If either rendered with old B040, that
      unit needs a photo-window range re-render + splice; do not deliver
      hard grid ends inside the photo.
- [ ] Per-unit review PASS each: grid fade to zero, no oval contour,
      line ends ≤3/255 (U5 A1 exception §5); no pulse inside question
      pauses (quiet ranges padded 14 fr); labels/arrows on top, readable
      at 400 px; per-frame head-size plot zero jumps >8% (U5 f1961–1963
      checked in the encode; U6 houseboat/cutter steady); audio identity
      to approved mixes; joins 3→4, 4→5, 5→6; U6 end → Unit 7 continuity.
- [ ] Probe on final grid scenes (frames 1..N, markers, timing vs
      plan.json, 1280×720/30 fps, no outside files/drivers/handlers,
      grid baked as plain objects/keys, no kit import at render time);
      scenes saved compressed/purged, sizes reported.

## 2. Joined film: exact commands and pass numbers

Edit `$P/watch-all/versions.json` `file` lines only (frames unchanged):

| Unit | file | frames | chapter start |
|---|---|---|---|
| 1–2 locked FINAL v2 | `units-01-02-final/Units-01-02-FINAL-v2.mp4` | 4,104 | U1 0:00.000, U2 0:45.200 (offset 1,356) |
| 3 | `unit3-ravi-v3/deliver/Unit-03-Ravi-v5.mp4` | 4,084 | 2:16.800 |
| 4 | `unit4-ravi-v2/deliver/Unit-04-Ravi-v4.mp4` | 1,962 | 4:32.933 |
| 5 | `unit5-ravi-v2/deliver/Unit-05-Ravi-v5.mp4` | 3,095 | 5:38.333 |
| 6 | `unit6-ravi-v2/deliver/Unit-06-Ravi-v4.mp4` | 2,346 | 7:21.500 |

```sh
cd ~/workspace/projects/section-zero-blender/watch-all
python3 verify.py --dry-run     # ffprobe checks + chapters; fix any FAIL first
bash assemble.sh                # flock -w 60 on render-slot/blender.lock;
                                # exit 75 = slot busy, rerun later, never loop.
                                # Encodes once (x264 CRF 18 medium, 2 threads,
                                # AAC 256k, chapters, faststart), then verify --full
python3 verify.py --full        # rerun only if assemble's own verify was cut short
```

Pass numbers (report `watch-all/out/verify-full.json`, film
`watch-all/out/Section-Zero-Units-01-06-watch-all.mp4`):
- **Total 15,591 frames = 519.7 s = 8:39.7**, 1280×720, 30 fps continuous.
- Chapters at the five starts above (U1/U2 inside the locked file).
- Loudness **−14.8 ±0.5 LUFS**, true peak **≤ −1 dBTP**.
- Joins sample-exact butt joins, 1,600 stereo samples/frame; **no gap
  or click within ±0.5 s of each join** vs the same source samples.
  Nothing is crossfaded at assembly (1–2 continuous inside FINAL v2;
  2→3 and 4→5 restart crossfades inside the incoming unit's first
  second; 3→4 and 5→6 seamless).
- Watch/listen to every join at normal speed; 4→5 brightness step
  (mean diff 1.49/255, luma −1.33, at the planned music restart) is
  Hadi's to judge in the joined watch — flag, don't re-grade.
- Encode estimate ~10 min + ~3 min check (guess from U3 encode rate,
  not a measurement). One encode at a time; one ffmpeg decode beside it max.

## 3. Final delivery message to Hadi (one clean message + voice note)

Short scannable text; voice note attached on its own line covering
everything important, natural speech, no file names/IDs/hashes aloud.
Contents, in order:
1. **Joined Units 1–6 film** (chapters embedded) — the watch-through.
2. **Per-unit videos:** U3 v5, U4 v4, U5 v5, U6 v4, each with its
   **phone strip** (400 px changed-moments strip; regenerate for the
   final versions — old strips show pre-grid frames).
3. **Speed-test timing table** (package item 37, delivery-checklist §3):
   verdict line — atomic changes seconds-to-~2 min; over-5 rows are
   bundled builds, photo re-exposures, or fault diagnosis. **Add
   tonight's rows before sending** (grid builds, U4 fade range render,
   B040 re-take, flicker fixes) from the coordinator's actual times;
   render time reported separately.
4. **Flags/questions with full context** (unit, timestamp, words spoken,
   screen now, options, recommendation — never shorthand). Real calls
   first, minor flags grouped. From delivery-checklist §4, minus the
   items tonight settled (§5):
   - U3 item 5b heads 1:48–1:52 (accept ~18 px vs thinner full-length
     pair; push-in proved impossible); grey context borders; ticket
     over galleon sails ~0:18; print cards 5% bigger; "both" pulse subtle.
   - U4 cards 20–26% wider (one film-wide style); trireme disc ~0:38;
     houseboat title-safe dip f80 in transit; join 4→5 brightness.
   - U5 end-on average arrow 1:39.4–end (leave vs turn; grid C now marks
     the hub); bend speed 0:54.9–0:56.1; photo-01 ~16% tint; star
     colours near SIZE teal / dark pills; houseboat/cutter heads
     17.5/19.5 px ~0:31–0:38 (accept vs thinner pair, same as 5b).
   - U6 item 17 fallback C 1:00–1:01 (accept vs restage); cream drum
     words ~0:10/0:30 vs bright axis tints; minor f2190 bulbs, f1830
     flare, glow plateau, swing, full-size transport heads.
   - Grid: **confirm-in-film only** (D–G and U4 A/B/C decided §0);
     say plainly A1/A2 read faint edge-on and C was shrunk so its ends
     dissolve inside the frame — his watch is the verdict.
   - Still open, do not bury: package item 38 (which videos he watched)
     unanswered; item 42 (10 s old Unit 7 listen) accepted, not done.
5. Ask for his **lock on each of Units 3, 4, 5, 6** (nothing is locked
   by "all yes" or "build as recommended"; he locks after watching).

## 4. Cut 17 gate (only after his four locks)

Gate — every line true before building:
- [ ] Hadi locked **Units 3, 4, 5 AND 6** rollout versions; times +
      versions recorded. Units 1–2 untouched. U6 clean music, no chimes.
- [ ] Grid renders delivered + reviewed (U4 v4, U5 v5, U6 v4 — see §5
      on stale version names in the checklist).
- [ ] Copy `cut17-prep/inputs-final-TEMPLATE.json` → `inputs-final.json`;
      fill **U4 v4, U5 v5, U6 v4** video/scene/stem/scene_src lines,
      remove every `placeholder`/TBD, re-hash. `--final` refuses TBDs.
- [ ] `cd $P/cut17-prep && python3 rollout/dryrun_inputs.py inputs-final.json`
      = **PASS, no pending** (files exist/hash/size, 1280×720/30 fps,
      frame counts, audio 48 kHz stereo exact unit length, vs plan.json).
- [ ] Probe each final scene (DEPS/retime: frames 1..N, markers on cue
      frames, no outside deps/drivers/handlers, plain baked grid keys).
- [ ] U6 exactly 2,346 frames; music ending untouched (zero margin).

Build (~10 min) with the renderer patch inserted — **`run_cut17.sh`
runs package→sums in one go and has no stop-after-step, so do not use
it for the final**; dry-run it first, then run steps directly
(APPLY.md, exact):
```sh
cd ~/workspace/projects/section-zero-blender/cut17-prep
PY=$HOME/workspace/tools/audioenv/bin/python
OUT=final; EFF=$OUT/inputs-effective.json
$PY cut17_steps.py $EFF $OUT package --final
# patch opening/fast in the PACKAGE (never patch work/cut16 in place)
PKG=$OUT/package; F=$PKG/opening/fast
[ -e "$PKG/opening/fast.bak-pre-fade" ] || cp -a "$F" "$PKG/opening/fast.bak-pre-fade"
cp --remove-destination ../origin-grid/prep-u4/fast-new/raster.cpp \
                        ../origin-grid/prep-u4/fast-new/__init__.py "$F/"
touch "$F/raster.cpp"   # loader rebuilds raster.so on first render
sha256sum "$F/__init__.py" "$F/raster.cpp"
# expect 0c91df41… __init__.py   50e8d82f… raster.cpp
cmp ../origin-grid/prep-u4/fast-new/raster.cpp "$F/raster.cpp" && \
cmp ../origin-grid/prep-u4/fast-new/__init__.py "$F/__init__.py" && echo PATCH-OK
for s in production guides transcript audio master sums verify; do
  $PY cut17_steps.py $EFF $OUT $s --final || break
done
```
- [ ] Before `sums`: check whether `deliver.py inventory` picks up the
      in-package `opening/fast.bak-pre-fade` backup (untested); if it
      does, `mv "$PKG/opening/fast.bak-pre-fade" "$OUT/fast.bak-pre-fade"`
      first, so SHA256SUMS gains no extra files.
- [ ] After `sums`: `grep opening/fast $OUT/package/SHA256SUMS` shows
      the two patched hashes (`0c91df41…`, `50e8d82f…`). Without the
      patch a package rebuild of U4 restores hard grid ends. First
      package render rebuilds `raster.so` (hash `96e81629…` here,
      exports `alphas`); units without a `fade` attribute are unaffected.
- [ ] `~/workspace/tools/audioenv/bin/python assemble_cut17.py inputs-final.json final --qa`
      → `final/report.json`. Scenes re-timed to movies (1..N, markers);
      `production` step enforces it. Stems → Drive Audio (Voice private).

QA (~15 min, each pass/fail/flag with evidence; cut17-prep/CHECKLIST.md):
frames = sum of units, 30 fps, 1,600 samples/frame; picture framemd5 =
per-unit sources, 0 mismatches; locked prefix U1–2 audio max diff 0,
picture prefix_sha256 = Cut 16's; spelling vs approved scenes; sync
±1 frame; legibility/contrast (16 vs 24 px is Hadi's call, not a fail);
safe areas/clipping; flicker/stutter/black frames; loudness/true peak
≤ −1 dBTP, no clicks (shutter attack is not a click); music every 0.5 s
across all 5 joins, none >1 s below −55 dB under voice, one continuous
run per unit volume-only (1 LSB proof), no SFX in any bed; shutter sync
U3/U4 onsets 5.7 fr after flash; curve scans + leftover-key audit; exit
neighbourhood; workshop light/shadows identical, LANGUAGE MODELS sign
wherever the back bench is in view; five-frame previews + watch/listen
every join; `verify.py --film <Cut 17 mp4>` pass, mismatched film fails,
`test_join.py` pass, clean-copy reopen. **Unit 1 per-unit movie with new
sound goes on the upload list.**

Publish (~25 min, only after all QA pass):
- [ ] production.json finalize, master blend, README, AGENTS.md handoff,
      SHA256SUMS.
- [ ] GitHub: branch `ravi/direction-cut-17` from `ravi/direction-cut-16`,
      one commit via token helper, **draft PR into cut-16, read back head
      SHA + files**. Text files only via push-files; blends/FLAC/MP4 to
      Drive with SHA-256 listed in the repo handoff.
- [ ] Drive: create "Direction • Cut 17 • Units 01–06 • Production"
      under root `1qoR2vO1fNHDNJN5RlnioHlBPbixDAeOv` — **create only,
      NO moves, no sharing changes** (each move = an approval card);
      upload new, server-copy unchanged, **read back, SHA-256 match**.
- [ ] Links + voice note to Hadi; update `~/MEMORY.md` +
      `~/memory/topics/section-zero.md`. Unit 7 narration/build only
      after six lock + his go.

## 5. Stale items in the source docs (tonight's decisions)

1. **delivery-checklist §1 gate** ("once Hadi OKs…") and **§4.17/§4.18**
   (Z-ruler and grid as open questions): decided 21:29 (D–G, U4 A/B/C,
   §0). Delivery message confirms in film; it does not re-ask.
2. **delivery-checklist §1 table order** lists B040 re-exposure as step
   4, after U5/U4 renders; its own dependency warning overrides —
   B040 first, packed into both, or pay two photo-window re-renders.
3. **watch-all/versions.json** still points at U3 v4, U4 v3, U5 v2,
   U6 v2. Swap to v5/v4/v5/v4 (§2); frames/chapters unchanged.
4. **cut17-prep/inputs-final-TEMPLATE.json**: U4 lines say v3, U5 TBD
   v4, U6 TBD v3. Actual finals U4 v4 / U5 v5 / U6 v4 (video, scene,
   stem, scene_src), placeholders removed, re-hashed.
5. **cut17-prep/CHECKLIST.md gate** says "U5 v4 and U6 grid renders";
   read U5 v5 / U6 v4 / U4 v4. Its loudness "≈ −14.5 LUFS" vs watch-all
   −14.8 ±0.5 and unit mixes −14.7/−14.8: judge against measured unit
   loudness, do not renormalize to −14.5.
6. **delivery-checklist §1** "re-run soft-edge selftest before renders":
   done, PASS (§0); the live gates are now INNER_SEGS 12 + check_masks
   ≤0.15, which no source doc mentions yet.
7. **U5 A1 fade numbers FAIL** the blanket limits (step 5.34, end 9.0)
   from 8° edge-on foreshortening; 3× crop shows lines dissolving, no
   cut, last pixel 0.0. Recorded as FAIL, accepted under E — review
   must not silently pass it nor re-fail the unit on it; Hadi's phone
   watch decides brightening. A2 end 3.48 marginal, same cause.
8. **U5 C** in every doc is the pre-shrink size (lines cropped at left
   edge ~13/255, ring hidden). Final check: shrunk ~85%, ends dissolve
   inside frame, fan + dashed ruler read at 400 px, end hold and 5→6
   join pixel-unchanged.
9. **APPLY.md backup-in-package** inventory behaviour untested (§4);
   **run_cut17.sh one-go** conflicts with the patch insertion — split
   steps as written there, dry run first.
10. **Timing table** (delivery-checklist §3) ends at U6 v3b; tonight's
    grid/fade/photo rows missing — add actuals before delivery (§3.3).
    Phone strips for final versions likewise don't exist yet.
11. REHEARSAL.md hash table / stand-ins (U5 v3, U6 v2, U4 v3 scene) are
    rehearsal evidence only; nothing in it is a final input.
