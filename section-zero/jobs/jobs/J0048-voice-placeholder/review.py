import json,subprocess,textwrap,os
L={r['beat']:r for r in json.load(open('lines.json'))}
order=['B055','B075a','B079a','B082a','B082b','B082c','B082d','B086a','B086b','B086c','B086d','B086e','B092a','B092b','B094','B094a','B094b','B094c','B094d','B094e','B094f','B094g','B094h','B094i','B094j','B097a','B099','B105']
items=[]
for b in order:
    if b=='B055':
        items.append((b,'A',L[b]['text'],'wav/B055_voice.wav'))
        items.append((b,'B',"This middle arrow is their average. In concept space, it stands for what these boats share. We'll call it boatness, a word you rarely hear.",'alt/B055_B_voice.wav'))
    else: items.append((b,'',L[b]['text'],f'wav/{b}_voice.wav'))
F='/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
segs=[]; cues=[]; t=0.0
for i,(b,ab,txt,wav) in enumerate(items):
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',wav],capture_output=True,text=True).stdout)
    tot=0.4+d
    open(f'seg/{i:02d}.txt','w').write('\n'.join(textwrap.wrap(txt,40)))
    open(f'seg/{i:02d}.id','w').write(f"{b}  ({i+1}/{len(items)})"+(f"   take {ab}" if ab else '') + "   placeholder voice: Ravi")
    vf=(f"drawtext=fontfile={F}:textfile=seg/{i:02d}.id:fontsize=26:fontcolor=0x5a5040:x=40:y=30,"
        f"drawtext=fontfile={F}:textfile=seg/{i:02d}.txt:fontsize=46:line_spacing=14:fontcolor=0x2b2620:x=(w-text_w)/2:y=(h-text_h)/2")
    if ab: vf+=f",drawtext=fontfile={F}:text={ab}:fontsize=90:fontcolor=0xb5651d:x=w-140:y=40"
    subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i',f'color=c=0xe9e3d6:s=1280x720:r=24:d={tot:.3f}',
        '-f','lavfi','-t','0.4','-i','anullsrc=r=48000:cl=mono','-i',wav,
        '-filter_complex','[1][2]concat=n=2:v=0:a=1[a]','-map','0:v','-map','[a]','-vf',vf,
        '-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-c:a','pcm_s24le','-ar','48000','-ac','1','-t',f'{tot:.3f}',f'seg/{i:02d}.mkv'],check=True)
    segs.append(f'seg/{i:02d}.mkv'); cues.append(dict(i=i+1,beat=b,take=ab,start=round(t+0.4,3),end=round(t+tot,3),text=txt)); t+=tot
open('seg/list.txt','w').write(''.join(f"file '{os.path.basename(s)}'\n" for s in segs))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','seg/list.txt','-c','copy','seg/all.mkv'],check=True)
json.dump(cues,open('review/cues.json','w'),indent=1); print(round(t,2),len(items))
