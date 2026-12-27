"""UNIT=2 blender -b Picture-02.blend --python-exit-code 1 -P mix.py

Creates Direction-02-R4.blend beside the picture. UNIT_SOUND can point
at a different private sound directory. All voices and music are packed.
"""
from pathlib import Path
import bpy, json, os, wave

u = int(os.environ['UNIT'])
s = bpy.context.scene
base = Path(bpy.data.filepath).parent
media = Path(os.getenv('UNIT_SOUND', str(base/'sound'))).resolve()
manifest = json.loads((media/f'u{u}-strips.json').read_text())
assert u in (2, 3, 4) and s.get('unit') == u and s.camera
assert (s.frame_start, s.frame_end, s.render.fps, s.render.fps_base) == (1, manifest['frames'], 30, 1)
assert not (s.sequence_editor and s.sequence_editor.sequences)
assert not bpy.data.sounds, 'Open the silent picture before adding private media'
ed = s.sequence_editor_create()
labels = {m.name for m in s.timeline_markers}

def sound(label, path, channel, first, last):
    src = media/path
    channels = 2 if channel == 1 else 1
    with wave.open(str(src), 'rb') as w:
        assert (w.getframerate(), w.getnchannels()) == (48000, channels), src
        assert w.getnframes() == (last-first+1)*1600, (src, first, last, w.getnframes())
    a = ed.sequences.new_sound(label, str(src), channel, first)
    assert (a.frame_final_start, a.frame_final_end) == (first, last+1), (src, a.frame_final_duration)
    a.volume = 1.0 if channels == 2 else 2**.5  # Compensate Blender's mono center pan.
    # Blender 4.3 rounds some whole-frame audio starts up one sample.
    # Center these starts in the correct sample bin without moving the strip.
    if channel == 2:
        a.sound_offset = -0.5 / 48000
    a.show_waveform = True
    a.color_tag = 'COLOR_05' if channel == 1 else 'COLOR_03'
    a.select = False
    return a

sound('Music and effects', f'u{u}-score.wav', 1, 1, s.frame_end)
assert [r['id'] for r in manifest['strips']] == [m.name for m in sorted(s.timeline_markers, key=lambda m: m.frame)]
prev = 0
for row in manifest['strips']:
    first, last, beat = row['start'], row['end'], row['id']
    assert beat in labels and prev < first <= last <= s.frame_end, row
    a = sound(beat+'  /  Voice', row['file'], 2, first, last)
    a['beat_id'] = beat
    prev = last
assert prev and len(ed.sequences) == len(manifest['strips'])+1
ed.channels[1].name = 'Music and effects'
ed.channels[2].name = 'Narration'
s.render.use_sequencer = True
s.render.image_settings.file_format = 'FFMPEG'
ff = s.render.ffmpeg
ff.format, ff.codec, ff.constant_rate_factor = 'MPEG4', 'H264', 'HIGH'
ff.audio_codec, ff.audio_mixrate, ff.audio_bitrate = 'AAC', 48000, 256
ff.audio_channels = 'STEREO'
s.render.filepath = f'//exports/Direction-Unit-{u:02}-'
s.sync_mode = 'AUDIO_SYNC'
s.use_audio = s.use_audio_scrub = True
s['Edit status'] = 'Review'
guide = next(t for t in bpy.data.texts if t.name.startswith('START HERE'))
# Voice pickups can change the word index after a picture render.
index = media/f'u{u}.json'
if index.is_file():
    cues = json.loads(index.read_text())['beats']
    assert [b['id'] for b in cues] == [row['id'] for row in manifest['strips']]
    title, separator, _ = guide.as_string().partition(cues[0]['id']+'    ')
    assert separator, 'Missing picture cue guide'
    guide.clear()
    guide.write(title)
    for b in cues:
        assert s.timeline_markers[b['id']].frame == b['start']
        guide.write('%s    %d–%d\n%s\n' % (b['id'], b['start'], b['end'], b['text']))
        guide.write('   '.join('%d %s' % (frame, word) for frame, word in b['words'])+'\n\n')
guide.write('\nSOUND\nOpen the Video Sequencer with Shift + F8. Press Home to view all strips.\nChannel 1 carries music and effects. Channel 2 carries the individual voice takes.\nThe sound and fonts travel with this project. Save a copy before editing.\n')
guide.cursor_set(0, character=0)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all()
assert len(bpy.data.sounds) == len(ed.sequences)
for snd in bpy.data.sounds:
    assert snd.packed_file and snd.packed_file.size > 44, snd.name
    snd.filepath = '//sound/'+Path(snd.filepath).relative_to(media).as_posix()
for font in bpy.data.fonts:
    if font.filepath != '<builtin>':
        assert font.packed_file, font.name
        font.filepath = '//fonts/'+Path(font.filepath).name
edition = 'R4'
out = base/f'Direction-{u:02}-{edition}.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)
print('PACKED', out.name, s.frame_end, len(ed.sequences), out.stat().st_size)
