#!/usr/bin/env python3
"""Prepare an offline, sample-locked dialogue guide or mix for Direction 10.

Python 3.11+, NumPy, FFmpeg with ebur128. Use private paths outside the repo.
Number the untouched wave files 01.wav through 09.wav. Pass the raw approved
JSON, a take folder and a NEW destination. No network inputs or time scaling.

  python3 sound_r3.py approved.json takes/ output/ --marks marks/
  python3 sound_r3.py approved.json takes/ output/ --model /local/whisper marks/

The second command runs an already-installed faster-whisper model offline.
It preserves its findings in a fresh marks directory even on review failures.
Listen for actual delivery errors, especially at every take ending. Correct a
misaligned time or a transcription error by listening to the recording. Never
fill a missing performance with expected words. Each NN.json has this shape:

  {"master_sha256":"...", "words":[{"word":"...", "start":0.1, "end":0.4}]}

Times are take-relative seconds, one measured span per printed word. For a
combined recognition like a number, mark the individual spoken words locally.
Optional --score selects the original owned workshop recording. It must cover
the full cut with one unbroken excerpt. The default score origin uses Unit 9 R2.
For a replacement cut, pass --prior-timing and --prior-exit with its measured
timing.json and Blender exit.json. With no score this builds a voice guide.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess as sp
from tempfile import TemporaryDirectory
import unicodedata
import wave

import numpy as np

FPS, SR, SPF = 30, 48000, 1600
BLOB = "b90c27c0f6ad69bd83305180d5096703aaddfdc8"
ENDS = (9, 20, 29, 38, 49, 59, 69, 76, 83)
HOLDS = {9, 20, 26, 33, 48, 50, 57, 60}
# Positions in the original 48 kHz stereo source count sample frames.
PRIOR_START = 22107462
R2_FRAMES = 90 * FPS
SCORE_START = PRIOR_START + R2_FRAMES * SPF
SCORE_SHA = "bd790d65a86d6d8cbf12058e22f1b5c1d1b2e48433bbfeb807edea9d20235dc5"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    with path.open("x", encoding="utf-8") as dst:
        json.dump(data, dst, ensure_ascii=False, indent=2, allow_nan=False)
        dst.write("\n")


def prior_frames(timing):
    """Validate the measured clock delivered alongside a replacement Unit 9."""
    if timing is None:
        return R2_FRAMES
    mark = load(timing)
    frames = mark.get("frames")
    require(type(frames) is int and frames >= 5 * FPS
            and mark.get("performance") == "measured" and mark.get("fps") == FPS
            and mark.get("sample_rate") == SR and type(mark.get("samples")) is int
            and mark["samples"] == frames * SPF, "Wrong preceding performance clock")
    return frames


def score_clock(timing=None, exit_file=None):
    """Match the picture export and measured audio before choosing the first sample."""
    require((timing is None) == (exit_file is None),
            "Supply both --prior-timing and --prior-exit for a scored replacement")
    frames = prior_frames(timing)
    start = PRIOR_START + frames * SPF
    if exit_file is not None:
        data = load(exit_file)
        require(data.get("schema") == "direction.language-exit.v1"
                and data.get("from_beat") == "B086.6" and data.get("to_beat") == "B087"
                and type(data.get("frames")) is int and data["frames"] == frames
                and data.get("fps") == FPS and data.get("audio_rate") == SR
                and type(data.get("score_sample_next")) is int
                and data["score_sample_next"] == start, "Wrong preceding score exit")
    return dict(musicStart=start, musicSHA256=SCORE_SHA, priorFrames=frames,
                priorTimingSHA256=digest(timing) if timing else None,
                priorExitSHA256=digest(exit_file) if exit_file else None)


def samples(v):
    require(type(v) in (int, float) and math.isfinite(v) and v >= 0, "Bad timestamp")
    return round(v * SR)


def script(source):
    data = source.read_bytes()
    git = f"blob {len(data)}\0".encode() + data
    require(hashlib.sha1(git, usedforsecurity=False).hexdigest() == BLOB,
            "Expected the exact approved R3 JSON bytes")
    doc = json.loads(data)
    blocks = doc["blocks"]
    require([b["id"] for b in blocks] == [f"D10.{j:03}" for j in range(1, 84)],
            "Invalid paragraph order")
    require("\n\n".join(b["line"] for b in blocks) == doc["text"], "Text mismatch")
    return blocks


def ff(*args):
    return sp.check_output(["ffmpeg", "-nostdin", "-v", "error", "-xerror",
                            "-protocol_whitelist", "file,pipe", *map(str, args)])


def read_mono(path):
    with wave.open(str(path), "rb") as take:
        require(take.getnchannels() == 1 and take.getsampwidth() in (2, 3),
                f"Expected PCM mono in {path.name}")
        count = round(take.getnframes() * SR / take.getframerate())
    x = np.frombuffer(ff("-i", path.resolve(), "-map", "0:a:0", "-ar", SR,
                         "-ac", 1, "-f", "f32le", "-"), "<f4")
    require(count >= SR // 2 and abs(count - len(x)) <= 1 and np.isfinite(x).all(),
            f"Bad decode or short file {path.name}")
    require(np.max(abs(x[:samples(.005)])) < .01 and np.max(abs(x[-samples(.01):])) < .01,
            f"Inspect the onset or clipped tail of {path.name}")
    return x


def transcribe(takes, model_path, target):
    require(model_path.is_dir(), "Give an installed local model directory")
    os.environ["HF_HUB_OFFLINE"] = "1"
    from faster_whisper import WhisperModel
    model = WhisperModel(str(model_path.resolve()), device="cpu", compute_type="int8",
                         local_files_only=True)
    target.mkdir(parents=True, exist_ok=False)
    for path in takes:
        segments, _ = model.transcribe(str(path), language="en", word_timestamps=True,
                                       condition_on_previous_text=False, vad_filter=False)
        words = [dict(word=w.word.strip(), start=w.start, end=w.end)
                 for seg in segments for w in seg.words]
        write(target / (path.stem + ".json"), dict(master_sha256=digest(path), words=words))


def canonical(w):
    return "".join(c for c in unicodedata.normalize("NFC", w).casefold() if c.isalnum())


def align(lines, marks, sha, audio):
    """Strict matching through the last token of each run, including time bounds."""
    require(sha == marks["master_sha256"], "Stale alignment for " + lines[0]["id"])
    words = marks["words"]
    out, j, last = [], 0, 0
    for row in lines:
        key, aligned = row["id"], []
        for printed in row["line"].split():
            require(j < len(words), f"Missing speech in {key} at word {j+1}")
            w = words[j]
            require(canonical(printed) and canonical(printed) == canonical(w["word"]),
                    f"Check {key} word {j+1}, expected {printed!r}, heard {w['word']!r}")
            a, b = samples(w["start"]), samples(w["end"])
            require(last <= a < b <= len(audio), f"Invalid interval at {key} word {j+1}")
            require(np.max(np.abs(audio[a:b])) >= .002, f"Silent {key} word {j+1}")
            aligned.append((printed, a, b))
            last, j = b, j + 1
        require(aligned, f"Empty {key}")
        out.append(aligned)
    require(j == len(words), "Extra words after " + lines[-1]["id"])
    # Unmarked speech after a purported last word is a common truncated-mark failure.
    edges = [audio[:max(0, out[0][0][1] - samples(.15))], audio[last + samples(.15):]]
    for edge in edges:
        require(not len(edge) or np.max(np.abs(edge)) < .02,
                "Inspect unmarked audio at edge of take ending " + lines[-1]["id"])
    return out


def split_at(audio, lo, hi):
    """Permit padding only inside a measured low-energy inter-phrase interval."""
    quiet = samples(.005)
    choices = range(lo + quiet, hi - quiet + 1, samples(.001))
    for at in sorted(choices, key=lambda i: abs(i * 2 - lo - hi)):
        if np.max(abs(audio[at-quiet:at+quiet])) <= 10 ** (-48 / 20):
            return at
    raise ValueError(f"No clean pause from {lo/SR:.3f} to {hi/SR:.3f}. Inspect the marks.")


def rest(k, text):
    if k == 0:
        return samples(3.7)
    if k in (1, 2):
        return samples(1.0)
    if k in HOLDS:
        return samples(1.3)
    return samples(1.4 if text.endswith("?") else .72)


def place(lines, runs):
    """Every input sample occurs once in guide order. Insert only silence."""
    cues, clips, chunks = [], [], []
    cursor = previous = 0
    for number, (x, rows) in enumerate(runs, 1):
        shift, left = cursor, 0
        for j, spans in enumerate(rows):
            n = len(cues)
            onset, release = spans[0][1], spans[-1][2]
            gap = rest(n, lines[n-1]["line"] if n else "")
            delay = max(0, previous + gap - (onset + shift))
            if n == 1:
                delay = max(delay, samples(8.6) - (onset + shift), samples(9) - (release + shift))
            if delay:
                if j:
                    cut = split_at(x, rows[j-1][-1][2], onset)
                    chunks.append(x[left:cut])
                    clips.append(dict(take=number, source=[left, cut], at=left+shift))
                    left = cut
                chunks.append(np.zeros(delay, dtype="<f4"))
                shift += delay
            words = [dict(word=w, start=(a+shift)/SR, end=(b+shift)/SR)
                     for w, a, b in spans]
            cues.append(dict(id=lines[n]["id"], start=words[0]["start"], end=words[-1]["end"],
                             take=number, words=words, insertedSamples=delay))
            previous = release + shift
        chunks.append(x[left:])
        clips.append(dict(take=number, source=[left, len(x)], at=left+shift))
        cursor = len(x) + shift
    require(len(cues) == len(lines) and len(cues) > 1, "Missing paragraphs")
    count = (max(cursor, previous + samples(1.6)) + SPF - 1) // SPF
    chunks.append(np.zeros(count * SPF - cursor, dtype="<f4"))
    audio = np.concatenate(chunks)
    require(len(audio) == count * SPF, "Guide clock")
    for clip in clips:
        a, b = clip["source"]
        at = clip["at"]
        require(np.array_equal(audio[at:at+b-a], runs[clip["take"]-1][0][a:b]),
                "Source sample discontinuity")
    for n, cue in enumerate(cues):
        before = samples(cues[n-1]["end"]) if n else 0
        cue["pauseBefore"] = (samples(cue["start"]) - before) / SR
        require(samples(cue["pauseBefore"]) >= rest(n, lines[n-1]["line"] if n else ""),
                "Insufficient pause")
    require(samples(cues[1]["start"]) >= samples(8.6) and samples(cues[1]["end"]) >= samples(9), "Short opening")
    return audio, cues, clips


def save24(path, stereo):
    require(stereo.ndim == 2 and stereo.shape[1] == 2 and np.isfinite(stereo).all(),
            "Invalid stereo output")
    require(np.max(abs(stereo)) < 1 - 2**-23, "PCM overload")
    with wave.open(str(path), "wb") as dest:
        dest.setparams((2, 3, SR, 0, "NONE", "not compressed"))
        for start in range(0, len(stereo), SR):
            x = np.rint(stereo[start:start+SR] * 8388608).astype("<i4")
            dest.writeframesraw(x.view("u1").reshape(-1, 4)[:, :3].tobytes())


def meter(path):
    result = sp.run(["ffmpeg", "-nostdin", "-nostats", "-hide_banner", "-i", str(path),
                     "-af", "ebur128=peak=true:framelog=verbose", "-f", "null", "-"],
                    capture_output=True, check=True)
    summary = result.stderr.decode(errors="replace").split("Summary:")[-1]
    return dict(lufs=float(re.search(r"I:\s+(-?[.0-9]+) LUFS", summary)[1]),
                peakDBTP=float(re.search(r"Peak:\s+(-?[.0-9]+) dBFS", summary)[1]))


def score_excerpt(path, size, start=SCORE_START):
    require(digest(path) == SCORE_SHA, "Use the original local project score")
    filt = f"atrim=start_sample={start}:end_sample={start+size}"
    bed = np.frombuffer(ff("-i", path.resolve(), "-map", "0:a:0", "-af", filt,
                           "-ar", SR, "-ac", 2, "-f", "f32le", "-"), "<f4").reshape(-1, 2)
    require(len(bed) == size, "The continuous excerpt ends early. Do not loop it.")
    return bed.copy()


def rms(x):
    return math.sqrt(float(np.mean(np.square(x, dtype=np.float64))))


def mix(directory, voice, cues, score=None, score_start=SCORE_START):
    """Choose one common gain, keep the natural dynamics and continuous music."""
    dry = np.repeat(voice[:, None], 2, axis=1)
    bed, bed_gain = None, 0.
    if score:
        bed = score_excerpt(score, len(voice), score_start)
        edge = samples(.40)
        fade = np.sin(np.linspace(0, math.pi / 2, edge)) ** 2
        bed[:edge] *= fade[:, None]
        bed[-edge:] *= fade[::-1, None]
        spans = [slice(samples(c["start"]), samples(c["end"])) for c in cues]
        bed_gain = min(1., min(rms(voice[s]) / max(rms(bed[s]), 1e-8) for s in spans)
                       * 10 ** (-21 / 20))
        bed *= bed_gain
    combined = dry.copy() if bed is None else dry + bed
    seed = min(1., .8 / max(float(np.max(abs(combined))), 1e-8))
    probe = directory / "level.wav"
    save24(probe, combined * seed)
    first = meter(probe)
    gain = seed * 10 ** (min(-15.2 - first["lufs"], -1.2 - first["peakDBTP"]) / 20)
    probe.unlink()
    save24(directory / "voice.wav", dry * gain)
    if bed is not None:
        save24(directory / "bed.wav", bed * gain)
    save24(directory / "mix.wav", combined * gain)
    levels = meter(directory / "mix.wav")
    require(levels["peakDBTP"] <= -1, "Unsafe true peak")
    levels.update(voiceGain=gain, scoreGain=bed_gain * gain,
                  withinReviewLevel=-16.3 <= levels["lufs"] <= -13.5)
    return levels


def subtitle(cues):
    def stamp(t):
        s, ms = divmod(round(t * 1000), 1000)
        h, rem = divmod(s, 3600)
        m, sec = divmod(rem, 60)
        return f"{h:02}:{m:02}:{sec:02},{ms:03}"
    segments = []
    for cue in cues:
        words = cue["words"]
        i = 0
        while i < len(words):
            j = i + 1
            while j < len(words) and not words[j-1]["word"].endswith((".", "?", "!")):
                if len(" ".join(w["word"] for w in words[i:j+1])) > 64:
                    break
                j += 1
            text = " ".join(w["word"] for w in words[i:j])
            segments.append(f"{len(segments)+1}\n{stamp(words[i]['start'])} --> "
                            f"{stamp(words[j-1]['end'])}\n{text}\n")
            i = j
    return "\n".join(segments)


def stage(args):
    lines = script(args.lock)
    music = score_clock(getattr(args, "prior_timing", None),
                        getattr(args, "prior_exit", None)) if args.score else None
    paths = [args.takes / f"{i:02}.wav" for i in range(1, len(ENDS)+1)]
    require(not args.output.exists(), "Use a fresh private output directory")
    marks = args.marks
    if args.model:
        model, marks = args.model
        transcribe(paths, model, marks)
    runs, sources = [], []
    k = 0
    for path, end in zip(paths, ENDS, strict=True):
        checksum = digest(path)
        audio = read_mono(path)
        mark_file = marks / (path.stem + ".json")
        rows = align(lines[k:end], load(mark_file), checksum, audio)
        runs.append((audio, rows))
        sources.append(dict(take=path.name, sha256=checksum, marksSHA256=digest(mark_file),
                            first=k+1, last=end, decodedSamples=len(audio)))
        k = end
    voice, cues, clips = place(lines, runs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as tmp:
        out = Path(tmp) / "ready"
        out.mkdir()
        levels = mix(out, voice, cues, args.score, music["musicStart"] if music else None)
        (out / "captions.srt").write_text(subtitle(cues), encoding="utf-8")
        data = dict(fps=FPS, sampleRate=SR, totalFrames=len(voice)//SPF,
                    paragraphs=cues, rawLockBlob=BLOB, mixSHA256=digest(out / "mix.wav"),
                    mode="scored" if args.score else "voice guide", levels=levels,
                    tail=(len(voice)-samples(cues[-1]["end"]))/SR)
        if music:
            data["scoreClock"] = music
        write(out / "speech.json", data)
        write(out / "sources.json", dict(takes=sources, clips=clips, rate=1,
                                         **(music or dict(musicStart=None, musicSHA256=None))))
        require(not args.output.exists(), "Output path was taken during assembly")
        out.rename(args.output)
    print(data["mode"], data["totalFrames"], "frames", levels)
    print("Check for misreads, omissions and pronunciation at normal playback speed.")


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    for name in ("lock", "takes", "output"):
        cmd.add_argument(name, type=Path)
    source = cmd.add_mutually_exclusive_group(required=True)
    source.add_argument("--marks", type=Path)
    source.add_argument("--model", type=Path, nargs=2, metavar=("MODEL", "NEW_MARKS"))
    cmd.add_argument("--score", type=Path)
    cmd.add_argument("--prior-timing", type=Path)
    cmd.add_argument("--prior-exit", type=Path)
    stage(cmd.parse_args())


if __name__ == "__main__":
    main()
