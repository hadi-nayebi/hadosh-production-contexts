exec(open('audit.py').read().split("out=[]")[0])
import math
# screen speed of world origin-ish: track projected speed of a few key points; simpler: angular view speed + eye speed, per 0.25 s
t=A-0.5;prev=None;rows=[]
while t<Dend+0.6:
    C=camat(t)
    if prev:
        ang=math.degrees(math.acos(max(-1,min(1,dot(C[1],prev[1])))))*30
        rows.append((t,ang))
    prev=C;t+=1/30
for i in range(0,len(rows),8):
    seg=rows[i:i+8]; print(f'{seg[0][0]:.2f} B+{seg[0][0]-cue("v-B082b"):+.2f} max {max(s[1] for s in seg):6.1f} deg/s')
