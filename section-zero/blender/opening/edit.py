"""blender -b --factory-startup --app-template Video_Editing --python-exit-code 1 -P edit.py

Keep the four movies together. OPENING_DIR defaults to the script's directory.
The generated timeline links these files and contains no embedded source media.
"""
from pathlib import Path
import bpy, hashlib, os

root = Path(os.getenv('OPENING_DIR', str(Path(__file__).resolve().parent))).resolve()
out = root/'Direction-Opening.blend'
rows = [
    ('Section-Zero-Unit-01-v3.mp4', 1290, 'Workshop'),
    ('Direction-Unit-02.mp4', 2782, 'One number'),
    ('Direction-Unit-03.mp4', 4145, 'Plane and direction'),
    ('Direction-Unit-04.mp4', 1908, 'A third number'),
]
s = bpy.context.scene
s.name = 'Direction • Opening'
ed = s.sequence_editor_create()
assert not ed.sequences and not bpy.data.filepath, 'Start with the empty Video_Editing template'
for obj in list(s.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
r = s.render
r.fps, r.fps_base = 30, 1
r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
r.use_sequencer, r.use_compositing, r.use_stamp = True, False, False
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor = 'MPEG4', 'H264', 'HIGH'
r.ffmpeg.audio_codec, r.ffmpeg.audio_mixrate, r.ffmpeg.audio_bitrate = 'AAC', 48000, 256
r.ffmpeg.audio_channels = 'STEREO'
r.filepath = '//exports/Direction-Opening-'
s.frame_start, s.frame_end = 1, sum(length for _, length, _ in rows)
s.view_settings.view_transform, s.view_settings.look = 'Standard', 'None'
s.view_settings.exposure, s.view_settings.gamma = 0, 1
s.sequencer_colorspace_settings.name = 'sRGB'
s.sync_mode = 'AUDIO_SYNC'
s.use_audio = s.use_audio_scrub = True
s['Approved through'] = rows[0][1]
s['Playback rate'] = '30 fps'
s['Master audio rate'] = '48000 Hz'
txt = bpy.data.texts.new('START HERE • Direction')
txt.write('DIRECTION   /   SECTION ZERO\n\nMove this file with all four movies.\nPress Space to play. Home fits the timeline.\n\n')
start = 1
pairs = []
for u, (name, count, title) in enumerate(rows, 1):
    path = root/name
    with path.open('rb') as src:
        checksum = hashlib.file_digest(src, 'sha256').hexdigest()
    status = 'V3 LOCKED' if u == 1 else 'REVIEW'
    label = f'{u:02}   {title}   /   {status}'
    video = ed.sequences.new_movie(label, str(path), 2, start)
    sound = ed.sequences.new_sound(f'{u:02}   Mix   /   {status}', str(path), 1, start)
    assert video.frame_final_duration == count and abs(video.fps-30) < .001, name
    assert abs(sound.frame_final_duration-count) <= 1, (name, sound.frame_final_duration)
    for a in (video, sound):
        a.frame_final_duration = count
        a['status'], a['unit'], a['source_sha256'] = status, u, checksum
        a.lock, a.select = u == 1, False
        a.color_tag = 'COLOR_04' if u == 1 else ('COLOR_05' if a == video else 'COLOR_06')
        assert a.frame_final_start == start and a.frame_final_end == start+count
    sound.show_waveform = True
    pairs.append((video, sound, name))
    s.timeline_markers.new(f'{u:02}  {status}', frame=start)
    txt.write(f'{label}\nFrames {start}–{start+count-1}\n\n')
    start += count
assert start == s.frame_end+1 and len(ed.sequences) == 8
ed.channels[1].name = 'Mix'
ed.channels[2].name = 'Picture'
s.frame_set(1)
txt.write('The first picture and mix are locked.\n\nEdit a unit in its native scene. Replace the matching movie and reload it in the Sequencer. If a duration changes, update the frame totals and rebuild the assembly.\n\nSubtract the first frame of a unit and add 1 to find the frame in that unit.\n')
txt.cursor_set(0, character=0)
for area in bpy.context.screen.areas:
    if area.type == 'FILE_BROWSER':
        area.type = 'TEXT_EDITOR'
        pane = area.spaces.active
        pane.text, pane.show_line_numbers, pane.show_word_wrap = txt, False, True
        pane.show_syntax_highlight, pane.font_size, pane.top = False, 14, 0
    elif area.type == 'SEQUENCE_EDITOR':
        pane = area.spaces.active
        pane.show_region_ui = False
        if pane.view_type == 'SEQUENCER':
            pane.show_seconds = True
            window = next(w for w in area.regions if w.type=='WINDOW')
            with bpy.context.temp_override(area=area, region=window):
                bpy.ops.sequencer.view_all()
bpy.context.workspace.name = 'Direction'
bpy.context.preferences.filepaths.save_version = 0
for video, sound, name in pairs:
    video.filepath = sound.sound.filepath = '//'+name
    assert not sound.sound.packed_file
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)
print('ASSEMBLY', out.name, s.frame_end, len(ed.sequences), out.stat().st_size)
