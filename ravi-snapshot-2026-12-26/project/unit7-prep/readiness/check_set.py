import sys, itertools, json, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from axis_colours import dE, style
    from axis_colours2 import REF, MAT, BG_MED, BG_BRIGHT
def check(cs, names=('FLOOR AREA','AGE','MATERIAL')):
    rows=[]
    for n,c in zip(names,cs):
        rows.append((n,c,round(style.contrast(style.PAPER,c),2),round(style.contrast(c,BG_MED),2),round(style.contrast(c,BG_BRIGHT),2),
                     round(min(dE(c,r) for r in REF.values()),1),min(REF,key=lambda k:dE(c,REF[k]))))
    pw={f'{names[i]}/{names[j]}':round(dE(cs[i],cs[j]),1) for i,j in itertools.combinations(range(len(cs)),2)}
    mat={k:round(dE(cs[-1],v),1) for k,v in MAT.items()}
    return rows,pw,mat
if __name__=='__main__':
    for s in sys.argv[1:]:
        r,p,m=check(s.split(','))
        print(s); [print('  ',x) for x in r]; print('  pairwise',p,'\n   material vs inks',m)
