#!/usr/bin/env python3
"""Append Unit 9 to the Units 1–8 review audio without re-encoding the protected prefix.

Python 3.11+, NumPy, FFmpeg and ffprobe. Use the default 360-frame bridge
from filmwork/audio/bridge09.py. No upstream source package is modified.

    python3 cumulative_audio.py prior.mp4 bridge.wav complete.m4a
    ffmpeg -n -i combined-picture.mp4 -i complete.m4a -map 0:v:0 -map 1:a:0 \
        -c copy -movie_timescale 48000 -avoid_negative_ts disabled -movflags +faststart complete.mp4
    python3 cumulative_audio.py prior.mp4 bridge.wav complete.mp4 --verify

The video input to the mux must start at zero, the full joined frame count at 30 fps.
Use no second audio delay, no seek, and no truncation at the last packet.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import argparse, hashlib, json, subprocess as sp, tempfile, wave, shutil
from pathlib import Path

SR=48000
SPF=1600
SRC=22106*SPF
PRE=360*SPF
def total_samples():
    from assemble09 import frames09
    return SRC+frames09()*SPF

PACK=1024
FADE=32640
# Retain the complete AAC access unit straddling the first fade sample.
# Only 256 samples of that fade are included. No earlier packet is rewritten.
CUT=((SRC-FADE+PACK-1)//PACK)*PACK
BRIDGE_START=PRE-(SRC-CUT)
PREROLL=4
FF=['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads','1','-filter_threads','1']
FP=['ffprobe','-v','error','-select_streams','a:0']

def need(ok,why):
    if not ok:raise ValueError(why)

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def check_clock(path,length):
    stream=json.loads(sp.check_output([*FP,'-show_streams','-of','json',path]))['streams'][0]
    expected={'codec_name':'aac','profile':'LC','time_base':'1/48000','channels':2,
              'sample_rate':'48000','start_pts':0,'duration_ts':length}
    for key,wanted in expected.items():
        need(stream.get(key)==wanted,f'{path.name} {key} must be {wanted}')

def skip_packet(f):
    head=f.read(7)
    need(len(head)==7 and head[0]==255 and (head[1]&0xf1)==0xf1,'Malformed ADTS header')
    size=(int.from_bytes(head[3:6],'big')>>5)&8191
    need(size>=7 and len(f.read(size-7))==size-7,'Truncated ADTS frame')

def build(prior,bridge,out):
    need(out.suffix.lower()=='.m4a' and not out.exists(),'Supply a new .m4a output')
    with tempfile.TemporaryDirectory(dir=out.parent) as scratch:
        tmp=Path(scratch)
        raw=tmp/'joined.aac'
        tail=tmp/'tail.aac'
        # Include the existing negative-PTS encoder primer, preserved once.
        sp.run([*FF,'-i',prior,'-map','0:a:0','-frames:a',str(1+CUT//PACK),
                '-c:a','copy','-f','adts',raw],check=True)
        # Feed a short uncut source lead so the new encoder can settle.
        first=BRIDGE_START-PREROLL*PACK
        sp.run([*FF,'-i',bridge,'-map','0:a:0','-af',f'atrim=start_sample={first},asetpts=PTS-STARTPTS',
                '-c:a','aac','-ar','48000','-ac','2','-threads','1','-b:a','320k','-f','adts',tail],check=True)
        with raw.open('ab') as dst,tail.open('rb') as src:
            for _ in range(PREROLL+1):skip_packet(src)
            shutil.copyfileobj(src,dst)
        wrap_adts(raw,out,total_samples())

def wrap_adts(raw,out,length):
    # ADTS ticks can have a different time base from the MOV sample clock.
    # Use DURATION so the demuxer's native tick scale cancels exactly.
    last=(length+PACK-1)//PACK
    remainder=length-(last-1)*PACK
    bsf=(r'aac_adtstoasc,setts=ts=(N-1)*DURATION:'
         +fr'duration=if(eq(N\,{last})\,DURATION*{remainder}/{PACK}\,DURATION)')
    sp.run([*FF,'-f','aac','-i',raw,'-map','0:a:0','-c:a','copy','-bsf:a',bsf,
            '-movie_timescale','48000','-avoid_negative_ts','disabled',out],check=True)

def packet_rows(lines):
    # Some ffprobe releases put the primer hash on a separate line after
    # Skip Samples side data. Join only fields for the same packet.
    row = b''
    for line in lines:
        if line.startswith(b'packet|'):
            if row:yield row
            row=line.strip()
        elif row and b'data_hash=' in line:
            row+=b'|'+line.strip().lstrip(b'|')
    if row:yield row

def packets(path,length,exclude=None):
    # Stream the packet digest list to keep memory bounded on long movies.
    cmd=[*FP,'-show_entries','packet=pts,dts,duration,size,data_hash','-show_data_hash',
         'sha256','-of','compact',path]
    outside=hashlib.sha256()
    part=hashlib.sha256()
    full=hashlib.sha256()
    used=blocks=0
    with sp.Popen(cmd,stdout=sp.PIPE) as pipe:
        for line in packet_rows(pipe.stdout):
            values=dict(piece.split(b'=',1) for piece in line.strip().split(b'|') if b'=' in piece)
            at=(blocks-1)*PACK
            n=min(PACK,length-at)
            need(int(values[b'pts'])==int(values[b'dts'])==at and int(values[b'duration'])==n,
                 f'{path.name} AAC clock mismatch at {at}')
            checksum=values[b'data_hash'].decode().split(':')[1]
            row=f"{at},{n},{int(values[b'size'])},{checksum}\n".encode()
            full.update(row)
            if exclude and not exclude[0]<=at<exclude[1]:outside.update(row)
            if at<CUT:
                part.update(row)
                used+=1
            blocks+=1
        need(pipe.wait()==0,'ffprobe packet scan')
    need(used==1+CUT//PACK and blocks==1+(length+PACK-1)//PACK,'AAC packet count mismatch')
    if exclude:
        return outside.hexdigest()
    return dict(prefix_packets=used,prefix_packet_manifest_sha256=part.hexdigest(),
                audio_packets=blocks,audio_packet_manifest_sha256=full.hexdigest())

def pcm(path,length,bridge=None):
    # Hash BOTH channels as actually decoded, independently of packet hashes.
    cmd=[*FF,'-i',path,'-map','0:a:0','-af',f'atrim=end_sample={length}','-f','f32le','-']
    h=hashlib.sha256()
    stats={}
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        left=CUT*8
        while left:
            block=proc.stdout.read(min(left,131072))
            need(block,'Short decoded prefix')
            h.update(block)
            left-=len(block)
        if bridge:
            import numpy as np
            xx=yy=xy=0.
            with wave.open(str(bridge),'rb') as ref:
                ref.setpos(BRIDGE_START)
                at=CUT
                while at<length:
                    n=min(PACK if at==CUT else 8192,length-at)
                    a=np.frombuffer(proc.stdout.read(n*8),dtype='<f4').astype(np.float64)
                    z=np.frombuffer(ref.readframes(n),dtype='u1').reshape(-1,3).astype(np.int32)
                    y=(((z[:,0]|z[:,1]<<8|z[:,2]<<16)<<8)>>8)/8388608.
                    need(len(a)==len(y)==2*n,'Truncated new audio')
                    xx+=float(a@a)
                    yy+=float(y@y)
                    xy+=float(a@y)
                    if at==CUT:
                        err=float(10*np.log10(np.mean((a-y)**2)))
                        need(err<-55.,'Transient at AAC splice')
                        stats['first_new_packet_residual_dbfs']=round(err,4)
                    at+=n
                coeff=xy/(xx*yy)**.5
                need(coeff>.995,'New audio shifted or degraded')
                stats['bridge_and_unit9_correlation']=round(coeff,8)
        need(not proc.stdout.read(1) and proc.wait()==0,'PCM length or decoder error')
    stats['prefix_pcm_f32le_sha256']=h.hexdigest()
    return stats

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument('prior',type=Path)
    p.add_argument('bridge',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--verify',action='store_true',help='audit an existing M4A or muxed movie without writing')
    p.add_argument('--source-sha',required=True,help='Recorded SHA256 of the verified through-8 cut')
    p.add_argument('--bridge-sha',required=True,help='SHA256 from the verified R7 to R3 audio bridge report')
    a=p.parse_args()
    TOTAL=total_samples()
    SOURCE_SHA=a.source_sha
    BRIDGE_SHA=a.bridge_sha
    need(digest(a.prior)==SOURCE_SHA and digest(a.bridge)==BRIDGE_SHA,'Use the matched R7 movie and 360-frame bridge')
    check_clock(a.prior,SRC)
    if not a.verify:build(a.prior,a.bridge,a.out)
    check_clock(a.out,TOTAL)
    src=packets(a.prior,SRC)
    new=packets(a.out,TOTAL)
    need(src['prefix_packet_manifest_sha256']==new['prefix_packet_manifest_sha256'],'Prior AAC packets changed')
    left=pcm(a.prior,CUT)
    right=pcm(a.out,TOTAL,a.bridge)
    need(left['prefix_pcm_f32le_sha256']==right['prefix_pcm_f32le_sha256'],'Protected stereo PCM changed')
    print(json.dumps(dict(source_sha256=SOURCE_SHA,bridge_sha256=BRIDGE_SHA,output_sha256=digest(a.out),
          sample_rate=SR,audio_start=0,frames=TOTAL//SPF,samples=TOTAL,unit9_start_sample=SRC,
          protected_stereo_sample_frames=CUT,predecessor_fade_samples_kept=CUT-(SRC-FADE),
          prior_packet_manifest_sha256=src['prefix_packet_manifest_sha256'],
          prior_prefix_pcm_f32le_sha256=left['prefix_pcm_f32le_sha256'],
          includes_one_priming_packet=True,packet_identity_verified=True,pcm_identity_verified=True,
          **new,**right),indent=2))

if __name__=='__main__':main()
