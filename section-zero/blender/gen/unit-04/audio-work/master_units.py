"""Create or verify a joined Blender 4.3.2 timeline. Keep direction.json next to this script.
Build with scene and mix paths relative to ROOT, in a working copy:
blender -b --factory-startup --app-template Video_Editing --disable-autoexec --python-exit-code 1 -P master_units.py -- 3 ROOT
Verify after moving the complete root directory:
blender -b --factory-startup --disable-autoexec ROOT/Direction-01-03.blend --python-exit-code 1 -P master_units.py -- check 3
"""
from pathlib import Path
import json
import sys
import bpy

args = sys.argv[sys.argv.index('--') + 1:]
CHECK = bool(args and args[0] == 'check')
if CHECK:
    args = args[1:]
END = int(args[0])
ROOT = Path(bpy.data.filepath).resolve().parent if CHECK else Path(args[1]).resolve()
CONFIG = json.loads(Path(__file__).with_name('direction.json').read_text())
assert 3 <= END <= len(CONFIG['units'])
assert CONFIG['audio_hz'] == 48000 and CONFIG['fps'] == 30
BASE = f"Direction-01-{END:02d}"
MASTER = ROOT / (BASE + ".blend")
AUDIO = f"Mix-01-{END:02d}.flac"
UNITS = []
LENGTH = 0
for i, row in enumerate(CONFIG['units'][:END], 1):
    assert row['number'] == i and row['frames'] > 0
    UNITS.append((f"{i:02d}  •  {row['title']}", row['scene'], LENGTH+1, row['frames']))
    LENGTH += row['frames']


def build(scene):
    assert not bpy.data.filepath and not MASTER.exists(), "Use a fresh destination for this master"
    assert (ROOT / AUDIO).is_file()
    scene.name = f"Direction  •  Units 1 to {END}"
    scene.frame_start, scene.frame_end, scene.frame_step = 1, LENGTH, 1
    r = scene.render
    r.resolution_x, r.resolution_y = CONFIG['dimensions']
    r.resolution_percentage = 100
    r.fps, r.fps_base = CONFIG['fps'], 1
    r.use_sequencer, r.use_compositing = True, False
    r.filepath = "//exports/" + BASE
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.audio_codec = "MPEG4", "H264", "AAC"
    r.ffmpeg.audio_mixrate, r.ffmpeg.audio_bitrate = CONFIG['audio_hz'], 320
    r.ffmpeg.audio_channels = "STEREO"
    scene.view_settings.view_transform, scene.view_settings.look = "Standard", "None"
    scene.sequencer_colorspace_settings.name = "sRGB"
    scene.use_audio, scene.audio_volume, scene.sync_mode = True, 1, "AUDIO_SYNC"
    ed = scene.sequence_editor_create()
    ed.channels[1].name, ed.channels[2].name = "Joined mix", "Linked pictures"
    mix = ed.sequences.new_sound("Direction • stereo", str(ROOT / AUDIO), 1, 1)
    assert abs(mix.frame_duration - LENGTH) <= 1, mix.frame_duration
    mix.frame_final_duration = LENGTH
    mix.show_waveform, mix.select = True, False
    mix.sound.filepath = "//" + AUDIO
    tags = ["COLOR_04", "COLOR_05", "COLOR_03", "COLOR_06", "COLOR_02", "COLOR_07"]
    for (name, path, start, count), tag in zip(UNITS, tags, strict=False):
        assert (ROOT / path).is_file(), path
        with bpy.data.libraries.load(str(ROOT / path), link=True) as (src, dst):
            assert len(src.scenes) == 1, (path, src.scenes)
            dst.scenes = list(src.scenes)
        part = dst.scenes[0]
        assert (part.frame_start, part.frame_end) == (1, count), (path, part.frame_start, part.frame_end)
        assert part.render.fps / part.render.fps_base == CONFIG['fps'], path
        strip = ed.sequences.new_scene(name, part, 2, start)
        strip.scene_input = "CAMERA"
        strip.color_tag, strip.select = tag, False
        scene.timeline_markers.new(name, frame=start)
    for lib in bpy.data.libraries:
        if not lib.filepath.startswith("//"):
            lib.filepath = "//" + Path(lib.filepath).resolve().relative_to(ROOT).as_posix()
    scene.frame_set(1)
    guide = bpy.data.texts.new("Direction • Editing guide")
    guide.write(f"Direction\nUnits 1 to {END}  |  {LENGTH} frames at 30 fps\n\n" +
                ''.join(f"{name}   Frames {start}–{start+count-1}\n" for name, path, start, count in UNITS) +
                "\nThe upper track links the cameras. Open the corresponding unit file to edit its picture. "
                "The lower track plays the joined stereo mix. Keep the folders together. "
                "Press Home in the Sequencer to fit all units.\n")
    guide.cursor_set(0, character=0)
    for area in bpy.context.screen.areas:
        if area.type == "FILE_BROWSER":
            area.type = "TEXT_EDITOR"
            space = area.spaces.active
            space.text, space.top = guide, 0
            space.show_line_numbers, space.show_word_wrap = False, True
        elif area.type == "SEQUENCE_EDITOR":
            space = area.spaces.active
            space.show_region_ui = False
            if space.view_type == "SEQUENCER":
                space.show_seconds, space.show_markers = True, True
                region = next(r for r in area.regions if r.type == "WINDOW")
                with bpy.context.temp_override(area=area, region=region):
                    bpy.ops.sequencer.view_all()


