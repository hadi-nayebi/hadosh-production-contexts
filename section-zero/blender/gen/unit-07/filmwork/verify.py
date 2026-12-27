"""Verify a 30 fps Direction review against its picture and mix.

Run with Python 3.9+ and FFmpeg/ffprobe in PATH. All frame numbers in the report
are one-based. Motion diagnostics are viewing cues, not an artistic verdict.
"""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import subprocess

FPS, RATE = 30, 48000
W, H = 384, 216
FF = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "2", "-filter_threads", "1"]
PHONE = ["-map", "0:v:0", "-vf", f"scale={W}:{H}:flags=area,format=gray",
         "-threads", "1", "-fps_mode", "passthrough", "-f", "rawvideo"]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def inspect(path, kind, n):
    fields = ("stream=codec_name,width,height,pix_fmt,avg_frame_rate,time_base,start_pts,"
              "duration_ts,nb_frames,channels,channel_layout,sample_rate,extradata_hash:"
              "packet=pts,dts,duration,size,data_hash:packet_side_data=skip_samples,discard_padding")
    doc = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", kind, "-show_entries", fields,
        "-show_data_hash", "sha256", "-of", "json", path]))
    stream, = doc["streams"]
    packets = doc["packets"]
    label = f"{path.name} ({kind})"
    tb = Fraction(stream["time_base"])
    check(stream["start_pts"] == 0 and stream["duration_ts"] * tb == Fraction(n, FPS),
          label + " has an incorrect start or duration")
    check(len(packets) == int(stream["nb_frames"]), label + " has missing packets")
    check(all(p["data_hash"].startswith("SHA256:") and p["duration"] > 0 for p in packets),
          label + " has unverifiable packets")
    check(all(a["dts"] < b["dts"] for a, b in zip(packets, packets[1:])),
          label + " has non-monotonic decode timestamps")
    if kind == "v":
        check((stream["codec_name"], stream["width"], stream["height"], stream["pix_fmt"]) ==
              ("h264", 1280, 720, "yuv420p"), label + " has incorrect video format")
        tick = 1 / (FPS * tb)
        check(Fraction(stream["avg_frame_rate"]) == FPS and len(packets) == n and
              all(p["duration"] == tick for p in packets) and
              all(t == i * tick for i, t in enumerate(sorted(p["pts"] for p in packets))),
              label + " has missing, repeated or mistimed frames")
    else:
        check((stream["codec_name"], int(stream["sample_rate"]), stream["channels"],
               stream["channel_layout"], tb) == ("aac", RATE, 2, "stereo", Fraction(1, RATE)),
              label + " has incorrect audio format")
        skip = sum(s.get("skip_samples", 0) for s in packets[0].get("side_data_list", []))
        cursor = -skip
        for p in packets:
            check(p["pts"] == p["dts"] == cursor, label + " has a sample gap or overlap")
            cursor += p["duration"]
        check(cursor == n * RATE // FPS, label + " has an incorrect final audio sample")
    # Hash ordered packet payload digests together with their timing and priming.
    serialized = json.dumps([stream["time_base"], stream["extradata_hash"], packets],
                            sort_keys=True, separators=(",", ":")).encode()
    return {"packets": len(packets), "packet_manifest_sha256": hashlib.sha256(serialized).hexdigest()}


def annex_b(path, n):
    # FFmpeg's concat demuxer can repeat SPS/PPS inside keyframes. Compare all
    # NAL units, including the parameter sets, in a common framing in that case.
    data = subprocess.check_output(FF + ["-i", path, "-map", "0:v:0", "-c:v", "copy",
                                         "-bsf:v", "h264_mp4toannexb", "-f", "framehash",
                                         "-hash", "sha256", "-"])
    check(sum(not line.startswith(b"#") for line in data.splitlines()) == n,
          "Incorrect number of Annex B packets")
    return hashlib.sha256(data).hexdigest()


def decode_sound(path, n):
    # AAC may decode an entire final 1024-sample block despite a shorter MP4
    # presentation duration. Report encoder padding separately from audible time.
    raw = subprocess.check_output(FF + ["-i", path, "-map", "0:a:0", "-f", "s16le", "-"])
    expected = n * (RATE // FPS)
    decoded, partial = divmod(len(raw), 4)
    check(not partial and expected <= decoded <= ((expected + 1023) // 1024) * 1024,
          "Decoded PCM length disagrees with AAC presentation time")
    return {"samples_per_channel": expected, "decoded_per_channel": decoded,
            "trailing_padding_per_channel": decoded - expected,
            "presented_pcm_s16le_sha256": hashlib.sha256(raw[:4 * expected]).hexdigest()}


def motion(path, n):
    # Check real decoder output with no inserted hold frames. Sample the luma
    # every 17 pixels, walking diagonally through successive rows.
    refs = {0, n // 2, n - 1}
    frames, changes = {}, []
    quiet = longest = 0
    quiet_end = 1
    last = previous = None
    with subprocess.Popen(FF + ["-i", path] + PHONE + ["-"], stdout=subprocess.PIPE) as proc:
        for i in range(n):
            frame = proc.stdout.read(W * H)
            check(len(frame) == W * H, f"Video ended early at frame {i + 1}")
            if i in refs:
                frames[i] = frame
            sample = frame[::17]
            if last is not None:
                delta = sum(abs(a-b) for a, b in zip(sample, last)) / len(sample)
                changes.append((delta, i + 1))
                quiet = quiet + 1 if delta < 0.10 else 0
                if quiet > longest:
                    longest, quiet_end = quiet, i + 1
                # A missing grid layer briefly turned black in a single render.
                # Reject two large changes that return to almost the same picture.
                if previous is not None and delta>1.5 and changes[-2][0]>1.5:
                    bridge = sum(abs(a-b) for a,b in zip(sample, previous)) / len(sample)
                    check(bridge > .25 * min(delta,changes[-2][0]), f"Isolated flash at frame {i}")
            previous, last = last, sample
        extra = proc.stdout.read()
        check(proc.wait() == 0 and not extra, "Video decode failed or contains extra frames")
    # Request just before the target timestamp to avoid rounding up a frame.
    for i, expected in frames.items():
        seconds = max(0, (i - 0.1) / FPS)
        actual = subprocess.check_output(FF + ["-ss", f"{seconds:.9f}", "-i", path] +
                                         PHONE + ["-frames:v", "1", "-"])
        check(expected == actual, f"Random access mismatch at frame {i + 1}")
    moving = sum(d >= 0.10 for d, _ in changes)
    check(moving > 0, "No visible picture motion at phone size")
    return {"resolution": [W, H], "decoded_frames": n, "seek_match_frames": sorted(i + 1 for i in refs),
            "transitions_mean_luma_delta_at_least_0.10": moving,
            "longest_quiet_interval_frames": [quiet_end - longest, quiet_end],
            "largest_changes": [{"frame": f, "mean_luma_delta": round(d, 3)}
                                for d, f in sorted(changes, reverse=True)[:5]]}


def verify(film, picture, mix, frames):
    check(frames > 1, "Expected a multi-frame film")
    report = {"frames": frames, "fps": FPS, "seconds": frames / FPS, "audio_hz": RATE,
              "channels": 2, "start_seconds": 0, "samples_per_frame": RATE // FPS}
    for key, kind, source in (("video", "v", picture), ("audio", "a", mix)):
        track = inspect(film, kind, frames)
        original = inspect(source, kind, frames)
        match = track == original
        if not match and kind == "v":
            normalized = annex_b(film, frames)
            check(normalized == annex_b(source, frames), "H.264 packets or timestamps changed")
            track.update(annex_b_packet_identity=True, annex_b_manifest_sha256=normalized,
                         original_packet_manifest_sha256=original["packet_manifest_sha256"])
        else:
            check(match, f"{key} packets or timestamps changed")
        report[key] = dict(track, mp4_packet_identity=match)
    report["audio"].update(decode_sound(film, frames))
    report["phone"] = motion(film, frames)
    report["full_decode"] = True
    report["files"] = {k: {"name": p.name, "sha256": digest(p)}
                       for k, p in (("film", film), ("picture", picture), ("mix", mix))}
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("film", "picture", "mix"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.report and args.report.resolve() in {p.resolve() for p in (args.film, args.picture, args.mix)}:
        parser.error("The report must not overwrite an input")
    output = json.dumps(verify(args.film, args.picture, args.mix, args.frames), indent=2)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(output + "\n", encoding="utf-8")
    print(output)
