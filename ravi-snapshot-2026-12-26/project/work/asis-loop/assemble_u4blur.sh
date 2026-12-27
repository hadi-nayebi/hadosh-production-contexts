#!/bin/bash
# Full Unit 4 as-is: draft frames every 3rd on global grid, held to 30 fps, last frame held to frame 1962 (spec frame_end); u4-gen.wav (1962 f).
set -eu; cd /home/hatch/workspace/projects/section-zero-blender
W=work/u4-asis-3; O=/home/hatch/workspace/your_files/unit4-blur; mkdir -p $O; L=$W/frames.txt; : > $L
N=1962; files=($(ls $W/frames)); last=${files[-1]}
for f in "${files[@]}"; do fr=$((10#${f:1:5})); if [ $f = $last ]; then d=$((N-fr+1)); else d=3; fi
 echo "file '$PWD/$W/frames/$f'" >> $L; echo "duration $(python3 -c "print($d/30)")" >> $L; done
echo "file '$PWD/$W/frames/$last'" >> $L
ffmpeg -v error -y -f concat -safe 0 -i $L -i unit4-build/audio/u4-gen.wav -filter_complex "[0:v]fps=30,trim=end_frame=$N,setpts=PTS-STARTPTS,format=yuv420p[v];[1:a]atrim=end=65.4,asetpts=PTS-STARTPTS[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -preset veryfast -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 $O/Unit-04-blur-asis.mp4
ffmpeg -v error -y -i /home/hatch/workspace/your_files/unit3-c6/Units-01-02-03-joined-draft.mp4 -i $O/Unit-04-blur-asis.mp4 -i unit4-build/audio/units-01-04-joined.wav -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -crf 20 -preset veryfast -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -shortest $O/Units-01-04-blur-asis.mp4
for m in $O/Unit-04-blur-asis.mp4 $O/Units-01-04-blur-asis.mp4; do echo $m $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $m) $(ffprobe -v error -show_entries format=duration -of csv=p=0 $m); done
