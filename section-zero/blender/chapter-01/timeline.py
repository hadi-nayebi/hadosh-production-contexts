"""Pure clock, resource graph and content-addressed work planner."""
import csv, hashlib, json, math, os, re, tempfile, shutil, subprocess, functools
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))
def digest(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
@functools.lru_cache(maxsize=None)
def executable(program):
    file=shutil.which(program)
    if not file:raise FileNotFoundError(program)
    return digest(file)
@functools.lru_cache(maxsize=None)
def codec():
    return {binary:dict(sha256=executable(binary),version=subprocess.check_output(
        [binary,'-version'],text=True).splitlines()[0]) for binary in ('ffmpeg','ffprobe')}
def key(*args):
    return hashlib.sha256(json.dumps(args,separators=(',',':'),sort_keys=True,allow_nan=False).encode()).hexdigest()
def write(path, obj):
    """Commit only complete metadata. Keep staging on the same volume."""
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as f:
        json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name,path)
def runs(values):
    result=[]
    for f in sorted(set(values)):
        if result and result[-1][1]+1==f:
            result[-1][1]=f
        else:
            result.append([f,f])
    return result
def in_span(n,spans):
    return any(a<=n<=b for a,b in spans)

class Production:
    def __init__(self, root=ROOT):
        self.root=Path(root).resolve()
        self.data=load(self.root/'chapter.json')
        self.fps=self.data['fps']
        self.spf,rem=divmod(self.data['audio_hz'],self.fps)
        if rem or self.data['schema']!=1: raise ValueError('Invalid clock or schema')
        self.units={}
        self.offset={}
        self.length=0
        for u in self.data['units']:
            i=u['number']
            if i in self.units or u['frames']<1: raise ValueError('invalid unit')
            self.units[i]=u
            self.offset[i]=self.length
            self.length+=u['frames']
        self.rules=load(self.root/'inputs/controls.json')
        self.cues=load(self.root/'inputs/cues.json')
        self.assets=load(self.root/'inputs/assets.json')
        self.cache=Path(os.environ.get('CHAPTER_CACHE',self.root/'cache')).resolve()
        self.out=self.root/'out'
        self._hash={}
        self._scopes={}
        self._controls={}
        self._files={}
    def at(self,n):
        if type(n)!=int or not 1<=n<=self.length: raise ValueError('Frame outside chapter')
        for i,u in self.units.items():
            if n<=self.offset[i]+u['frames']: return i,n-self.offset[i]
    def frame(self,raw):
        parts=list(map(int,str(raw).split(':')))
        if len(parts)==1:
            self.at(parts[0])
            return parts[0]
        if len(parts)==2: parts.append(0)
        m,s,f=parts
        if not(0<=f<self.fps and 0<=s<60 and m>=0): raise ValueError('Expected MM:SS:FF')
        n=(60*m+s)*self.fps+f+1
        self.at(n)
        return n
    def window(self,center,seconds=5):
        self.at(center)
        size=min(self.length,seconds*self.fps)
        start=max(1,min(center-size//2,self.length-size+1))
        return start,start+size-1
    def local(self,i,a,b):
        offset=self.offset[i]
        return range(max(1,a-offset),min(self.units[i]['frames'],b-offset)+1)
    def controls(self,i):
        if i in self._controls:return self._controls[i].copy()
        c=load(self.root/self.units[i]['controls'])
        for name,v in c.items():
            if type(v) not in (int,float) or not math.isfinite(v):
                raise ValueError('Expected a finite number for '+name)
        for rid,r in self.rules.items():
            if r['unit']==i:
                val=c[r['key']]
                if not r['min']<=val<=r['max']: raise ValueError(f'{rid} outside supported limits')
        self._controls[i]=c.copy()
        return c
    def lookup(self,query):
        q=query.casefold().strip()
        exact={k:v for k,v in self.rules.items() if k.casefold()==q}
        matches=exact or {k:v for k,v in self.rules.items() if q in (k+' '+v['name']+' '+v['cue']+' '+v['object']).casefold()}
        result=[]
        for rid,r in matches.items():
            u=r['unit']
            a,b=r['check']
            ref=r.get('focus',(a+b)//2)+self.offset[u]
            result.append(dict(id=rid,**r,source=self.units[u]['controls'],value=self.controls(u)[r['key']],
                               joined=[a+self.offset[u],b+self.offset[u]],review=self.window(ref)))
        for match in result:
            unit=match['unit']
            c=self.controls(unit)
            k=match['key']
            trial=match['default'] if c[k]!=match['default'] else match['max']
            match['impact']=self.change(unit,c,{**c,k:trial})
            match['dependencies']=[self.units[unit]['scene']]
            if match['impact']['exposure']:
                match['dependencies'].append(self.units[unit]['exposure']+'.png')
        if not result or any(q==c['cue'].casefold() for c in self.cues):
            for c in self.cues:
                if q in (c['cue']+' '+c.get('label','')).casefold():
                    result.append(dict(**c,joined=c['local']+self.offset[c['unit']]))
        return result
    def hash(self,p):
        if p not in self._hash:self._hash[p]=digest(self.root/p)
        return self._hash[p]
    def inventory(self,unit):
        if unit in self._files:return self._files[unit]
        u=self.units[unit]
        files={}
        for spec in self.assets:
            if unit not in spec['consumers']:continue
            base=ROOT if spec.get('shared') else self.root
            matches=sorted(p for p in base.glob(spec['pattern']) if p.is_file() and not p.name.startswith('.') and p.suffix in ('.blend','.ttf','.otf','.json','.py','.png','.csv','.bin','.npz','.gz'))
            if not matches and not spec.get('optional'):raise FileNotFoundError(spec['pattern'])
            for path in matches:
                rel=path.relative_to(base).as_posix()
                if rel==u['controls'] or path.name.endswith('.selftest.json'):continue
                if not path.resolve().is_relative_to(base): raise ValueError(f'External link {rel}')
                if spec.get('shared'):files['shared/'+rel]=digest(path)
                else:files[rel]=self.hash(rel)
        self._files[unit]=files
        return files
    def signature(self,i):
        if i not in self._scopes:
            u=self.units[i]
            # The encoder is distributed with the kit. It never runs inside
            # Blender. Keep its digest for movie revisions and exclude it from
            # scene, shutter and picture signatures.
            sources={k:v for k,v in self.inventory(i).items() if k not in ('kit/encode.py','shared/kit/encode.py')}
            self._scopes[i]=key(sources,u,self.fps,self.data['dimensions'],self.data['toolchain']['blender'],executable('blender'))
        return self._scopes[i]
    def link(self,i,controls):
        return key(self.signature(i),controls,self.hash(self.data['mix']) if self.data.get('mix') else None,self.offset[i])
    def affected(self,i,frame,layer,controls):
        """Unknown controls conservatively invalidate the consuming unit.
        Rules describe parameter support including interpolation and print consumers.
        """
        active=dict(controls)
        for r in self.rules.values():
            if r['unit']!=i:continue
            spans=r['influence'].get(layer,[])
            if not in_span(frame,spans):
                active.pop(r['key'],None)
        return active
    def exposure_key(self,i,c):
        u=self.units[i]
        if 'shutter' not in u:return None
        return key('exposure',self.signature(i),self.affected(i,u['shutter'],'photo',c))
    def schedule(self,i,c):
        u=self.units[i]
        if u.get('cadence'):
            clock=load(self.root/u['cadence'])
        elif u.get('step'):
            clock=[(f//u['step'])*u['step']+1 for f in range(u['frames'])]
        else:clock=list(range(1,u['frames']+1))
        if len(clock)!=u['frames'] or sorted(clock)!=clock or any(not 1<=p<=f or clock[p-1]!=p for f,p in enumerate(clock,1)):
            raise ValueError('Invalid hold map')
        # Keep both sides of a one-frame interruption on the approved pose.
        for rule in self.rules.values():
            if rule['unit']==i and 'split_at' in rule and c[rule['key']]!=rule['default']:
                t=rule['split_at']
                clock[t-1]=t
        return clock
    def layers(self,i,c):
        u=self.units[i]
        plan={'picture':self.schedule(i,c)}
        if u.get('overlay'):
            from size_r5 import FIRST,LAST,pose
            plan['strip']=[pose(f) if FIRST<=f<=LAST else 0 for f in range(1,u['frames']+1)]
        return plan
    def pose(self,i,c,layer,f):
        u=self.units[i]
        state=self.affected(i,f,layer,c)
        if layer=='picture' and 'print_range' in u and in_span(f,[u['print_range']]):
            state['@photo']=self.exposure_key(i,c)
        token=key(self.signature(i),layer,f,state)
        folder=self.cache/str(i)/layer/token[:2]
        return folder/f'{f:05}-{token}.png'
    def tasks(self,i,c,frames=None):
        layers=self.layers(i,c)
        for name,clock in layers.items():
            selected={clock[f-1] for f in frames} if frames is not None else set(clock)
            for f in sorted(selected-{0}):
                yield name,f,self.pose(i,c,name,f)
    def change(self,i,before,after):
        left=self.layers(i,before)
        right=self.layers(i,after)
        delta={}
        for layer,clock in right.items():
            frames=[]; dirty=set()
            for f,b in enumerate(clock,1):
                a=left[layer][f-1]
                if a!=b or (b and self.pose(i,before,layer,a)!=self.pose(i,after,layer,b)):
                    frames.append(f)
                    if b:dirty.add(b)
            if frames:
                delta[layer]={'poses':runs(dirty),'pose_count':len(dirty),'local':runs(frames),'joined':runs(n+self.offset[i] for n in frames)}
        return dict(unit=i,exposure=self.exposure_key(i,before)!=self.exposure_key(i,after),layers=delta)
    def revision(self):
        return key(self.data,self.rules,self.cues,{i:self.link(i,self.controls(i)) for i in self.units},
                   self.hash(self.data['aac']) if self.data.get('aac') else None,digest(ROOT/'kit/encode.py'))
def valid(path):
    """An output is usable only with a matching complete content receipt."""
    path=Path(path)
    try:
        r=load(str(path)+'.receipt')
        return r["bytes"]>0 and path.name==r['name'] and path.stat().st_size==r['bytes'] and r['sha256']==digest(path)
    except (OSError,KeyError,ValueError,TypeError):
        return False
def seal(path):
    path=Path(path)
    write(str(path)+'.receipt',dict(name=path.name,bytes=path.stat().st_size,sha256=digest(path)))
