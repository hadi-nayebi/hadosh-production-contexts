#!/bin/bash
set -eu; cd /home/hatch/workspace/projects/section-zero-blender
W=work/u4-asis; O=/home/hatch/workspace/your_files/unit4-asis; mkdir -p $O; L=$W/frames.txt; : > $L
n=$(ls $W/frames | wc -l); [ $n -eq 227 ] || { echo "frames $n of 227"; exit 1; }
for f in $(ls $W/frames); do fr=${f:1:5}; fr=$((10#$fr)); d=3; [ $fr -eq 679 ] && d=2; echo "file '$PWD/$W/frames/$f'" >> $L; echo "duration $(python3 -c "print($d/30)")" >> $L; done
echo "file '$PWD/$W/frames/$(ls $W/frames|tail -1)'" >> $L
ffmpeg -v error -y -f concat -safe 0 -i $L -i unit4-build/audio/u4-gen.wav -filter_complex "[0:v]fps=30,trim=end_frame=680,setpts=PTS-STARTPTS,format=yuv420p[v];[1:a]atrim=end=22.6666667,asetpts=PTS-STARTPTS[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -preset veryfast -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 $O/Unit-04-C1-asis.mp4
ffmpeg -v error -y -i /home/hatch/workspace/your_files/unit3-c6/Units-01-02-03-joined-draft.mp4 -i $O/Unit-04-C1-asis.mp4 -i unit4-build/audio/units-01-03-u4c1-joined.wav -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -crf 20 -preset veryfast -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -shortest $O/Units-01-03-plus-U4C1-asis.mp4
for m in $O/*.mp4; do echo $m $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $m) $(ffprobe -v error -show_entries format=duration -of csv=p=0 $m); done
