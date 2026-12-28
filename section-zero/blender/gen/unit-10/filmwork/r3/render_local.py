"""Resumable per-frame Blender rendering for the Linux workstation.

Use preview_movie.py with --cache and optionally --limit. No network access.
Each cache belongs to one exact scene, dependency set, soundtrack and recipe.
The original 1-based source numbers remain on disk for the full-quality edit.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
from tempfile import TemporaryDirectory
import zlib


def digest(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp,'sha256').hexdigest()


def require(ok,why):
    if not ok:raise ValueError(why)


def inspect_png(path,width,height):
    """Verify the entire PNG, including every chunk CRC and end marker."""
    with path.open('rb') as fp:
        require(fp.read(8)==b'\x89PNG\r\n\x1a\n','Wrong image format')
        first=True
        pixels=False
        while True:
            raw=fp.read(8)
            require(len(raw)==8,'Truncated image')
            size,key=struct.unpack('>I4s',raw)
            require(size<64000000,'Unreasonable chunk')
            chunk=fp.read(size)
            crc=fp.read(4)
            require(len(chunk)==size and len(crc)==4 and
                    zlib.crc32(chunk,zlib.crc32(key))==int.from_bytes(crc,'big'),'Bad image CRC')
            if first:
                require(key==b'IHDR' and len(chunk)==13 and
                        struct.unpack('>IIBB',chunk[:10])==(width,height,8,2),'Wrong picture dimensions or mode')
                first=False
            if key==b'IDAT' and size:pixels=True
            if key==b'IEND':
                require(pixels and size==0 and not fp.read(1),'Incomplete image')
                return


def hardware(scene,bpy,device):
    if device=='CPU':
        scene.cycles.device='CPU'
        return 'CPU'
    require(device in ('OPTIX','CUDA'),'Unsupported accelerator')
    cycles=bpy.context.preferences.addons['cycles'].preferences
    cycles.compute_device_type=device
    cycles.refresh_devices()
    selected=[]
    for d in cycles.devices:
        d.use=d.type==device
        if d.use:selected.append(d.name)
    require(selected,'Requested GPU is unavailable. Select another device with a fresh cache.')
    scene.cycles.device='GPU'
    return device+' '+', '.join(sorted(selected))


def recipe(bpy,audio,fx,dimensions,offset,count,step,samples,device):
    scene=bpy.context.scene
    require(bpy.app.version==(4,3,2),'Use Blender 4.3.2')
    sound,=bpy.data.sounds
    require(sound.packed_file and hashlib.sha256(sound.packed_file.data).hexdigest()==scene['mix_sha256'],
            'Packed soundtrack differs from guide')
    files={}
    for lib in bpy.data.libraries:
        require(not lib.is_missing,'Missing library')
        files['library/'+lib.name]=digest(Path(bpy.path.abspath(lib.filepath)))
    for font in bpy.data.fonts:
        if font.packed_file or not font.filepath or font.filepath=='<builtin>':continue
        files['font/'+font.name]=digest(Path(bpy.path.abspath(font.filepath,library=font.library)))
    return dict(version=1,scene=digest(Path(bpy.data.filepath)),mix=scene['mix_sha256'],
                clock=digest(audio/'clock.json'),speech=digest(audio/'speech.json'),assets=files,
                tool=digest(Path(__file__)),encoder=digest(fx),offset=offset,count=count,
                dimensions=list(dimensions),step=step,samples=samples,
                device=hardware(scene,bpy,device),blender=bpy.app.version_string)


# Survey seconds, one frame number per source sample after voice conform.
# Keep the ordered list separate from narration and the actual output time.
LANDMARKS=(
    (-14,'English handoff'),(-8.2,'Alignment'),(-4.6,'Grid'),(-1.3,'Surface'),
    (10.2,'Rise'),(13.6,'Fleet'),(22.8,'Difference'),(35,'Ride'),
    (49,'Fleet return'),(51,'First crossing'),(64,'House'),(73,'Invention'),
    (90,'Design and story'),(96,'Idea'),(107.6,'Noun examples'),(110,'Noun'),
    (117.3,'Grammar'),(123,'Five steps'),(124,'Common origin'),(137,'Endings'),
    (147,'From the center'),(153.5,'Widen'),(166,'Copies'),(173.8,'Complete sphere'),
)


def landmarks(clock,step):
    mapping=clock['map']
    require(len(mapping)==5701 and clock['fps']==30 and mapping[0]==1
            and all(a<b for a,b in zip(mapping,mapping[1:])), 'Bad survey map')
    last=(clock['totalFrames']-1)//step
    rows=[]
    for t,name in LANDMARKS:
        i=round((t+14)*30)
        source=mapping[i]
        j=min(last,round((source-1)/step))
        frame=1+j*step
        require(abs(frame-source)<=step and (not rows or rows[-1]['frame']<frame),
                'Cannot separate these landmarks at this camera cadence')
        rows.append(dict(beat=name,surveyFrame=i+1,frame=frame,seconds=(frame-1)/30))
    return rows


class FrameStore:
    """The presence of a verified PNG and digest is the commit point."""
    def __init__(self,folder,recipe):
        self.root=folder
        self.images=folder/'pictures'
        self.stamps=folder/'verified'
        self.recipe=recipe
        self.width,self.height=recipe['dimensions']
        self.reused=self.made=0
        self.fd=None

    def __enter__(self):
        require(not self.root.is_symlink(),'Indirect cache folder')
        if not self.root.exists():self.root.mkdir(mode=0o700,parents=True)
        self.fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            fcntl.flock(self.fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            pin=self.root/'recipe.json'
            if not pin.exists():
                require(not any(self.root.iterdir()),'Expected a new or matching cache')
                with pin.open('x') as fp:json.dump(self.recipe,fp,sort_keys=True,indent=2)
            require(not pin.is_symlink() and json.loads(pin.read_text())==self.recipe,
                    'Different scene, audio, dependencies or render settings. Use a fresh cache.')
            for folder in (self.images,self.stamps):
                require(not folder.is_symlink(),'Indirect frame folder')
                folder.mkdir(exist_ok=True)
            for path in self.images.iterdir():
                require(path.is_file() and not path.is_symlink() and path.suffix=='.png'
                        and path.stem.isdigit() and path.name==f'{int(path.stem):05}.png'
                        and self.valid(int(path.stem)),'Unexpected picture in cache')
        except BaseException:
            os.close(self.fd)
            self.fd=None
            raise
        return self

    def __exit__(self,*exc):
        os.close(self.fd)
        self.fd=None

    def valid(self,n):
        k=n-1-self.recipe['offset']
        return 0<=k<self.recipe['count'] and k%self.recipe['step']==0

    def frame(self,n,draw,limit=0):
        require(self.fd is not None and self.valid(n),'Frame outside this render')
        file=self.images/f'{n:05}.png'
        mark=self.stamps/f'{n:05}.sha256'
        require(not file.is_symlink() and not mark.is_symlink(),'Indirect picture or stamp')
        if file.exists():
            require(mark.is_file() and digest(file)==mark.read_text(),'Damaged cached picture '+file.name)
            self.reused+=1
            return file
        if limit and self.made>=limit:return None
        require(shutil.disk_usage(self.root).free>256*1024**2,'Free disk space before continuing')
        with TemporaryDirectory(dir=self.root) as tmp:
            temp=Path(tmp)/'sample.png'
            draw(temp)
            inspect_png(temp,self.width,self.height)
            receipt=Path(tmp)/'sha256'
            receipt.write_text(digest(temp))
            # Interrupted between these two steps leaves no accepted PNG.
            # A retry can replace a receipt only while its picture is absent.
            receipt.replace(mark)
            os.link(temp,file)
        self.made+=1
        return file
