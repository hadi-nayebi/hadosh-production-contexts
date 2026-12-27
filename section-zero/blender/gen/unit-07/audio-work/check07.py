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
    # The boat callback poses the problem. The next cue must keep the reason
    # for comparing materials, including the economic and durability terms.
    assert specs['beats'][1]['id']=='B067' and 'Speed helped us tell boats apart.' in speech[1]
    assert specs['beats'][2]['id']=='B068' and 'a third number for material' in speech[2]
    assert "Wood, brick, or stone can affect a home's price and durability." in speech[2]
    assert hashlib.sha256((p/'Unit-07.txt').read_bytes()).hexdigest()=='be4ec9e533878bf3228ecf579f3799f24772d7f44f47a4031b2dc7538974c50c'
    assert stats['words']==232 and len(speech)==13 and len(a)==4096000 and end==3951164
    assert [e['start_sample'] for e in timeline['beats']][1:5]==[386160,742080,1027180,1348800]
    assert timeline['beats'][1]['after_s']>=1.2
    comparison=json.loads((p/'continuity.json').read_text())
    assert comparison['current_mix_sha256']==timeline['sha256'] and comparison['music_source_and_envelope_unchanged']
    assert [c['id'] for c in comparison['cues'] if not c['edit_identical_to_R2']]==['B067','B068']
    assert comparison['first_changed_sample']>=386160 and comparison['last_changed_sample']<1299861
    assert comparison['post_mix_rounding_max_abs_s16']<=1
    edits=json.loads((p/'edits.json').read_text())
    asr=json.loads((p/'voice-check.json').read_text())
    assert asr['mix_sha256']==timeline['sha256']==json.loads((p/'rhythm.json').read_text())['summary']['mix_sha256']
    for b,src,voice in zip(specs['beats'],edits['edits'],asr['takes'],strict=True):
        assert b['id']==src['id']==voice['id'] and voice['script']==b['text']
        assert voice['sha256']==b['sha256']==src['sha256']
        assert hashlib.sha256((p/src['source']).read_bytes()).hexdigest()==src['source_sha256']
    assert sum(t['ctc_word_count'] for t in asr['takes'])==stats['words']
    assert all(e['tempo']==1 for e in edits['edits'][1:3])
    assert all(take['review'] for take in asr['takes'] if take['differences'])
    stats['asr_exact_cues']=sum(not t['differences'] for t in asr['takes'])
    stats['asr_reviewed_cues']=[t['id'] for t in asr['takes'] if t['differences']]
    secondary=json.loads((p/'asr-small.json').read_text())['clips']
    letters=lambda s: re.sub('[^a-z]','',s.lower())
    for clip, beat in zip(secondary, specs['beats'], strict=True):
        assert clip['id']==beat['id'] and clip['source_sha256']==beat['sha256']
        assert clip['word_letters_equal']==(letters(clip['text'])==letters(beat['text']))
    assert all(row['word_letters_equal'] for row in secondary[1:3])
    stats['small_en_exact_cues']=sum(row['word_letters_equal'] for row in secondary)
    stats['small_en_reviewed_cues']=[row['id'] for row in secondary if not row['word_letters_equal']]
    def parse(stamp):
        h,m,s,ms=map(int,re.split('[:,]',stamp))
        return h*3600+m*60+s+ms/1000
    previous=0
    cps=[];width=[]
    for i,block in enumerate(srt):
        no,interval,*lines=block.splitlines()
        start,last=map(parse,interval.split(' --> '))
        assert int(no)==i+1 and 1<=len(lines)<=2 and previous<=start<last<=len(a)/r
        width.extend(map(len,lines))
        cps.append(len(' '.join(lines))/(last-start))
        previous=last
    assert len(cps)==26 and max(cps)<=20 and max(width)<=42
    stats.update(captions=len(cps),max_chars_per_second=round(max(cps),2),max_line_chars=max(width))
    quiet_blocks=set(stats['music_below_minus55dBFS_halfseconds'])
    assert not any(t+.5 in quiet_blocks and t+1 in quiet_blocks for t in quiet_blocks), 'Music dip exceeds one second'
    print(json.dumps(stats,indent=2))

if __name__=='__main__':
    check()
