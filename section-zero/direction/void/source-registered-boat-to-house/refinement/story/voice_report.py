"""Locate the exact dry narration samples and report the audible timing budget."""
import json
from pathlib import Path
import sys
import wave

import numpy as np

timing_path=Path(sys.argv[1])
plan=json.loads(timing_path.read_text())
beats={}
end_previous=None
gaps={}
for k,q in plan.items():
    wp=q['words']
    audio=timing_path.parent/'takes'/f'voice{k}.wav'
    with wave.open(str(audio),'rb') as take:
        rate=take.getframerate()
        assert take.getnchannels()==1
        first=round(q['source_start']*rate)
        last=min(round(q['source_end']*rate),take.getnframes())
        take.setpos(first)
        samples=np.frombuffer(take.readframes(last-first),'<i2')
    assert rate==48000 and q['speed']==1.
    assert abs(samples.astype(float)).max()>100
    import hashlib
    digest=hashlib.sha256(audio.read_bytes()).hexdigest()
    offset=q['offset']+wp[0]['start']
    if end_previous is not None:
        gaps[k]=round(offset-end_previous,3)
        assert 0.35<gaps[k]<4.5,(k,gaps[k])
    end_previous=q['offset']+wp[-1]['end']
    beats[k]={'source_file':audio.name,'source_sha256':digest,'sample_rate':rate,'speed':q['speed'],
              'first_sample':first,'end_sample_exclusive':last,
              'spoken_onset':round(wp[0]['start'],3),
              'spoken_release':round(wp[-1]['end'],3),
              'held_after_word_release':round(q['seconds']-wp[-1]['end'],3)}
print(json.dumps({'beats':beats,'join_speech_gaps_seconds':gaps,
                  'longest_join':max(gaps,key=gaps.get),
                  'purposeful_holds':{'76':'Wait for the hidden word.',
                                      '95':'Hold the first answer for bank as the camera moves.'}},indent=2))
