# Unit 3 delivery assembly — dry run (U3-ASSEMBLY-DRYRUN, Dec 25 2026)

Dry-run of every command that turns Unit 3 GEN into what Hadi watches, exercised on existing
footage where Unit 3 footage does not exist yet. No rendering, no Blender run, no `kit/` edits.
Heavy runs under `render-slot/cpulock --job <JOB_ID> -- nice -n 15 <cmd>` (SYS-CPULOCK-MIGRATE-CALLERS).

Draft standard throughout (H145/H147/H149, benchmark DRAFT-BENCH-RES reviewed right way 17:09):
every 3rd frame on the global grid 1,4,7,… (10 images/s, each held to 30 fps), 512×288 (40%),
Cycles samples 1, same kit look. Draft frames are never reused in the final.

## What was actually exercised

| Step | Dry-run evidence | Result |
|---|---|---|
| Chunk table + grid | Derived `u3/chunks.json` from `draft/CHUNKS.json` U3 in a scratch root; `draft_core.py range`/`blender-args` for c01–c06 | All 6 validate; grid args below |
| Chunk assembly refusal | `assemble_draft.py chunk` c01 with no frames/manifest | `REFUSED … manifest missing` (fail-closed, by name) |
| Joined assembly | `assemble_draft.py joined` on Unit 1 GEN + Unit 2 GEN preview, audio copied from the delivered joined Units 1–2 preview | `DRAFT OK`, 4,104 frames, 136.8 s video = 136.8 s audio, 512×288, BT.709 tagged, 31.2 s wall. Report: `assembly-dryrun-work/Units-01-02-draftsize-dryrun.mp4.report.json` |
| Joined without audio | `assemble_draft.py joined` with no `--audio` | `REFUSED … joined audio is copied, never re-mixed` |
| Per-chunk still choice | `chunk_stills.py --unit 2 --dump unit2-build/dump/gen --blend unit2-build/Picture-02-GEN.blend` (prints only, renders nothing) | U2-C1 f402, U2-C2 f1015, U2-C3 f1852, U2-C4 f2227, camera still each; printed command is 100% kit preset under `flock -n render-slot/blender.lock`, no overwrite |

Not exercised (cannot be, yet): chunk/unit assembly on real draft frames (no Unit 3 GEN blend,
frames, manifest or unit wav exists); the still render itself (Blender, Ravi admits the slot).

## Chunk map (draft/CHUNKS.json, v6 frames — re-snap on the GEN dump before first draft)

Unit 3 = 4,084 frames, 136.13 s. Beat groups stay; boundaries re-snap by the same rule on the
GEN evaluated dump (CHUNKS.md), so frame numbers below are the v6 basis, not yet final.

| Chunk | Folder/id | Frames | Length | Beats | Draft frames rendered (step 3) | Blender frame args |
|---|---|---|---|---|---|---|
| U3-C1 | `draft/u3/c01` | 1–842 | 28.07 s | B021–B024 | 281 | `-s 1 -e 842 -j 3 -a` |
| U3-C2 | `draft/u3/c02` | 843–1300 | 15.27 s | B025–B026 | 154 | `-f 843 -s 844 -e 1300 -j 3 -a` |
| U3-C3 | `draft/u3/c03` | 1301–2188 | 29.60 s | B027–B029 | 297 | `-f 1301 -s 1303 -e 2188 -j 3 -a` |
| U3-C4 | `draft/u3/c04` | 2189–2948 | 25.33 s | B030–B032 | 254 | `-f 2189 -s 2191 -e 2948 -j 3 -a` |
| U3-C5 | `draft/u3/c05` | 2949–3470 | 17.40 s | B033–B034 | 175 | `-f 2949 -s 2950 -e 3470 -j 3 -a` |
| U3-C6 | `draft/u3/c06` | 3471–4084 | 20.47 s | B035, B035.1, B036 | 206 | `-f 3471 -s 3472 -e 4084 -j 3 -a` |

Total draft frames 1,367;
at the measured 0.74 s/frame ≈ 17 min render for the whole unit (estimate, excludes scene
update per frame and assembly/encode), ≈2–4 min per chunk. Off-grid chunk starts
(843/1301/2189/2949/3471) render their own first frame, so no output frame holds another
chunk's picture.

