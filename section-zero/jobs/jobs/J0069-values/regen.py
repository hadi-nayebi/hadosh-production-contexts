import json,subprocess,os
from pace import pace
L=json.load(open('lines.json'))
for r in L:
    if 4.8<=r['pace']<=5.4 or r['beat']=='B031': continue
    sp=round(r['speed']*5.1/r['pace']); r['speed']=sp
    subprocess.run(['/opt/hatch/bin/tts','speak','--speed',str(sp),'--text',r['text'],'--output',os.path.abspath(f"raw/{r['beat']}.mp3")],check=True,capture_output=True)
    print(r['beat'],'speed',sp,flush=True)
json.dump(L,open('lines.json','w'),indent=1)
