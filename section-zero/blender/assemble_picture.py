"""Create or verify a five-scene Cut 09 timeline with sound using Blender 4.3.2.

From this directory, run one of the following commands.

blender --factory-startup -b --app-template Video_Editing -Y --python-exit-code 1 -P assemble_picture.py
blender --factory-startup -b -Y Direction-Cut-09.blend --python-exit-code 1 -P assemble_picture.py -- check

The first command replaces the timeline in this directory. It never saves
the linked source scenes. The second command checks the saved file in place.
"""
import csv
import sys
from pathlib import Path

import bpy

UNITS = [
    ("Workshop",            1290, "opening/workshop/Atelier.blend"),
    ("One number",          2782, "opening/Picture-02.blend"),
    ("The plane",           4145, "opening/Picture-03.blend"),
    ("The third number",    1908, "opening/Picture-04.blend"),
    ("Inside the computer", 3203, "unit-05/Direction-05.blend"),
]
LENGTHS = [1290,1391,1391,1382,1382,1381,954,954,1068,1068,1067]
FRAMES = sum(u[1] for u in UNITS)
MARKERS = 63
CSV = "Direction-Cues-01-05.csv"
MOVIE = "Direction-Cut-09.blend"
CHECK = "--" in sys.argv and sys.argv[sys.argv.index("--")+1:] == ["check"]
ROOT = Path(bpy.data.filepath if CHECK else __file__).resolve().parent


def cue_sheet():
    with (ROOT / CSV).open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    assert len(rows) == MARKERS and len(set(r["Marker"] for r in rows)) == MARKERS
    assert len(set((r["Unit"],r["Cue"]) for r in rows)) == MARKERS
    cursor = 1
    for number, (_, count, path) in enumerate(UNITS, 1):
        assert (ROOT / path).is_file(), path
        unit_rows = [r for r in rows if int(r["Unit"]) == number]
        assert unit_rows
        local = 1
        for row in unit_rows:
            assert row["Picture"] == path, row["Picture"]
            assert int(row["Local first"]) == local
            assert int(row["Master first"]) == cursor + local - 1
            last = int(row["Local last"])
            assert local <= last <= count
            assert int(row["Master last"]) == cursor + last - 1
            local = last + 1
        assert local == count + 1
        cursor += count
    assert cursor == FRAMES + 1
    assert [int(row["Master first"]) for row in rows] == sorted(
        int(row["Master first"]) for row in rows
    )
    return rows


def setup(scene, rows):
    assert not bpy.data.filepath, "Start from the factory Video Editing template"
    scene.name = "Direction  /  Units 01–05  /  Cut 09"
    scene.frame_start, scene.frame_end = 1, FRAMES
    render = scene.render
    render.resolution_x, render.resolution_y, render.resolution_percentage = 1280, 720, 100
    render.fps, render.fps_base = 30, 1
    render.use_sequencer, render.use_compositing = True, False
    render.image_settings.file_format = "PNG"
    render.filepath = "//exports/frame-"
    scene.use_audio = True
    scene.use_audio_scrub = False
    scene.sync_mode = "AUDIO_SYNC"
    scene.audio_volume = 1
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.sequencer_colorspace_settings.name = "sRGB"
    editor = scene.sequence_editor_create()
    editor.channels[2].name = "Linked scenes"
    editor.channels[1].name = "Stereo mix"
    first=1
    for i,length in enumerate(LENGTHS,1):
        file=f"Audio/Mix-{i:02}.flac"
        strip=editor.sequences.new_sound(f"Cut 09 mix {i:02}",str(ROOT/file),1,first)
        strip.sound.filepath = "x"*1023
        strip.sound.filepath = "//"+file
        strip.frame_final_duration=length
        strip.show_waveform=True
        strip.select=False
        first+=length
    assert first==FRAMES+1
    for row in rows:
        scene.timeline_markers.new(row["Marker"], frame=int(row["Master first"]))
    guide = bpy.data.texts.new("START HERE  /  Direction")
    guide.write(
        "DIRECTION    /    SECTION ZERO\nUnits 01–05    •    30 fps    •    07:24.267\n\n"
        "Cut 09. The lower track plays the final stereo mix. Press Home over the Sequencer to fit all "
        "five scenes. Use the markers to find a cue. Open a source scene below to "
        "edit its camera, objects or keyframes. Keep the folder structure intact.\n\n"
        "Direction-Cues-01-05.csv maps narration to master and local frames. "
        "Ranges include both endpoints. B001 starts with 26 frames of lead-in.\n\n"
        "The opening occupies frames 1–10,125. Unit 5 starts at frame 10,126 "
        "(05:37.500). Native previews can differ in lighting, focus and edge "
        "treatment. See the unit guides for matching render instructions.\n\n"
    )
    start = 1
    for number, (title, count, path) in enumerate(UNITS, 1):
        label = f"{number:02}   /   {title}"
        with bpy.data.libraries.load(str(ROOT / path), link=True) as (src, dst):
            assert len(src.scenes) == 1
            dst.scenes = list(src.scenes)
        strip = editor.sequences.new_scene(label, dst.scenes[0], 2, start)
        strip.scene_input = "CAMERA"
        strip.lock = strip.select = False
        strip.color_tag = ["COLOR_04", "COLOR_05", "COLOR_03", "COLOR_02", "COLOR_06"][number-1]
        guide.write(f"{label}\n{start}–{start+count-1}\n{path}\n\n")
        start += count
    guide.cursor_set(0, character=0)
    for lib in bpy.data.libraries:
        relative = Path(lib.filepath).relative_to(ROOT).as_posix()
        lib.filepath = "x" * 1023
        lib.filepath = "//" + relative
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b"x" * 1023
                    space.params.directory = b"//"
    for area in bpy.context.screen.areas:
        if area.type == "FILE_BROWSER":
            area.type = "TEXT_EDITOR"
            space = area.spaces.active
            space.text, space.top = guide, 0
            space.show_line_numbers = space.show_syntax_highlight = False
            space.show_word_wrap = True
        elif area.type == "SEQUENCE_EDITOR":
            space = area.spaces.active
            space.show_region_ui = False
            if space.view_type == "SEQUENCER":
                space.show_seconds = space.show_markers = True
                region = next(r for r in area.regions if r.type == "WINDOW")
                with bpy.context.temp_override(area=area, region=region):
                    bpy.ops.sequencer.view_all()


