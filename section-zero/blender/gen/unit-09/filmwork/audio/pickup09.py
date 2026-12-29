#!/usr/bin/env python3
"""Recreate the R5 dialogue, captions and mix from the R4 folder and the private B086 pickup.

python3 -B pickup09.py /path/to/R4 /path/to/B086-pickup.wav /new/stage
Only the B086 take is edited. No speed or pitch changes. The score retains
the exact signed 16-bit samples from the start of the approved R4 excerpt.
"""
from pathlib import Path
import argparse
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from ingest09 import (HERE, SPEC, IDS, SR, SPF, digest, sample, align, script, read,
                      write, decode, layout, captions, check_dialogue, require)

FRAMES = 2394
TARGETS = (16,153,288,418,465,505,736,790,1070,1503,1907,2080)
SHIFTS = (0,-13,-13,-13,None,-156,-171,-171,-171,-243,-243,-243)
SOURCE = '3c04899f32147a0911cc3e4f7c8e0255c87ee8096a16e74369544ca9cfbbb3ca'
FLAC = 'b866d27bfe4b28cd25b1e0e11bf361e9fdeee745b3b3eedb9f77ca539b4fb0eb'
TIMING = '3dcff6c0f28a94c0c45a978bf210044d8350f795af99d8769e6e522062e807ec'

def spoken(r4, pickup):
    """All edit coordinates are local to the source takes, in seconds."""
    base = decode(r4/'B086.wav', 0).astype(float)
    def join(start, sound, first, stop, gain):
        left, a, b = map(sample, (start,first,stop))
        seg = sound[a:b].astype(float) * 10**(gain/20)
        dst = base[left:left+len(seg)]
        m = sample(.015)
        fade = .5 - .5*np.cos(np.linspace(0., np.pi, m))
        seg[:m] = seg[:m]*fade + dst[:m]*(1-fade)
        seg[-m:] = seg[-m:]*(1-fade) + dst[-m:]*fade
        dst[:] = seg
    # The English voice read German Boot with an /u/ vowel. Borrow the
    # narrator's isolated rounded /o/ in B083. Do not alter the B083 take.
    join(4.946, decode(r4/'B083.wav',0), 3.164,3.647,-1.8)
    # Convert once from 24 kHz. Use only the last word of this contextual read.
    join(6.047, decode(pickup,-.8), 6.087,7.,0.)
    out = base[:sample(6.96)]
    out[-720:] *= np.linspace(1,0,720)
    require(np.max(np.abs(out)) < 8388607, 'Clipped B086')
    return np.rint(out).astype('<i4')

def score(r4, audio):
    src = r4/'music09.flac'
    require(digest(src) == FLAC, 'Use the checked R4 excerpt')
    dst = audio/'music09.flac'
    cmd = ['ffmpeg','-v','error','-xerror','-nostdin','-n','-i']
    subprocess.run([*cmd,str(src),'-af',f'atrim=end_sample={FRAMES*SPF}',
                    '-map_metadata','-1','-sample_fmt','s16','-c:a','flac',
                    '-compression_level','8','-fflags','+bitexact','-flags:a','+bitexact',
                    str(dst)],check=True)
    def pcm(path):
        return subprocess.check_output([*cmd,str(path),'-f','s16le','-'])
    raw = pcm(dst)
    require(len(raw)==FRAMES*SPF*4 and raw==pcm(src)[:len(raw)], 'Score samples changed')
    subprocess.run([sys.executable,'-B',str(audio/'mix09.py')],check=True)
    subprocess.run([sys.executable,'-B',str(audio/'mix09.py'),'--verify'],check=True)

def rebuild(root, r4, pickup):
    old = r4/'filmwork'/'audio'
    require(digest(pickup)==SOURCE and digest(old/'timing.json')==TIMING, 'Wrong audio sources')
    audio = root/'filmwork'/'audio'
    spec = root/'filmwork'/SPEC
    spec.mkdir(parents=True)
    (audio/'takes').mkdir(parents=True)
    clock = read(old/'timing.json')
    design = read(r4/'filmwork'/SPEC/'render.json')
    design.update(frame_end=FRAMES,markers=[list(v) for v in zip(IDS,TARGETS,strict=True)])
    lock = read(r4/'filmwork'/SPEC/'approved.json')
    require(script(lock) == {c['id']:c['text'] for c in clock['cues'] if c.get('text')}, 'Old transcript mismatch')
    cue = lock['cues'][5]
    cue['text'] = cue['text'].rsplit(' ',1)[0]+' tekne.'
    write(spec/'approved.json',lock)
    lines = script(lock)
    chunks, cuts, marks = [], [0], []
    for c,move in zip(clock['cues'],SHIFTS,strict=True):
        if move is None:
            continue
        k = c['id']
        chunk = spoken(old/'takes',pickup) if k=='B086' else decode(old/c['file'], 0)
        words = []
        for w in c['words']:
            a,b = (sample(w[t])-c['file_start_sample'] for t in ('start','end'))
            words.append(dict(word=w['word'],start=(a+cuts[-1])/SR,end=(b+cuts[-1])/SR))
        if k=='B086':
            for index, word, a, b in [(18,'Boot,',5.029,5.352),(20,'tekne.',6.136,6.724)]:
                words[index]=dict(word=word,start=cuts[-1]/SR+a,end=cuts[-1]/SR+b)
        marks.append(dict(id=k,words=words,at=(sample(c['start'])+move*SPF)/SR))
        chunks.append(chunk)
        cuts.append(cuts[-1]+len(chunk))
    src = np.concatenate(chunks)
    timing,render,clips,_ = layout(design,lines,list(align(lines,{'cues':marks},len(src))),cuts,src,audio,FRAMES)
    require(render==design,'Unexpected picture marks or length')
    for c in timing['cues']:
        if c['text'] and c['id']!='B086':
            require(digest(old/c['file'])==digest(audio/c['file']), 'Original changed '+c['id'])
    write(audio/'timing.json', timing)
    shutil.copyfile(audio/'timing.json',spec/'timing.json')
    write(spec/'render.json',render)
    (root/'Unit-09.srt').write_text(captions(timing['cues']),encoding='utf-8')
    for fn in ['ingest09.py','pickup09.py','remix.py','mix09.py']:
        shutil.copyfile(HERE/fn,audio/fn)
    check_dialogue(audio,timing,src)
    score(old,audio)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('r4','pickup','output'):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    require(not args.output.exists() and not args.output.is_symlink(),'Use an unused output directory')
    with tempfile.TemporaryDirectory(dir=args.output.parent) as t:
        folder=Path(t)/'stage'
        rebuild(folder,args.r4,args.pickup)
        folder.rename(args.output)
