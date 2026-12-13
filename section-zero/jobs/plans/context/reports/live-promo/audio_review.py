import json,sys,subprocess,os,textwrap
sys.path.insert(0,'cand/system/capture'); import scene_include as s
from PIL import Image,ImageDraw,ImageFont
r=s.load('cand/system/scenes/section-zero-b001-035.final.json')
B=r['beats']
secs=[(74.94,89.42,'B015 new arithmetic line'),(112.85,131.39,'B019 by one property + B020 retime'),(187.36,203.76,'B028-B029 (visual-only change)'),(221.0,231.0,'MUSIC JOIN 225.93 s (bar 64 -> 57)'),(245.35,287.04,'B035 locked + B035.1 new + B036-B039')]
W,H=854,480
F=lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
fh,fc=F(16),F(15)
os.makedirs('/tmp/lpar',exist_ok=True); parts=[]
k=0
for a,b,tag in secs:
    cuts=sorted({a,b}|{x for bt in B for x in (bt['start'],) if a<x<b}|({225.93} if a<225.93<b else set()))
    for t0,t1 in zip(cuts,cuts[1:]):
        if t1-t0<0.05: continue
        bt=[x for x in B if x['start']<=t0+1e-3<x['end']][0]
        im=Image.new('RGB',(W,H),(12,12,14)); d=ImageDraw.Draw(im)
        d.rectangle([0,0,W,30],fill=(40,40,48))
        d.text((8,6),f"LIVE CANDIDATE fe210aad (not live) | {tag} | {bt['id']} | {int(t0//60)}:{t0%60:05.2f}-{int(t1//60)}:{t1%60:05.2f}",font=fh,fill=(255,230,120))
        d.text((W//2-210,H//2-20),"AUDIO REVIEW - visuals not rendered",font=F(22),fill=(120,120,130))
        d.text((W//2-260,H//2+12),"(render pipeline down: cold + warm Chromium both stalled)",font=fc,fill=(100,100,110))
        if abs(t0-225.93)<0.01: d.text((W//2-120,H//2+50),">> MUSIC JOIN NOW <<",font=F(22),fill=(255,120,120))
        lines=textwrap.wrap(bt['written']['narration'],80)
        y=H-24*len(lines)-12
        for L in lines: d.text((20,y),L,font=fc,fill=(255,255,255)); y+=24
        p=f'/tmp/lpar/{k:03d}.png'; im.save(p); o=f'/tmp/lpar/{k:03d}.mp4'; k+=1
        subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate','5','-i',p,'-ss',f'{t0:.3f}','-to',f'{t1:.3f}','-i','cand_mix.wav','-t',f'{t1-t0:.3f}','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-r','5','-c:a','aac','-b:a','128k','-ar','48000','-shortest',o],check=True)
        parts.append(o)
open('/tmp/lpar/list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
out=sys.argv[1]
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/lpar/list.txt','-c:v','libx264','-preset','veryfast','-r','5','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',out],check=True)
print(out, sum(b-a for a,b,_ in secs))
