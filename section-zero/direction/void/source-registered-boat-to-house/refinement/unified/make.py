"""Build the continuous computer review with the original prefix and revised Direction."""
from pathlib import Path
import argparse,json,math,re,tempfile
from difflib import SequenceMatcher
import numpy as np
from scipy.io import wavfile
from prefix_audio import chunks
from continue_direction import RATE,level,pcm,soften,underscore,invoke
D=Path(__file__).resolve().parent
FPS=30
CUT_FRAME=6169
CUT=CUT_FRAME/FPS
# Use the last aligned packet boundary before the new picture, after the old voice.
PREFIX_AAC=math.floor((CUT-.12)*RATE/1024)+1
AUDIO_T=(PREFIX_AAC-1)*1024/RATE

def words(s):
    return re.sub(r'[^a-z0-9]','',s.lower())
def calibrate(number,row,heard):
    source=D/'takes'/f'{number}.wav'
    rate,n=wavfile.read(source)
    assert rate==RATE
    flat=n.astype(float)/32768.
    a=np.asarray([np.sqrt(np.mean(flat[j:j+960]**2)) for j in range(0,len(flat)-960,480)])
    audible=np.where(a>max(.006,float(a.max())*.052))[0]
    assert len(audible)>0
    first=max(0.,min(float(heard[0]['start']),float(audible[0])*.01)-.09)
    sequence=row['line'].split()
    heard_words=[w['word'] for w in heard]
    blocks=SequenceMatcher(None,[words(w) for w in sequence],[words(w) for w in heard_words],autojunk=False)
    matched=[(i+k,j+k) for i,j,n in blocks.get_matching_blocks() for k in range(n)]
    assert matched,number
    utterance_end=heard[matched[-1][1]]['end']
    # The recognizer often allocates the last consonant to a short second unit.
    # Keep the natural release through the next trough, with a bound on extras.
    if matched[-1][0]>=len(sequence)-2:
        following=[j for j in audible if j*.01>=utterance_end-.12 and j*.01<=utterance_end+.22]
        listen_end=max(following)*.01+.057 if len(following) else utterance_end+.11
        stop=min(len(flat)/RATE,max(utterance_end+.09,listen_end))
    else:
        stop=min(len(flat)/RATE,max(utterance_end+.15, float(audible[-1])*.01+.06))
    onset={67:.37,68:.38,69:.46,70:.54,71:.35,72:.40,73:.45,74:.29,75:.45,76:.43,77:.42,78:.40,79:.39,80:.37,81:.42,82:.41,83:.37,84:.36,85:.44,86:.34,87:2.60}[number]
    quiet={70:1.35,73:1.24,74:.71,84:.94,85:.77,86:1.00,87:1.01}.get(number,.63)
    seconds=math.ceil(FPS*max(row['seconds'],stop-first+onset+quiet))/FPS
    match_by_word={i:heard[j] for i,j in matched}
    aligned=[]
    for i,w in enumerate(sequence):
        if i in match_by_word:
            z=match_by_word[i]
            aligned.append({'word':w,'start':round(z['start']-first+onset,4),'end':round(z['end']-first+onset,4)})
    return {'line':row['line'],'seconds':seconds,'source_start':round(first,6),'source_end':round(stop,6),
            'voice_start':onset,'words':aligned,'speed':1.0}

def plan():
    rows=json.loads((D/'dialogue.json').read_text())
    tags=json.loads((D/'rehearsal.json').read_text())
    final={}; at=0.
    for k,r in rows.items():
        d=calibrate(int(k),r,tags[k]);d['offset']=at;final[k]=d;at+=d['seconds']
    (D/'timeline.json').write_text(json.dumps(final,ensure_ascii=False,indent=2)+'\n')
    return final

def score(master,ending):
    offset=round((AUDIO_T+(9137-9069)/30)*RATE)
    take=underscore(master,240.)
    count=round((ending-AUDIO_T)*RATE)
    overlap=round(2.4*RATE)
    while len(take)<offset+count:
        tail=take[68*RATE:180*RATE]
        fade=np.linspace(0,1,overlap)[:,None]
        take=np.concatenate((take[:-overlap],take[-overlap:]*(1-fade)+tail[:overlap]*fade,tail[overlap:]))
    return take[offset:offset+count].copy()

