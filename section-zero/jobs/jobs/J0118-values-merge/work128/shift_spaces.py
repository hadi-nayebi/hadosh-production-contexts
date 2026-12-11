"""J0128 post-step: tools/time_insert.py does not read fragment `spaces` blocks; their camera tracks are keyed in ABSOLUTE
scene seconds. Apply the same inserts to every numeric key time (and numeric/derived `time` spans) in spaces/*/camera/tracks."""
import json,glob,sys
SC=sys.argv[1]; INS=[(float(a),float(b)) for a,b in (x.split(':') for x in sys.argv[2].split(','))]   # at:delta in order
def mv(t):
    for at,dl in INS:
        if t>=at-1e-9: t+=dl
    return round(t,6)
for f in sorted(glob.glob(SC+'/section-zero/*.json')):
    d=json.loads(open(f).read()); n=0
    for sid,sp in (d.get('spaces') or {}).items():
        for tk,keys in ((sp.get('camera') or {}).get('tracks') or {}).items():
            if isinstance(keys,list):
                for k in keys:
                    if isinstance(k,list) and isinstance(k[0],(int,float)): k[0]=mv(k[0]); n+=1
                    elif isinstance(k,list): print('NON-NUMERIC KEY',f,sid,tk,k[0])
        for pk,pv in (sp.get('points') or {}).items():
            if isinstance(pv,dict): print('POINT WITH TRACKS (check)',f,sid,pk)
    if n: open(f,'w').write(json.dumps(d,ensure_ascii=False,indent=1)+'\n'); print('shifted',n,'space keys in',f.split('/')[-1])
