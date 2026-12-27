"""Check the local 48 kHz edit and its AAC deliverable. Run python check07.py."""
import difflib, hashlib, json, re, subprocess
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
    reviewed={
        'Unit-07.txt': '6893ab3cf44604295500a560c09a52d6b0e3a884bf6f4d1f0eefe86624989c3c',
        'Unit-07.wav': 'f1ae47f03f0fbfff010d1ebeef2ce594c8ef41b39df63871e7123ca2195e1067',
        'Unit-07-voice.wav': '3c906fffaa4ed3166d728a21030f7b947fbf94270c56fd96180c73e2d5d5b3a5',
        'Unit-07.m4a': 'd2574063713ec3b1abefc6f257a18984bf17b5f005fe536e5829219dcecb40cd',
        'Unit-07.srt': 'f7db93b1efa8b6239cce87bbd50d78bb56208f8a8a5bfb51a5f7ac84edc58d8f',
        'cues07.json': 'f2b02e87e7b75aafab36c13338e2857e18720de18424b8a4a36ca55438fe70bd',
    }

    for name,fingerprint in reviewed.items():
        assert digest(name)==fingerprint, 'R5 lock differs in '+name
    assert stats['words']==264 and len(speech)==22 and len(a)==5344000 and end==5287920
    assert [e['start_sample'] for e in timeline['beats']]==[24000, 367200, 722400, 1053600, 1173600, 1372800, 1708800, 1898400, 2177280, 2378400, 2642400, 2878560, 3096960, 3359520, 3559680, 3799680, 3996960, 4206720, 4402560, 4612800, 4824000, 5087040]
    assert [e['id'] for e in timeline['beats']]==['B065.1', 'B065.2', 'B066', 'B066.1', 'B066.2', 'B067', 'B067.1', 'B068', 'B068.1', 'B068.2', 'B068.3', 'B070', 'B076', 'B071', 'B071.1', 'B073', 'B074', 'B078', 'B081', 'B081.1', 'B082', 'B079']

    assert 'roughly toward the idea of a home' in speech[1] and 'houseness.' in speech[1]
    assert 'Cabin. Cottage. Mansion.' in speech[2] and 'cave' in speech[3]
    assert 'How big a place' in speech[5] and 'What era' in speech[5]
    assert 'castle and a palace' in speech[7] and 'suggest defense?' in speech[9]
    assert speech[11] == "Let's try another question. What might each place be built from?"
    assert 'A cabin might suggest wood.' in speech[12]
    assert 'Houseness.' in speech[13] and 'Patrol.' in speech[16]
    assert speech[14] == "Those smaller steps give us directions for wood, stone, and brick."
    assert gaps[11]>.85 and gaps[14]>1.2
    assert 'Change the question' in speech[17] and 'concept space.' in speech[-1]
    assert gaps[3]>=1.15 and gaps[8]>=1.20
    q_gaps=[]
    for cue,answer in zip(timeline['beats'][18:21],['Wood,','Bricks,','Patrol.'],strict=True):
        w=cue['words']
        k=next(i for i,a1 in enumerate(w) if a1['word'].endswith('?'))
        assert w[k+1]['word']==answer
        q_gaps.append(round(w[k+1]['start']-w[k]['end'],3))
    assert min(q_gaps)>=.7 and min(gaps[18:20])>.9
    stats.update(closing_question_answer_gaps_s=q_gaps)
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

    assert comparison['current_mix_sha256']==timeline['sha256'] and comparison['same_music_source']
    assert [c['id'] for c in comparison['cues'] if c['edit_identical_to_R4']]==['B079']
    assert comparison['cues'][-1]['start_shift_samples']==26*48000
    assert comparison['identical_raw_music_prefix_samples_per_channel']==4192000
    assert comparison['unmodified_gain_automation_through_s']==80.8 and comparison['post_mix_rounding_max_abs_s16']<=1
    edits=json.loads((p/'edits.json').read_text())
    asr=json.loads((p/'voice-check.json').read_text())
    assert asr['mix_sha256']==timeline['sha256']==json.loads((p/'rhythm.json').read_text())['summary']['mix_sha256']
    for b,src,voice in zip(specs['beats'],edits['edits'],asr['takes'],strict=True):
        assert b['id']==src['id']==voice['id'] and voice['script']==b['text']
        assert voice['sha256']==b['sha256']==src['sha256']
        assert digest(src['source'])==src['source_sha256']
    assert sum(t['ctc_word_count'] for t in asr['takes'])==stats['words']+1   # high-rise
    assert all(take['review'] for take in asr['takes'] if take['differences'])
    stats['asr_exact_cues']=sum(not t['differences'] for t in asr['takes'])
    stats['asr_reviewed_cues']=[t['id'] for t in asr['takes'] if t['differences']]
    secondary=json.loads((p/'asr-small.json').read_text())['clips']
    def terms(s):
        s=re.sub(r"\b(boat|house)[ -]ness\b",r"\1ness",s.lower())
        s=re.sub(r"\bhigh[ -]rise\b","high-rise",s)
        s=re.sub(r"\bhouse[ -]boat\b","houseboat",s)
        return re.findall("[a-z]+(?:'[a-z]+)?(?:-[a-z]+)?",s)
    def differences(a,b):
        a=terms(a);z=terms(b)
        ops=difflib.SequenceMatcher(None,a,z,autojunk=False).get_opcodes()
        return [dict(script=' '.join(a[i:j]),decode=' '.join(z[k:l]))for op,i,j,k,l in ops if op!='equal']
    def matched(a,b):
        a=terms(a);b=terms(b);return sum(x.size for x in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks())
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

    assert differences(review['script'],review['text'])==review['differences']
    stats['decoded_aac_words_matching']=matched(review['script'],review['text'])
    assert stats['decoded_aac_words_matching']==review['exact_words']>=len(target)-3
    assert sum(g['script_words'] for g in review['groups'])==len(target)
    stats['aac_alignment_differences']=review['differences']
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
    assert len(cps)==44 and max(cps)<=20 and max(width)<=42
    stats.update(captions=len(cps),max_chars_per_second=round(max(cps),2),max_line_chars=max(width))
    quiet_blocks=set(stats['music_below_minus55dBFS_halfseconds'])
    assert not any(t+.5 in quiet_blocks and t+1 in quiet_blocks for t in quiet_blocks), 'Music dip exceeds one second'
    print(json.dumps(stats,indent=2))

if __name__=='__main__':
    check()
