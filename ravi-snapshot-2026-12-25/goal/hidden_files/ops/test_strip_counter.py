"""Tests for DASH-FIX-STRIP-COUNTER (dashboard order 5, Dec 25 02:29).

(a) Render count = Blender render processes only; ffmpeg checks/encodes are
    CPU load, never renders. Known-bad case is the 02:29 sample itself:
    1 Blender + 2 ffmpeg read "3 renders".
(b) Constraint-strip lines wrap to the 1080 px picture instead of running
    off / truncating at the right edge. Known-bad: the 02:29 strip lines,
    whose measured width exceeds the strip width before wrapping.
Plain Python, seconds."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect, constraint_panel as c, dashboard as d

ok = []
def check(name, cond):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name)

P = lambda comm, ppid=1: dict(comm=comm, ppid=ppid)
# (a) counter
check("1 blender + 2 ffmpeg = 1 render (02:29 known-bad read 3)",
      len(collect.render_processes([P("blender"), P("ffmpeg"), P("ffmpeg")])) == 1)
check("ffmpeg alone = 0 renders", collect.render_processes([P("ffmpeg"), P("ffprobe")]) == [])
check("2 blender = 2 renders (real over-subscription still caught)",
      len(collect.render_processes([P("blender"), P("blender"), P("ffmpeg")])) == 2)
check("old sample recounts stored procs, ignoring inflated renders field",
      collect.blender_render_count({"renders": 3, "procs": [P("blender"), P("ffmpeg"), P("ffmpeg")]}) == 1)
check("new sample uses blender_renders",
      collect.blender_render_count({"renders": 1, "blender_renders": 1, "ffmpeg_procs": 2,
                                    "procs": [P("ffmpeg")]}) == 1)
check("sample with no procs falls back to renders",
      collect.blender_render_count({"renders": 2}) == 2)
now = 1_800_000_000.0
hist = [{"t": now - 600, "renders": 2, "procs": [P("ffmpeg"), P("ffmpeg")]},   # ffmpeg only: slot idle
        {"t": now - 300, "renders": 3, "procs": [P("blender"), P("ffmpeg")]}]  # blender: busy
b, n = c.slot_busy_pct(hist, now, live=False)
check("slot busy % counts Blender only (ffmpeg-only sample is idle)", (b, n) == (33, 3))

# (b) strip wrap: the actual 02:29 lines (bold headline 19 pt, rest 17 pt)
STRIP_W = 9.7   # inches of text that fit the 1080 px picture (axes 0.54-10.48 in)
lines = [(19, True, "Units locked: 0 of 14 · next to watch: dashboard interval set from measured runtime, "
                     "drift check every run, comprehensive gaps ~5:35 AM"),
         (17, False, "Render U1: 294 of 1356 · 9.6 s/frame (7.7-12.0) · finish ~5:19 AM (4:47 AM-5:40 AM, ESTIMATE)"),
         (17, False, "Last thing Hadi could watch: Unit 1 GEN preview frames 1-156 (opening 5.2 s), 2:05 AM (24 min ago)"),
         (19, True, "Standards drift: 2 findings · 14 of 16 rules clean"),
         (17, False, "• WIP: 16 started in-focus jobs (running+code-done+waiting for Blender) > cap 6")]
for fs, bold, line in lines:
    wrapped = d._wrap_in(line, STRIP_W, fs, bold=bold)
    check(f"wrapped lines fit {STRIP_W} in: {line[:44]}...",
          all(d._text_width_in(w, fs, bold) <= STRIP_W for w in wrapped))
    check(f"wrap keeps every word, no truncation: {line[:44]}...",
          " ".join(wrapped).split() == line.split() and "…" not in " ".join(wrapped))
check("known-bad: unwrapped headline really is too wide (check can fail)",
      d._text_width_in(lines[0][2], 19, bold=True) > STRIP_W)
check("known-bad: unwrapped render line really is too wide",
      d._text_width_in(lines[1][2], 17) > STRIP_W)
print(f"{sum(ok)}/{len(ok)} " + ("ALL PASS" if all(ok) else "FAILED"))
sys.exit(0 if all(ok) else 1)
