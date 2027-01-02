"""Build the editable Chapter 2 stems from the original sources, then sum once.

Usage: python audio11/rebuild.py [--frames 12470] [--out DIRECTORY]
Environment: Python 3.12, NumPy, SciPy and FFmpeg with FLAC.
The score clock is anchored to the existing Chapter 3 transition, in samples.
New voice takes are integrated at 48 kHz with no resampling or speed changes.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import subprocess as sp
import tempfile
import wave

import numpy as np
from scipy import ndimage, signal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RATE = 48000
FPS = 30
SPF = RATE // FPS
R6_FRAMES = 13024
FRAMES = 12470
U7_START = 172.3
U8_ONSET = 15588640       # R6 first phoneme of B079.1
U8_IN = 324 * RATE        # in quiet gap before B079.1
END_SAMPLE = 22107462     # end-exclusive in Workshop.mp3 at 48 kHz
EXPECTED = {
    "Workshop.mp3": "bd790d65a86d6d8cbf12058e22f1b5c1d1b2e48433bbfeb807edea9d20235dc5",
    "Narration.flac": "462b06124f634bf962c5d515d1a327febba81b9d1bc1c64682dfb3b0e0ea6c38",
    "Voice.flac": "ed40efbd760a604683d4f981634720f91d89b59139766384fd25a21ba79e8b90",
    "cues.json": "06fadf7c6457ddb08a70a1e56bb2f7a99f1f5ae88333c19d6ae270335cd69110",
    "cues.csv": "5e043ff824118cb9e54267e7c25e0e473cc504ab14734c4179a479b5173be032",
    "read.txt": "a2a86d59c7863f911865604115d63faee5f5ae7ceae3a006be26ef6942725e46",
    "words.txt": "8b69f431eacfe9b4aa267fd66840bf625dfa357e2d9303c6acebe2a7fbd7e017",
}

def find_file(*names):
    for name in names:
        obj = ROOT / name
        if obj.is_file():
            return obj
    raise FileNotFoundError(names)

def sound_folder():
    """Locate the single delivery copy of the soundtrack."""
    return find_file("final11/sound/Chapter.flac", "work/final11/sound/Chapter.flac",
                     "audio11/sound/Chapter.flac").parent

def audio_sources():
    media = find_file("in2/sound/media/Workshop.mp3", "r2/sound/media/Workshop.mp3",
                      "sound/media/Workshop.mp3").parent
    six = find_file("work/final6/cues.json", "final6/cues.json").parent
    script = find_file("source8/study11/words.txt", "study11/words.txt").parent
    files = [media / "Workshop.mp3", media / "Narration.flac", media.parent / "cues.csv",
             six / "sound/Voice.flac", six / "cues.json", script / "read.txt", script / "words.txt"]
    for f in files:
        require(digest(f) == EXPECTED[f.name], f"{f} differs from its source receipt")
    return {f.name: f for f in files}

def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()

def hash_pcm(x):
    return hashlib.sha256(memoryview(np.ascontiguousarray(x))).hexdigest()

def require(condition, failure):
    if not condition:
        raise ValueError(str(failure))

def sample(t):
    return round(t * RATE)

def sec(s):
    return round(s / RATE, 6)

def put_text(path, s):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".partial")
    tmp.write_text(s.strip() + "\n", encoding="utf8")
    os.replace(tmp, path)

def put_json(path, obj):
    put_text(path, json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False))

def decode(path, first, last, channels=1, kind="s16le"):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "1",
           "-i", str(path), "-map", "0:a:0", "-af", f"atrim=start_sample={first}:end_sample={last}",
           "-ar", str(RATE), "-ac", str(channels), "-f", kind, "-"]
    dtype = "<i2" if kind == "s16le" else "<f4"
    return np.frombuffer(sp.check_output(cmd), dtype).reshape(last-first, channels)

def write_lossless(path, x):
    require(x.dtype == np.dtype("<i2") and x.ndim == 2, path)
    n, channels = x.shape
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as t:
        tmp = Path(t) / path.name
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "1",
               "-y", "-f", "s16le", "-ar", str(RATE), "-ac", str(channels), "-i", "-",
               "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact",
               "-c:a", "flac", "-compression_level", "5", str(tmp)]
        sp.run(cmd, input=x.tobytes(), check=True)
        require(np.array_equal(x, decode(tmp, 0, n, channels)), f"Lossless readback failed for {tmp.name}")
        os.replace(tmp, path)
    return dict(sha256=digest(path), pcm_sha256=hash_pcm(x), channels=channels,
                samples_per_channel=n, peak=int(np.max(abs(x.astype("i4")))))

def ramp(n):
    return np.sin(np.linspace(0, np.pi/2, n, dtype="f"))**2

def db(value):
    return float(10*np.log10(max(1.e-15, value)))

def level(pcm):
    return db(np.mean((pcm.astype("d")/32768.)**2))

def correlation(x, y):
    x = x.astype("d")
    y = y.astype("d")
    return float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()))

def envelope(raw, frames):
    """R5's smooth automation, on the recording's 100 ms grid."""
    head = ((frames - 11608) * SPF) % 4800
    n = (len(raw) - head) // 4800
    env = np.empty(n)
    for i in range(n):
        z = raw[head+i*4800:head+(i+1)*4800]
        env[i] = (z*z).mean()
    profile = 10*np.log10(np.maximum(1.e-11, ndimage.gaussian_filter1d(env, 18)))
    gain = ndimage.gaussian_filter1d(np.clip(-24.2-.72*(profile+19.2), -29.2, -17.9), 7)
    return head + (np.arange(n)+.5)*4800, gain

def make_score(source, frames, destination):
    """One contiguous decode of the supplied performance. No loop or transport change."""
    n = frames * SPF
    start = END_SAMPLE - n
    require(0 <= start < 3534662, "Outside original score coverage")
    raw = decode(source, start, END_SAMPLE, 2, "f32le")
    bed = raw.copy()
    xp, gain = envelope(raw, frames)
    for i in range(0, n, RATE):
        j = min(n, i+RATE)
        bed[i:j] *= (10**(np.interp(np.arange(i,j),xp,gain)/20.))[:,None]

    # A short, smooth standalone attack. No second starting point of the score.
    attack = sample(.18)
    bed[:attack] *= ramp(attack)[:,None]
    # Preserve the studio's stereo room return during the quietest release.
    # This send is added to the moving bed, never substituted for it.
    lo, hi = (3534662-start + sample(x) for x in (180,189))
    room = bed[lo:hi].copy()
    tail = np.zeros_like(room)
    for delay, weight, stereo in ((1.717,.37,1), (2.173,.34,-1), (2.863,.28,1), (3.437,.25,-1)):
        d = sample(delay)
        tail[d:] += room[:-d,::stereo]*weight
    w = np.r_[ramp(sample(4.9)), np.ones(sample(.8)), 1-ramp(sample(3.3))]
    bed[lo:hi] += w[:,None]*tail
    # Match the exit sample clock and gain handed to Chapter 3.
    t = 2*RATE
    g = np.interp(np.arange(-t,0)/RATE, [-2,-1,-.7,-.5,-.25,0], [.071,.074,.074,.073,.065,.0579])
    fader = ramp(t)[:,None]
    bed[-t:] = bed[-t:]*(1-fader) + raw[-t:]*g[:,None]*fader
    bed *= 32768.
    np.rint(bed, out=bed)
    require(bed.min() > -32768 and bed.max() < 32767, "Music saturation")
    x = bed.astype("<i2")
    del bed
    receipt = write_lossless(destination / "sound/Bed.flac", x)
    fits = []
    for left, right in ((attack,lo), (hi,n-t)):
        for i in range(left, right, RATE//4):
            j = min(right, i+RATE//4)
            ratio = 10**(np.interp(np.arange(i,j),xp,gain)/20.)
            pred = np.rint((raw[i:j].astype("d")*ratio[:,None]).astype("f")*32768.).astype("<i2")
            require(np.array_equal(pred, x[i:j]), f"Source mismatch at sample {i}")
            fits.append((i, correlation(raw[i:j], x[i:j])))
    where, minimum = min(fits,key=lambda p:p[1])
    block = RATE//20
    levels = [level(x[i:i+block]) for i in range(0,n,block)]
    require(min(levels) > -82 and minimum > .995, (min(levels), minimum))
    require(np.max(abs(np.diff(gain))) < .5, "Abrupt gain change")
    receipt.update(source=source.name, source_sha256=digest(source), frames=frames, sample_rate=RATE,
                   source_interval=[start,END_SAMPLE], output_interval=[0,n], stretch=False, loops=0,
                   startup_samples=attack, room_return=[lo,hi], exit_gain_samples=t,
                   direct_gain_samples=(lo-attack)+(n-t-hi),
                   max_gain_change_per_100ms_db=float(np.max(abs(np.diff(gain)))),
                   min_50ms_dbfs=min(levels), quietest_50ms_position=levels.index(min(levels))/20,
                   windows=len(fits), least_source_correlation=minimum, minimum_start=where)
    put_json(destination / "qa/score.json", receipt)
    return x


def clean_early_voice(arr, recording):
    """Remove residual print-through from the early reference-separated narration.

    Only the intervals below are treated. The same recording originally sat under
    these lines on two earlier clocks. A local soft mask removes energy at the
    matching frequencies. It is applied to the voice track only. Confirm the
    retained speech against the untouched cue recordings in make_outer_voice().
    """
    raw = arr.copy()
    changes = []
    # Chapter start and end times in seconds, old reference offset in samples.
    for a, b, offset in [(32.72,34.5,2977862), (60.96,61.85,2977862),
                         (71.85,72.82,2977862), (123.79,124.35,3534662),
                         (130.60,132.08,3534662), (148.48,149.89,3534662),
                         (157.22,158.19,3534662)]:
        start, end = sample(a), sample(b)
        ref = recording[start+offset:end+offset].mean(1)
        old = arr[start:end].astype("f") / 32768.
        fft = dict(nperseg=4096, noverlap=3584)
        X = signal.stft(old, **fft)[2]
        R = signal.stft(ref, **fft)[2]
        # Leave speech-dominated bins nearly untouched. Remove the broad quiet
        # tails and sidebands of the old underscore while keeping breath noise.
        mask = ndimage.gaussian_filter(abs(R), (.65,.65))
        silence = 1.e-14
        weight = abs(X)**2 / (abs(X)**2 + (.082*mask)**2 + silence)
        weight = ndimage.gaussian_filter(weight,(.35,.5))
        result = signal.istft(X*weight, **fft)[1][:len(old)]
        fade = sample(.035)
        m = np.ones_like(old)
        m[:fade] = ramp(fade)
        m[-fade:] = 1-ramp(fade)
        arr[start:end] = np.rint(32768.*(old+m*(result-old))).astype("<i2")
        changes.append(dict(start=a, end=b, source_offset=offset))
    # Quiet handles checked against the actual spectrum and voice by ear.
    gaps = []
    for a, b in [(32.71,32.885), (33.62,36.19), (60.95,61.225),
                 (123.66,124.323), (130.42,131.025)]:
        start, end = sample(a), sample(b)
        fade = sample(.035)
        require(np.max(np.abs(arr[start:end])) < 1500, (a,b,"Unexpected speech"))
        arr[start:start+fade] = np.rint(arr[start:start+fade]*(1-ramp(fade)))
        arr[end-fade:end] = np.rint(arr[end-fade:end]*ramp(fade))
        arr[start+fade:end-fade] = 0
        gaps.append(dict(start=a,end=b,before_dbfs=level(raw[start:end]),after_dbfs=level(arr[start:end])))
    return dict(voice_only_residual_mask=changes, silence_handles=gaps)

def make_outer_voice(src, frames):
    old = json.loads(src["cues.json"].read_text())
    with src["cues.csv"].open(encoding="utf-8-sig", newline="") as stream:
        original = [r for r in csv.DictReader(stream) if r["kind"] == "speech"]
    u6 = [dict(name=z["event"], text=z["text"], start=sec(int(z["start_sample"])),
               end=sec(int(z["stop_sample"]))) for z in original if 107.97 <= int(z["start_sample"])/RATE < 171.8]
    added = (frames - R6_FRAMES)*SPF
    before = [r for r in old if r["start"] < 107.97]+u6
    after = [dict(r, **{k:sec(sample(r[k])+added) for k in ("start","end")})
             for r in old if sample(r["start"]) >= U8_ONSET]
    require(len(before)==54 and len(u6)==22 and len(after)==15, "Cue count")
    # Start in a quiet passage unchanged between R6 and the original stem.
    cut = sample(107.00)
    stop = sample(171.80)
    original_voice = decode(src["Narration.flac"], 0, stop)[:,0]
    r6 = decode(src["Voice.flac"], 0, R6_FRAMES*SPF)[:,0]
    require(np.array_equal(r6[cut-RATE//4:cut+RATE//4], original_voice[cut-RATE//4:cut+RATE//4]),
            "Source mismatch at earlier original speech lead-in")
    require(np.max(abs(r6[U8_IN-2400:U8_IN+2400])) < 16, "Late seam in speech")
    v = np.zeros(frames*SPF, "<i2")
    v[:cut] = r6[:cut]
    v[cut:stop] = original_voice[cut:stop]
    v[U8_IN+added:] = r6[U8_IN:]
    music = decode(src["Workshop.mp3"], 0, 3534662+stop, 2, "f32le")
    first = v[:stop].copy()
    proof = clean_early_voice(v[:stop], music)
    del music
    scores = []
    for row in before:
        i, j = sample(row["start"]), sample(row["end"])
        scores.append((row["name"], correlation(first[i:j], v[i:j])))
    minimum = min(scores,key=lambda x:x[1])
    require(minimum[1] > .9995, ("Changed speech", minimum))
    proof.update(lowest_similarity_cue=minimum, r6_early_interval=[0,cut], original_interval=[cut,stop],
                 r6_sphere=[U8_IN,len(r6)], offset_samples=added,
                 sphere_PCM_exact=np.array_equal(v[U8_IN+added:],r6[U8_IN:]),
                 first_cues=len(before), original_cues=len(u6), sphere_cues=len(after),
                 minimum_voice_correlation=minimum[1], measured_cues=dict(scores))
    return before, after, v, proof

def read_wav(path):
    with wave.open(str(path), "rb") as handle:
        require((handle.getnchannels(), handle.getsampwidth(), handle.getframerate()) == (1,2,RATE),
                f"Expected PCM mono 48 kHz, 16 bit: {path}")
        v = np.frombuffer(handle.readframes(handle.getnframes()), "<i2")
        require(len(v) == handle.getnframes(), f"Truncated {path}")
        return v

def make_chapter_voice(src, frames, destination):
    before, after, v, proof = make_outer_voice(src, frames)
    take_path = find_file("voice11/takes.json")
    take_rows = json.loads(take_path.read_text())
    words = src["words.txt"].read_text().strip().splitlines()
    require(len(words) == len(take_rows) == 22, "Unit 7 take count")
    new, clips = [], []
    limit = sample(171.8)
    for num, (take, text) in enumerate(zip(take_rows,words), 1):
        key = f"U7.{num:02d}"
        require(take["name"] == key and take["text"] == text, f"Transcript mismatch in {key}")
        path = find_file(take["path"], "voice11/"+take["path"])
        require(path.resolve().is_relative_to(take_path.parent.resolve()), "Unexpected WAV path")
        x = read_wav(path)
        require(digest(path) == take["sha256"], f"Changed take {key}, refresh voice11/takes.json")
        first = sample(U7_START) + sample(take["start"])
        stop = first + len(x)
        require(abs(stop-sample(U7_START)-sample(take["end"])) <= 1, (key, "duration"))
        require(first >= limit and stop <= U8_IN+(frames-R6_FRAMES)*SPF, (key,"clip boundary",first,stop,limit))
        require(not v[first:stop].any(), (key,"voice overlap"))
        lead, tail = int(take["lead_samples"]), int(take["tail_samples"])
        require(lead+tail < len(x) and min(lead,tail) >= 0, (key,lead,tail))
        onset, end = first+lead, stop-tail
        v[first:stop] = x
        new.append(dict(name=key, text=text, start=sec(onset), end=sec(end)))
        clips.append(dict(name=key, source=path.relative_to(ROOT).as_posix(), file_sha256=digest(path),
                          header_samples=lead, tail_samples=tail, start_sample=first, stop_sample=stop))
        limit = stop

    rows = before + new + after
    for p, q in zip(rows, rows[1:]):
        require(p["start"] < p["end"] <= q["start"], (p,q))
    expected = " ".join(src["read.txt"].read_text().split())
    j = next(i for i,r in enumerate(rows) if r["name"]=="B059/01")
    k = next(i for i,r in enumerate(rows) if r["name"]=="B079.4/01")
    require(" ".join(z["text"] for z in rows[j:k+1])==expected, "Mismatch against original reading")
    require(len(rows)==len(set(c["name"] for c in rows))==91, "Cue names must be unique")
    require(new[10]["start"]-new[9]["end"] >= 1.48, "Leave room to guess")
    require(after[0]["start"]-new[-1]["end"] >= .75, "Leave room before sphere")
    require(abs(new[0]["start"]-U7_START)<.025, "Unit 7 first word")
    proof.update(takes=clips, number_of_cues=len(rows), frames=frames,
                 voice_manifest_sha256=digest(take_path), source_checksums=EXPECTED,
                 unit7_words=len(" ".join(words).split()), read_match=True)
    text = "\n\n".join(row["text"] for row in rows)
    paragraphs = []
    lead = ""
    for i, row in enumerate(rows[:j]):
        lead += (" " if lead else "") + row["text"]
        if i+1==j or rows[i+1]["name"].split("/")[0] != row["name"].split("/")[0]:
            paragraphs.append(lead)
            lead = ""
    paragraphs += src["read.txt"].read_text().strip().splitlines()
    paragraphs += [row["text"] for row in rows[k+1:]]
    require(" ".join(paragraphs) == text.replace("\n\n"," "), "Formatted text mismatch")
    put_text(destination / "Chapter-2.txt", "\n\n".join(paragraphs))
    put_text(destination / "Narration.txt", text)
    put_json(destination / "cues.json", rows)
    put_json(destination / "qa/conform.json", proof)
    return v, rows

def gain_window(cues, i, length):
    p = cues[i]
    x, y = sample(p["start"]), sample(p["end"])
    a = sample(cues[i-1]["end"]) if i else 0
    b = sample(cues[i+1]["start"]) if i+1 < len(cues) else length
    left, right = min(sample(.08), (x-a)//2), min(sample(.08), (b-y)//2)
    require(min(left,right)>0, f"Overlapping cue gain at {p['name']}")
    return x-left, x, y, y+right

def gain_curve(bounds, delta):
    a, x, y, b = bounds
    require(np.isfinite(delta) and -120 <= delta <= 24, "Gain must be between -120 dB and +24 dB")
    curve = np.r_[ramp(x-a), np.ones(y-x), 1-ramp(b-y)]
    return 1+(10**(delta/20.)-1)*curve

def take_levels(v, cues, values):
    """Apply non-overlapping per-line gains, smoothly ramped in surrounding gaps."""
    by_id = {r["name"]:i for i,r in enumerate(cues)}
    require(not set(values).difference(by_id), "Unknown cue in levels.json")
    for key, gain in values.items():
        i = by_id[key]
        bounds = gain_window(cues, i, len(v))
        segment = v[bounds[0]:bounds[-1]]
        w = segment*gain_curve(bounds,gain)
        require(np.max(abs(w)) < 32767, ("Cue too loud",key))
        segment[:] = np.rint(w)

def scale_pcm(pcm, db_gain):
    if db_gain == 0:
        return pcm
    w = np.rint(pcm.astype("f") * (10**(db_gain/20.)))
    require(np.max(abs(w)) < 32767, ("Level clips", db_gain))
    return w.astype("<i2")

def sum_stems(v, music, cues, destination, levels_path):
    levels = json.loads(levels_path.read_text())
    require(set(levels) == {"voice","bed","cues"}, "Unknown mixer setting")
    take_levels(v, cues, levels["cues"])
    v = scale_pcm(v,levels["voice"])
    music = scale_pcm(music,levels["bed"])
    mix = music.astype("i4")+v[:,None]
    require(np.max(abs(mix)) < 32767, "Clipping in chapter mix")
    c = destination/"sound"
    music_file = c/"Bed.flac"
    # The unedited music was already rendered and verified by make_score.
    if levels["bed"] != 0:
        write_lossless(music_file,music)
    receipt = dict(voice=write_lossless(c/"Voice.flac", v[:,None]),
                   bed=dict(sha256=digest(music_file),pcm_sha256=hash_pcm(music)),
                   master=write_lossless(c/"Chapter.flac",mix.astype("<i2")),
                   levels=levels, rate=RATE, frames=len(v)//SPF, ticks_per_frame=SPF,
                   cues_sha256=digest(destination/"cues.json"))
    put_json(destination/"qa/mix.json",receipt)
    return receipt

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--frames", type=int, default=FRAMES)
    a.add_argument("--out", type=Path, default=ROOT/"audio-render")
    a.add_argument("--levels", type=Path, default=HERE/"levels.json")
    options = a.parse_args()
    src = audio_sources()
    target = options.out.resolve()
    target.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=target) as temp:
        d = Path(temp)
        voice, cues = make_chapter_voice(src,options.frames,d)
        music = make_score(src["Workshop.mp3"],options.frames,d)
        receipt = sum_stems(voice,music,cues,d,options.levels)
        for f in sorted(d.rglob("*")):
            if f.is_file():
                p = target / f.relative_to(d)
                p.parent.mkdir(exist_ok=True, parents=True)
                os.replace(f,p)
    print("Chapter 2 audio verified", receipt["master"])

if __name__ == "__main__":
    main()
