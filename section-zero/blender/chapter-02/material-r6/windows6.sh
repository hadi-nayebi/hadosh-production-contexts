set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=2
file=$1
shift
out=final6/windows
mkdir -p "$out"
while [[ $# -gt 0 ]]; do
 first=$1
 last=$2
 shift 2
 blender -b -t 1 --factory-startup --disable-autoexec "$file" --python-exit-code 1 -P r3/project.py -- --range "$first" "$last" --film "$out/$first.mp4" --receipt "$out/$first.json" >"$out/$first.log" 2>&1 || { tail -12 "$out/$first.log"; exit 1; }
 tail -5 "$out/$first.log" | head -1
done