## Commands, in order (run from `~/workspace/projects/section-zero-blender`)

Placeholders that swap in when Unit 3 GEN lands are marked `<…>`; everything else is exact
and was checked against the tools' `--help`/source today.

### 0. Prerequisite — chunk table in draft-tool schema (BLOCKER, does not exist yet)

`draft_core.load_table` reads `draft/u3/chunks.json` (`{unit:"u3", frames:4084, chunks:[{id:"c01",
start, end, beats}]}`); `draft/CHUNKS.json` is the chunk-map schema (`U3-C1`, `frame_start`) and
is **not** readable by `render_chunk.sh`/`assemble_draft.py`. The derivation is mechanical
(scratch copy proven today in `assembly-dryrun-work/draft/u3/chunks.json`), but it must be
written to `draft/u3/chunks.json` **after** the GEN-dump re-snap, from the re-snapped numbers —
never from the v6 numbers above if they move. Ids `c01…c06` match the folders `chunk_stills.py`
already prints (`draft/u3/c01/still_####.png`).

### 1. Per chunk, as each chunk passes its checks (deliver subsection by subsection, H148)

```bash
# a. Draft-render the chunk (Blender; Ravi admits the slot — flock -n refuses if busy, exit 3).
#    Defaults step 3 / percent 40 / samples 1 are read from draft_core; pass them explicitly
#    so the manifest and the register agree at a glance.
bash draft/render_chunk.sh u3 c01 <unit3-GEN.blend> 4084 3 40 1
#    -> draft/u3/c01/f_####.png (global frame numbers, 512x288) + manifest.json binding
#       blend SHA, range, step/percent/samples and every input file; a changed input
#       supersedes the whole chunk to _superseded/<time>/ with WHY.txt (recoverable).

# b. Assemble the chunk draft (plain Python + ffmpeg, no Blender).
render-slot/cpulock --job DAILY-U3-C1 -- nice -n 15 python3 draft/assemble_draft.py chunk \
  --unit u3 --chunk c01 --frames 4084 \
  --wav <unit3-GEN-unit.wav> --blend <unit3-GEN.blend> \
  --step 3 --percent 40 --samples 1 \
  --out ~/workspace/your_files/unit3-draft/Unit-03-C1-draft.mp4
#    -> 842 output frames at 30 fps (each draft image held), audio = exact slice
#       0.000–28.067 s of the unit wav (sample-exact atrim), BT.709; report JSON beside it.
#    --wav must be exactly 4,084 frames long (6,534,400 samples at 48 kHz) or it refuses.

# c. Full-size still for line weight / label legibility (judged on this, never the draft).
python3 draft/chunk_stills.py --unit 3 --dump <unit3-GEN-evaldump-prefix> \
  --blend <unit3-GEN.blend> --chunk U3-C1
#    prints the chosen frame (most settled labels/lines, camera still; refuses empty
#    evidence / unknown or non-finite camera by name) and the exact render command:
#    flock -n render-slot/blender.lock …/blender -b <blend> -t 2 --python-exit-code 2
#      --python-expr '<kit render_preset.apply + assert>' -o draft/u3/c01/still_#### -F PNG -f <frame>
#    Ravi admits that command in the slot; output draft/u3/c01/still_####.png at 1280x720,
#    kit final preset (samples 3), no overwrite.
```

Repeat a–c for `c02…c06` / `U3-C2…U3-C6`. A fix to one chunk re-runs only that chunk
(changed inputs supersede its frames; assembly refuses a manifest that does not match).

### 2. Whole-unit draft (once all six chunks exist)

```bash
render-slot/cpulock --job DAILY-U3-C1 -- nice -n 15 python3 draft/assemble_draft.py unit \
  --unit u3 --frames 4084 \
  --wav <unit3-GEN-unit.wav> --blend <unit3-GEN.blend> \
  --step 3 --percent 40 --samples 1 \
  --out ~/workspace/your_files/unit3-draft/Unit-03-draft.mp4
#    ONE image sequence (all chunks in table order) + the WHOLE unit audio in one encode:
#    never concatenated chunk audio (AAC priming clicks at joins; music stays one
#    continuous run). 4,084 frames, 136.13 s. Mixed blends must be named per chunk
#    with --chunk-blend cNN=PATH or assembly refuses.
```

