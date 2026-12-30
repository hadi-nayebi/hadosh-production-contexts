"""The two readings have a common scene and an untouched score.
A cue starts at its audible onset. Additional pauses are at low-energy word boundaries, in seconds.
"""
from pathlib import Path
import csv,json,hashlib,wave,subprocess as sp
import numpy as np
R=48000
P=Path
startA=[
 ("nearby",138.52,[(2.15,.16)]),("asked",142.83,[(2.25,.37)]),
 ("add",147.98,[(2.59,.3),(5.14,.15)]),("longhouse",155.93,[(1.36,.63),(2.07,.28)]),
 ("withboats",161.52,[(.94,.17),(2.64,.16),(5.25,.28),(6.34,.17),(7.98,.18)])]
startB=[
 ("nearby",138.52,[(2.15,.16)]),("asked",142.83,[(2.25,.37)]),
 ("shift",147.9,[(3.18,.28)]),("link3",156.35,[(1.15,.47)]),
 ("withboats",161.52,[(.94,.17),(2.64,.16),(5.25,.28),(6.34,.17),(7.98,.18)])]
common=[
 ("size2",184.84,[(1.42,.09),(2.79,.35),(4.79,.15)])]
core=[
 ("anchor",204.98,[(1.46,.34),(2.34,.46)]),
 ("scale3",209.47,[]),
 ("four",215.43,[]),
 ("watch",218.65,[(2.37,.21),(3.52,.43)]),
 ("rest",226.12,[])]
end=[
 ("other3",249.26,[(3.3,.19)])]
A=startA+common+[
 ('reverse',192.39,[(2.46,.41)]),
 ('aRate',198.72,[(2.88,.16)])]+core+[
 ('aRecall',229.16,[]),('question',233.57,[(1.4,.27),(2.97,.39)]),
 ('race',238.55,[(1.77,.14),(3.31,.37)]),
 ('load',244.07,[(2.63,.79)])]+end+[
 ('compare2',256.12,[(1.38,.31),(4.2,.32)]),
 ('words',264.34,[]),('final',270.29,[])]
B=startB+common+[
 ('walls',192.52,[(2.72,.46)]),('test',198.38,[(1.33,.56)])]+core[:2]+[('guide',215.32,[]),('avstep',219.03,[(2.,.28),(3.83,.25)])]+core[4:]+[
 ('bRecall',229.36,[(3.35,1.05),(4.78,.58)]),
 ('activity',238.50,[(2.56,.35)]),
 ('freight',243.69,[])]+end+[
 ('bSort',256.61,[(2.56,.58)]),
 ('words',264.34,[]),('bFinal',270.29,[(1.77,.16),(3.12,.28),(4.48,.46)])]
def decode(f,ch=1):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(f),'-ac',str(ch),'-ar','48000','-f','s16le','-']),'<i2').reshape(-1,ch)
def energy(x):
 vec=(x[:len(x)//480*480].reshape(-1,480)**2).mean(axis=1)
 ids=np.flatnonzero(vec>10**(-42/10))
 return 10*np.log10(vec[ids].mean()),int(ids[0]*480),int((ids[-1]+1)*480)
def write(out,stereo):
 with wave.open(str(out),'wb')as h:
  h.setparams((2,2,R,0,'NONE','not compressed'));h.writeframes(stereo.tobytes())
def h(z):return hashlib.sha256(z.tobytes()).hexdigest()
def sample(t):return int(round(t*R))
def clip(path,extra):
 x=decode(path)[:,0].astype('f')/32768.
 for centre,dur in reversed(extra):
  pad=sample(.07);at=sample(centre)
  w=x[at-pad:at+pad].reshape(-1,480)
  a=at-pad+int(np.argmin((w*w).mean(axis=1)))*480+240
  assert np.max(abs(x[a-100:a+100]))<.032,(path,centre)
  x[a-240:a]*=np.linspace(1,0,240);x[a:a+240]*=np.linspace(0,1,240)
  x=np.concatenate([x[:a],np.zeros(sample(dur),dtype='f'),x[a:]])
 v,head,tail=energy(x)
 x*=10**((-16.55-v)/20)
 # Gentle soft knee only on isolated hot peaks, to leave the scored mix headroom.
 loud=np.abs(x)>.64
 x[loud]=np.sign(x[loud])*(.64+.129*np.tanh((abs(x[loud])-.64)/.129))
 left=max(0,head-4200);right=min(len(x),tail+5400)
 x=x[left:right]
 x[:600]*=np.linspace(0,1,600);x[-900:]*=np.linspace(1,0,900)
 return np.rint(x*32768.).astype('<i2'),head-left,tail-head
def make(root=P('r3'),base=P('r2')):
 library=json.loads((root/'readings.json').read_text())
 oldrows=list(csv.DictReader((base/'sound/cues.csv').open()))
 old=decode(base/'sound/media/Narration.flac')[:,0]
 music=decode(base/'sound/media/Bed.flac',2)
 assert len(music)==len(old)==18572800
 baseline=decode(base/'sound/Chapter2.wav',2)
 assert np.array_equal(baseline,old[:,None]+music)
 assert h(music)==library['music']
 areas=[(137.99,171.79),(184.325,277.37)]
 voice=old.copy()
 for a,b in areas:
  i,j=sample(a),sample(b)
  voice[i:j]=0
  voice[i-960:i]=np.rint(voice[i-960:i]*np.linspace(1,0,960))
  voice[j:j+960]=np.rint(voice[j:j+960]*np.linspace(0,1,960))
 for key,plan in [('A',A),('B',B)]:
  v=voice.copy()
  rows=[dict(q,event=q['event'],start_sample=int(q['start_sample']),stop_sample=int(q['stop_sample'])) for q in oldrows if not any(a<int(q['start_sample'])/R<b for a,b in areas)]
  for i,(name,t,gaps) in enumerate(plan):
   path=root/'takes'/(name+'.wav');data=library['lines'][name]
   assert hashlib.sha256(path.read_bytes()).hexdigest()==data['sha256']
   w,lead,dur=clip(path,gaps);first=sample(t)-lead
   assert not v[first:first+len(w)].any(),(name,first/R, len(w)/R)
   v[first:first+len(w)]=w
   rows.append(dict(event='R3/'+name,beat='Discovery',source_id=name,kind='speech',start_sample=sample(t),stop_sample=sample(t)+dur,timing='new',text=data['text']))
  rows.sort(key=lambda x:x['start_sample'])
  cues=[];last=0
  for q in rows:
   a=q['start_sample'];b=q['stop_sample']
   if q['timing']=='new' or (last>sample(160) and last<sample(277.5)):
    print(key,q['source_id'],round(a/R,3),round(b/R,3),round((a-last)/R,3))
   assert a>=last,(q['event'],last)
   last=b
  with (root/f'sound/cues-{key}.csv').open('w')as f:
   writer=csv.DictWriter(f,list(oldrows[0]));writer.writeheader();writer.writerows(rows)
  total=music.astype('i4')+v[:,None]
  assert abs(total).max()<32767
  pcm=total.astype('<i2');write(root/f'sound/Chapter-{key}.wav',pcm)
  assert np.array_equal(pcm.astype('i4')-v[:,None],music)
  print(key,h(pcm),'Music',h(music),float(abs(pcm).max()/32768))
  (root/f'review/sound-{key}.json').write_text(json.dumps(dict(master=h(pcm),voice=h(v),bed=h(music),changed_voice_intervals_seconds=areas,readings=len(plan),sample_frames=len(pcm),sample_rate=48000),indent=2))
if __name__=='__main__':make()
