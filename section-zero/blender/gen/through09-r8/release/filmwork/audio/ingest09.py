#!/usr/bin/env python3
"""Stage one final Unit 9 performance, at its natural speed, for the existing mixer.

From filmwork/audio, with Python 3.11+, NumPy and FFmpeg:

    python3 ingest09.py approved.json master.wav marks.json --template
    # Complete the word bounds locally from the waveform or a checked alignment.
    python3 ingest09.py approved.json master.wav marks.json new-stage

The lock uses {"cues":[{"id":"B083","text":"..."}, ...]}. B085.1 alone is
silent (null or ""). Marks are master-relative seconds, never picture times:

    {"master_sha256":"...", "words":[{"word":"Let's","start":0.2,"end":0.45}, ...]}

Alternatively use {"master_sha256":"...", "cues":[{"id":"B083","words":[...],
"at":0.5}, ...]} with just the spoken cues. Optional "at" is the earliest
on-screen speech onset in seconds. A template intentionally has no estimated
word times. Resolve genuine misreads before marking. Use one aligned span per
printed word, including a number read as several syllables.

The private folder preserves the original and edit record. Keep it out of
viewer copies. In a new editable project, overlay only the staged filmwork,
retime animation to timing.json, and rebuild the score with mix09.py (a changed
length requires --source). Rebuild the packed scene, receipts and checksums.
Audition the words, pronunciation, silence and both sides of the Unit 8 join.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
SPEC = Path("unit9-build/spec")
SR, FPS, SPF = 48000, 30, 1600
REST = "B085.1"
IDS = ("B083", "B083.1", "B084", "B085", REST, "B086",
       "B086.1", "B086.2", "B086.3", "B086.4", "B086.5", "B086.6")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")


def sample(t):
    require(type(t) in (int, float) and math.isfinite(t) and t >= 0,
            f"Missing or invalid measured time: {t!r}")
    return round(t * SR)


def script(lock):
    rows = lock["cues"]
    require(tuple(c["id"] for c in rows) == IDS, "Wrong Unit 9 cue sequence")
    for c in rows:
        text = c["text"]
        if c["id"] == REST:
            require(text in (None, ""), "B085.1 must remain silent")
        else:
            require(isinstance(text, str) and text and " ".join(text.split()) == text,
                    "Missing or irregular cue text " + c["id"])
    return {c["id"]: c["text"] for c in rows if c["id"] != REST}


def token(s):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFC", s).casefold())


def align(lines, marks, length):
    """Reject stale script, extra speech, missing word spans and overlapping words."""
    require(not str(marks.get("mode","")).startswith("unverified") and "candidate_spans" not in marks,
            "Timing suggestions require listening and separate measured marks")
    require(("words" in marks) != ("cues" in marks), "Choose grouped or flat alignment")
    if "cues" in marks:
        rows = marks["cues"]
        require([r["id"] for r in rows] == list(lines), "Spoken cue order")
    else:
        rows, cursor = [], 0
        for key, text in lines.items():
            end = cursor + len(text.split())
            rows.append(dict(id=key, words=marks["words"][cursor:end]))
            cursor = end
        require(cursor == len(marks["words"]), "Unexpected number of words")
    previous = 0
    for row in rows:
        key, words = row["id"], []
        for printed, mark in zip(lines[key].split(), row["words"], strict=True):
            require(not {"flags","confidence"}.issubset(mark),
                    "Use the measured template, not raw acoustic predictions")
            require(token(printed) and token(printed) == token(mark["word"]),
                    f"{key} expected {printed}, heard {mark['word']}")
            a, b = sample(mark["start"]), sample(mark["end"])
            require(previous <= a < b <= length, f"{key} bad interval for {printed}")
            words.append((printed, a, b))
            previous = b
        yield key, words, sample(row["at"]) if "at" in row else None


def source_clock(master):
    details = subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file,pipe", "-select_streams", "a",
        "-show_entries", "stream=sample_rate,channels", "-of", "json", str(master.resolve())])
    streams = json.loads(details)["streams"]
    require(len(streams) == 1, "Select a single final voice recording")
    return int(streams[0]["sample_rate"])


def decode(master, gain_db):
    """Convert once, before splitting. No stretching, gate, compression or fades."""
    data = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file,pipe",
        "-i", str(master.resolve()), "-map", "0:a:0", "-ac", "1", "-ar", str(SR),
        "-f", "f64le", "pipe:1"])
    y = np.frombuffer(data, dtype="<f8") * 10 ** (gain_db / 20)
    require(len(y) and np.isfinite(y).all() and np.max(np.abs(y)) < 1 - 2**-23,
            "Invalid audio or overload. Check the master and --gain-db")
    return np.rint(y * 8388608).astype("<i4")


def split_points(x, aligned):
    """Cut only in a verified quiet window between consecutive measured phrases."""
    radius = sample(0.008)
    quiet = 8388608 * 10**(-48 / 20)
    require(np.max(np.abs(x[:radius])) <= quiet and np.max(np.abs(x[-radius:])) <= quiet,
            "Check the recording for a hot start or a clipped ending")
    cuts = [0]
    for left, right in zip(aligned, aligned[1:]):
        lo, hi = left[1][-1][2], right[1][0][1]
        center = (lo + hi) // 2
        candidates = range(lo + radius, hi - radius + 1, SR // 1000)
        for pos in sorted(candidates, key=lambda t: abs(t - center)):
            if np.max(np.abs(x[pos-radius:pos+radius])) <= quiet:
                cuts.append(pos)
                break
        else:
            raise ValueError(f"Inspect the pause between {left[0]} and {right[0]}")
    return cuts + [len(x)]


# Each number ends a line at that one-based word index. Consecutive
# tuples are separate captions. The word clock is the sole text source.
CAPTIONS = {
    "B083": ((7,13),),
    "B083.1": ((5,), (8,12)),
    "B084": ((3,7),),
    "B085": ((5,),),
    "B086": ((8,), (17,), (21,)),
    "B086.1": ((4,),),
    "B086.2": ((5,), (11,), (15,), (18,22)),
    "B086.3": ((6,11), (16,21), (23,), (27,33), (36,40)),
    "B086.4": ((4,8), (13,16), (20,), (24,27), (30,), (33,)),
    "B086.5": ((6,), (10,15)),
    "B086.6": ((6,11), (15,22), (26,31)),
}

def captions(cues):
    """Break at phrases and borrow a short reading hold from nearby rests."""
    def clock(t):
        sec, ms = divmod(round(t * 1000), 1000)
        minute, sec = divmod(sec, 60)
        h, m = divmod(minute, 60)
        return f"{h:02}:{m:02}:{sec:02},{ms:03}"

    rows = []
    for cue in cues:
        words = cue["words"]
        if not words:
            continue
        k = cue["id"]
        groups = CAPTIONS[k]
        if k == "B086.6" and len(words) == 32:  # Earlier approved cuts
            groups = ((6,11), (15,22), (25,32))
        require(groups[-1][-1] == len(words), "Update caption grouping at " + k)
        i = 0
        for group in groups:
            lines = []
            start = words[i]["start"]
            for end in group:
                line = " ".join(w["word"] for w in words[i:end])
                require(0 < len(line) <= 42, "Review caption line in " + k + ": " + line)
                lines.append(line)
                i = end
            rows.append((start, words[i-1]["end"], "\n".join(lines)))

    entries = []
    for n, (a, b, line) in enumerate(rows):
        # Preserve speech bounds and fit any added reading time inside the gap.
        limit = rows[n+1][0] - .04 if n+1 < len(rows) else b + .90
        end = max(b, min(limit, b+.90, max(b+.14, a+1.08, a+len(line)/19.)))
        entries.append(f"{n+1}\n{clock(a)} --> {clock(end)}\n{line}\n")
    return "\n".join(entries)


def take(path, x):
    data = x.view("u1").reshape(-1, 4)[:, :3].tobytes()
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 3, SR, 0, "NONE", "not compressed"))
        stream.writeframes(data)
    return data


def layout(render, lines, aligned, cuts, x, audio, frames):
    """Retain pauses inside each phrase and add only the space required by picture."""
    require(render["frame_start"] == 1 and tuple(k for k, f in render["markers"]) == IDS,
            "Wrong render markers")
    targets = {k: (f-1) * SPF for k, f in render["markers"]}
    require(all(type(t) is int and t >= 0 for t in targets.values()), "Expected frame numbers")
    clips, cues, remapped = [], [], []
    cursor = sample(.28)  # No speech under the opening score join.
    previous = 0
    joined = hashlib.sha256()
    for i, (key, spans, target) in enumerate(aligned):
        left, right = cuts[i:i+2]
        onset, release = spans[0][1], spans[-1][2]
        if key == "B086":
            rest_at = max(cursor, targets[REST])
            # R5 holds 33 clean frames between the two native takes.
            cursor = rest_at + 33 * SPF
            cues.append(dict(id=REST, text=None, words=[], start=rest_at/SR, end=cursor/SR))
        earliest = targets[key] if target is None else target
        if key == "B086.5":
            # The last syllable of "language" lands the result. Give the
            # word, sentence and transition 16 + 42 + 7 picture frames.
            last_words = cues[-1]["words"]
            if last_words[-1]["word"].strip(".,?!").casefold() == "language":
                earliest = max(earliest, previous + 66*SPF)
        at = max(earliest, cursor + onset - left, previous + sample(.6) if i else 0)
        shift = at - onset
        start = left + shift
        previous = release + shift
        cursor = right + shift
        words = [dict(word=w, start=(a+shift)/SR, end=(b+shift)/SR) for w, a, b in spans]
        filename = "takes/" + key + ".wav"
        require(np.max(np.abs(x[onset:release])) > 8388608 * 10**(-40/20),
                f"Silent or very quiet line {key}")
        data = take(audio/filename, x[left:right])
        joined.update(data)
        cues.append(dict(id=key, text=lines[key], start=at/SR, end=previous/SR,
                         words=words, file=filename, file_start_sample=start))
        clips.append(dict(id=key, source_samples=[left, right], speech_samples=[onset, release],
                          file_start_sample=start, sha256=digest(audio/filename)))
        remapped.append((key, targets[key], at))
    canonical = x.view("u1").reshape(-1, 4)[:, :3].tobytes()
    require(joined.hexdigest() == hashlib.sha256(canonical).hexdigest(), "Lost source samples")
    count = max(frames or render["frame_end"], (cursor + sample(.68) + SPF-1)//SPF)
    markers = [[c["id"], round(c["start"]*FPS)+1] for c in cues]
    timing = dict(performance="measured", fps=FPS, frames=count, samples=count*SPF, sample_rate=SR,
                  duration=count/FPS, cues=cues)
    return timing, dict(render, markers=markers, frame_end=count), clips, remapped


def check_dialogue(audio, timing, x):
    """Use the production remix and independently check both channels against the take."""
    command = [sys.executable, str(audio/"remix.py")]
    path = audio/"Dialogue.wav"
    subprocess.run([*command, "--write", str(path)], check=True)
    subprocess.run(command, check=True)
    with wave.open(str(path), "rb") as wav:
        data = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.uint8).reshape(-1, 2, 3)
    require(np.array_equal(data[:, 0], data[:, 1]), "Off-center dialogue")
    recovered = bytearray()
    cursor = 0
    for cue in timing["cues"]:
        if cue["text"] is None:
            continue
        pos = cue["file_start_sample"]
        with wave.open(str(audio/cue["file"]), "rb") as wav:
            end = pos + wav.getnframes()
        require(not data[cursor:pos].any(), "Unexpected sound between cues")
        recovered.extend(data[pos:end, 0].tobytes())
        cursor = end
    require(not data[cursor:].any(), "Unexpected voice in closing hold")
    require(recovered == x.view("u1").reshape(-1, 4)[:, :3].tobytes(), "Dialogue changed")
    # Measure quiet runs in the actual exported signal in 10 ms steps.
    raw = data[:, 0].astype(np.int32)
    y = ((raw[:, 0] | raw[:, 1] << 8 | raw[:, 2] << 16) << 8) >> 8
    step = SR // 100
    peaks = np.maximum.reduceat(np.abs(y), np.arange(0, len(y), step))
    mask = peaks < 8388608 * 10**(-50/20)
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False])) * step
    return [[int(a), int(min(b, len(y)))] for a, b in edges.reshape(-1, 2) if b-a >= 10*step]


def stage(lock, master, marks, out, render, frames=None, gain_db=0):
    """Publish a new stage only after all checks succeed. Never replace an existing take."""
    if out.exists() or out.is_symlink():
        raise FileExistsError(out)
    require(frames is None or frames > 0, "Invalid picture length")
    lines = script(read(lock))
    m = read(marks)
    require(digest(master) == m["master_sha256"], "Marks belong to another performance")
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        root = Path(temp)/"stage"
        private = root/"private"
        work = root/"filmwork"
        audio = work/"audio"
        spec = work/SPEC
        for folder in (private, audio/"takes", spec):
            folder.mkdir(parents=True)
        saved = private/("Master" + master.suffix.lower())
        shutil.copyfile(master, saved)
        require(digest(saved) == m["master_sha256"], "Source changed during copy")
        shutil.copyfile(marks, private/"marks.json")
        shutil.copyfile(lock, spec/"approved.json")
        shutil.copyfile(render, private/"render-source.json")
        require(read(private/"marks.json") == m and script(read(spec/"approved.json")) == lines,
                "Inputs changed during ingest")
        source_hz = source_clock(saved)
        x = decode(saved, gain_db)
        aligned = list(align(lines, m, len(x)))
        cuts = split_points(x, aligned)
        timing, camera, clips, moved = layout(read(private/"render-source.json"), lines,
                                              aligned, cuts, x, audio, frames)
        # All sample spans are half-open. Shared boundaries use the same rounding.
        for clip in clips:
            clip["original_rate_samples"] = [
                round(t * source_hz / SR) for t in clip["source_samples"]]
        write(audio/"timing.json", timing)
        shutil.copyfile(audio/"timing.json", spec/"timing.json")
        write(spec/"render.json", camera)
        (root/"Unit-09.srt").write_text(captions(timing["cues"]), encoding="utf-8")
        shutil.copyfile(HERE/"remix.py", audio/"remix.py")
        quiet = check_dialogue(audio, timing, x)
        write(private/"native-samples.json", dict(
            master_sha256=digest(saved), marks_sha256=digest(private/"marks.json"),
            lock_sha256=digest(spec/"approved.json"), original_hz=source_hz,
            dialogue_sha256=digest(audio/"Dialogue.wav"), gain_db=gain_db, playback_rate=1,
            clock_hz=SR, ranges="half-open, original positions rounded from the edit clock", source_samples=len(x),
            clips=clips, cue_onsets_old_new=moved, quiet_runs_50dbfs=quiet,
            longest_quiet_samples=max((b-a for a, b in quiet), default=0),
            listening_review="Pending"))
        root.rename(out)
        return timing


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("lock", "master", "marks"):
        parser.add_argument(name, type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--template", action="store_true", help="Write a blank, take-specific marks file")
    parser.add_argument("--render", type=Path, default=HERE.parent/SPEC/"render.json")
    parser.add_argument("--frames", type=int, help="Minimum frame count, extended to retain full speech")
    parser.add_argument("--gain-db", type=float, default=0, help="Single linear gain applied before quantizing")
    args = parser.parse_args()
    if args.template:
        if args.output is not None:
            parser.error("Omit output when creating an alignment template")
        lines = script(read(args.lock))
        words = [dict(word=w, start=None, end=None) for s in lines.values() for w in s.split()]
        write(args.marks, dict(master_sha256=digest(args.master), words=words))
    else:
        if args.output is None:
            parser.error("Provide an unused output directory")
        timing = stage(args.lock, args.master, args.marks, args.output, args.render,
                       args.frames, args.gain_db)
        print(f"Staged {timing['frames']} pictures. Check markers, voice, music and picture together.")


if __name__ == "__main__":
    main()
