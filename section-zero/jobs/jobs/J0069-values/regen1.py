import json,subprocess,os,sys
from pace import pace
L=json.load(open('lines.json'))
for _ in range(3):
  bad=[r for r in L if r['beat']!='B031' and not 4.8<=r.get('pace',0)<=5.4]
  if not bad: break
  for r in bad:
    if r.get('pace'): r['speed']=round(r['speed']*5.1/r['pace'])
    subprocess.run(['/opt/hatch/bin/tts','speak','--speed',str(r['speed']),'--text',r['text'],'--output',os.path.abspath(f"raw/{r['beat']}.mp3")],check=True,capture_output=True)
  json.dump(L,open('lines.json','w'),indent=1)
  subprocess.run('rm -f wav/* && python3 process.py >/dev/null',shell=True,check=True)
  for r in L:
    s,t,d,p=pace('wav/'+r['file'],r['text']); r['pace']=p; r['dur']=d
  json.dump(L,open('lines.json','w'),indent=1)
for r in L: print(r['beat'],r['speed'],r['dur'],r['pace'])
