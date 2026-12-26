#!/bin/bash
# Grid timing proof clips: render one frame range of a retimed COPY scene, then build a back-to-back
# NOW (delivered) / PROPOSED clip with the delivered narration+music for each half.
# usage: proof_clip.sh <unit 5|6> <scene.blend> <first> <last> <name>
# Exit 75 = render slot busy (do other work, rerun; never wait-loop).
set -euo pipefail
R=/home/hatch/workspace/projects/section-zero-blender; T=$R/origin-grid/timing; W=$T/work; O=$T/proofs
B=/home/hatch/workspace/tools/blender-4.3.2/blender
U=$1; SCENE=$2; A=$3; Z=$4; N=$5
mkdir -p $W $O
if [ $U = 5 ]; then P=$R/unit5-ravi-v2/project; DEL=$R/unit5-ravi-v2/deliver/Unit-05-Ravi-v5b.mp4
else P=$R/unit6-ravi-v2/work/project/unit-06; DEL=$R/unit6-ravi-v2/deliver/Unit-06-Ravi-v4b.mp4; fi
PIC=$W/pic-$N.mp4
if [ ! -s $PIC ]; then
  exec 9>$R/render-slot/blender.lock; flock -w 60 9 || { echo "render slot busy"; exit 75; }
  echo "render $N start $(TZ=America/New_York date +%H:%M:%S)" >> $T/NOTES.md
  cd $P
  SLOTS="$A $Z" CLIP=$PIC.tmp.mp4 OPENBLAS_NUM_THREADS=2 timeout 900 $B --factory-startup -b -t 2 -Y "$SCENE" \
    --python-exit-code 1 -P $P/export.py > $W/render-$N.log 2>&1
  flock -u 9; exec 9>&-
  mv $PIC.tmp.mp4 $PIC
  echo "render $N end $(TZ=America/New_York date +%H:%M:%S)" >> $T/NOTES.md
fi
n=$((Z - A + 1)); ss=$(python3 -c "print(($A-1)/30)"); du=$(python3 -c "print($n/30)")
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
lab() { echo "drawtext=fontfile=$FONT:text='$1':x=24:y=20:fontsize=34:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=12"; }
# NOW = delivered frames A..Z ; PROPOSED = rendered range ; both get the delivered audio for A..Z
nice ffmpeg -v error -y -threads 2 -ss $ss -t $du -i $DEL -i $PIC -ss $ss -t $du -i $DEL -filter_complex \
 "[0:v]setpts=PTS-STARTPTS,$(lab 'NOW (delivered)')[a];[1:v]setpts=PTS-STARTPTS,$(lab 'PROPOSED timing')[b];\
  [0:a]asetpts=PTS-STARTPTS,afade=t=out:st=${FADEOUT:-9999}:d=0.04[x];[2:a]asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.04[y];[a][x][b][y]concat=n=2:v=1:a=1[v][au]" \
 -map "[v]" -map "[au]" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart $O/$N.mp4
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames,width,height -of csv=p=0 $O/$N.mp4