### 3. Joined Units 1–3 draft (Hadi sees the film so far, every delivery)

```bash
render-slot/cpulock --job DAILY-U3-C1 -- nice -n 15 python3 draft/assemble_draft.py joined \
  --parts unit1-final/out/Unit-01-GEN.mp4 \
          ~/workspace/your_files/unit2-gen/Unit-02-GEN-preview.mp4 \
          ~/workspace/your_files/unit3-draft/Unit-03-draft.mp4 \
  --audio <units-01-03-joined.wav> \
  --percent 40 \
  --out ~/workspace/your_files/unit3-draft/Units-01-03-draft.mp4
#    Each part's video scaled once to 512x288, joined by stream copy after identical-params
#    proof (kit/encode.join copy_only); audio copied/encoded once from --audio, never
#    re-mixed. Total 1,356 + 2,748 + 4,084 = 8,188 frames, 272.93 s.
#    Dry-run today with the first two parts + delivered joined audio: DRAFT OK (above).
```

**Joined-audio gap (needs one small job before step 3 can run for real):** `--audio` must be
exactly the joined length (8,188 × 1,600 = 13,100,800 samples) and is copied, never re-mixed —
but no Units 1–3 joined audio exists. It must be built once, as PCM, from the **published
joined Units 1–2 audio** (4,104 frames; the continuous 1→2 music join + tail fade Hadi locked —
not the standalone unit mixes, whose music restarts differ, and not `unit1-final/work/u12-mix.wav`,
which is 4,138 frames) decoded sample-exact, with the Unit 3 GEN unit wav (4,084 frames)
appended at the sample boundary. That keeps each unit's music one continuous untouched run
(Unit 3's clean bed `clean-music/units/u3-clean-bed.wav` already bakes in the 2→3 restart,
score_offset 0) and the join seamless; verify no click and no loudness step at 136.8 s
(`kit/audio.clicks`, `kit/qa.join_music`) before first use. Concatenating the three standalone
unit wavs instead would silently change the locked 1→2 join — do not.

## What swaps in when Unit 3 GEN lands

| Placeholder | Becomes | Source |
|---|---|---|
| chunk frame numbers | re-snapped boundaries on the GEN evaluated dump (beat groups unchanged) | CHUNKS.md rule; then write `draft/u3/chunks.json` (step 0) |
| `<unit3-GEN.blend>` | the GEN shot blend (path TBD by the build job; Unit 2 analogue `unit2-build/Picture-02-GEN.blend`) | GEN build |
| `<unit3-GEN-unit.wav>` | `kit/audio.build_unit_audio` output: voice takes B021–B036+B035.1 + clean bed + separate shutter, exactly 6,534,400 samples | spec `sound.json` (score/shutter pinned; takes/gain/end_fade from v6 dump) |
| `<unit3-GEN-evaldump-prefix>` | GEN evaluated dump prefix (Unit 2 analogue `unit2-build/dump/gen`) | GEN proof dump |
| `<units-01-03-joined.wav>` | built once per the joined-audio gap above | published U1–2 joined audio + U3 unit wav |

Nothing else changes: commands, chunk ids/folders, draft settings, output names and the
refusal behaviour are as dry-run today.

## Flags for Ravi

1. `draft/u3/chunks.json` does not exist — step 0 is a real prerequisite job after the re-snap,
   not paperwork; without it `render_chunk.sh`/`assemble_draft.py` refuse every chunk.
2. Joined audio for Units 1–3 needs the one-time PCM build above; `assemble_draft.py joined`
   deliberately cannot create it (copied, never re-mixed).
3. Chunk C3's boundary was flagged in CHUNKS.md (no fully still frame in the silent gap);
   the re-snap decides it — assembly is indifferent, the cut frame just moves.
4. Draft limits to say with each delivery: 1.5 px line ≈0.60 px and 16 px label ≈6.4 px at
   512×288 (judge on the full-size still); motion faster than ~54 px/frame at full size can
   strobe at 10 images/s.
