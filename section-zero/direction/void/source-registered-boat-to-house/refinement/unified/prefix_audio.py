"""Replace only the selected early narration packets over original score and stereo bed."""
import json
from pathlib import Path

import numpy as np
from scipy.signal import correlate

from continue_direction import RATE, level, pcm, soften, underscore


PATCHES=(("57",),("64","65"),("67b","68"))
STEMS={"57":57,"64":64,"65":65,"67b":167,"68":68}
SPEECH_START={"57":.25,"64":.30,"65":.29,"67b":.28,"68":.25}
AAC=1024
COMP_FROM_MUSIC=(9137-9069)/30


def chunks(raw):
    at=0
    while at<len(raw):
        assert raw[at]==255 and raw[at+1]&0xf0==0xf0,at
        size=((raw[at+3]&3)<<11)+(raw[at+4]<<3)+(raw[at+5]>>5)
        assert size>7 and at+size<=len(raw)
        yield raw[at:at+size]
        at+=size


def restore_music(old,music,source_point):
    # Fit the music to the actual stereo difference before rebuilding its center.
    # The premixed narration is essentially centered. Preserve the decoded side.
    shift=round(RATE*.38)
    fitting=music[source_point-shift:source_point+len(old)+shift]
    sample=fitting[:,0]-fitting[:,1]
    side=(old[:,0]-old[:,1])*.50
    align=int(np.argmax(correlate(sample,side*2,mode="valid",method="fft")))
    fitted=fitting[align:align+len(old)]
    fitting_side=fitted[:,0]-fitted[:,1]
    corr=float(np.corrcoef(side*2,fitting_side)[0,1])
    gain=float(np.dot(2*side,fitting_side)/np.dot(fitting_side,fitting_side))
    assert corr>.82 and .68<gain<1.23,(corr,gain)
    mono=fitted.mean(axis=1)*gain
    return np.column_stack((mono+side,mono-side)),round(corr,4),round((align-shift)/RATE,6)


def find_word_tail(words,line):
    normalize=lambda x:''.join(ch for ch in x.lower() if ch.isalnum())
    final=normalize(line.split()[-1])
    for word in words[::-1]:
        if normalize(word["word"])==final and word.get("conf",0)>.50:
            return word["end"]
    raise ValueError(("Unconfirmed prefix voice ending",line,words[-5:]))


def replace_audio(parts,root,base,master,render,encode):
    if not (root/"prefix-patches.json").is_file():
        return parts,[]
    data=json.loads((root/"prefix-patches.json").read_text())
    timing=json.loads((root/"voice-timing.json").read_text())
    score=underscore(master,239)
    old=pcm(base)
    reference=level(pcm(master,297.9,300.9))
    evidence=[]
    for slot,section in enumerate(PATCHES):
        first=data[section[0]]
        last=data[section[-1]]
        lo=int((first["start"]-.19)*RATE/AAC)+1
        hi=int((last["start"]+last["duration"]-.10)*RATE/AAC)+1
        a=(lo-1)*AAC
        b=(hi-1)*AAC
        original=old[a:b].copy()
        recovered,corr,lag=restore_music(original,score,a+round(COMP_FROM_MUSIC*RATE))
        edge=round(.058*RATE)
        change=np.ones(len(recovered))
        ramp=np.linspace(0,1,edge)
        change[:edge]=ramp
        change[-edge:]=ramp[::-1]
        rebuilt=original*(1-change[:,None])+recovered*change[:,None]
        for k in section:
            record=data[k]
            index=STEMS[k]
            path=root/"takes"/f"voice{index}.wav"
            recognized=timing[str(index)]
            raw_start=max(0.,recognized[0]["start"]-.12)
            last_word=find_word_tail(recognized,record["line"])
            end=min(last_word+.23,record.get("manual_end",100.0))
            stem=pcm(path,raw_start,end).copy()
            soften(stem,round(.019*RATE))
            stem*=min(.77/max(.001,abs(stem).max()),reference/max(.001,level(stem)))
            onset=round((record["start"]+SPEECH_START[k])*RATE)-a
            end_space=(record["duration"]-SPEECH_START[k])-len(stem)/RATE
            assert end_space>=.17,(k,end_space)
            assert onset>edge and onset+len(stem)<len(rebuilt)-edge,(k,onset,len(stem),len(rebuilt))
            rebuilt[onset:onset+len(stem)]+=stem
        assert float(abs(rebuilt).max())<.97
        encoded=encode(rebuilt.astype("f4"),render/f"prefix-passage-{slot}")
        replacement=list(chunks(encoded))[1:1+hi-lo]
        assert len(replacement)==hi-lo
        parts[lo:hi]=replacement
        evidence.append({"beats":list(section),"start":a/RATE,"end":b/RATE,
                         "first_packet":lo,"last_packet_exclusive":hi,
                         "packets_replaced":hi-lo,"old_score_stereo_correlation":corr,
                         "score_offset_seconds":lag})
    return parts,evidence
