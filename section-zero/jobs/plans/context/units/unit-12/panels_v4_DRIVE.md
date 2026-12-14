# Unit 12 panels_v4 — binary delivery (row 34606 UPDF-FIX-U12V3-P16, 2026-12-14 02:48 EST)

Route A landed. P16 re-rendered in Blender (v4work/scene_u12_v4.py via render_slot.sh,
raw v4work/render/p16.png 906206B sha256 f2f49c305938f38cdbc395b37e47ca97168327ee265d7bdd0b3265ce78551e9a):
8 small chains dimmed left + ONE enlarged chain centre/bottom-right
(The river rose over its bank, and flooded the -> gold arrow), earlier words dim tags,
final word "town." gold large (260px Kalam at 2048 wide, ~52px at 412px wide).
Balloons unchanged at desc_v2 boxes [0.324,0.043,0.751,0.216] + [0.395,0.28,0.826,0.452].

Bare panels P2/P4/P11/P12/P13/P17: exact desc_v2 balloons baked at desc_v2 balloon_boxes
(actual boxes within 0.001, panels_v4.json) + exact word tags at proj.json positions
(v4work/panels_u12_v4.py, method of v2work/panels_u12_v2.py). P13 BANK first-read stamp
baked at [0.02,0.224,0.229,0.347] — v4 assembly builder must DROP its own P13 BANK overlay
(build_pdf_u12_v3.py panel_at) or it doubles/overlaps balloon 1. P11 tags sit just below
balloon 2 (desc box overlaps the raised v3 row).

Eyeballed 02:47 EST: all 7 panels full-size contact sheet + P16 at 412px wide
("town." readable without zoom, no balloon overlap; P2 uncrossed, P4 underline clear,
P11/P12 inside window, P13 amber vault + BANK, P17 thread in frame).

Binary delivery: Google Drive folder `unit-12-panels_v4-34606`
id `1n4kyBGms8e8TQgC2OVg1-Ga6wO_c8Gwc` (Section Zero/working/, parent 1uXbAfotBjZzkuk0Z75pWkmcpOViMZFdC).
7 images verified in Drive listing 02:48 EST, sizes match local. Also local panels_v4/.
Git route impossible for binaries (pusher skips non-UTF8, panels_v3_DRIVE.md precedent);
text (scripts, panels_v4.json, this manifest, row) via jobcommit.
Next: Forward assembly + fresh-check + visual_gate dl03:30 (row 21888 slice), then
different-worker review. No Hadi stamp ask below 80 checkpoint (66 cap79 stands until
v4 consolidation recomputed; cover balloons item may return to 1.0 only on fresh-check).

## sha256 (7) + Drive ids
- p02.jpg 175092B ee8e98f1cb701a150468f5b14dbe8aa3ee9a61e503961edc92e2f162bfb173cd drive 11l5g9lX_DmBmNU9CpRhS-rO3Rc77HD5K
- p04.jpg 173635B d3e9b551c83213678ec80562871d2f246281582b0a2ee7a08e4c9a369293da02 drive 1VMxzRy1LVUTdKPL-Gqgb7p-h_GDAncyR
- p11.jpg 237851B ca1eabd19982c822d0b6d53fa9e5b7c2f059f3abc079252d6b9d63b270d51f2c drive 1nBRJDWXVJdsz-tRA2z9VAm0aphiF-rFl
- p12.jpg 302293B f9c922f656ffbb7b2a42591a21ffb61bd2fe77f9ddd7459cb58a702a308c14f6 drive 1WZ6ZAO9rlp0iJybflGys8-0AwGod38GL
- p13.jpg 227412B 27f2ee748b2810f4c35d1d657bdc3adb041024e2155126aa59c12372aa79278a drive 1ZLL8iPIIx0jyrK72xmMlKI57g9ti9EhQ
- p16.jpg 173519B 062363549c1b02b2ca07dfe0f8e5b483a3a7fd2907eaec6b536b053b2a77695c drive 1jgtHWjBTZitOUbz-dui4jbz93wkBkQq-
- p17.jpg 204464B 8d7182b26a4642b6d94f511c028e213a29c15c97436719f18231b7cbf18659ab drive 1g6ayP7XBoBTZBPus5U3kwZlZPSav-C7u

Reproduce: `bash v4work/run_render_v4.sh` (P16 raw), then `python3 v4work/panels_u12_v4.py`.
Check: `sha256sum panels_v4/*.jpg` matches list above.
