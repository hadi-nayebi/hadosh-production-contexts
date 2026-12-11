#!/bin/bash
# J0121 (P067m): rebuild the job tree from pipeline/wt (= live head, refresh_wt.py first) and apply the music merge.
# Idempotent; re-run after any live change (e.g. P051-M2 time inserts) so music.edits follow the final beat clock.
set -e
cd "$(dirname "$0")"; J=$PWD; W=$J/../../../pipeline/wt; G=${1:-0.060}
rm -rf wt; mkdir -p wt/system/scenes
cp -r $W/CHANGELOG.json $W/tools wt/
cp -r $W/system/capture $W/system/compiler wt/system/
for d in $W/system/scenes/*; do n=$(basename $d)
  if [ "$n" = assets ]; then cp -al $d wt/system/scenes/ 2>/dev/null || true; else cp -r $d wt/system/scenes/; fi; done
cp c58ref/tools/music_fill.py wt/tools/
rm -f wt/system/scenes/assets/audio/score/workshop-score.analysis.json
cp c58ref/system/scenes/assets/audio/score/workshop-score.analysis.json wt/system/scenes/assets/audio/score/
python3 - <<'EOF'
p='wt/tools/validate_scene.py'; t=open(p).read()
old="""        if any(c.get('asset') == m.get('asset') for c in s.get('audio', [])): Wn('music asset also placed as a clip in "audio"')\n"""
new=open('c58ref/tools/validate_scene.py').read()
i=new.index("        for k, e in enumerate(E_[1:], 1):"); k="re-run tools/music_fill.py ROOT --write once beats are placed')\n"; j=new.index(k)+len(k)
assert t.count(old)==1, 'validator anchor'; open(p,'w').write(t.replace(old,new[i:j]))
p='wt/system/compiler/v2/audio.js'; t=open(p).read()
o="        const from = Math.max(s.t0, T);\n        const src = c.createBufferSource(); src.buffer = buffers[music.asset];\n"
n="        const from = Math.max(s.t0, T, s.t0 - s.f0);   // a segment whose pre-roll reaches before the file's start\n        const src = c.createBufferSource(); src.buffer = buffers[music.asset];   // (a join INTO bar 1) waits for file time 0\n"
assert t.count(o)==1, 'audio.js anchor'; open(p,'w').write(t.replace(o,n)); print('patched validator + audio.js')
EOF
python3 apply_music.py wt --gain $G | tail -4
