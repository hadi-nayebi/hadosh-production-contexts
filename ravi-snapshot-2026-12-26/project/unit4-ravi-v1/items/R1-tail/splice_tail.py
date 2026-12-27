#!/usr/bin/env python3
"""Splice the Cut 16 Unit 4 tail into a Unit 4 candidate, frame-exact.

Out frames 1-1815 are stream-copied from the candidate (decoded pixels
therefore identical to the candidate). Out frames 1816-1928 are Cut 16
Unit 4 local frames 1796-1908, decoded to raw yuv420p (no RGB round-trip,
as in scripts/assemble_u4v1.py) and re-encoded with the kit preset
(libx264 CRF 15, medium, yuv420p, 30 fps), starting with an IDR frame.
The two parts are joined with the concat demuxer (video stream copy) and
the supplied audio is muxed in as AAC 256 kb/s, 48 kHz (kit preset).

Cut 16 film mapping: Unit 4 local frame 1 = film frame 8250 (1-based),
so local 1796-1908 = film 0-based frame indices 10044-10156.

Usage:
  splice_tail.py CANDIDATE.mp4 OUTPUT.mp4 AUDIO.wav [--film CUT16.mp4]

The candidate must have exactly 1928 frames at 1280x720, 30 fps, yuv420p.
"""
import argparse
import os
import subprocess as sp
import sys
import tempfile

P = os.path.expanduser("~/workspace/projects/section-zero-blender/")
sys.path.insert(0, P + "kit")
import encode as ENC  # noqa: E402

DEFAULT_FILM = P + "cut16-build/out/Direction-Units-01-06-Cut-16.mp4"
HEAD_FRAMES = 1815          # out 1..1815 from candidate
TAIL_FRAMES = 113           # out 1816..1928
TOTAL_FRAMES = HEAD_FRAMES + TAIL_FRAMES  # 1928
FILM_TAIL_START0 = 8249 + (1796 - 1)      # 10044, 0-based film index
FS = 1280 * 720 * 3 // 2                  # one yuv420p frame, bytes


def run(cmd):
    sp.run(cmd, check=True)


def probe(path):
    import json
    out = sp.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=nb_frames,width,height,pix_fmt,r_frame_rate",
         "-of", "json", path], text=True)
    s = json.loads(out)["streams"][0]
    return dict(nb_frames=int(s["nb_frames"]), width=s["width"],
                height=s["height"], pix_fmt=s["pix_fmt"],
                r_frame_rate=s["r_frame_rate"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("candidate")
    ap.add_argument("output")
    ap.add_argument("audio", help="audio file to mux (e.g. final u4 wav)")
    ap.add_argument("--film", default=DEFAULT_FILM,
                    help="Cut 16 film mp4 (default: %(default)s)")
    a = ap.parse_args()

    for f in (a.candidate, a.audio, a.film):
        assert os.path.exists(f), f
    info = probe(a.candidate)
    assert info == dict(nb_frames=TOTAL_FRAMES, width=1280, height=720,
                        pix_fmt="yuv420p", r_frame_rate="30/1"), info

    out_dir = os.path.dirname(os.path.abspath(a.output))
    os.makedirs(out_dir, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out_dir, prefix=".r1-tail-") as td:
        head = os.path.join(td, "head.mp4")
        tail = os.path.join(td, "tail.mp4")
        lst = os.path.join(td, "concat.txt")

        # Head: stream copy, so decoded frames 1..1815 are bit-identical
        # to the candidate's.
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a.candidate,
             "-map", "0:v", "-frames:v", str(HEAD_FRAMES),
             "-c:v", "copy", "-an", head])

        # Tail: Cut 16 local 1796..1908 via raw yuv420p, kit encode preset.
        dec = ["ffmpeg", "-v", "error", "-threads", "2", "-i", a.film,
               "-vf", "select=between(n\\,%d\\,%d)"
                      % (FILM_TAIL_START0, FILM_TAIL_START0 + TAIL_FRAMES - 1),
               "-fps_mode", "passthrough",
               "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"]
        enc = ["ffmpeg", "-nostdin", "-v", "error", "-y",
               "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "1280x720",
               "-r", "30", "-i", "-", "-map", "0:v",
               *ENC.VIDEO, "-threads", "2", "-an", tail]
        pd = sp.Popen(dec, stdout=sp.PIPE)
        pe = sp.Popen(enc, stdin=sp.PIPE)
        got = 0
        while True:
            chunk = pd.stdout.read(FS)
            if not chunk:
                break
            assert len(chunk) == FS, len(chunk)
            pe.stdin.write(chunk)
            got += 1
        pd.stdout.close()
        assert pd.wait() == 0
        pe.stdin.close()
        assert pe.wait() == 0
        assert got == TAIL_FRAMES, got

        # Join head+tail by stream copy; mux supplied audio (kit preset).
        with open(lst, "w") as fh:
            fh.write("file '%s'\nfile '%s'\n" % (head, tail))
        run(["ffmpeg", "-nostdin", "-v", "error", "-y",
             "-f", "concat", "-safe", "0", "-i", lst, "-i", a.audio,
             "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", *ENC.AUDIO, *ENC.MUX, a.output])

    print("spliced %d frames (%d copied + %d Cut16 tail) -> %s (%.1f MB)"
          % (TOTAL_FRAMES, HEAD_FRAMES, TAIL_FRAMES, a.output,
             os.path.getsize(a.output) / 1e6))


if __name__ == "__main__":
    main()
