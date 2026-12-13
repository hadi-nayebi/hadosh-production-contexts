import os,sys,hashlib
def blob(p):
    d=open(p,'rb').read(); return hashlib.sha1(b'blob %d\0'%len(d)+d).digest()
def tree(d):
    ents=[]
    for n in os.listdir(d):
        p=os.path.join(d,n)
        if n=='__pycache__': continue
        if os.path.isdir(p): ents.append((n+'/',b'40000 '+n.encode()+b'\0'+tree(p)))
        else:
            mode=b'100755' if os.access(p,os.X_OK) and False else b'100644'
            ents.append((n,mode+b' '+n.encode()+b'\0'+blob(p)))
    ents.sort(key=lambda e:e[0])
    body=b''.join(e[1] for e in ents)
    return hashlib.sha1(b'tree %d\0'%len(body)+body).digest()
print(tree(sys.argv[1]).hex())
