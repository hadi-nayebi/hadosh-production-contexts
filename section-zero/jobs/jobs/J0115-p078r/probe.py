exec(open('audit.py').read().split("out=[]")[0])
import sys
def show(G,ids=None):
    C=camat(G); print('G',G)
    for n in labs:
        op=samp(n['tracks']['opacity'],G)
        if op<0.05 or (ids and n['id'] not in ids): continue
        x,y,dd=proj(C,pt(n['anchor']['point'],G)); ox,oy=n['anchor']['offset']; w,h=n['box'][2],n['box'][3]
        print(' ',n['id'],'pt',round(x),round(y),'box',round(x+ox-w/2),round(y+oy-h/2),round(x+ox+w/2),round(y+oy+h/2),'op',round(op,2))
    for p in world['prims']:
        if p['kind']!='arrow':continue
        tr=p.get('tracks',{});op=samp(tr['opacity'],G) if 'opacity' in tr else 1;dr=samp(tr['draw'],G) if 'draw' in tr else 1
        if op<0.3 or dr<0.3: continue
        a=proj(C,pt(p['from'],G)); b=proj(C,pt(p['to'],G)); print('  arrow',p['id'],[round(a[0]),round(a[1])],[round(b[0]),round(b[1])],'op',round(op,2),'dr',round(dr,2))
for G in map(float,sys.argv[1:]): show(G)