def verify(scene, rows):
    assert len(scene.timeline_markers) == MARKERS
    assert len(bpy.data.sounds)==len(LENGTHS) and not bpy.data.movieclips
    assert scene.use_audio and scene.audio_volume == 1
    assert scene.render.use_sequencer
    assert (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) == (1, FRAMES, 30, 1)
    assert len(bpy.data.libraries) in (len(UNITS),len(UNITS)+2)
    strips = scene.sequence_editor.sequences
    assert len(strips)==len(UNITS)+len(LENGTHS)
    cursor=1
    for i,length in enumerate(LENGTHS,1):
        st=strips[f"Cut 09 mix {i:02}"]
        path=f"Audio/Mix-{i:02}.flac"
        assert st.sound.filepath=="//"+path and (ROOT/path).is_file() and not st.mute
        assert st.frame_final_start==cursor and st.frame_final_duration==length
        cursor+=length
    assert cursor==FRAMES+1
    start = 1
    for number, (title, count, path) in enumerate(UNITS, 1):
        strip = strips[f"{number:02}   /   {title}"]
        assert strip.type == "SCENE" and strip.scene_input == "CAMERA" and not strip.mute
        assert (strip.frame_final_start, strip.frame_final_end, strip.frame_final_duration) == (start, start+count, count)
        src = strip.scene
        assert src.camera and not src.is_missing and not src.camera.is_missing
        assert (src.frame_start, src.frame_end, src.render.fps, src.render.fps_base) == (1, count, 30, 1)
        assert src.library.filepath == "//" + path
        if CHECK:
            assert Path(bpy.path.abspath(src.library.filepath)).samefile(ROOT / path)
        unit_rows = [r for r in rows if int(r["Unit"]) == number]
        for row in unit_rows:
            assert scene.timeline_markers[row["Marker"]].frame == int(row["Master first"])
            local = int(row["Local first"])
            cue = "B009 s1" if number == 1 and row["Cue"] == "B009" else row["Cue"]
            marker = src.timeline_markers.get(cue)
            assert marker and marker.frame == (27 if number == 1 and local == 1 else local), cue
        for frame in (start, start + count - 1):
            scene.frame_set(frame)
            assert [s for s in strips if s.type=="SCENE" and s.frame_final_start <= frame < s.frame_final_end] == [strip]
        print("LINK OK", path, start, start + count - 1, "markers", len(unit_rows))
        start += count
    assert start == FRAMES + 1
    scene.frame_set(1)
    print("Verified", MARKERS, "markers and", FRAMES, "contiguous frames across five scenes with the stereo mix.")


rows = cue_sheet()
root = bpy.context.scene
if not CHECK:
    setup(root, rows)
verify(root, rows)
if not CHECK:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / MOVIE), compress=True, relative_remap=False)
