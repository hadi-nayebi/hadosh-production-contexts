"""Create or verify the current production timeline with sound using Blender 4.3.2.

From this directory, run one of the following commands.

blender --factory-startup -b --app-template Video_Editing -Y --python-exit-code 1 -P assemble_picture.py
blender --factory-startup -b -Y <timeline.blend> --python-exit-code 1 -P assemble_picture.py -- check

The first command replaces the timeline in this directory. It never saves
the linked source scenes. The second command checks the saved file in place.
"""
import csv
import sys
from pathlib import Path

import bpy

CHECK = "--" in sys.argv and sys.argv[sys.argv.index("--")+1:] == ["check"]
ROOT = Path(bpy.data.filepath if CHECK else __file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from production import load, check_rows

SPEC = load()
UNITS = [(u["title"], u["frames"], u["scene"]) for u in SPEC["units"]]
FRAMES, FPS, MARKERS = SPEC["frames"], SPEC["fps"], SPEC["cues"]
MIX = list(zip(SPEC["mix"], SPEC["mix_frames"], strict=True))
assert sum(length for _, length in MIX) == FRAMES == sum(u[1] for u in UNITS)
MOVIE = SPEC["timeline"]
CUT = SPEC["cut"]
CSV = "Guide/Cues.csv"
PALETTE = ("COLOR_04", "COLOR_05", "COLOR_03", "COLOR_02", "COLOR_06")


def elapsed(frames):
    mins, seconds = divmod(frames / FPS, 60)
    return f"{int(mins):02}:{seconds:06.3f}"


def cue_sheet():
    with (ROOT / CSV).open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    check_rows(SPEC, rows)
    assert len(rows) == MARKERS and len(set(r["Marker"] for r in rows)) == MARKERS
    assert len(set((r["Unit"],r["Cue"]) for r in rows)) == MARKERS
    # Existing masters can point to the compact cue sheet embedded in their instructions.
    # When present, its columns must agree with the authoritative guide.
    legacy = ROOT / f"Direction-Cues-01-{len(UNITS):02}.csv"
    if legacy.is_file():
        with legacy.open(encoding="utf-8-sig", newline="") as source:
            compact = list(csv.DictReader(source))
        for old, full in zip(compact, rows, strict=True):
            assert all(full.get(k) == v for k, v in old.items()), f"Stale cue in {legacy.name}"
    cursor = 1
    for number, (_, count, path) in enumerate(UNITS, 1):
        assert (ROOT / path).is_file(), path
        unit_rows = [r for r in rows if int(r["Unit"]) == number]
        assert len(unit_rows) == SPEC["units"][number-1]["cues"]
        local = 1
        for row in unit_rows:
            assert row["Picture"] == path, row["Picture"]
            assert row["Marker"] == f"{number:02}  {row['Cue']}"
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
    scene.name = SPEC["edition"]
    scene.frame_start, scene.frame_end = 1, FRAMES
    render = scene.render
    render.resolution_x, render.resolution_y, render.resolution_percentage = 1280, 720, 100
    render.fps, render.fps_base = FPS, 1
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
    for i, (file, length) in enumerate(MIX, 1):
        assert (ROOT/file).is_file(), file
        strip=editor.sequences.new_sound(f"Cut {CUT} mix {i:02}",str(ROOT/file),1,first)
        strip.sound.filepath = "x"*1023
        strip.sound.filepath = "//"+file
        assert strip.frame_duration == length, file
        strip.frame_final_duration=length
        strip.show_waveform=True
        strip.select=False
        first+=length
    assert first==FRAMES+1
    for row in rows:
        scene.timeline_markers.new(row["Marker"], frame=int(row["Master first"]))
    guide = bpy.data.texts.new("START HERE  /  Direction")
    guide.write(
        f"{SPEC['edition']}\n{FPS} fps    •    {elapsed(FRAMES)}\n\n"
        "The lower track plays the final stereo mix. Press Home over the Sequencer "
        f"to fit all {len(UNITS)} scenes. Use the markers to find a cue. "
        "Open a source scene below to edit its camera, objects or keyframes. "
        "Keep the folder structure intact.\n\n"
        f"{CSV} maps narration to master and local frames. "
        "Ranges include both endpoints. Native previews can differ in lighting, "
        "focus and edge treatment. See the unit guides for matching render instructions.\n\n"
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
        strip.color_tag = PALETTE[(number-1) % len(PALETTE)]
        guide.write(f"{label}\n{start}–{start+count-1}\n{path}\n\n")
        start += count
    guide.cursor_set(0, character=0)
    for lib in bpy.data.libraries:
        # Blender expands indirect libraries against the scene during loading.
        # Store every resolved path relative to the new master before saving.
        if lib.filepath.startswith("//"):
            continue
        relative = Path(lib.filepath).resolve().relative_to(ROOT).as_posix()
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
    assert len(bpy.data.sounds)==len(MIX) and not bpy.data.movieclips
    assert scene.use_audio and scene.audio_volume == 1
    assert scene.render.use_sequencer
    assert (scene.frame_start, scene.frame_end, scene.render.fps, scene.render.fps_base) == (1, FRAMES, FPS, 1)
    assert sum(lib.parent is None for lib in bpy.data.libraries) == len(UNITS)
    assert not any(ch.mute for ch in scene.sequence_editor.channels)
    assert not any(action.is_missing for action in bpy.data.actions)
    for lib in bpy.data.libraries:
        assert lib.filepath.startswith("//") and not lib.is_missing
        if CHECK:
            target = Path(bpy.path.abspath(lib.filepath)).resolve()
            assert target.is_relative_to(ROOT) and target.is_file(), lib.filepath
    strips = scene.sequence_editor.sequences
    assert len(strips)==len(UNITS)+len(MIX)
    cursor=1
    for i, (path, length) in enumerate(MIX, 1):
        st=strips[f"Cut {CUT} mix {i:02}"]
        assert st.type == "SOUND" and st.channel == 1 and st.volume == 1
        assert st.sound.channels == "STEREO" and st.sound.samplerate == SPEC["sample_rate"]
        assert st.sound.filepath=="//"+path and (ROOT/path).is_file() and not st.mute
        assert st.frame_final_start==cursor and st.frame_final_duration==length
        cursor+=length
    assert cursor==FRAMES+1
    start = 1
    for number, (title, count, path) in enumerate(UNITS, 1):
        strip = strips[f"{number:02}   /   {title}"]
        assert strip.type == "SCENE" and strip.channel == 2 and strip.scene_input == "CAMERA" and not strip.mute
        assert (strip.frame_final_start, strip.frame_final_end, strip.frame_final_duration) == (start, start+count, count)
        src = strip.scene
        assert src.camera and not src.is_missing and not src.camera.is_missing
        assert (src.frame_start, src.frame_end, src.render.fps, src.render.fps_base) == (1, count, FPS, 1)
        assert src.library.filepath == "//" + path
        if CHECK:
            assert Path(bpy.path.abspath(src.library.filepath)).samefile(ROOT / path)
        unit_rows = [r for r in rows if int(r["Unit"]) == number]
        assert len(src.timeline_markers) == len(unit_rows)
        for row in unit_rows:
            assert scene.timeline_markers[row["Marker"]].frame == int(row["Master first"])
            local = int(row["Local first"])
            marker, = [m for m in src.timeline_markers if m.name.split(" ")[0] == row["Cue"]]
            expected = int(row["Voice local first"]) if number == 1 and local == 1 else local
            assert marker.frame == expected, row["Cue"]
        for frame in (start, start + count - 1):
            scene.frame_set(frame)
            assert [s for s in strips if s.type=="SCENE" and s.frame_final_start <= frame < s.frame_final_end] == [strip]
        print("LINK OK", path, start, start + count - 1, "markers", len(unit_rows))
        start += count
    assert start == FRAMES + 1
    scene.frame_set(1)
    print("Verified", MARKERS, "markers and", FRAMES, "contiguous frames across", len(UNITS), "scenes with the stereo mix.")


rows = cue_sheet()
root = bpy.context.scene
if not CHECK:
    setup(root, rows)
verify(root, rows)
if not CHECK:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / MOVIE), compress=True, relative_remap=False)
