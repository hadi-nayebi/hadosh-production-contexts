import subprocess, sys, os
# usage: grab.py unit mp4 frame1 frame2 ...   (1-based local frames)
u, mp4 = sys.argv[1], sys.argv[2]
frames = [int(x) for x in sys.argv[3:]]
os.makedirs('/tmp/arrinv/fr', exist_ok=True)
sel = '+'.join('eq(n\\,%d)' % (f-1) for f in frames)
tmp = '/tmp/arrinv/fr/%s_tmp_%%03d.png' % u
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, '-vf', "select='%s'" % sel, '-fps_mode', 'passthrough', tmp], check=True)
for i, f in enumerate(sorted(frames)):
    os.replace(tmp % (i+1), '/tmp/arrinv/fr/%s_f%04d.png' % (u, f))
print('ok', u, len(frames))
