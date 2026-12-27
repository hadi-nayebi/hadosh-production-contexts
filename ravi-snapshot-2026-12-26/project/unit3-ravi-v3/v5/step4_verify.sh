#!/bin/bash
# Step 4: verify v5 vs v4 (one ffmpeg decode pipeline) + phone crop 2890/2894/2899.
set -e
U=~/workspace/projects/section-zero-blender/unit3-ravi-v3; D=$U/deliver
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames,width,height,r_frame_rate -of csv=p=0 $D/Unit-03-Ravi-v5.mp4
for f in $D/Unit-03-Ravi-v4.mp4 $D/Unit-03-Ravi-v5.mp4; do
  ffmpeg -nostdin -v error -threads 1 -i $f -map 0:a -c copy -f hash -hash sha256 -; done
ffmpeg -nostdin -threads 1 -i $D/Unit-03-Ravi-v5.mp4 -i $D/Unit-03-Ravi-v4.mp4 -filter_complex \
"[0:v][1:v]psnr=stats_file=$U/v5/psnr.txt" -f null - 2>/dev/null
python3 - <<'PY'
import re
rows = [dict((k, float(v)) for k, v in re.findall(r'(\w+):([\d.]+|inf)', l)) for l in open('psnr.txt')]
def mad(r): return 0.0 if r['mse_avg'] == 0 else r['mse_avg'] ** 0.5
out = [r for r in rows if not (2885 <= r['n'] <= 2915)]; inn = [r for r in rows if 2885 <= r['n'] <= 2915]
print('frames', len(rows), 'outside max RMSE %.2f mean %.2f' % (max(map(mad, out)), sum(map(mad, out))/len(out)))
print('inside 2885-2915 RMSE per frame:', [round(mad(r), 1) for r in inn])
PY
ffmpeg -nostdin -v error -y -threads 1 -i $D/Unit-03-Ravi-v5.mp4 -filter_complex \
"[0:v]select='eq(n\,2889)+eq(n\,2893)+eq(n\,2898)',scale=400:225,setpts=N/30/TB,tile=3x1" -frames:v 1 $U/v5/proofs/v5-phone-2890-2894-2899.png
echo "VERIFIED $(date +%T)"
