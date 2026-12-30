"""Rebuild just the two AAC tracks from R7 and the updated 24-bit final mix."""
from pathlib import Path
import argparse, bisect, hashlib, json, struct, subprocess as sp, tempfile, wave
FF=['ffmpeg','-nostdin','-v','error','-xerror','-n']
FP=['ffprobe','-v','error']
MUX=['-movie_timescale','48000','-avoid_negative_ts','disabled','-movflags','+faststart']
N=3830400
OFFSET=21758*1600
KEYS=['solo','review','master']
NAMES=['Direction-Unit-09-R7.mp4','Direction-Units-01-09-R7-Review.mp4','Direction-Units-01-09-R7.mp4']
EXPECTED=['a5f6f9e96115807f9fc0cffa6aee935883338520cc0f253b9928b3cd88e79949','93bdeba533164061347c3c7e13e73dffb46424999ae9c79a3eec0c7e67651699','ee33d8121a6d5f4ee64ca8dac11220619e5a002ecb431b1f772467da5abfd211']
TRACKS=['Audio-Unit-09-R8.m4a','Audio-Units-01-09-R8.m4a']
CUTS=[3650560,3650688]
def check(value,detail):
    if not value: raise ValueError(detail)
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def info(p):return dict(name=p.name,size=p.stat().st_size,sha256=sha(p))
def digest(b):return hashlib.sha256(b).hexdigest()
def run(*args):sp.run(FF+list(args),check=True)
def out(cmd):return sp.check_output(cmd).decode().strip()
def audio(p,n):
    data=json.loads(out(FP+['-select_streams','a:0','-show_entries','stream=codec_name,profile,channels,time_base,duration_ts,start_pts,sample_rate,extradata_hash:packet=pts,dts,duration,size,pos,data_hash','-show_data_hash','sha256','-of','json',p]))
    s=data['streams'][0]
    check([s[k] for k in ('codec_name','profile','channels','time_base','duration_ts','start_pts','sample_rate')]==['aac','LC',2,'1/48000',n,0,'48000'],str(p)+' AAC settings')
    pp=data['packets']
    check([(x['pts'],x['dts'],x['duration']) for x in pp]==[(i,i,min(1024,n-i)) for i in range(-1024,n,1024)],str(p)+' AAC timeline')
    return pp,s['extradata_hash']
def signature(pp):return [p['data_hash'] for p in pp]
def aac_sha(p):return out(FF+['-i',p,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-'])
def video_sha(p):return out(FF+['-i',p,'-map','0:v:0','-c:v','copy','-f','hash','-hash','sha256','-'])
def extract(source,destination):
    run('-copyts','-i',source,'-map','0:a:0','-c:a','copy','-map_metadata','-1',*MUX,destination)
def read32(buf,offset):return struct.unpack_from('>I',buf,offset)[0]
def write32(buf,offset,value):struct.pack_into('>I',buf,offset,value)
def swap(a,b,source,segment,raw,first):
    """Change complete access units in a single-track M4A, retaining its original sample clock."""
    base=bytearray(source.read_bytes())
    payload=segment.read_bytes()
    stsz=base.index(b'stsz')
    stco=base.index(b'stco')
    mdat=base.index(b'mdat')
    check(read32(base,stsz+8)==0 and read32(base,stsz+12)==len(a),'Unexpected sample-size table')
    check(int(a[0]['pos'])==mdat+4 and len(base)==mdat-4+read32(base,mdat-4),'Unexpected media layout')
    check(len(a)-first==len(b),'Tail count')
    starts=[int(x['pos']) for x in a]
    sizes=[int(x['size']) for x in a]
    check(all(starts[i+1]-starts[i]==sizes[i] for i in range(len(a)-1)) and starts[-1]+sizes[-1]==len(base),'Noncontiguous media')
    start=starts[first]
    del base[start:]
    for i,p in enumerate(b,first):
        k=int(p['pos']);s=int(p['size'])
        check(read32(base,stsz+16+i*4)==sizes[i],'Sample table mismatch')
        write32(base,stsz+16+i*4,s)
        sizes[i]=s
        base.extend(payload[k:k+s])
    newpos=[starts[0]]
    for s in sizes:newpos.append(newpos[-1]+s)
    for j in range(read32(base,stco+8)):
        k=stco+12+j*4
        original=read32(base,k)
        index=bisect.bisect_left(starts,original)
        check(starts[index]==original,'Chunk start is not a sample start')
        write32(base,k,newpos[index])
    write32(base,mdat-4,len(base)-mdat+4)
    raw.write_bytes(base)
def make_track(source,wav,target,idx):
    local=CUTS[idx]
    frames=N+(OFFSET if idx else 0)
    cut=local+(OFFSET if idx else 0)
    check(cut%1024==0 and 75.9*48000<local<76.5*48000,'Expected an AAC boundary in the final breath')
    with tempfile.TemporaryDirectory(dir=target.parent) as work:
        folder=Path(work)
        src=folder/'source.m4a';part=folder/'tail.m4a';raw=folder/'edit.m4a'
        extract(source,src)
        # The encoder receives 32 packets of real preceding music and room tone.
        lead=32768
        run('-i',wav,'-af',f'atrim=start_sample={local-lead},asetpts=PTS-STARTPTS','-c:a','aac','-b:a','320k','-ar','48000','-ac','2',*MUX,part)
        old,header=audio(src,frames)
        repl,_=audio(part,N-local+lead)
        first=cut//1024+1
        changed=repl[lead//1024+1:]
        swap(old,changed,src,part,raw,first)
        extract(raw,target)
        pp,sig=audio(target,frames)
        check(header==sig and signature(pp)==signature(old[:first])+signature(changed),'Spliced packet bytes differ')
        check(signature(old)==signature(audio(source,frames)[0]),'Extracted original AAC differs')
        check(signature(old[first:])!=signature(changed),'No audio changed')
        return dict(**info(target),aac_payload=aac_sha(target),source_aac_payload=aac_sha(source),first_changed_sample=cut,first_changed_local_sample=local,first_changed_seconds=local/48000,retained_packets_including_priming=first,inserted_packets=len(changed),source_samples=frames,retained_packets_sha256=digest(b''.join(bytes.fromhex(h.split(':')[1]) for h in signature(pp[:first]))))
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('base',type=Path,help='Folder with the R7 standalone and viewing movies')
    cli.add_argument('wav',type=Path,help='R8 Unit-09.wav, 24-bit stereo')
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with wave.open(str(args.wav),'rb') as f:
        check(f.getparams()[:4]==(2,3,48000,N),'Expected 24-bit stereo 48 kHz final mix')
    report={'mix':info(args.wav)}
    for i in range(2):
        source=args.base/NAMES[i]
        check(sha(source)==EXPECTED[i],str(source)+' R7 file identity')
        report[KEYS[i]]=make_track(source,args.wav,args.output/TRACKS[i],i)
    (args.output/'R8-AAC.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
