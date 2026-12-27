import json, re, subprocess, sys
P = '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)
out = {}
# frame count + format
r = run(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
         '-show_entries','stream=width,height,r_frame_rate,nb_read_frames,duration',
         '-of','json', P+'deliver/Unit-05-Ravi-v3.mp4'])
out['video'] = json.loads(r.stdout)['streams'][0]
# audio bit-identity: hash of copied AAC stream, v2 vs v3
for tag in ('v2','v3'):
    r = run(['ffmpeg','-nostdin','-v','error','-i',P+f'deliver/Unit-05-Ravi-{tag}.mp4',
             '-map','0:a','-c','copy','-f','hash','-hash','sha256','-'])
    out[f'audio_hash_{tag}'] = r.stdout.strip()
out['audio_identical'] = out['audio_hash_v2'] == out['audio_hash_v3']
# per-frame diff v2 vs v3 in ONE ffmpeg process (two inputs, blend difference)
r = run(['ffmpeg','-nostdin','-v','info','-i',P+'deliver/Unit-05-Ravi-v2.mp4',
         '-i',P+'deliver/Unit-05-Ravi-v3.mp4',
         '-filter_complex','[0:v][1:v]blend=all_mode=difference,signalstats,metadata=mode=print:key=lavfi.signalstats.YAVG',
         '-f','null','-'])
yavg = [float(x) for x in re.findall(r'lavfi\.signalstats\.YAVG=([0-9.]+)', r.stderr)]
out['diff_frames'] = len(yavg)
def stats(frames):  # 1-indexed inclusive range
    vals = [yavg[f-1] for f in frames]
    return dict(max=round(max(vals),4), mean=round(sum(vals)/len(vals),4))
out['diff_outside_409_539'] = stats(list(range(1,409))+list(range(540,3096)))
out['diff_inside_409_539'] = stats(range(409,540))
out['diff_seams'] = {str(f): round(yavg[f-1],4) for f in (407,408,409,410,538,539,540,541)}
out['diff_argmax_frame'] = yavg.index(max(yavg))+1
json.dump(out, open(P+'v3fix/verify.json','w'), indent=1)
print(json.dumps(out, indent=1))
