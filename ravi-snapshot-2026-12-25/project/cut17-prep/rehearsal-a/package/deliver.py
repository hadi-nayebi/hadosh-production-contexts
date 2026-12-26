"""Build local delivery packages or check downloaded copies. No network or publishing."""
import argparse, csv, hashlib, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
from production import load, spans, require, check_rows, relative

ROOT=Path(__file__).resolve().parent
BASE='https://github.com/hadi-nayebi/hadosh-production-contexts'
SPEC=load()
NAME=Path(SPEC['timeline']).stem
ZIP=NAME+'-Viewer-Source.zip'

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def inventory(root):
    return {f.relative_to(root).as_posix() for f in root.rglob('*')
            if f.is_file() and '__pycache__' not in f.parts and '.git' not in f.parts
            and f.suffix not in ('.blend1','.pyc','.so') and f.name!='.DS_Store'
            and f!=root/'SHA256SUMS'}

def checked(root,name):
    p=root/relative(name)
    require(p.is_file() and p.resolve()==p and p.stat().st_size, 'Missing or linked file '+name)
    return p

def checksums(root,files,write=False):
    text=''.join(digest(checked(root,n))+'  '+n+'\n' for n in sorted(files))
    path=root/'SHA256SUMS'
    if write:
        path.write_text(text,encoding='utf-8')
    require(path.read_text(encoding='utf-8')==text,'The inventory has changed in '+root.name)

def archive(root,files,prefix,target):
    tmp=target.with_suffix('.zip.tmp')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for n in sorted(files):
            entry=zipfile.ZipInfo(prefix+n)
            entry.compress_type=zipfile.ZIP_DEFLATED
            entry.external_attr=0o100644<<16
            z.writestr(entry,checked(root,n).read_bytes(),compresslevel=3)
    tmp.replace(target)

def compare_archive(root,files,prefix,target,extract=None):
    with zipfile.ZipFile(target) as z:
        require(sorted(z.namelist())==sorted(prefix+n for n in files),'Wrong ZIP inventory '+target.name)
        for n in sorted(files):
            data=z.read(prefix+n)
            require(hashlib.sha256(data).hexdigest()==digest(checked(root,n)),'Stale ZIP member '+n)
            if extract:
                path=extract/n
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(data)

def git_tree(files):
    def obj(kind,data):
        return hashlib.sha1(kind+b' '+str(len(data)).encode()+b'\0'+data).digest()
    def subtree(items):
        entries={}
        groups={}
        for name,path in items:
            first,_,tail=name.partition('/')
            if tail:
                groups.setdefault(first,[]).append((tail,path))
            else:
                entries[first]=b'100644 '+first.encode()+b'\0'+obj(b'blob',path.read_bytes())
        for name,items in groups.items():
            entries[name+'/']=b'40000 '+name.encode()+b'\0'+subtree(items)
        return obj(b'tree',b''.join(entries[k] for k in sorted(entries)))
    return subtree([(name,ROOT/name) for name in files]).hex()

def cue_rows(root):
    with (root/'Guide/Cues.csv').open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def chapters(rows):
    firsts={start:u['chapter'] for u,start,end in spans(SPEC)}
    extras=SPEC.get('extra_chapters',{})
    require(set(extras)<={r['Marker'] for r in rows},'Unknown chapter cue')
    for row in rows:
        if row['Marker'] in extras:
            firsts[int(row['Master first'])]=extras[row['Marker']]
    lines=[]
    for start,title in sorted(firsts.items()):
        minutes,seconds=divmod(round((start-1)/SPEC['fps']),60)
        lines.append(f'{minutes:02}:{seconds:02} {title}')
    return '\n'.join(lines)

def description(rows,rev):
    return (SPEC['description']+'\n\nOpen the editable project for this film\n'
            +BASE+'/tree/'+rev+'\n\nDownload the Blender source, assets, transcript, stereo mix and render tools\n'
            +BASE+'/archive/'+rev+'.zip\n\nExtract the whole folder and open '+SPEC['timeline']
            +' in Blender 4.3.2. To see how a single moment was made, find a phrase in Guide/Transcript.md and look up its frame in Guide/Cues.csv.\n\n'
            +chapters(rows)+'\n\nSection Zero · Direction · Hadosh Academy\n')

