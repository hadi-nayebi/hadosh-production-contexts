#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export MALLOC_ARENA_MAX=2 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
run_blender() {
  blender -t "${THREADS:-2}" --factory-startup -b --disable-autoexec "Chapter-1/out/$1.blend" --python-exit-code 2 -P "$2"
}
for unit in 3 4; do
  case "${1:-}" in
    audit) run_blender "0$unit" audit.py
           run_blender "0$unit-R6" audit.py ;;
    photos) run_blender "0$unit" reprint.py ;;
    samples)
      if [[ "$unit" == 3 ]];then picks='1376 2981'
      else picks='1 741'; fi
      ONLY_POSES="$picks" RENDER_ROOT="$PWD/check" WRITE_NATIVE=no run_blender "0$unit" clean.py ;;
    renders) WRITE_NATIVE=no run_blender "0$unit" clean.py ;;
    scenes) WRITE_NATIVE=yes NATIVE_ONLY=yes run_blender "0$unit" clean.py ;;
    *) echo 'Choose audit, photos, samples, renders or scenes' >&2;exit 2 ;;
  esac
done