def mixdown(prior,master,p,d):
    ending=CUT+sum(r['seconds'] for r in p.values())
    audio=score(master,ending)
    retained=pcm(prior)
    n=round(.10*RATE)
    shape=np.linspace(0,1,n)[:,None]
    sample=round(AUDIO_T*RATE)
    audio[:n]=retained[sample:sample+n]*(1-shape)+audio[:n]*shape
    use=round((CUT+p['87']['offset']-AUDIO_T)*RATE)
    phase=np.arange(len(audio)-use)/RATE
    audio[use:]*=np.interp(phase,[0,2.3,5.5,9.2,14],[1.,.95,.68,.35,.30])[:,None]
    # The reused environmental stem is a distant outdoor bed, enters only near
    # the actual sill. The visual set and outside assets are wholly geometric.
    water=(D/'assets/river-ambience.mp3')
    q=pcm(water,audio_filter='highpass=f=96,lowpass=f=2700')[:len(phase)]
    assert len(q)==len(phase)
    q=q*(.0047/max(.0001,float(np.sqrt(np.mean(q*q)))))
    q*=np.interp(phase,[0,4.3,5.4,7.8,15],[0.,0.,.18,.93,1.])[:,None]
    audio[use:]+=q
    ref=level(pcm(master,297.9,300.9))
    for k,r in p.items():
        sample=round((CUT+r['offset']+r['voice_start']-AUDIO_T)*RATE)
        dry=pcm(D/'takes'/f'{k}.wav',r['source_start'],r['source_end']).copy()
        soften(dry,round(.023*RATE))
        assert sample+len(dry)<=len(audio),(k,sample,len(dry),len(audio))
        dry*=min(.76/max(.001,abs(dry).max()),ref/max(.001,level(dry)))
        audio[sample:sample+len(dry)]+=dry
    assert abs(audio).max()<.98,float(abs(audio).max())
    wavfile.write(d/'new.wav',RATE,audio.astype('f4'))
    invoke('-i',d/'new.wav','-c:a','aac','-b:a','192k','-f','adts',d/'new.aac')
    invoke('-i',prior,'-map','0:a:0','-c','copy','-f','adts',d/'old.aac')
    keep=list(chunks((d/'old.aac').read_bytes()))[:PREFIX_AAC]
    suffix=list(chunks((d/'new.aac').read_bytes()))[1:]
    (d/'aligned.aac').write_bytes(b''.join(keep+suffix))
    return ending

def compile(prior,master,p,out):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        invoke('-i',prior,'-map','0:v:0','-frames:v',CUT_FRAME,'-c','copy',d/'old.mp4')
        listing=f"file '{d/'old.mp4'}'\nduration {CUT:.9f}\n"
        for k in range(67,86):
            q=D/'renders'/f'{k}.mp4'
            listing+=f"file '{q}'\nduration {p[str(k)]['seconds']:.9f}\n"
        listing+=f"file '{D/'renders'/'exit.mp4'}'\n"
        (d/'parts.txt').write_text(listing)
        invoke('-f','concat','-safe','0','-i',d/'parts.txt','-map','0:v:0','-c','copy',
               '-bsf:v','setts=pts=round(PTS/512)*512:dts=round(DTS/512)*512',d/'new.mp4')
        ending=mixdown(prior,master,p,d)
        length=round(ending*RATE)
        clock=f"aac_adtstoasc,setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{length}-(N-1)*1024)"
        invoke('-i',d/'new.mp4','-f','aac','-i',d/'aligned.aac',
               '-map','0:v:0','-map','1:a:0','-c','copy','-bsf:a',clock,'-movflags','+faststart',out)

def narration(previous,output,p):
    early=Path(previous).read_text().strip().split('\n\n')[:29]
    joined=early+[q['line'] for q in p.values()]
    Path(output).write_text('\n\n'.join(joined)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--plan',action='store_true')
    p.add_argument('--prefix')
    p.add_argument('--master')
    p.add_argument('--output')
    p.add_argument('--narration')
    p.add_argument('--previous-narration',default='../edit/Section-Zero-Computer-Grounded-Narration.txt')
    a=p.parse_args()
    rows=plan()
    if a.output:compile(a.prefix,a.master,rows,Path(a.output))
    if a.narration:narration(a.previous_narration,a.narration,rows)
    print('Exit duration',round(rows['86']['seconds']+rows['87']['seconds'],5),'Full computer cut',round(CUT+sum(x['seconds'] for x in rows.values()),5))
