"""One encode preset for every unit (Unit 1 v5/FINAL settings: libx264 CRF 15, yuv420p, AAC 256 kb/s, 48 kHz).

Colour (U1-ENC-TAGS, Dec 25 2026): RGB renders are converted to YUV with the BT.709 matrix in limited (TV)
range and the stream is tagged BT.709, the HD standard (ITU-R BT.709; FFmpeg scale filter options
out_color_matrix/out_range, ffmpeg codec options -colorspace/-color_primaries/-color_trc/-color_range).
Before this, swscale converted PNG RGB with its default BT.601 matrix and wrote no tags, so players guessed
(most assume BT.709 for 720p) and shifted colours slightly (greens/reds). Proof: unit1-fix2/proof/enc-tags.json.
"""
COLOR_VF = ('scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,'
            'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv')
COLOR_TAGS = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
VIDEO = ['-vf', COLOR_VF, '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30',
         *COLOR_TAGS]
AUDIO = ['-c:a', 'aac', '-b:a', '256k', '-ar', '48000']
MUX = ['-movflags', '+faststart']

def args(frames_pattern, audio_wav, out_mp4, threads=2):
    """ffmpeg argv for PNG sequence + wav -> delivery MP4 (threads capped for the 1.5-core machine)."""
    return ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', '30', '-i', frames_pattern, '-i', audio_wav,
            '-map', '0:v', '-map', '1:a', *VIDEO, '-threads', str(threads), *AUDIO, '-shortest', *MUX, out_mp4]

def check(mp4):
    """True when the video stream carries the BT.709 tags (ffprobe)."""
    import json, subprocess
    s = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=pix_fmt,color_space,color_primaries,color_transfer,color_range', '-of', 'json', mp4]))['streams'][0]
    want = dict(pix_fmt='yuv420p', color_space='bt709', color_primaries='bt709', color_transfer='bt709', color_range='tv')
    return all(s.get(k) == v for k, v in want.items()), s

# --- Splice / assembly colour guard (U1-SPLICE-709, Dec 25 2026) ---
# Old deliveries: swscale default BT.601 matrix, limited range, NO colour tags.
# New renders: BT.709 matrix, limited range, tagged (COLOR_VF/COLOR_TAGS above).
# Stream-copying an old segment into a BT.709-tagged joined film makes players
# decode its BT.601 YUV as BT.709 and shift colours at the join. Rule: an
# untagged (or BT.601-tagged) segment is decoded AS BT.601 and re-encoded ONCE
# to tagged BT.709 before any join; only tagged BT.709 segments may stream-copy.
# Method: FFmpeg scale filter in_color_matrix/out_color_matrix + in_range/
# out_range override the autodetected YCbCr type (ffmpeg-filters scale docs);
# setparams forces the frame colour properties the encoder writes as tags.
# accurate_rnd+full_chroma_int+full_chroma_inp (U1-RENDER-PREP, Dec 25 2026): swscale's default fast rounding
# darkened converted Unit 2 by ~1.1 levels (signed mean -1.03/-1.32/-1.06 RGB, the same step Hadi saw at the
# Cut 15 Unit 2->3 join); with these flags the bias is +0.24/0.00/+0.05 (ffmpeg-scaler docs, sws_flags).
CONVERT_VF = ('scale=in_color_matrix=bt601:in_range=tv:out_color_matrix=bt709:out_range=tv:'
              'flags=accurate_rnd+full_chroma_int+full_chroma_inp,'
              'format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv')

def probe(mp4):
    """Video-stream colour fields via ffprobe (dict, may hold 'unknown')."""
    import json, subprocess
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
        '-show_entries', 'stream=pix_fmt,color_space,color_primaries,color_transfer,color_range',
        '-of', 'json', mp4]))['streams'][0]

def classify(mp4):
    """'bt709' (tagged, copy-safe) | 'bt601' (untagged or 601-tagged, convert) | 'other' (refuse)."""
    s = probe(mp4)
    if (s.get('color_space'), s.get('color_primaries'), s.get('color_transfer'), s.get('color_range')) == \
            ('bt709', 'bt709', 'bt709', 'tv'):
        return 'bt709'
    # Untagged = the old deliveries: matrix unknown; range tv or unknown (limited either way).
    # smpte170m is ffprobe's name for the BT.601 matrix when tagged.
    if s.get('color_space') in (None, 'unknown', 'smpte170m', 'bt470bg') and \
            s.get('color_range') in (None, 'unknown', 'tv'):
        return 'bt601'
    return 'other'

# Concat stream-copy needs identical streams, not only colour tags (U1-RENDER-PREP, Dec 25 2026; ffmpeg-formats
# concat demuxer: "All files must have the same streams (same codecs, same time base, etc.)").
COPY_VIDEO_KEYS = ('codec_name', 'profile', 'width', 'height', 'pix_fmt', 'r_frame_rate', 'time_base',
                   'sample_aspect_ratio')
COPY_AUDIO_KEYS = ('codec_name', 'sample_rate', 'channels', 'channel_layout', 'time_base')

