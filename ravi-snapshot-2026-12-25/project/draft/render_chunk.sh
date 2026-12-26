#!/bin/bash
# Draft render of ONE chunk (Hadi 15:29 Dec 25, H143; step/percent H147 16:31): the chunk's frames on the GLOBAL
# draft grid ((f-1) % STEP == 0, default STEP 3 = 10 fps) plus an off-grid first frame, at PERCENT (default 40 =
# 512x288), same Cycles look. Defaults are read from draft_core (benchmark DRAFT-BENCH-RES, reviewed Dec 25 17:09).
# Samples (H149 16:46): Cycles samples is a draft parameter too (default 1), manifest-bound.
# Usage: render_chunk.sh UNIT CHUNK BLEND FRAMES [STEP [PERCENT [SAMPLES]]]   e.g. render_chunk.sh u2 c03 unit2-build/Picture-02-GEN.blend 2748
# One Blender at a time: takes render-slot/blender.lock or refuses (exit 3). Provenance (DRAFT-PRESET-2/3): prep
# compares draft/<unit>/<chunk>/manifest.json (blend SHA-256, range, step, percent, every recorded input file) and
# supersedes ALL frames to _superseded/<time>/ on any difference; draft_preset.py records the input set Blender
# loaded (libraries, images, fonts, preset scripts) before drawing; check re-hashes all of it after the render.
# Film gate at DELIVERY, not before Blender (KIT-BUILD-NO-CI-GATE, Hadi's yes 21:19 Dec 25: "Blender never waits on
# code tests"): film_gate.py draft only logs the code-test state and admits; the draft-frames check runs on the drawn
# frames and its PASS/FAIL is recorded beside the draft (film-checks.json); film_gate.py deliver refuses a draft whose
# film checks failed. P and B resolve from this file's own location (real: projects/section-zero-blender, tools/).
set -u
P=$(cd "$(dirname "$0")/.." && pwd -P) || exit 2
B=$(cd "$P/../.." && pwd -P)/tools/blender-4.3.2/blender
[ $# -ge 4 ] && [ $# -le 7 ] || { echo "usage: $0 UNIT CHUNK BLEND FRAMES [STEP [PERCENT [SAMPLES]]]"; exit 2; }
UNIT=$1; CHUNK=$2; BLEND=$3; N=$4; DEF=$(cd "$P/draft" && python3 -c "import draft_core as D; print(D.DEFAULT_STEP, D.DRAFT_OVERRIDES['percent'], D._samples(None))") || exit 2
read -r DSTEP DPCT DSMP <<< "$DEF"
STEP=${5:-$DSTEP}; PCT=${6:-$DPCT}; SMP=${7:-$DSMP}
cd "$P" || exit 2
[ -f "$BLEND" ] || { echo "no blend $BLEND"; exit 2; }
FARGS=$(python3 draft/draft_core.py blender-args "$UNIT" "$CHUNK" --frames "$N" --step "$STEP") || exit 2
[ -n "$FARGS" ] || { echo "chunk frame args unreadable"; exit 2; }
exec 9>"$P/render-slot/blender.lock"
flock -n 9 || { echo "SLOT BUSY"; exit 3; }
python3 "$P/draft/film_gate.py" draft "$UNIT" "$CHUNK" || { echo "DRAFT $UNIT $CHUNK REFUSED: film gate (see draft/film-gate-log.jsonl)"; exit 4; }
python3 draft/draft_core.py prep "$UNIT" "$CHUNK" --frames "$N" --step "$STEP" --percent "$PCT" --samples "$SMP" --blend "$BLEND" || exit 2
echo "DRAFT $UNIT $CHUNK step $STEP percent $PCT samples $SMP frames: $FARGS START $(date '+%F %T %Z')"
# shellcheck disable=SC2086
$B -b "$BLEND" -t 2 --python-exit-code 2 -P draft/draft_preset.py $FARGS -- --unit "$UNIT" --chunk "$CHUNK" --step "$STEP" --percent "$PCT" --samples "$SMP"; rc=$?
echo "DRAFT $UNIT $CHUNK END rc=$rc $(date '+%F %T %Z')"
[ $rc -eq 0 ] || exit $rc
# draft-frames takes no command: film_gate builds the frame check from this chunk manifest (KIT-BUILD-NO-CI-GATE-3)
python3 draft/film_gate.py record "$UNIT" "$CHUNK" draft-frames
