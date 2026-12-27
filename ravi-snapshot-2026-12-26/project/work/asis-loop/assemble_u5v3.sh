#!/bin/bash
# Unit 5 as-is (partial or full): draft frames every 3rd on global grid held to 30 fps; length = last rendered frame +2 (partial) or 3380 (full).
# Audio: u5-gen.wav trimmed to the same length. Joined = Units-01-04-asis.mp4 (Unit 4 as-is, 1962 f basis) + Unit 5; joined audio = units-01-04-joined.wav + u5-gen.wav.
set -eu; cd /home/hatch/workspace/projects/section-zero-blender
W=work/u5-asis-3; O=/home/hatch/workspace/your_files/unit5-asis-3; TAG=${1:-partial}; mkdir -p $O; L=$W/frames-$TAG.txt; : > $L
files=($(ls $W/frames)); [ $TAG = full ] || files=("${files[@]:0:${#files[@]}-1}"); last=${files[-1]}; lf=$((10#${last:1:5}))
if [ $TAG = full ]; then N=3380; else N=$((lf+2)); fi
for f in "${files[@]}"; do fr=$((10#${f:1:5})); if [ $f = $last ]; then d=$((N-fr+1)); else d=3; fi
 echo "file '$PWD/$W/frames/$f'" >> $L; echo "duration $(python3 -c "print($d/30)")" >> $L; done
echo "file '$PWD/$W/frames/$last'" >> $L
S=$(python3 -c "print($N/30)")
U5=$O/Unit-05-$TAG-asis.mp4; J=$O/Units-01-05-$TAG-asis.mp4
ffmpeg -v error -y -f concat -safe 0 -i $L -i unit5-build/audio/u5-gen.wav -filter_complex "[0:v]fps=30,trim=end_frame=$N,setpts=PTS-STARTPTS,format=yuv420p[v];[1:a]atrim=end=$S,asetpts=PTS-STARTPTS[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -preset veryfast -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 $U5
ffmpeg -v error -y -i /home/hatch/workspace/your_files/unit4-blur/Units-01-04-blur-asis.mp4 -i $U5 -i unit4-build/audio/units-01-04-joined.wav -i unit5-build/audio/u5-gen.wav -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,format=yuv420p[v];[3:a]atrim=end=$S,asetpts=PTS-STARTPTS[b];[2:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a0];[b]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[b0];[a0][b0]concat=n=2:v=0:a=1[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -preset veryfast -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 $J
echo last_frame=$lf N=$N
for m in $U5 $J; do echo $m $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $m) $(ffprobe -v error -show_entries format=duration -of csv=p=0 $m); done
