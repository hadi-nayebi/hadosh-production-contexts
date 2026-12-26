#!/usr/bin/env bash
# Cut 17 one-command build for Section Zero / Direction. LOCAL ONLY: never pushes, uploads, shares or moves anything.
# Usage:  run_cut17.sh INPUTS.json OUTDIR [--u6 A|B] [--final] [--no-qa] [--from STEP]
#   --u6 B  (default, recommended, pending Hadi): Unit 6 music = clean seamless continuation of Unit 5's run
#   --u6 A  Unit 6 keeps its Cut 16 sound (5->6 dip and ~2 s music-free ending come back)
#   --u6 applies ONLY when Unit 6 is the Cut 16 unit (has cut16_region). A real Unit 6 (e.g. Ravi v1) always uses its
#           own built mix/bed (music option chosen when that unit was built); --u6 is then ignored and reported as such.
#   --final strict: no placeholders/TBD, README + AGENTS.md must carry the Cut 17 handoff
#   --no-qa skip the per-frame picture framemd5 + loudness pass (dry runs only; refused with --final)
#   --from STEP  resume at a step (assemble package production guides transcript audio master sums verify)
# Stops at the first failure (set -e + every step asserts). Log: OUTDIR/run.log, reports: report.json, steps-report.json
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; PY="$HOME/workspace/tools/audioenv/bin/python"
INPUTS="$(realpath "$1")"; OUT="$(realpath -m "$2")"; shift 2
U6=B; FINAL=""; QA="--qa"; FROM=assemble
while [ $# -gt 0 ]; do case "$1" in
  --u6) U6="$2"; shift 2;; --final) FINAL="--final"; shift;; --no-qa) QA=""; shift;; --from) FROM="$2"; shift 2;;
  *) echo "unknown option $1"; exit 2;; esac; done
[ "$U6" = A ] || [ "$U6" = B ] || { echo "--u6 must be A or B"; exit 2; }
[ -n "$FINAL" ] && [ -z "$QA" ] && { echo "--final needs the full picture QA (no --no-qa)"; exit 2; }
mkdir -p "$OUT"; exec > >(tee -a "$OUT/run.log") 2>&1
echo "=== Cut 17 run $(date '+%F %T %Z')  inputs=$INPUTS  u6=$U6 ${FINAL:-dry-run} ${QA:-no-qa}"
# effective inputs: apply the Unit 6 music option (A = cut16, B = clean continuation; p sample from clean-music plan)
EFF="$OUT/inputs-effective.json"
"$PY" - "$INPUTS" "$EFF" "$U6" <<'EOF'
import json, sys
src, dst, u6 = sys.argv[1:]
cfg = json.load(open(src))
plan = json.load(open('/home/hatch/workspace/projects/section-zero-blender/clean-music/logs/plan.json'))['units']
u6u = next(u for u in cfg['units'] if u['number'] == 6)
if not u6u.get('cut16_region'):
    cfg['u6_music'] = 'own'; cfg.pop('u6_clean_p_sample', None)   # real Unit 6 v1: its own mix/bed, built with the music option
    print('Unit 6 is a real unit: its own mix/bed used, --u6 ignored')
elif u6 == 'B':
    cfg['u6_music'] = 'clean'
    cfg['u6_clean_p_sample'] = plan['5']['p_sample'] + plan['5']['frames'] * 1600   # Unit 5 in-point + Unit 5 samples
    assert cfg['u6_clean_p_sample'] == plan['6']['p_sample'], 'clean-music plan Unit 6 in-point disagrees'
else:
    cfg['u6_music'] = 'cut16'; cfg.pop('u6_clean_p_sample', None)
u5 = next(u for u in cfg['units'] if u['number'] == 5)
if u6 == 'B' and not u5.get('placeholder') and u5['frames'] != plan['5']['frames']:
    sys.exit(f"Unit 5 is {u5['frames']} frames but the clean-music plan says {plan['5']['frames']}: update plan.json and rebuild beds first")
json.dump(cfg, open(dst, 'w'), indent=1); print('u6_music =', cfg['u6_music'], cfg.get('u6_clean_p_sample', ''))
EOF
STEPS=(package production guides transcript audio master sums verify)
cd "$HERE"
if [ "$FROM" = assemble ]; then
  t=$(date +%s); "$PY" assemble_cut17.py "$EFF" "$OUT" $QA > "$OUT/assemble.log"
  echo "assemble: $(( $(date +%s)-t )) s"
else
  i=0; for s in "${STEPS[@]}"; do [ "$s" = "$FROM" ] && break; i=$((i+1)); done
  STEPS=("${STEPS[@]:$i}")
fi
# gate on the assemble report before packaging
"$PY" - "$OUT/report.json" "$U6" "${FINAL:-dry}" <<'EOF'
import json, sys
r = json.load(open(sys.argv[1])); c = r['checks']; u6 = sys.argv[2]; final = sys.argv[3] == '--final'; bad = []
if not c['samples']['ok']: bad.append('sample count')
if c['locked_prefix_audio_max_diff'] != 0: bad.append('locked Units 1-2 audio changed')
if 'film_frames' in c and not c['film_frames']['ok']: bad.append('film frame count')
if 'film_first_video_pts' in c and not c['film_first_video_pts']['ok']: bad.append('picture starts late vs sound')
if 'picture_framemd5' in c and c['picture_framemd5']['mismatches']: bad.append('picture frames differ from sources')
if 'loudness' in c and not (-15.5 <= (c['loudness']['integrated_LUFS'] or 0) <= -13.5 and c['loudness']['true_peak_dBTP'] <= -1): bad.append('loudness')
fails = [j for j in c['join_music'] if j['status'] != 'pass']
if fails:
    msg = 'join music: ' + ', '.join(f"{j['join']} {j['detail']}" for j in fails)
    if final: bad.append(msg)
    else: print('FLAG (dry run, placeholders):', msg)
mode = c.get('u6_music', {}).get('mode', '')
if final and mode.startswith('own'):
    # real Unit 6: its authored fade may land on silence in the last 0.5 s block; anything longer, or a flat tail, fails
    tp = c.get('tail_profile_db', [])
    fading = len(tp) >= 4 and all(b < a for a, b in zip(tp[-4:], tp[-3:]))
    if c['music_free_end_s'] > 0.5: bad.append(f"music-free end {c['music_free_end_s']} s (> 0.5 s fade allowance)")
    elif c['music_free_end_s'] > 0 and not fading: bad.append(f"music-free end {c['music_free_end_s']} s and tail not fading {tp[-4:]}")
elif final and u6 == 'B' and c['music_free_end_s'] > 0: bad.append(f"music-free end {c['music_free_end_s']} s with option B")
print('assemble gate:', 'FAIL ' + '; '.join(bad) if bad else 'pass', '| frames', r['film_frames_total'], '| music-free end', c['music_free_end_s'], 's')
sys.exit(1 if bad else 0)
EOF
for s in "${STEPS[@]}"; do
  t=$(date +%s); "$PY" cut17_steps.py "$EFF" "$OUT" "$s" $FINAL
  echo "$s: $(( $(date +%s)-t )) s"
done
echo "=== Cut 17 run complete $(date '+%F %T %Z'): all steps passed. Package: $OUT/package  Stems: $OUT/stems  (nothing published)"
