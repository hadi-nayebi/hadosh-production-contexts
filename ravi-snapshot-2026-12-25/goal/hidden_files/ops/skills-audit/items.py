import re,sys,json,os
def items(path):
    out=[];fm=False;cur=None;sec=''
    lines=open(path,encoding='utf-8').read().split('\n')
    i=0
    if lines and lines[0].strip()=='---':
        j=lines.index('---',1); i=j+1
    for n in range(i,len(lines)):
        l=lines[n]
        if l.startswith('#'): sec=l.strip('# ').strip(); cur=None; continue
        if not l.strip(): cur=None; continue
        if re.match(r'^\s*([-*]|\d+\.)\s',l) and not l.startswith('  '):
            cur={'line':n+1,'sec':sec,'text':l.strip()}; out.append(cur)
        elif cur is not None and (l.startswith('  ') or not re.match(r'^\s*([-*]|\d+\.)\s',l)):
            cur['text']+=' '+l.strip()
        else:
            cur={'line':n+1,'sec':sec,'text':l.strip()}; out.append(cur)
    return out
if __name__=='__main__':
    tot=0
    for f in sorted(os.listdir('pre')):
        it=items('pre/'+f); tot+=len(it); print(f,len(it))
    print('total',tot)