def run(where,*args):
    subprocess.run([sys.executable,'-B',*args],check=True,cwd=where,
                   env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1'})

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--owner',type=Path,required=True)
    phase=parser.add_mutually_exclusive_group(required=True)
    phase.add_argument('--sync',action='store_true',help='Mirror the unit registry and reader before building')
    phase.add_argument('--prepare',action='store_true',help='Regenerate the working copies and check both before uploading')
    phase.add_argument('--seal',action='store_true',help='Generate the description and check the pinned snapshot')
    phase.add_argument('--check',action='store_true',help='Test both packages without updating them')
    parser.add_argument('--revision',help='Full Git commit ID')
    parser.add_argument('--tree',help='Root tree ID of the public project')
    parser.add_argument('--include',action='append',default=[],help='Additional reviewed viewer file for --prepare')
    a=parser.parse_args()
    owner=a.owner.resolve(strict=True)
    require((owner/'Source').is_dir() and (owner/'Tools/verify_delivery.py').is_file(),'Extract Source.zip first')
    require(not ROOT.is_relative_to(owner) and not owner.is_relative_to(ROOT),'Keep both workspaces separate')
    if a.sync:
        for f in ('production.json','production.py'):
            shutil.copyfile(ROOT/f,owner/'Source'/f)
        print("Synchronized",len(SPEC['units']),"units",SPEC['frames'],"frames")
        return
    files=inventory(ROOT)
    rows=cue_rows(ROOT)
    private=cue_rows(owner)
    check_rows(SPEC,rows)
    check_rows(SPEC,private,private=True)
    for x,y in zip(rows,private,strict=True):
        require(all(x[k]==y[k] for k in x if k!='Picture'),'Viewer cue differs from owner copy '+x['Marker'])
    for key in ('Words.csv',NAME+'.srt'):
        require(digest(ROOT/'Guide'/key)==digest(owner/'Guide'/key),'Guide mismatch '+key)
    film=owner/'Movies'/SPEC['movie']
    require(digest(film)==SPEC['film_sha256'],'Wrong movie for the current production manifest')
    if a.prepare:
        allowed={line.split('  ',1)[1] for line in (ROOT/'SHA256SUMS').read_text().splitlines()}
        unknown=files-allowed-set(a.include)
        require(not unknown,'Review new public files before including '+str(sorted(unknown)))
        for f in ('production.json','production.py'):
            shutil.copyfile(ROOT/f,owner/'Source'/f)
        checksums(ROOT,files,True)
    for f in ('production.json','production.py'):
        require(digest(ROOT/f)==digest(owner/'Source'/f),'Private copy out of date '+f)
    checksums(ROOT,files)
    files.add('SHA256SUMS')
    tree=git_tree(files)
    print('Viewer tree',tree,len(files),'files',flush=True)
    if not a.prepare:
        require(tree==a.tree and re.fullmatch('[0-9a-f]{40}',a.revision or ''),'Missing or wrong source revision or tree')
        desc=description(rows,a.revision)
        guide=owner/'Guide/Video-description.txt'
        start=owner/'START-HERE.md'
        if a.seal:
            checksums(owner,inventory(owner))
            guide.write_text(desc)
            start.write_text(re.sub(re.escape(BASE+'/tree/')+'[0-9a-f]{40}',BASE+'/tree/'+a.revision,start.read_text()))
        require(guide.read_text()==desc and BASE+'/tree/'+a.revision in start.read_text(),'Stale viewer links or chapters')
    source=inventory(owner/'Source')
    if a.prepare:
        archive(ROOT,files,NAME+'/',owner/ZIP)
        archive(owner/'Source',source,'Source/',owner/'Source.zip')
    compare_archive(owner/'Source',source,'Source/',owner/'Source.zip')
    with tempfile.TemporaryDirectory() as tmp:
        clean=Path(tmp)/NAME
        compare_archive(ROOT,files,NAME+'/',owner/ZIP,clean)
        if a.prepare or a.seal:
            checksums(owner,inventory(owner),True)
        checksums(owner,inventory(owner))
        run(clean,'verify.py','--film',film)
        if a.prepare or a.check:
            run(clean,'test_join.py')
            run(clean,'test_extension.py')
            if len(SPEC['units'])>1:
                boundary=SPEC['frames']-SPEC['units'][-1]['frames']
                run(clean,'render.py','all',Path(tmp)/'boundary.mp4','--sound',
                    '--start',str(max(1,boundary-1)),'--end',str(min(SPEC['frames'],boundary+3)))
            run(owner,'Tools/verify_delivery.py','--self-test')
        else:
            run(owner,'Tools/verify_delivery.py','--quick','--self-test')
    print('Passed',SPEC['edition'],tree,'movie',digest(film),'ZIP',digest(owner/ZIP))

if __name__=='__main__':
    main()
