#!/bin/bash
# After run_u1.sh: full splice (U1+U2) -> verify -> proof stills -> joined Units 1-2 via upto.py on a draft
set -e
cd ~/workspace/projects/section-zero-blender/render-s1-u1
grep -q '^OK' logs/run_u1.out || { echo "render not OK"; cat logs/run_u1.out; exit 3; }
mkdir -p out
nice -n 10 python3 splice.py $PWD/out/Units-01-02-FIX1.mp4 > logs/splice.log 2>&1
nice -n 10 python3 verify.py $PWD/out/Units-01-02-FIX1.mp4 > logs/verify.log 2>&1
python3 - <<'EOF' > logs/proof.log 2>&1
import subprocess
from PIL import Image, ImageDraw
SRC='../units-01-02-final/Units-01-02-FINAL-v2.mp4'; NEW='out/Units-01-02-FIX1.mp4'
def grab(p,i,o): subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-vf',f'select=eq(n\\,{i})','-frames:v','1',o],check=True)
for name,f,crop in (('english-numbers-words',300,(180,260,1010,660)),('words-123',600,(180,320,900,660)),('u2-gold-arrow',1356+1697,None)):
    grab(SRC,f-1,f'proof/{name}-locked.png'); grab(NEW,f-1,f'proof/{name}-fix.png')
    a=Image.open(f'proof/{name}-locked.png'); b=Image.open(f'proof/{name}-fix.png')
    if crop: a=a.crop(crop); b=b.crop(crop)
    w,h=a.size; s=Image.new('RGB',(w*2+10,h+40),'white'); s.paste(a,(0,40)); s.paste(b,(w+10,40))
    d=ImageDraw.Draw(s); d.text((10,10),f'LOCKED frame {f}',fill='black'); d.text((w+20,10),f'FIXED frame {f}',fill='black')
    s.save(f'proof/{name}-side-by-side.png'); print('proof',name)
sc=Image.open('/home/hatch/workspace/user/files/1000040590_6_8nsc.jpg'); sc.thumbnail((900,900)); sc.save('proof/hadi-screenshot-1-ref.jpg')
EOF
cd ../watch-all
cp versions-upto.json /tmp/versions-upto.backup.json
python3 - <<'EOF'
import json
c=json.load(open('versions-upto.json'))
u=c['units'][0]; assert u['last_unit']==2
u['label']='Units 1-2 FIX1 (Dec 24: desk-word fonts/bevel, gold arrow hold)'; u['file']='render-s1-u1/out/Units-01-02-FIX1.mp4'
json.dump(c,open('versions-upto-draft-fix1.json','w'),indent=1)
EOF
cp versions-upto-draft-fix1.json versions-upto.json
rc=0; bash assemble.sh --upto 2 > ../render-s1-u1/logs/upto2.log 2>&1 || rc=$?
cp /tmp/versions-upto.backup.json versions-upto.json
echo "upto rc $rc"; tail -5 ../render-s1-u1/logs/upto2.log
echo POST-DONE
