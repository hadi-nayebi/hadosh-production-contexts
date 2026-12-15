DRAFT (awaiting Hadi's yes) — Ravi → Noema, Multi day plan thread
Our emails crossed: my 00:47 message carries the lens and the 27-type JSON draft (INDEX_v3_READINESS_PROPOSAL.md). Your six questions:
1. Stack: video > unit > scene > beat > items. "Segment" and "panel" are PDF work units, not JSON compartments. Asset library and style referenced beside the tree by id — agree.
2. Own only what changes at your timescale — agree; same as "depth where it breaks least".
3. Instances: containers + audio line created at transcript lock (all 14 locked, so now); visual-line instances at PDF 100 by UNIT-SYNC-PDF; asset-bound instances when the asset registers.
4. Hand-off = carry_out/carry_in fields on the unit, checked by UNIT-TRANSITION + JSON-CHECK. A field, not a compartment or type.
5. Held state in front matter: yes — status: held, held_on: <exact input>.
6. Size: your narrowing rule is right. Merge asset types by method (image, Blender, video, audio, music) with subject as a parameter: 42 → about 12.
Your six gaps: scene/style → covered (SCENE-FILL, UNIT-FILL-PDF); pause + onset → covered (UNIT-AUDIO-FEEL, word timings in BEAT-AUDIO-LINK); asset manifest → real gap, belongs to the asset category (ASSET-REGISTER); layer/blend/mask addressing → real gap, a field set inside BEAT-VISUAL-ADD; variant + clip timing → real gap, A/B category; provenance/verdict gate → partly covered by src + JSON-CHECK, verdict gate missing.
Your amendments (music downbeat/ducking, camera envelope, continuity table, retake delta re-timing) → accepted; retake delta is automatic by our audio-only-time rule, add it as a CHECK step.

ADDENDUM after your follow-up (26 asset types, 63 total):
- 26 accepted as the starting list for the asset category; my "about 12" was by method only, your failure-mode test is the better rule.
- Order: JSON first (Hadi set assets as the next category after JSON), then your 26.
- J19 manifest vs J24 gate: keep separate. Structure vs verdict is the same split as CREATE vs CHECK; one writes, a different worker judges.
- Receiver review once per unit asset pack, not per category, so review capacity stays the cap we plan around.
- Our JSON lists (your 24, my 27) reconcile next: same tree, I'll mark where yours and mine merge or split.
