"""Recover an R8 movie from its R7 picture and a small verified update.

python3 restore.py master path/to/the/ten/R7/archives restored
python3 restore.py solo Direction-Unit-09-R7.mp4 restored
python3 restore.py review Direction-Units-01-09-R7-Review.mp4 restored
"""
from pathlib import Path
from zipfile import ZipFile
from contextlib import ExitStack
from argparse import ArgumentParser, RawTextHelpFormatter
import hashlib, json, tempfile
ROOT=Path(__file__).resolve().parent
CHUNK=1048576

def guard(ok,reason):
    if not ok: raise ValueError(reason)

def readers(src,stack,manifest):
    if src.is_file():
        return [stack.enter_context(src.open('rb'))]
    guard(src.is_dir(),'Supply the R7 movie or directory of R7 master archives.')
    files=[]
    for part in manifest:
        name=part['zip']
        guard(Path(name).name==name,'Invalid archive name')
        archive=stack.enter_context(ZipFile(src/name))
        member=archive.getinfo(part['member'])
        guard(member.file_size==part['bytes'],'Incorrect part length '+name)
        files.append(stack.enter_context(archive.open(member)))
    return files

def apply(kind,source,destination,check_only=False):
    doc=json.loads((ROOT/'R8-Changes.json').read_text())
    rec=doc[kind]
    src=rec['base']
    end=rec['output']
    patch=rec['payload']
    for ref in [src,end,patch]:
        guard(Path(ref['name']).name==ref['name'],'Invalid filename')
    data=(ROOT/patch['name']).read_bytes()
    guard(hashlib.sha256(data).hexdigest()==patch['sha256'],'Update payload changed')
    old=hashlib.sha256();new=hashlib.sha256()
    before=0;after=0;at=0
    destination.mkdir(exist_ok=True,parents=True)
    target=destination/end['name']
    guard(check_only or not target.exists(),'Choose a new output folder')
    with tempfile.TemporaryDirectory(dir=destination) as work:
        path=Path(work)/'movie'
        with ExitStack() as stack:
            files=iter(readers(source,stack,doc['volumes'] if kind=='master' else []))
            f=next(files,None)
            output=None if check_only else stack.enter_context(path.open('xb'))
            def write(b):
                nonlocal after
                if output is not None:output.write(b)
                new.update(b);after+=len(b)
            def transfer(size,keep):
                nonlocal f,before
                guard(size>=0,'Negative byte length')
                while size:
                    guard(f is not None,'Truncated R7 stream')
                    block=f.read(min(size,CHUNK))
                    if not block:
                        f=next(files,None)
                        continue
                    before+=len(block);size-=len(block);old.update(block)
                    if keep:write(block)
            for keep,skip,insert in rec['changes']:
                transfer(keep,True)
                transfer(skip,False)
                guard(0<=insert<=len(data)-at,'Invalid payload boundary')
                write(data[at:at+insert]);at+=insert
            transfer(src['size']-before,True)
            guard(f is not None and not f.read(1) and next(files,None) is None,'Unexpected additional movie bytes')
        guard(before==src['size'] and old.hexdigest()==src['sha256'],'Wrong R7 input')
        guard(at==len(data),'Unconsumed update bytes')
        guard(after==end['size'] and new.hexdigest()==end['sha256'],'R8 rebuild mismatch')
        if not check_only:
            with path.open('rb') as f: guard(hashlib.file_digest(f,'sha256').hexdigest()==end['sha256'],'Disk verification failed')
            guard(not target.exists(),'Output already exists')
            path.rename(target)
    print('Verified',end['name'],after,new.hexdigest(),flush=True)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__,formatter_class=RawTextHelpFormatter)
    p.add_argument('kind',choices=['master','solo','review'])
    p.add_argument('source',type=Path)
    p.add_argument('destination',type=Path)
    p.add_argument('--verify-only',action='store_true',help='Read the original and compute the complete recovered digest without writing another film')
    a=p.parse_args()
    apply(a.kind,a.source,a.destination,a.verify_only)
