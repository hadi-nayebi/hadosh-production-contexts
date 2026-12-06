"""Patch the approved Direction review and append one voiced teaching beat."""
import argparse
import json
import math
from pathlib import Path
import subprocess as sp
import sys
import tempfile

import cv2 as cv
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

import render as r
from concept_map import COLORS, LAYOUT
from language_space import language_scene
from text_calculator import phrase


RATE = 48000
FPS = 30
LOCK = 9137 / FPS
BASE_FRAMES = 17829
CUE_OFFSET = LOCK - 7
AUDIO_CUT = 335.
BEAT_FRAMES = 270
PLAN = Path(__file__).with_name("calculator-beats.json")
API = (r.arrow, r.line, r.circle, r.glow, r.ease, r.blend)


def invoke(*args, **kwargs):
    return sp.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)],
                  check=True, **kwargs)


def pcm(media, start=0.0, end=None, audio_filter="anull"):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(media)]
    if end is not None:
        cmd += ["-t", str(end-start)]
    cmd += ["-vn", "-ac", "2", "-ar", str(RATE), "-af", audio_filter, "-f", "f32le", "-"]
    return np.frombuffer(sp.check_output(cmd), "<f4").reshape(-1, 2)


def level(samples):
    voiced = np.max(abs(samples), axis=1) > .12 * abs(samples).max()
    return np.sqrt(np.mean(samples[voiced] ** 2))


def underscore(master, length):
    """Align the same production score with the existing workshop mix."""
    audio_filter = "highpass=f=48,equalizer=f=1600:t=o:w=1.5:g=-2"
    source = pcm(r.D / "score.mp3", 117., 117.+length+4, audio_filter)
    if len(source) < round((length+4)*RATE):
        extra = pcm(r.D / "score.mp3", 42., 42.+length+8-len(source)/RATE, audio_filter)
        overlap = 2 * RATE
        blend = np.linspace(0, 1, overlap)[:, None]
        source = np.concatenate((source[:-overlap], source[-overlap:]*(1-blend)
                                 + extra[:overlap]*blend, extra[overlap:]))
    reference = pcm(master, 301.5, 302.1)
    side = reference[:, 0] - reference[:, 1]
    source_side = source[:3*RATE, 0] - source[:3*RATE, 1]
    lag = int(np.argmax(correlate(source_side, side, mode="valid", method="fft")))
    matched = source_side[lag:lag+len(side)]
    assert np.corrcoef(matched, side)[0, 1] > .95
    gain = (side @ matched) / (matched @ matched)
    start = lag + round((9069/FPS-301.5)*RATE)
    return source[start:start+round(length*RATE)] * gain


def soften(samples, fade_samples):
    ramp = np.linspace(0, 1, fade_samples)[:, None]
    samples[:fade_samples] *= ramp
    samples[-fade_samples:] *= ramp[::-1]


def align_words(timing, line):
    # Use the exact authored spelling and punctuation with the verified word boundaries.
    # Where the recognizer combines adjacent syllables, retain its measured span.
    from difflib import SequenceMatcher
    import re

    def normalize(word):
        return re.sub(r"\W", "", word.lower())
    spoken = [w["word"] for w in timing]
    authored = line.split()
    result = []
    matcher = SequenceMatcher(None, list(map(normalize, spoken)), list(map(normalize, authored)),
                              autojunk=False)
    for tag, i, j, m, n in matcher.get_opcodes():
        if tag == "equal":
            result.extend(dict(timing[i+k], word=authored[m+k]) for k in range(j-i))
        elif n > m:
            start = timing[min(i, len(timing)-1)]["start"]
            end = timing[min(max(i, j-1), len(timing)-1)]["end"]
            edges = np.linspace(start, end, n-m+1)
            result.extend({"word": word, "start": a, "end": b}
                          for word, a, b in zip(authored[m:n], edges[:-1], edges[1:]))
    return result


def retime_take(media, timing, start, end, reference):
    first = max(0., timing[0]["start"]-.055)
    last = min(float(sp.check_output(["ffprobe", "-v", "error", "-show_entries",
                                    "format=duration", "-of", "csv=p=0", media])),
               timing[-1]["end"]+.055)
    speed = max(1., (last-first)/(end-start))
    assert speed < 1.25, (media, speed)
    samples = pcm(media, first, last, f"atempo={speed:.8f}").copy()
    soften(samples, 115)
    samples *= min(.82/abs(samples).max(), reference/level(samples))
    words = [dict(w, start=round(start+(w["start"]-first)/speed-CUE_OFFSET, 3),
                  end=round(start+(w["end"]-first)/speed-CUE_OFFSET, 3)) for w in timing]
    return samples, words


