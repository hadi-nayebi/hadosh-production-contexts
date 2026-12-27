"""Check the local 48 kHz edit and its AAC deliverable. Run python check07.py."""
import hashlib, json, re, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile

p=Path(__file__).resolve().parent
def report(audio):
    cmd=['ffmpeg','-nostdin','-hide_banner','-xerror','-i',str(audio),'-af','ebur128=peak=true','-f','null','-']
    meter=subprocess.run(cmd,check=True,capture_output=True,text=True).stderr.split('Summary:')[-1]
    integrated=float(re.search(r'I:\s*([\d.-]+) LUFS',meter)[1])
    peak=float(re.search(r'Peak:\s*([\d.-]+) dBFS',meter)[1])
    assert -16<=integrated<=-13.5 and peak<=-1,(integrated,peak)
    return dict(integrated_LUFS=integrated,true_peak_dBTP=peak)
def rms(v):
    return 10*np.log10(np.mean((v.astype(np.float32)/32768)**2)+1e-12)
def check():
    timeline=json.loads((p/'cues07.json').read_text())
    specs=json.loads((p/'speech.json').read_text())
    wav=p/'Unit-07.wav'
    r,a=wavfile.read(wav)
    v_r,v=wavfile.read(p/'Unit-07-voice.wav')
    assert r==v_r==48000 and a.shape==v.shape==(timeline['frames']*1600,2)
    bed=specs['music']
    assert hashlib.sha256((p/bed['path']).read_bytes()).hexdigest()==bed['sha256']
    assert bed['source_first_sample'] + len(a) == bed['used_last_sample_exclusive'] <= bed['source_last_sample_exclusive']
    assert hashlib.sha256(wav.read_bytes()).hexdigest()==timeline['sha256']
    assert np.array_equal(v[:,0],v[:,1]) and not np.array_equal(a[:,0],a[:,1])
    assert np.all(a[0]==0) and np.all(a[-1]==0)
    t=round(specs['preroll']*r)
    speech=[];quiet=[];gaps=[]
    delta=a.astype(np.int32)-v
    for e,b in zip(timeline['beats'],specs['beats'],strict=True):
        assert b['id']==e['id'] and e['start_sample']==t
        assert e['end_sample_exclusive']==t+b['samples']
        assert hashlib.sha256((p/b['path']).read_bytes()).hexdigest()==b['sha256']
        src_rate,take=wavfile.read(p/b['path'])
        assert src_rate==r and len(take)==b.get('source_samples',b['samples'])
        if len(take)>b['samples']:
            # A mid-phrase cut must finish in a quiet interval.
            k=b['samples']
            last=take[k-round(.01*r):k].astype(float)/(2**(8*take.dtype.itemsize-1))
            assert np.sqrt(np.mean(last*last)) < .001, 'Trim cuts through audible speech'
        assert max(w['end'] for w in e['words'])<=e['end']
        assert [z['word'] for z in e['words']]==b['text'].split()
        speech.append(' '.join(w['word'] for w in e['words']))
        st=e['start_sample'];end=e['end_sample_exclusive']
        assert all(0<z['frame']<=timeline['frames'] and z['end']>z['start'] for z in e['words'])
        sep=float(rms(v[st:end])-rms(delta[st:end]));assert sep>=20, (e['id'],sep)
        quiet.append(sep)
        t=end+round(b['after']*r)
        assert np.count_nonzero(v[end:t])==0
        gaps.append(b['after'])
    assert t<=len(a)<t+1600
    assert ' '.join(speech)==' '.join((p/'Unit-07.txt').read_text().split())
    srt=(p/'Unit-07.srt').read_text().strip().split('\n\n')
    assert ' '.join(' '.join(' '.join(block.splitlines()[2:]).split()) for block in srt)==' '.join(speech)
    s=p/'Unit-07.m4a'
    aac=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(s)]))['streams'][0]
    assert aac['duration_ts']==len(a) and aac['time_base']=='1/48000' and aac['start_pts']==0 and aac['channels']==2
    floor=[round(float(rms(delta[k:k+24000])),2)for k in range(0,len(delta)-23999,24000)]
    stats=dict(frames=timeline['frames'],sample_frames=len(a),beat_count=len(speech),words=len(' '.join(speech).split()),
               gaps_s=gaps,closing_tail_s=round((len(a)-end)/r,6),
               min_beat_voice_over_music_dB=round(min(quiet),2),
               music_below_minus55dBFS_halfseconds=[k/2 for k,x in enumerate(floor) if x < -55],
               wav=report(wav),aac=report(s))
    # Pin the reviewed text, clock and word timing. A stale take can have the
    # same duration and ID, so a filename alone is insufficient.
    def digest(path):
        return hashlib.sha256((p/path).read_bytes()).hexdigest()
    assert digest('Unit-07.txt')=='699c123488e9665172f3886d68ef5a3148b19ff89bb6faeb34dbb1c0cfd7ef50', 'R4 transcript required'
    assert stats['words']==246 and len(speech)==13 and len(a)==4096000 and end==4039920
    assert [e['start_sample'] for e in timeline['beats']]==[
        24000,384000,746400,1075200,1406400,1752000,2097600,2464800,2769600,3033600,3244800,3645600,3839040]
    assert [e['id'] for e in timeline['beats']]==[
        'B066','B067','B068','B068.1','B068.2','B071','B076','B073','B074','B078','B081','B082','B079']
    assert 'seventy-five years old' in speech[1] and 'forty-eight square meters' in speech[1]
    assert 'estimated cost per square meter' in speech[3] and 'height' in speech[4]
    assert "A price alone can't tell us what a house is made of." in speech[6]
    assert 'Patrol.' in speech[8] and 'Bricks go with houses and boats.' in speech[10]
    for cue,take in zip(timeline['beats'],specs['beats'],strict=True):
        prev=cue['start_sample']
        for word,(a0,b0) in zip(cue['words'],take['words_10ms'],strict=True):
            start=cue['start_sample']+480*a0
            stop=cue['start_sample']+480*b0
            assert prev<=start<stop<=cue['end_sample_exclusive']
            assert word['frame']==start//1600+1
            assert word['start']==round(start/r,6) and word['end']==round(stop/r,6)
            prev=stop
    comparison=json.loads((p/'continuity.json').read_text())
    assert comparison['current_mix_sha256']==timeline['sha256'] and comparison['music_source_and_envelope_unchanged']
    assert [c['id'] for c in comparison['cues'] if c['edit_identical_to_R3']]==['B066','B079']
    assert comparison['first_changed_sample']>=384000 and comparison['post_mix_rounding_max_abs_s16']<=1
    edits=json.loads((p/'edits.json').read_text())
    asr=json.loads((p/'voice-check.json').read_text())
    assert asr['mix_sha256']==timeline['sha256']==json.loads((p/'rhythm.json').read_text())['summary']['mix_sha256']
    for b,src,voice in zip(specs['beats'],edits['edits'],asr['takes'],strict=True):
        assert b['id']==src['id']==voice['id'] and voice['script']==b['text']
        assert voice['sha256']==b['sha256']==src['sha256']
        assert digest(src['source'])==src['source_sha256']
    assert sum(t['ctc_word_count'] for t in asr['takes'])==stats['words']+2   # two hyphenated numbers
    assert all(take['review'] for take in asr['takes'] if take['differences'])
    stats['asr_exact_cues']=sum(not t['differences'] for t in asr['takes'])
    stats['asr_reviewed_cues']=[t['id'] for t in asr['takes'] if t['differences']]
    secondary=json.loads((p/'asr-small.json').read_text())['clips']
    def terms(s):
        s=re.sub(r'\b48\b','forty-eight',re.sub(r'\b75\b','seventy-five',s))
        return re.findall("[a-z]+(?:'[a-z]+)?(?:-[a-z]+)?",s.lower())
    for clip,beat in zip(secondary,specs['beats'],strict=True):
        assert clip['id']==beat['id'] and clip['source_sha256']==beat['sha256']
        assert clip['word_letters_equal']==(terms(clip['text'])==terms(beat['text']))
        assert clip['word_letters_equal'] or clip['review']
    stats['small_en_exact_cues']=sum(row['word_letters_equal'] for row in secondary)
    stats['small_en_reviewed_cues']=[row['id'] for row in secondary if not row['word_letters_equal']]
    review=json.loads((p/'aac-review.json').read_text())
    assert digest(s)==review['sha256'] and review['script']==' '.join(speech)
    target,decoded=terms(review['script']),terms(review['text'])
    assert review['match']==(target==decoded)
    assert [(x,y) for x,y in zip(target,decoded,strict=True) if x!=y]==[("cutter's","cutter")]
    stats['decoded_aac_words_matching']=sum(a==b for a,b in zip(target,decoded,strict=True))
    assert stats['decoded_aac_words_matching']==review['exact_words']==245
    def parse(stamp):
        h,m,s,ms=map(int,re.split('[:,]',stamp))
        return h*3600+m*60+s+ms/1000
    previous=0
    cps=[];width=[]
    for i,block in enumerate(srt):
        no,interval,*lines=block.splitlines()
        start,last=map(parse,interval.split(' --> '))
        assert int(no)==i+1 and 1<=len(lines)<=2 and previous<=start<last<=len(a)/r and last-start>=.999
        width.extend(map(len,lines))
        cps.append(len(' '.join(lines))/(last-start))
        previous=last
    assert len(cps)==33 and max(cps)<=20 and max(width)<=42
    stats.update(captions=len(cps),max_chars_per_second=round(max(cps),2),max_line_chars=max(width))
    quiet_blocks=set(stats['music_below_minus55dBFS_halfseconds'])
    assert not any(t+.5 in quiet_blocks and t+1 in quiet_blocks for t in quiet_blocks), 'Music dip exceeds one second'
    print(json.dumps(stats,indent=2))

if __name__=='__main__':
    check()
