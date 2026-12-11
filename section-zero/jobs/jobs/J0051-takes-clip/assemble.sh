#!/bin/bash
# Join fast-lane chunks into 3 moving excerpts (player frames + the player's own JSON mix), label each, and join them
# into ONE review clip. Excerpt edges sit in natural pauses between sentences (measured from the mix), and the joins
# are a 0.25 s picture dissolve + audio crossfade inside those pauses, so no word is clipped and there is no silence gap.
set -e
J=~/workspace/section-zero/polish/plans/jobs/J0051-takes-clip; cd $J
FONT=/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf; [ -f $FONT ] || FONT=$(fc-match -f '%{file}' 'Noto Sans:bold')
# name | video list | render start | cut start | cut end   (scene seconds; cuts inside measured pauses)
ex() { # $1 name, $2 list file, $3 render-start, $4 cut-start, $5 cut-end, $6 label
  ffmpeg -v error -y -f concat -safe 0 -i $2 -ss $(python3 -c "print($4-$3)") -t $(python3 -c "print($5-$4)") -an -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p v_$1.mp4
  ffmpeg -v error -y -ss $4 -to $5 -i mix_full.wav -c:a pcm_s24le a_$1.wav
  ffmpeg -v error -y -i v_$1.mp4 -i a_$1.wav -filter_complex \
   "[0:v]drawtext=fontfile=$FONT:text='$6':fontsize=17:fontcolor=white:box=1:boxcolor=0x1d2b45@0.85:boxborderw=8:x=(w-tw)/2:y=h*0.30:enable='lt(t,3)'[v]" \
   -map "[v]" -map 1:a -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p -c:a pcm_s24le -shortest ex_$1.mkv
}
{ echo "file '$J/B015_pre.mp4'"; ls chunks/B015_*.mp4 | sort | sed "s|^|file '$J/|;s|$|'|"; echo "file '$J/B015_post.mp4'"; } > list_B015.txt
ls chunks/B027_*.mp4 | sort | sed "s|^|file '$J/|;s|$|'|" > list_B027.txt
ls chunks/B030_*.mp4 | sort | sed "s|^|file '$J/|;s|$|'|" > list_B030.txt
ex B015 list_B015.txt 74.375 74.375 85.75 "1 of 3  -  Beat 15  -  new second sentence"
ex B027 list_B027.txt 164.0 164.0 175.65 "2 of 3  -  Beat 27  -  new line (+1.6 s pause inserted)"
ex B030 list_B030.txt 186.3 187.05 198.5 "3 of 3  -  Beat 30  -  new line"
X=0.25
d1=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ex_B015.mkv)
d2=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ex_B027.mkv)
o1=$(python3 -c "print($d1-$X)"); o2=$(python3 -c "print($d1+$d2-2*$X)")
ffmpeg -v error -y -i ex_B015.mkv -i ex_B027.mkv -i ex_B030.mkv -filter_complex \
 "[0:v][1:v]xfade=transition=fade:duration=$X:offset=$o1[v01];[v01][2:v]xfade=transition=fade:duration=$X:offset=$o2[v];\
  [0:a][1:a]acrossfade=d=$X[a01];[a01][2:a]acrossfade=d=$X[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart \
 SZ_PREVIEW_new-takes_B015-B027-B030_in-motion.mp4
echo assembled