def verify(scene):
    r = scene.render
    assert (r.fps, r.fps_base, scene.frame_start, scene.frame_end, scene.frame_step) == (CONFIG['fps'], 1, 1, LENGTH, 1)
    assert [r.resolution_x, r.resolution_y] == CONFIG['dimensions'] and r.resolution_percentage == 100
    assert r.use_sequencer and scene.use_audio and scene.audio_volume == 1
    ed = scene.sequence_editor
    assert len(ed.sequences_all) == END+1 and not any(channel.mute for channel in ed.channels)
    assert not any(strip.mute for strip in ed.sequences_all)
    mix, = [strip for strip in ed.sequences_all if strip.type == "SOUND"]
    assert (mix.channel, mix.volume, mix.frame_final_start, mix.frame_final_end) == (1, 1, 1, LENGTH+1)
    assert mix.sound.filepath == "//" + AUDIO and (ROOT / AUDIO).is_file()
    assert (mix.sound.samplerate, mix.sound.channels) == (CONFIG['audio_hz'], "STEREO")
    assert not [lib.name for lib in bpy.data.libraries if lib.is_missing]
    for lib in bpy.data.libraries:
        assert lib.filepath.startswith("//"), lib.filepath
        target = (ROOT / lib.filepath[2:]).resolve()
        assert target.is_relative_to(ROOT) and target.is_file(), target
    for name, path, start, count in UNITS:
        strip = ed.sequences[name]
        assert strip.type == "SCENE" and strip.scene_input == "CAMERA" and strip.scene.camera
        assert strip.scene.library.filepath == "//" + path
        assert (strip.scene.frame_start, strip.scene.frame_end) == (1, count)
        assert (strip.channel, strip.frame_final_start, strip.frame_final_end) == (2, start, start + count)
        assert scene.timeline_markers[name].frame == start
        print(name, start, start + count - 1, strip.scene.library.filepath)
    print("Verified", END, "linked pictures, one stereo mix,", LENGTH, "frames and", len(bpy.data.libraries), "libraries")


if __name__ == "__main__":
    scene = bpy.context.scene
    if not CHECK:
        build(scene)
    verify(scene)
    if not CHECK:
        bpy.ops.wm.save_as_mainfile(filepath=str(MASTER), compress=True, relative_remap=False)
