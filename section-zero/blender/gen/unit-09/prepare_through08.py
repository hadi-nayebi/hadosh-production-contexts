"""Build the revised through-8 master from the original review and approved replacements.

All picture frame and stereo sample ranges in this module
are zero based, half open. The reference, sources and old release pins are read only.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess as sp
import tempfile
import wave

from cumulative_audio import (FF, PACK, PREROLL, SPF, SR, SRC, check_clock,
                              digest, need, packets, skip_packet, wrap_adts)
from assemble09 import exact_picture, movie, mux
import numpy as np

SIX, SEVEN, EIGHT, END = 13306, 15652, 18812, 22106
OFFSET = SEVEN * SPF
N7 = (EIGHT-SEVEN) * SPF
REFERENCE = '13bd54b275ef4a6bb2aba2013398ecbd585bc7e749948d7eac87f65f29fd3fad'
PINS = {
    'cues07.json': '9fa851d135446bb71f62d9656cf417f2f3f7307f9ae84772f43958ccb36c320a',
    'Unit-07.wav': 'e530997f73c19a2e9d98f25cf850f1855b8078eb7d014371d92d0f38e54ba32e',
    'Unit-07-voice.wav': '8a86f624a2bbded20474257742a89b3907aab04635a1fd7cee6af052ce0a26e8',
    'music07.flac': 'bb196e0b84b9675a7e3516b9942e3a6bb36fc2c68d8aadcdd2ffdc454142f68e',
}

def frames(path):
    raw = sp.check_output([*FF, '-i', path, '-map', '0:v:0', '-fps_mode', 'passthrough',
                           '-enc_time_base', '1:30', '-pix_fmt', 'yuv420p', '-f', 'framemd5', '-'])
    need(b'#tb 0: 1/30' in raw.splitlines(), 'Unexpected frame time base')
    hashes = []
    for line in raw.splitlines():
        if line.startswith(b'#'):
            continue
        _,dts,pts,duration,_,checksum = line.split(b',',5)
        need(int(dts)==int(pts)==len(hashes) and int(duration)==1,'Discontinuous frame clock')
        hashes.append(checksum.strip().decode())
    return hashes

def verify_picture(reference, six, seven, candidate):
    need(digest(reference) == REFERENCE, 'Use the original through-8 R7 review')
    for src,n in [(reference,END), (candidate,END), (six,SEVEN-SIX), (seven,EIGHT-SEVEN)]:
        movie(src,n,src in (reference,candidate))
    old, new, a, b = map(frames, (reference,candidate,six,seven))
    need([len(v) for v in (old,new,a,b)] == [END,END,SEVEN-SIX,EIGHT-SEVEN], 'Wrong frame count')
    need(old[:SIX] == new[:SIX] and old[EIGHT:] == new[EIGHT:], 'Protected picture changed')
    need(new[SIX:SEVEN] == a and new[SEVEN:EIGHT] == b, 'Wrong render, frame order or color conversion')
    for first,stop in [(515,519),(575,579),(584,587),(591,596)]:
        r = slice(first*30,stop*30)
        need(new[r] != old[r], f'Old review footage remains at {first}s')
    return new

def stereo(path):
    with wave.open(str(path),'rb') as f:
        need(f.getparams()[:4] == (2,2,SR,N7), f'Wrong Unit 7 clock in {path.name}')
        return np.frombuffer(f.readframes(N7),'<i2').reshape(N7,2)

def pickup(original, revised):
    for name,pin in PINS.items():
        need(digest(original/name) == pin, f'Original Unit 7 input changed in {name}')
    need(digest(revised/'music07.flac') == PINS['music07.flac'], 'Wrong Unit 7 bed')
    old, new = [json.loads((p/'cues07.json').read_text()) for p in (original,revised)]
    need(new['sha256'] == digest(revised/'Unit-07.wav'), 'New mix does not match its cue sheet')
    a,b = old['beats'],new['beats']
    need(a[:15] == b[:15] and a[17:] == b[17:], 'Dialogue outside pickup changed')
    need([x['id'] for x in b[15:18]] == ['B074','B078','B078.1'], 'Wrong cue order')
    words = lambda cue: [entry['word'] for entry in cue['words']]
    need(words(b[15]) == words(a[15]) + 'Other boats point toward sport and transport.'.split()
         and words(b[16]) == words(a[16]), 'Unexpected pickup text')
    start, stop = a[15]['start_sample'],a[17]['start_sample']
    need(start == b[15]['start_sample'] < b[16]['start_sample'] < stop, 'Pickup moved')
    need(b[15]['end_sample_exclusive'] <= b[16]['start_sample']
         and b[16]['end_sample_exclusive'] <= stop-round(.28*SR), 'Check space before water')
    x,y = [stereo(p/'Unit-07.wav') for p in (original,revised)]
    u,v = [stereo(p/'Unit-07-voice.wav') for p in (original,revised)]
    for left,right in ((x,y),(u,v)):
        need(np.array_equal(left[:start],right[:start]) and np.array_equal(left[stop:],right[stop:]),
             'Unit 7 PCM changed outside pickup')
    delta = y[start:stop].astype(np.int32) - x[start:stop]
    speech = v[start:stop].astype(np.int32) - u[start:stop]
    need(np.max(np.abs(delta-speech)) <= 1, 'Unit 7 score or gain changed')
    changed = np.flatnonzero(np.any(delta != 0,axis=1))
    need(len(changed)>0, 'Old Unit 7 mix supplied')
    first,last = start+int(changed[0]),start+int(changed[-1])+1
    # The word before Patrol is part of the original performance.
    retain = round(a[15]['words'][-2]['end']*SR)
    need(first >= retain, 'Pickup changes the retained opening')
    return x,y,first,last

def bounds(first,last):
    # Include at least two unchanged packets on either side of the changed PCM.
    lo = ((OFFSET+first)//PACK-2)*PACK
    hi = ((OFFSET+last+PACK-1)//PACK+2)*PACK
    need(OFFSET+PREROLL*PACK <= lo < hi <= OFFSET+N7-PREROLL*PACK, 'Edit outside Unit 7')
    return lo,hi

def copy_packets(src,dst,count):
    for _ in range(count):
        start = src.tell()
        skip_packet(src)
        end = src.tell()
        src.seek(start)
        dst.write(src.read(end-start))

def splice(raw, patch, output, lo, hi):
    need(0 < lo < hi < SRC and lo%PACK == hi%PACK == 0, 'Wrong packet boundaries')
    with raw.open('rb') as a, patch.open('rb') as b, output.open('xb') as dst:
        copy_packets(a,dst,1+lo//PACK)     # Original negative-PTS primer, once.
        for _ in range(1+PREROLL):
            skip_packet(b)
        n = (hi-lo)//PACK
        copy_packets(b,dst,n)
        for _ in range(n):
            skip_packet(a)
        shutil.copyfileobj(a,dst)

# AAC noise substitution can change the decoded tail even when every
# protected access unit matches. This rate pair was tested for this PCM
# only, with FFmpeg 7.1.6. The split is at B078's quiet boundary.
R8_PCM = '5c68d3b9719fc10d27ea160ed5e09ce7e2c01c6a4c8db3fbeca78840e432f4f0'
R8_SPLIT = OFFSET + 3475200  # Unit 7 at 72.400 s

def combine_passes(first, second, patch, count):
    need(count>0,'Use a positive number of leading AAC packets')
    with first.open('rb') as a, second.open('rb') as b, patch.open('xb') as dst:
        copy_packets(a,dst,count)
        for _ in range(count):
            skip_packet(b)
        # Require the start of the second section to be intact.
        copy_packets(b,dst,1)
        shutil.copyfileobj(b,dst)

def encode_patch(reference, y, lo, hi, work):
    raw, patch, joined, out = [work/p for p in ('old.aac','patch.aac','joined.aac','sound.m4a')]
    sp.run([*FF,'-i',reference,'-map','0:a:0','-c:a','copy','-f','adts',raw],check=True)
    margin = PREROLL*PACK
    audio = y[lo-OFFSET-margin:hi-OFFSET+margin]
    def encode(rate,path):
        sp.run([*FF,'-f','s16le','-ar',str(SR),'-ac','2','-i','pipe:0','-c:a','aac',
                '-threads','1','-b:a',str(rate),'-f','adts',path],input=audio.tobytes(),check=True)
    if hashlib.sha256(y).hexdigest()==R8_PCM:
        need(lo < R8_SPLIT < hi and (R8_SPLIT-lo)%PACK==0,'Check the pickup pause')
        first, second = work/'first.aac', work/'second.aac'
        encode(327750,first)
        encode(295900,second)
        combine_passes(first,second,patch,1+PREROLL+(R8_SPLIT-lo)//PACK)
    else:
        encode(320000,patch)
    splice(raw,patch,joined,lo,hi)
    wrap_adts(joined,out,SRC)
    check_clock(out,SRC)
    return out

def verify_sound(reference,output,x,y,lo,hi):
    """Audit the mux itself. Preserve the original AAC on both sides.

    The first retained AAC packet after the patch overlaps its predecessor in
    the decoder. Include that one packet in the seam measurement.
    """
    check_clock(output,SRC)
    kept = packets(reference,SRC,exclude=(lo,hi))
    need(kept == packets(output,SRC,exclude=(lo,hi)), 'Protected AAC packet or clock changed')
    def decode(p):
        return sp.Popen([*FF,'-i',p,'-map','0:a:0','-af',f'atrim=end_sample={SRC}',
                         '-f','f32le','-'],stdout=sp.PIPE)
    stop = hi+PACK
    def equal(a,b,at,n):
        while n:
            step = min(n,16384)
            left,right = a.stdout.read(step*8), b.stdout.read(step*8)
            need(len(left)==len(right)==step*8, 'Short protected audio')
            if left != right:
                changed = np.frombuffer(left,'<u8') != np.frombuffer(right,'<u8')
                raise ValueError(f'Protected decoded stereo differs at sample {at+int(np.argmax(changed))}')
            at += step
            n -= step
    def compare(stream,source):
        n = stop-lo
        raw = stream.stdout.read(n*8)
        need(len(raw)==n*8,'Short audio')
        actual = np.frombuffer(raw,'<f4').reshape(-1,2).astype(float)
        expected = source[lo-OFFSET:stop-OFFSET].astype(float)/32768
        coeff = np.sum(actual*expected)/np.sqrt(np.sum(actual**2)*np.sum(expected**2))
        need(coeff>.995 and np.max(np.abs(actual)) < 1, 'Shift, clipping or mismatched dialogue')
        residual = actual-expected
        if source is y and hashlib.sha256(source).hexdigest()==R8_PCM:
            cut = R8_SPLIT-lo
            pause = residual[cut-PACK:cut+2*PACK]
            need(len(pause)==3*PACK and np.mean(pause**2)<1e-6, 'Check pickup pause residual')
        edges = [float(10*np.log10(max(1e-16,np.mean(z**2))))
                 for z in (residual[:PACK],residual[-2*PACK:])]
        need(max(edges)<-48, 'Inspect the AAC edit boundaries')
        return dict(correlation=float(coeff),edge_error_dbfs=edges)
    with decode(reference) as a, decode(output) as b:
        equal(a,b,0,lo)
        before,after = compare(a,x),compare(b,y)
        equal(a,b,stop,SRC-stop)
        for proc in (a,b):
            need(not proc.stdout.read(1) and proc.wait()==0,'Decoder error')
    return dict(unchanged_packet_manifest_sha256=kept,original=before,candidate=after,
                protected_pcm=[[0,lo],[stop,SRC]],replaced_aac_samples=[lo,hi])

def build(reference,six,seven,original,revised,stage):
    need(__debug__, 'Disable Python optimization')
    need(digest(reference)==REFERENCE,'Use the original through-8 R7 review')
    movie(reference,END)
    check_clock(reference,SRC)
    movie(six,SEVEN-SIX,False)
    movie(seven,EIGHT-SEVEN,False)
    x,y,first,last = pickup(original,revised)
    lo,hi = bounds(first,last)
    stage.mkdir(parents=True,exist_ok=False)
    dest = stage/'Through08.mp4'
    with tempfile.TemporaryDirectory(dir=stage) as tmp:
        work = Path(tmp)
        audio = encode_patch(reference,y,lo,hi,work)
        sound = verify_sound(reference,audio,x,y,lo,hi)
        picture = work/'picture.mp4'
        exact_picture([(reference,0,SIX),(six,0,SEVEN-SIX),(seven,0,EIGHT-SEVEN),
                       (reference,EIGHT,END)],picture)
        candidate = work/dest.name
        mux(picture,audio,candidate,copy=True)
        verify_picture(reference,six,seven,candidate)
        check_clock(candidate,SRC)
        need(packets(candidate,SRC)==packets(audio,SRC),'Mux changed AAC')
        receipt = dict(reference_sha256=REFERENCE,six_sha256=digest(six),seven_sha256=digest(seven),
                       mix_sha256=digest(revised/'Unit-07.wav'),output_sha256=digest(candidate),
                       frames=END,samples=SRC,changed_pcm_extent=[OFFSET+first,OFFSET+last],sound=sound)
        candidate.rename(dest)
    (stage/'through08.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for label in ('reference','six','seven','original','revised','stage'):
        parser.add_argument(label,type=Path)
    print(json.dumps(build(**vars(parser.parse_args())),indent=2))
