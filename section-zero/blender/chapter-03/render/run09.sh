#!/bin/bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
usage() {
  echo 'Usage: bash run09.sh path/to/file.blend {stills|native} frame [frame ...]' >&2
  echo '       bash run09.sh path/to/file.blend film first last output.mp4' >&2
  exit 2
}
[[ $# -ge 3 && -f $1 ]] || usage
scene="$(realpath -- "$1")"
shift
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
case $1 in
  film|proof) [[ $# -eq 4 && ! -e $4 ]] || usage ;;
  stills|sample) ;;
  native)
    shift
    exec blender -b -t 2 --factory-startup --disable-autoexec "$scene" --python-exit-code 2 -P "$root/native09.py" -- "$@" ;;
  *) usage ;;
esac
if [[ ! -s $root/emission09.so || $root/emission09.cc -nt $root/emission09.so ]];then
  bash "$root/compile.sh"
fi
exec blender -b -t 2 --factory-startup --disable-autoexec "$scene" --python-exit-code 2 -P "$root/vector09.py" -- "$@"
