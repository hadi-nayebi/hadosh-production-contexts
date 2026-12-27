"""Replay the Unit 5 opening trim using its R4 stereo masters.

Run 'python3 audio-work/shorten.py' from the extracted project. Requires
Python 3.10+, FFmpeg, ffprobe and NumPy. No new narration or music is needed.
Each 80-frame trim spans exactly 125 AAC access units on the 48 kHz clock.
"""
from pathlib import Path
import json
import struct
import subprocess
import tempfile
import hashlib
import numpy as np

ROOT=Path(__file__).resolve().parent
RATE=48000
BLOCK=1024
CUT=80*1600
BEFORE=3236*1600
AFTER=BEFORE-CUT
SKIP=CUT//BLOCK
assert SKIP==125 and SKIP*BLOCK==CUT
# The end of 'direction' and attack of 'Then' stay outside these handles.
FIRST, LAST=380,407
FADE_A,FADE_B=round(8.15*RATE),round(8.58*RATE)
FF=['ffmpeg','-v','error','-nostdin','-xerror','-threads','1','-filter_threads','1']

def decode(file):
    raw=subprocess.check_output(FF+['-i',str(file),'-ar','48000','-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape((-1,2))

def prepare(decoded):
    # Keep the music on both sides of the pause. A gradual equal-power
    # transition finishes before the first displaced attack.
    left,right=decoded[FADE_A:FADE_B],decoded[FADE_A+CUT:FADE_B+CUT]
    assert max(abs(left).max(),abs(right).max())<.050
    t=np.linspace(0,1,len(left))[:,None]
    w=(np.pi/2)*(t*t*(3.-2*t))
    blend=(np.cos(w)*left+np.sin(w)*right).astype('<f4')
    return np.concatenate((decoded[:FADE_A],blend,decoded[FADE_B+CUT:]))

def encode(mix):
    # Supply encoder context outside the edit and drop it along with AAC priming.
    data=mix[(FIRST-48)*BLOCK:(LAST+48)*BLOCK]
    adts=subprocess.check_output(FF+['-ar','48000','-ac','2','-f','f32le','-i','-',
                    '-c:a','aac','-b:a','256k','-f','adts','-'],input=data.tobytes())
    result=[]
    i=0
    while i<len(adts):
        assert adts[i]==255 and adts[i+1]&0xf1==0xf1
        n=(adts[i+3]&3)*2048+adts[i+4]*8+(adts[i+5]>>5)
        result.append(adts[i+7:i+n])
        i+=n
    assert len(result)==LAST-FIRST+97 and i==len(adts)
    return result[49:-48]

def u32(b,p):
    return struct.unpack_from('>I',b,p)[0]

def write(b,p,n):
    struct.pack_into('>I',b,p,n)

def packets(b):
    p=b.index(b'stsz')+8
    assert u32(b,p)==0
    count=u32(b,p+4)
    sizes=np.frombuffer(b,dtype='>u4',offset=p+8,count=count)
    start=b.index(b'mdat')+4
    ends=np.r_[0,np.cumsum(sizes,dtype=np.int64)]+start
    assert ends[-1]==len(b)
    return [b[a:z] for a,z in zip(ends,ends[1:])]

def splice(source,insert):
    # Preserve the source track and its 1024-sample edit-list offset. The
    # program has one AAC track, version-zero boxes and a 48 kHz movie clock.
    units=packets(source)
    size=len(units)
    assert size==5058 and len(insert)==LAST-FIRST
    units[FIRST+1:LAST+1+SKIP]=insert
    assert len(units)==size-SKIP
    b=bytearray(source[:source.index(b'mdat')+4])
    for box,offset,expected,subtract in [
          (b'mvhd',20,BEFORE,CUT),(b'tkhd',24,BEFORE,CUT),
          (b'elst',12,BEFORE,CUT),(b'mdhd',20,BEFORE+BLOCK,CUT),
          (b'stts',12,size-1,SKIP),(b'sbgp',16,size,SKIP),
          (b'stsz',12,size,SKIP)]:
        pos=b.index(box)+offset
        assert u32(b,pos)==expected,(box,u32(b,pos),expected)
        write(b,pos,expected-subtract)
    chunks=b.index(b'stco')+8
    nchunks=u32(b,chunks)
    assert nchunks>1
    t=b.index(b'stsc')+8
    count=u32(b,t)
    final=t+4+12*(count-1)
    assert u32(b,final)==nchunks and u32(b,final+4)>SKIP
    write(b,final+4,u32(b,final+4)-SKIP)
    # Keep all but the last chunk's packet count. Chunk offsets are recomputed
    # from the revised packet table, which is 500 bytes shorter.
    sizes=np.asarray([len(x) for x in units],dtype='>u4')
    lengths=np.r_[0,np.cumsum(sizes,dtype=np.int64)]
    index=0
    for i in range(nchunks):
        write(b,chunks+4+4*i,len(b)-4*SKIP+int(lengths[index]))
        row=max(j for j in range(count) if u32(b,t+4+12*j)<=i+1)
        index+=u32(b,t+8+12*row)
    assert index==len(units)
    for box in (b'moov',b'trak',b'mdia',b'minf',b'stbl',b'stsz'):
        pos=b.index(box)-4
        write(b,pos,u32(b,pos)-4*SKIP)
    p=b.index(b'stsz')+16
    b[p:p+size*4]=sizes.tobytes()
    write(b,len(b)-8,int(lengths[-1])+8)
    return b+b''.join(units)

def produce(source,target):
    decoded=decode(source)
    mix=prepare(decoded)
    original=source.read_bytes()
    edited=splice(original,encode(mix))
    a,b=packets(original),packets(edited)
    assert a[:FIRST+1]==b[:FIRST+1] and a[LAST+1+SKIP:]==b[LAST+1:]
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)/target.name
        out.write_bytes(edited)
        details=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                    '-of','json',str(out)]))['streams'][0]
        assert int(details['duration_ts'])==AFTER and details['time_base']=='1/48000'
        assert details['channels']==2 and details['start_pts']==0 and int(details['nb_frames'])==len(b)
        pcm=decode(out)
        assert len(pcm)==len(mix) and len(pcm)-AFTER==768
        assert np.array_equal(pcm[:FIRST*BLOCK],mix[:FIRST*BLOCK])
        assert np.array_equal(pcm[(LAST+2)*BLOCK:],mix[(LAST+2)*BLOCK:])
        assert np.max(abs(pcm[FIRST*BLOCK:(LAST+2)*BLOCK]))<.05
    target.write_bytes(edited)
    print(target.name,len(b),'packets,',len(b)-(LAST-FIRST),'unchanged,',
          AFTER,'presented samples per channel, SHA-256',hashlib.sha256(edited).hexdigest(),flush=True)

if __name__=='__main__':
    assert json.loads((ROOT/'direction.json').read_text())['units'][4]['frames']==3156
    for label in 'ABC':
        name='Unit-05'+label+'.m4a'
        produce(ROOT/'R4'/name,ROOT/name)
