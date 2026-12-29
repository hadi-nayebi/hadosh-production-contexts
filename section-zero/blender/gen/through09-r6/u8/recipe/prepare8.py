"""Prepare native audio and transcript files from the final Unit 8 local mix and cue sheet."""
from pathlib import Path
from hashlib import file_digest
import argparse,json,subprocess,shutil,re
def digest(path):
 with open(path,'rb') as f:return file_digest(f,'sha256').hexdigest()
def valid_audio(path):
 v=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
 assert len(v)==1 and v[0]['codec_name']=='pcm_s24le' and v[0]['channels']==2
 assert int(v[0]['sample_rate'])==48000 and int(v[0]['duration_ts'])==5270400
 return digest(path)
def canonical(text):
 return re.sub('[^a-z0-9]','',(text or '').lower())
def prepare(root,full,dry,cues,link=False):
 audio=root/'filmwork/audio'
 records={}
 for name,source in [('Direction-08-R6.wav',full),('Direction-08-R6-Dry.wav',dry)]:
  records[name]=valid_audio(source)
  target=audio/name
  if not target.exists():
   if link:target.symlink_to(source.resolve())
   else:shutil.copyfile(source,target)
  assert digest(target)==records[name]
 original=json.loads((audio/'timing.json').read_text())
 incoming=json.loads(cues.read_text())
 incoming=incoming if isinstance(incoming,list) else incoming['cues']
 revised={row['id']:row for row in incoming}
 output=[]
 for prior in original['cues']:
  name=prior['id']
  if name=='B079.2':assert name in revised
  source=revised.get(name,prior)
  row={k:source.get(k) for k in ('id','start','end','text')}
  if row['text'] is None:row['type']='score'
  if name=='B079.2':
   assert canonical(row['text'])==canonical('With arrows of equal length, the tips trace a sphere. In higher dimensions, a hypersphere.')
   row['assembly']={k:source[k] for k in ('source_start_sample','source_end_sample','programme_start_sample','rate','trim_db') if k in source}
   row['phrases']=[dict(start=a,end=b,text=c) for a,b,c in ((4.85,6.06,'With arrows of equal length,'),(6.32,7.49,'the tips trace a sphere.'),(8.01,9.01,'In higher dimensions,'),(9.24,row['end'],'a hypersphere.'))]
  else:
   assert canonical(source.get('text'))==canonical(prior['text']),(name,source)
   assert abs(source['start']-prior['start'])<.02 and abs(source['end']-prior['end'])<.02,(name,source)
  for k in ('start','end'):row[k+'_sample']=round(48000*row[k])
  assert 0<=row['start_sample']<row['end_sample']<=5270400 and (not output or output[-1]['end_sample']<=row['start_sample'])
  output.append(row)
 assert len(output)==16 and sum(bool(r['text']) for r in output)==14
 t=dict(unit=8,version='Direction R6',fps=30,duration=109.8,frames=3294,samples=5270400,sample_rate=48000,channels=2,pcm_bits=24,audio_sha256=records,cues=output)
 (audio/'Direction-08-R6.json').write_text(json.dumps(t,ensure_ascii=False,indent=2)+'\n')
 (audio/'Direction-08-R6.md').write_text('# Direction · Unit 8\n\n'+ '\n\n'.join(r['text'] for r in output if r['text'])+'\n')
 print('Prepared',len(output),'cues')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for item in ('root','mix','dialogue','cues'):p.add_argument(item,type=Path)
 p.add_argument('--link',action='store_true',help='Use symbolic links only in a temporary build tree')
 a=p.parse_args()
 prepare(a.root,a.mix,a.dialogue,a.cues,a.link)
