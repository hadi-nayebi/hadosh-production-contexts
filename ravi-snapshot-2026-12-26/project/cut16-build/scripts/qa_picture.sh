#!/bin/bash
# framemd5 of film vs each source (video only)
cd ~/workspace/projects/section-zero-blender/cut16-build
M=../work/cut14-movies
ffmpeg -nostdin -v error -threads 2 -i out/Direction-Units-01-06-Cut-16.mp4 -an -f framemd5 work/film.md5
i=0; for f in ../cut14-build/out/Direction-01-FINAL.mp4 out/Unit-02-FINAL-video.mp4 $M/Direction-03-R4.mp4 ../cut14-build/out/Direction-04-Cut-14.mp4 $M/Direction-Unit-05-Cut-10.mp4 $M/Direction-Unit-06-Cut-13.mp4; do i=$((i+1)); ffmpeg -nostdin -v error -threads 2 -i $f -an -f framemd5 work/src$i.md5; done
python3 - <<'P'
L=lambda p:[l.split(',')[-1].strip() for l in open(p) if not l.startswith('#')]
film=L('work/film.md5'); src=sum([L(f'work/src{i}.md5') for i in range(1,7)],[])
bad=[i+1 for i,(a,b) in enumerate(zip(film,src)) if a!=b]
open('logs/qa_picture.txt','w').write(f'film frames {len(film)} source frames {len(src)} mismatches {len(bad)} first {bad[:10]}\n')
print(open('logs/qa_picture.txt').read())
P