def edit_sound(previous, master, takes, scratch):
    base = BASE_FRAMES / FPS
    end = (BASE_FRAMES+BEAT_FRAMES) / FPS
    first_src = 9069/FPS
    score = underscore(master, end-first_src)
    original = pcm(previous)[:round(base*RATE)]
    # Old soundtrack and original AAC packets survive through the first editable passage.
    offset_packets = math.floor(AUDIO_CUT*RATE/1024) + 1
    offset_sample = (offset_packets-1)*1024
    mixed = np.pad(original[offset_sample:], ((0, round(end*RATE)-len(original)), (0, 0)))
    bed = np.zeros((round(end*RATE), 2), dtype=score.dtype)
    bed[round(first_src*RATE):round(first_src*RATE)+len(score)] = score
    parent_rows = json.loads((r.D / "review-word-timing.json").read_text())
    plan = json.loads(PLAN.read_text())
    alignment = json.loads((takes / "take-timing.json").read_text())
    starts = dict(zip(r.ids, LOCK+r.starts))
    windows = {
        "49": (starts["49"], starts["49a"], 336.04, 343.34),
        "67b": (starts["67b"], starts["68"], 523.35, 530.77),
        "68": (starts["68"], starts["69"], 531.90, 538.85),
        "70": (starts["70"], starts["71"], 545.84, 552.04),
        "71": (starts["71"], starts["72"], 552.86, 558.60),
        "77": (base-.15, end, base+.55, end-1.1),
    }
    ref = level(pcm(master, 297.9, 300.9))
    for beat, (replace_start, replace_end, start, finish) in windows.items():
        a, b = (round(t*RATE) for t in (replace_start, replace_end))
        old = mixed[a-offset_sample:b-offset_sample]
        fade = round(.10*RATE)
        ramp = np.linspace(0, 1, fade)[:, None]
        new = bed[a:b].copy()
        new[:fade] = old[:fade]*(1-ramp)+new[:fade]*ramp
        if beat != "77":
            new[-fade:] = new[-fade:]*(1-ramp)+old[-fade:]*ramp
        line = plan[beat]["line"]
        timing = align_words(alignment[beat], line)
        sample, words = retime_take(takes/f"take-{beat}.wav", timing, start, finish, ref)
        k = round(start*RATE)-a
        assert k+len(sample)<=len(new), beat
        new[k:k+len(sample)] += sample
        mixed[a-offset_sample:b-offset_sample] = new
        row = {"beat": beat, "line": line, "start": round(start-CUE_OFFSET, 5), "words": words}
        if beat == "77":
            parent_rows.append(row)
        else:
            index = next(i for i,row in enumerate(parent_rows) if row["beat"] == beat)
            parent_rows[index] = row
    assert abs(mixed).max()<.97
    wavfile.write(scratch/"new.wav", RATE, mixed)
    invoke("-i", previous, "-map", "0:a", "-frames:a", offset_packets,
           "-c", "copy", "-f", "adts", scratch/"prefix.aac")
    invoke("-i", scratch/"new.wav", "-c:a", "aac", "-b:a", "192k",
           "-f", "adts", scratch/"tail.aac")
    tail = (scratch/"tail.aac").read_bytes()
    prime = ((tail[3]&3)<<11)+(tail[4]<<3)+(tail[5]>>5)
    (scratch/"sound.aac").write_bytes((scratch/"prefix.aac").read_bytes()+tail[prime:])
    (scratch/"review-word-timing.json").write_text(json.dumps(parent_rows))
    sp.run([sys.executable, r.D/"review_captions.py"], cwd=scratch, check=True)
    return parent_rows[-1]


def extend_picture(previous, scratch, row):
    cap=cv.VideoCapture(str(previous))
    cap.set(cv.CAP_PROP_POS_FRAMES, BASE_FRAMES-1)
    ok,last=cap.read()
    cap.release()
    assert ok
    phrase_start = next(w["start"] for w in row["words"] if w["word"]=="The")
    phrase_start += CUE_OFFSET - BASE_FRAMES/FPS
    symbols = row["words"][-1]["end"] + CUE_OFFSET - BASE_FRAMES/FPS + .17
    command = ["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24",
               "-s","1280x720","-r","30","-i","-","-an","-c:v","libx264","-bf","0",
               "-crf","15","-preset","fast","-x264-params","repeat-headers=1","-threads","4","-pix_fmt","yuv420p",
               "-video_track_timescale","15360",str(scratch/"extension.mp4")]
    encoder=sp.Popen(command,stdin=sp.PIPE)
    for i in range(BEAT_FRAMES):
        t=i/FPS
        view=language_scene(r.void.copy(),77,t/(BEAT_FRAMES/FPS),LAYOUT,COLORS,API)
        opacity=r.ease(t,.04,.44)
        if opacity<1:
            view=cv.addWeighted(last,1-opacity,view,opacity,0)
        phrase(view,t,phrase_start,symbols,r.ease,r.arrow)
        encoder.stdin.write(view.tobytes())
    encoder.stdin.close()
    assert encoder.wait()==0
    invoke("-i",previous,"-map","0:v","-c","copy",scratch/"base.mp4")
    listing=f"file 'base.mp4'\nduration {BASE_FRAMES/FPS:.9f}\nfile 'extension.mp4'\n"
    (scratch/"concat.txt").write_text(listing)
    invoke("-f","concat","-auto_convert","0","-safe","0","-i",scratch/"concat.txt","-c:v","copy",
           scratch/"picture.mp4")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("previous",type=Path)
    cli.add_argument("workshop_master",type=Path)
    cli.add_argument("takes",type=Path)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        scratch=Path(tmp)
        row=edit_sound(args.previous,args.workshop_master,args.takes,scratch)
        extend_picture(args.previous,scratch,row)
        samples=(BASE_FRAMES+BEAT_FRAMES)*1600
        bsf=f"aac_adtstoasc,setts=time_base=1/48000:pts=(N-1)*1024:dts=(N-1)*1024:duration=min(1024\\,{samples}-(N-1)*1024)"
        invoke("-i",scratch/"picture.mp4","-f","aac","-i",scratch/"sound.aac",
               "-itsoffset",f"{CUE_OFFSET:.9f}","-i",scratch/"Direction-review.srt",
               "-map","0:v","-map","1:a","-map","2:s","-c","copy","-c:s","mov_text",
               "-bsf:a",bsf,"-disposition:s:0","0","-movflags","+faststart",args.output)
        args.output.with_suffix(".timing.json").write_text((scratch/"review-word-timing.json").read_text())


if __name__=="__main__":
    main()
