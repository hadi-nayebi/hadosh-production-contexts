# REV-U4-KIT-TIPZ — verdict: right way

Reviews U4-KIT-TIPZ (code-done 21:50 EST) against geometry.DEFINITION
(work/u4-c1-g11-fix-redo/geometry.py, gated REV-U4-C1-G11-FIX-REDO2 right way).
Evidence here: rerun logs + probe.py/probe.log. Heavy steps under
render-slot/cpulock --job REV-U4-KIT-TIPZ -- nice -n 15. No Blender (judged
from builder's Blender head-dump, independently recomputed); no live edits.

## Critical list covered

- Schema exact: validate_head_z {interpolation:'linear', keys [[int,z]]},
  strictly increasing, covering span f1-1962; census 13 items count_outside 0
  (probe.log). Live unit4-build/spec/arrows.json head_z count 0 (untouched).
- q pair input-only exactly once, evaluated-equal: independent pair_err
  <=2.2e-16 u all 13 boats (own F-curve eval, LINEAR+BEZIER census 2704/26);
  disposition refuses duplicate/static/missing/near-miss/archive spellings
  (Head|houseboat, index True, keys=[]+value in builder tests 276/276 rerun).
- s_root/head_scale: census 65 rig channels = 13x(Head loc0 keyed, Length
  scale0 keyed, Head loc1/2 static 0, Head scale0 static 1), so both 1;
  keyed uniform sources + non-uniform/zero/negative refused (tests + probe).
- Builder rig: root hub unkeyed QUATERNION (dump rig census 13 QUATERNION,
  root loc dev from hub <=1.7e-8), _aim_quat sign continuity, subdivision
  <=5e-5, head_len 0.095931/0.126378/0.153000 by shrink class.
- Built picture path: head-dump.json vs H(t) recomputed independently from
  DEFINITION (own curve eval + head_z interp, not builder model): max err
  4.17815e-05 u worst speedboat f216 <= 5e-5 PASS, matching builder claim.
- L4_anim skips exactly input_only_anim (diff read; Blender log skipped 26,
  arrows problems 0, BUILD OK); plan strips head_z, input_only_anim exposed;
  anim_problems judges head_z by disposition only, ANIM_ALLOWED_HEAD_Z has
  no root rotation.
- No regression: rerun kit/test_arrow_layer.py 276/276, dryrun spec-copy
  --range 1-680 PASS (L2c/L4 ok), dryrun --ci PASS (Unit 2 no-head_z PASS).
  Non-head_z code paths gated on 'head_z' in plan (diff read).

## Own unseen plants (probe.log, 28 plants)

Refused by name: head_z None/tuple keys/z bool/'linear ' trailing space/
first key after span start; owners lowercase/double-space/trailing-space/
.001 suffix; path trailing space; index '0'/3; exact duplicate q; ipo AUTO;
unknown key field; static-rest value True; keyed+value; extend LINEAR;
owner_kind MATERIAL; span reversed/float; non-dict channel; s_root
non-uniform mid-span.
Accepted, archive (census 0 live; downstream refuses by name):
'Head | Houseboat' / 'Head | houseboats' owners (not this rig; L4 local_obj
asserts by name; live rig-like owners outside canonical set: 0); keyed scale
missing h1/h2 or h1='FOO' (sparse_keys.validate_keys refuses by name in
write_keys/dryrun; live keyed scale channels: 0). q=0 accepted correctly
(|H-hub|=0.02>0, DEFINITION refuses only dist<=0).

## Archive

Two dropped rows in ops/review-archive.jsonl (accepted unseen spellings
above; census 0, downstream named refusal). No must-fix, no redo.
Whole-unit as-is draft not held for this review; nothing to re-draft.
