"""Create or verify the linked Direction opening in Blender 4.3.2.

blender -b --factory-startup --app-template Video_Editing --disable-autoexec --python-exit-code 1 -P master.py
blender -b --factory-startup --disable-autoexec opening/Direction-Opening.blend --python-exit-code 1 -P master.py -- check
Rebuild in a fresh folder. The two GEN scenes are always read-only inputs.
"""
from pathlib import Path
import sys
import bpy

CHECK = "--" in sys.argv and "check" in sys.argv[sys.argv.index("--") + 1:]
ROOT = Path(bpy.data.filepath).resolve().parent if CHECK else Path(__file__).resolve().parent / "opening"
MASTER = ROOT / "Direction-Opening.blend"
UNITS = (
    ("01  •  Workshop", "unit1-final/Atelier-Ravi-GEN.blend", 1, 1356),
    ("02  •  One number", "unit2-build/Picture-02-GEN.blend", 1357, 2748),
)
AUDIO = "Opening.m4a"
LENGTH = 4104


def build(scene):
    assert not bpy.data.filepath and not MASTER.exists(), "Build in a fresh folder"
    scene.name = "Direction  •  Units 1 and 2"
    scene.frame_start, scene.frame_end, scene.frame_step = 1, LENGTH, 1
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
    r.fps, r.fps_base = 30, 1
    r.use_sequencer, r.use_compositing = True, False
    r.filepath = "//exports/Direction-Opening"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.audio_codec = "MPEG4", "H264", "AAC"
    r.ffmpeg.audio_mixrate, r.ffmpeg.audio_bitrate = 48000, 256
    r.ffmpeg.audio_channels = "STEREO"
    scene.view_settings.view_transform, scene.view_settings.look = "Standard", "None"
    scene.sequencer_colorspace_settings.name = "sRGB"
    scene.use_audio, scene.audio_volume, scene.sync_mode = True, 1, "AUDIO_SYNC"
    ed = scene.sequence_editor_create()
    ed.channels[1].name, ed.channels[2].name = "Joined mix", "Linked pictures"
    mix = ed.sequences.new_sound("Opening • stereo", str(ROOT / AUDIO), 1, 1)
    assert abs(mix.frame_duration - LENGTH) <= 1, mix.frame_duration
    mix.frame_final_duration = LENGTH
    mix.show_waveform, mix.select = True, False
    mix.sound.filepath = "//" + AUDIO
    for (name, path, start, count), tag in zip(UNITS, ("COLOR_04", "COLOR_05")):
        with bpy.data.libraries.load(str(ROOT / path), link=True) as (src, dst):
            assert len(src.scenes) == 1
            dst.scenes = list(src.scenes)
        part = dst.scenes[0]
        assert (part.frame_start, part.frame_end) == (1, count)
        strip = ed.sequences.new_scene(name, part, 2, start)
        strip.scene_input = "CAMERA"
        strip.color_tag, strip.select = tag, False
        scene.timeline_markers.new(name, frame=start)
    for lib in bpy.data.libraries:
        if not lib.filepath.startswith("//"):
            lib.filepath = "//" + Path(lib.filepath).resolve().relative_to(ROOT).as_posix()
    scene.frame_set(1)
    guide = bpy.data.texts.new("Direction • Editing guide")
    guide.write("Direction\nUnits 1 and 2  |  2 min 16.8 s\n\n"
                "Unit 1   Frames 1–1356\nUnit 2   Frames 1357–4104\n\n"
                "The upper track links both cameras. Open the individual GEN files to edit the pictures. "
                "The lower track carries the joined stereo mix. Keep the folders together. "
                "Use Home in the Sequencer to fit both units.\n")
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
    assert (r.fps, r.fps_base, scene.frame_start, scene.frame_end, scene.frame_step) == (30, 1, 1, LENGTH, 1)
    assert (r.resolution_x, r.resolution_y, r.resolution_percentage) == (1280, 720, 100)
    assert r.use_sequencer and scene.use_audio and scene.audio_volume == 1
    ed = scene.sequence_editor
    assert len(ed.sequences_all) == 3 and not any(channel.mute for channel in ed.channels)
    assert not any(strip.mute for strip in ed.sequences_all)
    mix, = [strip for strip in ed.sequences_all if strip.type == "SOUND"]
    assert (mix.channel, mix.volume, mix.frame_final_start, mix.frame_final_end) == (1, 1, 1, LENGTH+1)
    assert mix.sound.filepath == "//" + AUDIO and (ROOT / AUDIO).is_file()
    assert (mix.sound.samplerate, mix.sound.channels) == (48000, "STEREO")
    assert not [lib.name for lib in bpy.data.libraries if lib.is_missing]
    for lib in bpy.data.libraries:
        assert lib.filepath.startswith("//"), lib.filepath
        target = (ROOT / lib.filepath[2:]).resolve()
        assert target.is_relative_to(ROOT) and target.is_file(), target
    for name, path, start, count in UNITS:
        strip = ed.sequences[name]
        assert strip.type == "SCENE" and strip.scene_input == "CAMERA" and strip.scene.camera
        assert strip.scene.library.filepath == "//" + path
        assert (strip.channel, strip.frame_final_start, strip.frame_final_end) == (2, start, start + count)
        assert scene.timeline_markers[name].frame == start
        print(name, start, start+count-1, strip.scene.library.filepath)
    print("Verified both linked pictures, one active stereo mix, 4104 frames and", len(bpy.data.libraries), "libraries")


if __name__ == "__main__":
    scene = bpy.context.scene
    if not CHECK:
        build(scene)
    verify(scene)
    if not CHECK:
        bpy.ops.wm.save_as_mainfile(filepath=str(MASTER), compress=True, relative_remap=False)
