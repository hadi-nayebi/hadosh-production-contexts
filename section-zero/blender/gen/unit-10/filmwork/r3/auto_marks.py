"""Local CTC timing suggestions for an unapproved listening review.

    python3 auto_marks.py fetch /tmp/acoustic-model
    python3 auto_marks.py align LOCK TAKES FRESH_DIRECTORY --cache /tmp/acoustic-model

Only fetch needs the network. Use the CPU builds of torch and torchaudio
2.7.1, NumPy, Python 3.12 and FFmpeg. The nine mono WAVs are 01.wav to
09.wav. Keep input, output, transcript and any listening copies private.
The acoustic model follows the supplied words. It does not certify that
each word was spoken. Read the flags and listen, including each ending.
The *.review.json names are distinct from the strict mixer's mark files.
"""
import argparse
from difflib import SequenceMatcher
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unicodedata
import struct
import wave

import numpy as np

import sound_r3 as r


# Published torchaudio WAV2VEC2_ASR_BASE_960H English checkpoint.
NAME = "wav2vec2_fairseq_base_ls960_asr_ls960.pth"
URL = "https://download.pytorch.org/torchaudio/models/" + NAME
WEIGHTS = "488fd4f16de84438ffc945334278c1b9fb9b7159a806c1080b16111a958c945d"
HOP = r.SR // 50                 # 320 acoustic input samples at 16 kHz
CENTER = (400 * r.SR // 16000) // 2
PAD = r.samples(.035)
FLOOR = .002


def verified(cache):
    path = cache / NAME
    r.require(path.is_file() and r.digest(path) == WEIGHTS,
              "Missing or incorrect acoustic checkpoint")
    return path


def fetch(cache):
    import torch
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / NAME
    if not path.exists():
        with TemporaryDirectory(dir=cache) as tmp:
            local = Path(tmp)
            torch.hub.download_url_to_file(URL, str(local / NAME),
                                           hash_prefix=WEIGHTS, progress=False)
            os.link(verified(local), path)
    verified(cache)
    print("Verified acoustic checkpoint", WEIGHTS)


def acoustic(cache):
    # No URL loader in this path, even if the checkpoint is missing.
    path = verified(cache)
    import torch
    import torchaudio
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    bundle = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
    labels = tuple(bundle.get_labels())
    r.require(bundle.sample_rate == 16000 and labels[:2] == ("-", "|")
              and len(labels) == 29, "Unexpected CTC vocabulary")
    params = torch.load(path, map_location="cpu", weights_only=True)
    # Reproduce the bundle's removal of the three unused fairseq axes.
    for field in ("aux.weight", "aux.bias"):
        r.require(params[field].shape[0] == len(labels) + 3, "Unknown model head")
        params[field] = torch.cat((params[field][:1], params[field][4:]))
    model = torchaudio.models.wav2vec2_base(aux_num_out=len(labels))
    model.load_state_dict(params, strict=True)
    model.eval()

    def infer(wav):
        raw = r.ff("-i", wav.resolve(), "-map", "0:a:0", "-ar", 16000,
                   "-ac", 1, "-f", "f32le", "-")
        x = torch.from_numpy(np.frombuffer(raw, "<f4").copy())
        with torch.inference_mode():
            out, _ = model(x.unsqueeze(0))
            return out[0].log_softmax(-1).numpy()

    return labels, infer


def token(word):
    word = unicodedata.normalize("NFKD", word.replace("’", "'")).upper()
    word = "".join(c for c in word if not unicodedata.combining(c))
    core = re.sub("[^A-Z']", "", word).strip("'")
    r.require(core and not any(c.isdigit() for c in word), "Unspoken or numeric token")
    return core


def viterbi(logp, target):
    """Return inclusive first/last frames and peak posterior per target.

    Even states are blanks. A two-state jump skips a blank only between
    different characters. This also handles a run of repeated letters.
    """
    ticks, classes = logp.shape
    target = np.asarray(target, dtype=np.int32)
    r.require(target.ndim == 1 and len(target) and
              np.all((target > 0) & (target < classes)), "Bad CTC target")
    need = len(target) + np.count_nonzero(target[1:] == target[:-1])
    r.require(ticks >= need, "Shorter than the minimum CTC path")
    states = np.zeros(2 * len(target) + 1, dtype=np.int32)
    states[1::2] = target
    skip = np.zeros(len(states), dtype=bool)
    skip[3::2] = target[1:] != target[:-1]
    prev = np.full(len(states), -np.inf, dtype=np.float64)
    prev[0] = 0.
    choices = np.full((3, len(states)), -np.inf, dtype=np.float64)
    back = np.empty((ticks, len(states)), dtype=np.uint8)
    for t, row in enumerate(logp):
        choices[0] = prev
        choices[1, 1:] = prev[:-1]
        choices[2, 2:] = prev[:-2]
        choices[2, ~skip] = -np.inf
        back[t] = choices.argmax(axis=0)
        prev = choices.max(axis=0) + row[states]
    end = len(states) - 2 + int(prev[-1] > prev[-2])
    r.require(np.isfinite(prev[end]), "No path through audible speech")
    path = np.empty(ticks, dtype=np.int32)
    for t in range(ticks - 1, -1, -1):
        path[t] = end
        end -= int(back[t, end])
    r.require(end == 0, "Incomplete CTC backtrace")
    used = np.flatnonzero(path % 2)
    ix = path[used] // 2
    first = np.full(len(target), ticks)
    last = np.full(len(target), -1)
    peak = np.zeros(len(target))
    np.minimum.at(first, ix, used)
    np.maximum.at(last, ix, used)
    np.maximum.at(peak, ix, np.exp(logp[used, target[ix]]))
    r.require(np.all(first <= last), "Uncovered character")
    return first, last, peak


def decoded(logp, labels):
    raw = logp.argmax(axis=1)
    letters = (labels[k] for k in raw[np.r_[True, raw[1:] != raw[:-1]]] if k)
    return "".join(letters).replace("|", " ").split()


def suggest(rows, audio, logp, labels, sha):
    """Map lexical evidence to nonoverlapping, take-relative sample spans."""
    r.require(len(audio) >= 2*CENTER and np.isfinite(audio).all(), "Invalid audio")
    r.require(logp.ndim == 2 and len(logp) and logp.shape[1] == len(labels)
              and np.isfinite(logp).all(), "Invalid acoustic likelihoods")
    r.require(len(logp) == 1 + (len(audio) - 2 * CENTER) // HOP
              or abs(len(logp)*HOP - len(audio)) <= 2*HOP, "Acoustic clock mismatch")
    printed, expected, owners, spans, target = [], [], [], [], []
    vocab = {v: i for i, v in enumerate(labels)}
    r.require(labels[0] == "-" and "|" in vocab, "Wrong blank or separator")
    for row in rows:
        r.require(row["line"].strip(), "Empty paragraph")
        for word in row["line"].split():
            if target:
                target.append(vocab["|"])
            w = token(word)
            start = len(target)
            target.extend(vocab[c] for c in w)
            spans.append((start, len(target)))
            owners.append(row["id"])
            expected.append(w)
            printed.append(word)
    # The independent greedy read is a review signal. Never silently replace
    # an invented word with a nearby dictionary spelling.
    read = decoded(logp, labels)
    match = SequenceMatcher(None, expected, read, autojunk=False)
    uncertain = set()
    for op, i, j, _, _ in match.get_opcodes():
        if op != "equal":
            uncertain.update(range(i, j) if i < j else (i-1, i))
    centers = np.arange(len(logp))*HOP + CENTER
    lo = np.maximum(0, centers-HOP//2)
    hi = np.minimum(len(audio), centers+HOP//2)
    active = np.r_[0, np.cumsum(np.abs(audio) >= FLOOR)]
    # Intraword blanks can span low energy. A letter cannot be placed
    # entirely in silence, even when a transcript has an extra word.
    silent = active[hi] == active[np.minimum(lo, len(audio))]
    masked = logp.copy()
    letters = np.ones(len(labels), dtype=bool)
    letters[[0, vocab["|"]]] = False
    masked[np.ix_(silent, letters)] = -np.inf
    first, last, posterior = viterbi(masked, target)
    left = [int(lo[first[a]]) for a, _ in spans]
    right = [int(hi[last[b-1]]) for _, b in spans]
    boundaries, words = [], []
    for i, (a, b) in enumerate(spans):
        start = max(left[i]-PAD, (right[i-1]+left[i])//2 if i else 0)
        end = min(right[i]+PAD, (right[i]+left[i+1])//2 if i+1 < len(spans) else len(audio))
        r.require(0 <= start < end <= len(audio) and active[end] > active[start],
                  "Refusing a silent word")
        peaks = posterior[a:b]
        flags = []
        if i in uncertain:
            flags.append("greedy_difference")
        if np.mean(peaks) < .55 or np.min(peaks) < .01:
            flags.append("weak_acoustics")
        if end-start < r.samples(.05) or end-start > r.samples(2.2):
            flags.append("inspect_duration")
        words.append(dict(word=printed[i], start=start/r.SR, end=end/r.SR,
                          confidence=round(float(np.mean(peaks)), 5), flags=flags))
    # Search for safe silence using the acoustic cores before padding.
    # Preserve at least 5 ms on each side for the strict split check.
    for i in range(len(words)-1):
        if owners[i] == owners[i+1]:
            continue
        try:
            cut = r.split_at(audio, right[i], left[i+1])
        except ValueError:
            cut = None
        if cut is not None:
            words[i]["end"] = min(words[i]["end"], (cut-r.samples(.005))/r.SR)
            words[i+1]["start"] = max(words[i+1]["start"], (cut+r.samples(.005))/r.SR)
        boundaries.append(dict(after=owners[i], before=owners[i+1], quiet=cut is not None,
                               time=cut/r.SR if cut is not None else None))
    edges = [audio[:max(0,r.samples(words[0]["start"])-r.samples(.15))],
             audio[r.samples(words[-1]["end"])+r.samples(.15):]]
    return dict(mode="unverified_ctc_review", master_sha256=sha, words=words,
                boundaries=boundaries, greedy=read, agreement=round(match.ratio(), 5),
                inspect_edges=any(len(side) and np.max(abs(side)) >= .02 for side in edges))


def preflight(takes):
    """Reject damaged or incomplete inputs before loading the acoustic model."""
    r.require(len(r.ENDS) == 9, "Expected nine takes")
    for number in range(1, 10):
        name = f"{number:02}.wav"
        path = takes / name
        try:
            r.require(path.is_file(), f"Missing {name}")
            with path.open("rb") as src, wave.open(src, "rb") as w:
                rate, width, count = w.getframerate(), w.getsampwidth(), w.getnframes()
                r.require(w.getcomptype() == "NONE" and w.getnchannels() == 1
                          and width in (2, 3) and rate > 0 and 2*count >= rate,
                          f"Expected mono 16/24-bit PCM lasting at least half a second in {name}")
                r.require(src.tell() + count * width <= os.fstat(src.fileno()).st_size,
                          f"Truncated PCM in {name}")
        except (OSError, EOFError, struct.error, wave.Error):
            raise ValueError(f"Cannot read WAV header for {name}") from None


def run(lock, takes, dest, cache):
    r.require(not dest.exists(), "Use a fresh private review directory")
    lines = r.script(lock)
    preflight(takes)
    labels, infer = acoustic(cache)
    summary = dict(mode="unverified_ctc_review", modelSHA256=WEIGHTS, takes=[])
    offset = 0
    dest.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        ready = Path(tmp)/"ready"
        ready.mkdir()
        for number, end in enumerate(r.ENDS, 1):
            name = f"{number:02}"
            wav = takes/(name + ".wav")
            audio = np.frombuffer(r.ff("-i", wav.resolve(), "-map", "0:a:0",
                                      "-ar", r.SR, "-ac", 1, "-f", "f32le", "-"), "<f4")
            marks = suggest(lines[offset:end], audio, infer(wav), labels, r.digest(wav))
            r.write(ready/(name + ".review.json"), marks)
            flagged = [j+1 for j,w in enumerate(marks["words"]) if w["flags"]]
            summary["takes"].append(dict(number=number, count=len(marks["words"]),
                inspect_words=flagged, inspect_edges=marks["inspect_edges"],
                agreement=marks["agreement"], joins_without_quiet=sum(
                    not b["quiet"] for b in marks["boundaries"])))
            offset = end
        r.require(offset == len(lines), "Incomplete take schedule")
        r.write(ready/"review.json", summary)
        ready.rename(dest)
    print("Unverified review alignment complete. Inspect all takes locally.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    jobs = p.add_subparsers(dest="cmd", required=True)
    get = jobs.add_parser("fetch")
    get.add_argument("cache", type=Path)
    align = jobs.add_parser("align")
    for name in ("lock", "takes", "dest"):
        align.add_argument(name, type=Path)
    align.add_argument("--cache", required=True, type=Path)
    a = p.parse_args()
    if a.cmd == "fetch":
        fetch(a.cache)
    else:
        run(a.lock, a.takes, a.dest, a.cache)


if __name__ == "__main__":
    main()
