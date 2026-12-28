#!/usr/bin/env python3
"""Assemble a private Unit 10 R3 picture/sound review on a 30 fps clock.

  python3 review_r3.py prior.mp4 png_directory sound_directory new_review/
  python3 review_r3.py prior.mp4 png_directory sound_directory opening/ --first-frames 240

For an independently verified replacement Unit 9 with the same exit, pass both
--prior-sha256 and --prior-camera (unit9-build/spec/camera.json). Re-register
the shot before use if the rail or picture format has changed. If a new
performance changes the duration, also supply --prior-timing with Unit 9's
measured timing.json. The count must match the decoded movie. For every
scored replacement include both --prior-timing and --prior-exit from the
same Unit 9 build used to mix the soundtrack.
The review lead-in contributes exactly 150 frames to the joined movie only.
Keep the lossless join for checks. Inspect the MP4s at playback speed before
sharing. A correct clock alone cannot establish an approved performance.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
import wave

import numpy as np
from sound_r3 import BLOB, FPS, SPF, SR, digest, load, require, write
from sound_r3 import prior_frames, score_clock


PIN = "bc93c5d790836fa77c6ed25e17ff9a7b4d9f794950e7954d3071595e1858436c"
EXIT = [[86.7, 260, 503, 52, .084, -.02], [88.9, 135, 500, 40.95, .033, -.018],
        [90.8, 58, 495, 36.2, .012, -.01], [93, 14, 494, 34.2, 0, 0]]
LEAD = 5 * FPS
PRIOR = 90 * FPS
COLOR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
ENCODE = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
          "-c:a", "aac", "-b:a", "256k", "-ar", SR, "-ac", 2, "-movflags", "+faststart"]
BASE = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]


def ff(*args):
    sp.run(list(map(str, [*BASE, *args])), check=True)


def clock(path, count):
    meta = json.loads(sp.check_output(["ffprobe", "-v", "error", "-count_frames",
                                       "-show_streams", "-of", "json", str(path)]))
    v, = [r for r in meta["streams"] if r["codec_type"] == "video"]
    a, = [r for r in meta["streams"] if r["codec_type"] == "audio"]
    require(int(v["nb_read_frames"]) == count and v["r_frame_rate"] == "30/1"
            and (v["width"], v["height"], v["pix_fmt"]) == (1280, 720, "yuv420p"),
            "Wrong image count, rate or format in " + path.name)
    require(int(a["sample_rate"]) == SR and int(a["channels"]) == 2, "Audio clock")
    if path.suffix.lower() == ".mp4":
        require(a["time_base"] == "1/48000" and
                abs(int(a["duration_ts"]) - count * SPF) <= 48, "Audio duration")


def segment(path, kind, start, frames):
    """Return hashes for an exact range of decoded frames or stereo PCM samples."""
    stop = start + frames
    if kind == "video":
        params = ["-map", "0:v:0", "-vf", f"trim=start_frame={start}:end_frame={stop}",
                  "-an", "-pix_fmt", "yuv420p", "-vsync", "0", "-f", "rawvideo"]
        expected = frames * 1280 * 720 * 3 // 2
    else:
        params = ["-map", "0:a:0", "-af", f"atrim=start_sample={start*SPF}:end_sample={stop*SPF}",
                  "-vn", "-ar", "48000", "-ac", "2", "-f", "s24le"]
        expected = frames * SPF * 6
    sha, size = hashlib.sha256(), 0
    cmd = [*BASE, "-i", str(path), *params, "pipe:1"]
    with sp.Popen(cmd, stdout=sp.PIPE) as job:
        for block in iter(lambda: job.stdout.read(1024 * 1024), b""):
            sha.update(block)
            size += len(block)
        require(job.wait() == 0 and size == expected, "Bad decoded " + kind + " range")
    return sha.hexdigest()


def decoded_audio(path, start, frames):
    end = start + frames
    data = sp.check_output([*BASE, "-i", str(path), "-map", "0:a:0", "-vn",
                            "-af", f"atrim=start_sample={start*SPF}:end_sample={end*SPF}",
                            "-ar", "48000", "-ac", "2", "-f", "f32le", "pipe:1"])
    require(len(data) == frames * SPF * 8, "Truncated audio")
    return np.frombuffer(data, "<f4").reshape(-1, 2)


def correlation(x, y):
    xx = np.sum(x*x, dtype="float64")
    yy = np.sum(y*y, dtype="float64")
    require(xx > 0. and yy > 0., "Silent track")
    return float(np.sum(x*y, dtype="float64") / (xx*yy)**.5)


def verify_score(args, meta, sha, frames):
    timing = getattr(args, "prior_timing", None)
    exit_file = getattr(args, "prior_exit", None)
    if meta["mode"] != "scored":
        require("scoreClock" not in meta, "Unexpected score data on voice guide")
        if exit_file is not None:
            score_clock(timing, exit_file)
        return
    require(sha == PIN or (timing is not None and exit_file is not None),
            "Scored replacement requires --prior-timing and --prior-exit")
    expected = score_clock(timing, exit_file)
    legacy = sha == PIN and timing is None and "scoreClock" not in meta
    require(expected["priorFrames"] == frames and (legacy or meta.get("scoreClock") == expected),
            "Score clock does not match preceding cut")
    sources = load(args.sound / "sources.json")
    keys = ("musicStart", "musicSHA256") if legacy else expected
    require(all(k in sources and sources[k] == expected[k] for k in keys),
            "Score sources do not match preceding cut")


def cache_stamps(pictures, sound, meta):
    """Bind a workstation image sequence to its exact sound and animation clock."""
    root = pictures.parent
    pin, stamps = root/"recipe.json", root/"verified"
    if not (pin.exists() or pin.is_symlink() or stamps.exists()):
        return None  # An independent uncached render from render10.py.
    require(pictures.name == "pictures" and not pictures.is_symlink()
            and pin.is_file() and not pin.is_symlink() and stamps.is_dir()
            and not stamps.is_symlink(), "Incomplete local cache")
    recipe = load(pin)
    expected = dict(version=1, offset=0, count=meta["totalFrames"], step=1,
                    dimensions=[1280, 720], mix=meta["mixSHA256"],
                    clock=digest(sound/"clock.json"), speech=digest(sound/"speech.json"))
    for name, value in expected.items():
        require(recipe.get(name) == value, f"Different render or recording ({name})")
    return stamps


def inputs(args):
    sha = digest(args.prior)
    measured = getattr(args, "prior_timing", None)
    if args.prior_sha256 or args.prior_camera or measured:
        require(args.prior_camera and args.prior_sha256 == sha, "Unverified preceding cut")
        require(load(args.prior_camera)["rail"][-4:] == EXIT, "Preceding shot changed")
    else:
        require(sha == PIN, "Expect the verified Unit 9 R2 or supply the replacement digest and rail")
    prior = prior_frames(measured)
    clock(args.prior, prior)
    meta = load(args.sound / "speech.json")
    require(meta.get("mode") != "automatic timing review", "Inspect and verify the timing before joined assembly")
    mix = args.sound / "mix.wav"
    require(meta["rawLockBlob"] == BLOB and meta["fps"] == FPS and meta["sampleRate"] == SR
            and len(meta["paragraphs"]) == 83, "Expected R3 timing")
    require(digest(mix) == meta["mixSHA256"], "Mismatched soundtrack")
    verify_score(args, meta, sha, prior)
    total = meta["totalFrames"]
    with wave.open(str(mix), "rb") as f:
        require(f.getparams()[:4] == (2, 3, SR, total*SPF), "PCM duration")
    n = total if args.first_frames is None else args.first_frames
    require(type(n) is int and 5 <= n <= total, "Invalid proof length")
    numbered = [int(p.stem) for p in args.pngs.glob("*.png")
                if re.fullmatch(r"[0-9]{5}", p.stem)]
    require(sorted(i for i in numbered if i <= n) == list(range(1, n+1)) and
            (args.first_frames is not None or len(numbered) == n), "Missing or extra PNGs")
    stamps = cache_stamps(args.pngs, args.sound, meta)
    pngs = hashlib.sha256()
    for i in range(1, n+1):
        path = args.pngs / f"{i:05}.png"
        with path.open("rb") as f:
            header = f.read(24)
        require(header[:8] == b"\x89PNG\r\n\x1a\n" and
                header[16:24] == struct.pack(">II", 1280, 720), f"Check image {i}")
        identity = digest(path)
        if stamps is not None:
            stamp = stamps / f"{i:05}.sha256"
            require(not path.is_symlink() and stamp.is_file() and not stamp.is_symlink()
                    and stamp.read_text() == identity, f"Wrong or incomplete cached image {i}")
        pngs.update(bytes.fromhex(identity))
    return sha, meta, mix, n, pngs.hexdigest(), prior


def make(args):
    require(not args.output.exists(), "Choose a new review directory")
    sha, meta, mix, n, images, prior = inputs(args)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=args.output.parent) as tmp:
        dst = Path(tmp) / "ready"
        dst.mkdir()
        join = dst / "join.mkv"
        standalone = dst / "Unit-10-R3.mp4"
        review = dst / "Unit-09-tail-10-R3.mp4"
        graph = (
            f"[0:v]trim=start_frame={prior-LEAD}:end_frame={prior},setpts=PTS-STARTPTS,"
            "setsar=1,format=yuv420p[u9];"
            f"[1:v]trim=end_frame={n},setpts=PTS-STARTPTS,setsar=1,"
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[u10];"
            "[u9][u10]concat=n=2:v=1:a=0[v];"
            f"[0:a]atrim=start_sample={(prior-LEAD)*SPF}:end_sample={prior*SPF},"
            "asetpts=PTS-STARTPTS,aformat=sample_fmts=s32:channel_layouts=stereo[a9];"
            f"[2:a]atrim=end_sample={n*SPF},asetpts=PTS-STARTPTS,"
            "aformat=sample_fmts=s32:channel_layouts=stereo[a10];"
            "[a9][a10]concat=n=2:v=0:a=1[a]")
        ff("-i", args.prior, "-framerate", FPS, "-start_number", 1,
           "-i", args.pngs / "%05d.png", "-i", mix, "-filter_complex_threads", 1,
           "-filter_complex", graph, "-map", "[v]", "-map", "[a]", "-c:v", "ffv1",
           "-level", 3, "-r", FPS, *COLOR, "-c:a", "pcm_s24le", "-ar", SR, "-ac", 2, join)
        clock(join, n + LEAD)
        prefix = {}
        for kind in ("video", "audio"):
            prefix[kind] = segment(args.prior, kind, prior-LEAD, LEAD)
            require(prefix[kind] == segment(join, kind, 0, LEAD), "Altered prefix " + kind)
        require(segment(join, "audio", LEAD, n) == segment(mix, "audio", 0, n),
                "Lossless join changed the new mix")
        master = decoded_audio(mix, 0, n)
        quality = {}
        for target, skip in ((standalone, LEAD), (review, 0)):
            ff("-i", join, "-map", "0:v:0", "-map", "0:a:0",
               "-vf", f"trim=start_frame={skip},settb=1/30,setpts=N",
               "-af", f"atrim=start_sample={skip*SPF},asetpts=N/SR/TB",
               "-r", FPS, *COLOR, *ENCODE, target)
            clock(target, n + LEAD - skip)
            track = decoded_audio(target, LEAD-skip, n)
            corr = correlation(master, track)
            require(corr > .99, "Encoded audio alignment failed")
            quality[target.name] = dict(sha256=digest(target), correlation=corr)
        write(dst / "review.json", dict(priorSHA256=sha, pictureCount=n, fps=FPS,
                                         priorFrames=prior, prefixStartFrameZeroBased=prior-LEAD,
                                         scoreClock=meta.get("scoreClock"),
                                         prefix=prefix, prefixFrames=LEAD, mode=meta["mode"],
                                         completeLength=n == meta["totalFrames"],
                                         orderedImageDigest=images, speechSHA256=digest(
                                             args.sound / "speech.json"), files=quality))
        require(not args.output.exists(), "Review path was taken during encoding")
        dst.rename(args.output)
    print(n, "new pictures, 150 verified prefix frames,", meta["mode"], quality)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("prior", "pngs", "sound", "output"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--prior-sha256")
    parser.add_argument("--prior-camera", type=Path)
    parser.add_argument("--prior-timing", type=Path)
    parser.add_argument("--prior-exit", type=Path)
    parser.add_argument("--first-frames", type=int)
    make(parser.parse_args())


if __name__ == "__main__":
    main()