def stream_params(mp4):
    """Copy-relevant parameters of the first video and audio stream ({'v': {...}, 'a': {...} or None})."""
    import json, subprocess
    ss = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', mp4]))['streams']
    v = next((x for x in ss if x.get('codec_type') == 'video'), None)
    a = next((x for x in ss if x.get('codec_type') == 'audio'), None)
    norm = lambda x: None if x in (None, '0:1', 'N/A') else x
    vv = {k: norm(v.get(k)) for k in COPY_VIDEO_KEYS} if v else None
    if vv is not None and vv.get('sample_aspect_ratio') is None:
        vv['sample_aspect_ratio'] = '1:1'  # unset SAR (0:1 / N/A) displays square: same as 1:1
    return dict(v=vv,
                a={k: norm(a.get(k)) for k in COPY_AUDIO_KEYS} if a else None)

def params_mismatch(inputs):
    """List of (field, [values]) that differ between inputs (video fields, audio presence, audio fields)."""
    ps = [stream_params(p) for p in inputs]
    out = []
    for kind, keys in (('v', COPY_VIDEO_KEYS), ('a', COPY_AUDIO_KEYS)):
        if len({x[kind] is None for x in ps}) > 1:
            out.append((kind + ' stream present', [x[kind] is not None for x in ps])); continue
        if ps[0][kind] is None:
            continue
        for k in keys:
            vals = [x[kind].get(k) for x in ps]
            if len({str(v) for v in vals}) > 1:
                out.append((kind + '.' + k, vals))
    return out

def assert_copy_safe(inputs):
    """Raise unless every input is tagged BT.709 AND all share codec/profile/size/fps/timebase/pix_fmt/audio."""
    bad = [(p, classify(p)) for p in inputs if classify(p) != 'bt709']
    if bad:
        raise ValueError('stream-copy into BT.709-tagged film refused, convert first '
                         '(kit.encode.normalize): %r' % (bad,))
    mm = params_mismatch(inputs)
    if mm:
        raise ValueError('stream-copy refused, segments differ (re-encode with kit.encode.normalize(force=True)): %r' % (mm,))
    return True

def normalize_args(src, dst, threads=2, force=False):
    """ffmpeg argv bringing one segment to tagged BT.709: copy if already tagged, else convert once.
    force=True re-encodes a tagged BT.709 segment to the kit preset (x264 CRF 15, 30 fps, AAC 256k) so its
    stream parameters match the other parts of a concat; colour stays BT.709 (no matrix change)."""
    kind = classify(src)
    if kind == 'other':
        raise ValueError('refusing unknown colour tags, decide explicitly: %s %r' % (src, probe(src)))
    if kind == 'bt709' and force:
        return ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-map', '0:v', '-map', '0:a?',
                '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30',
                *COLOR_TAGS, '-threads', str(threads), *AUDIO, *MUX, dst]
    if kind == 'bt709':
        return ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-map', '0', '-c', 'copy', *MUX, dst]
    return ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-map', '0:v', '-map', '0:a?',
            '-vf', CONVERT_VF, '-c:v', 'libx264', '-crf', '15', '-preset', 'medium',
            '-pix_fmt', 'yuv420p', '-r', '30', *COLOR_TAGS, '-threads', str(threads),
            '-c:a', 'copy', *MUX, dst]

def normalize(src, dst, threads=2, force=False):
    """Run normalize_args; verify the result really carries the BT.709 tags. Returns kind of src."""
    import os, subprocess
    assert os.path.abspath(src) != os.path.abspath(dst), 'normalize must not overwrite its input'
    kind = classify(src)
    subprocess.run(normalize_args(src, dst, threads, force), check=True)
    ok, s = check(dst)
    assert ok, 'normalized output not BT.709-tagged: %s %r' % (dst, s)
    return kind

def join(inputs, dst, workdir, copy_only=False, threads=2):
    """Concatenate segments into one BT.709-tagged film. Untagged/BT.601 segments are
    converted once (normalize) into workdir first; with copy_only=True they are refused
    outright instead of converted. Parts whose streams still differ (codec, profile, size, fps, timebase,
    pix_fmt, audio presence/params) are re-encoded once to the kit preset; copy_only=True refuses them instead.
    The concat itself is always stream-copy of tagged, identical-stream parts."""
    import os, subprocess
    assert inputs and all(os.path.abspath(p) != os.path.abspath(dst) for p in inputs)
    if copy_only:
        assert_copy_safe(inputs)
        parts = list(inputs)
    else:
        os.makedirs(workdir, exist_ok=True)
        parts = []
        for i, p in enumerate(inputs):
            if classify(p) == 'bt709':
                parts.append(p)
            else:
                q = os.path.join(workdir, 'seg%03d-709.mp4' % i)
                normalize(p, q, threads)
                parts.append(q)
        if params_mismatch(parts):  # colour fixed but streams still differ: re-encode each part once to the preset
            fixed = []
            for i, p in enumerate(parts):
                q = os.path.join(workdir, 'seg%03d-preset.mp4' % i)
                normalize(p, q, threads, force=True)
                fixed.append(q)
            parts = fixed
    assert_copy_safe(parts)
    lst = os.path.join(workdir, 'concat.txt')
    os.makedirs(workdir, exist_ok=True)
    with open(lst, 'w') as f:
        for p in parts:
            f.write("file '%s'\n" % os.path.abspath(p).replace("'", "'\\''"))
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0',
                    '-i', lst, '-map', '0', '-c', 'copy', *MUX, dst], check=True)
    ok, s = check(dst)
    assert ok, 'joined film not BT.709-tagged: %s %r' % (dst, s)
    return parts
