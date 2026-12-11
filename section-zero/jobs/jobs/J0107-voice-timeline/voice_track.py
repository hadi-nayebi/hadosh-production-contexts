# builds the B046-B109 voice track straight from the scene JSON clips (what the player schedules) and measures silences
import json,subprocess,numpy as np,glob,sys,re
SC='wt/system/scenes/';R=48000
r=json.load(open(SC+'section-zero-b001-035.final.json'))
clips=[];assets={}
for f in glob.glob(SC+'section-zero/*.json'):
  d=json.load(open(f)); assets.update(d.get('assets',{}))
  for k,v in d.get('audio_runs',{}).items():
    if k.startswith('voice-b') and k[6:] >= '046': clips+=v
inc={a['$include'] for a in r['audio'] if isinstance(a,dict) and '$include' in a}
clips=[c for c in clips if c['id'].startswith('voice-b')]
end=r['duration'];t0=296.0
buf=np.zeros(int((end-t0)*R)+R,np.float32)
for c in clips:
  src=SC+assets[c['asset']]['src']
  x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-f','f32le','-ac','1','-ar',str(R),'-'],capture_output=True).stdout,np.float32)
  i=int((c['time'][0]-t0)*R); buf[i:i+len(x)]+=x*c['gain']
buf.tofile('voice_b046_b109.f32')
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','voice_b046_b109.f32','-c:a','pcm_s16le','voice_b046_b109.wav'])
o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i','voice_b046_b109.wav','-af','silencedetect=n=-45dB:d=1.0','-f','null','-'],capture_output=True,text=True).stderr
ds=[float(x) for x in re.findall(r'silence_duration: ([\d.]+)',o)]
st=[float(x)+t0 for x in re.findall(r'silence_start: ([\d.]+)',o)]
print('clips',len(clips),'silences>1.0s',len(ds),'max',max(ds) if ds else 0)
print([(round(s,1),round(d,2)) for s,d in zip(st,ds) if d>1.3])
