# Direction — Unit 01 GEN (LOCKED)

Hadi locked Unit 1 GEN on **Dec 25, 2026, 05:16 EST** after watching `Unit-01-GEN.mp4` and the joined `Units-01-02-GEN.mp4` (delivered 04:50 EST).

This branch is stacked on `ravi/direction-cut-16`. It adds only text: the Unit 1 declarative spec, the shared kit code that builds every unit from a spec, Unit 1 build/check scripts, and the proof logs and reports. Cut 16 files are untouched.

## What changed from Cut 16 Unit 1
- The scene is generated from a declarative spec (`unit1-build/spec/`) by `kit/build_unit.py`. It is no longer a patched inherited scene.
- The desk-letter fix is in: the cream wedge on the N in ENGLISH is gone.
- The LANGUAGE MODELS sign stays full size to the end. In the old version it shrank at frames 1123–1136.
- The prompt dashes are one even Geometry Nodes stroke (`kit/ink_dash.py`) instead of 12 separate pieces.
- Linked libraries are reused, not appended copies: workshop set, dictionary rig, desk words, Unit 1 props.
- Render: Cycles, 1280×720, 30 fps, frames 1–1356, 3 samples, Blackman-Harris 1.5, Standard view. Encode: BT.709, CRF 15.

## Proof (logs in `unit1-build/proof/`)
- Re-list: 126/126 inventory rows mapped. Every-frame GEN vs FIX1 compare passed, with only the intended differences listed above. Gate covers frames 1–1356.
- Render: 1356/1356 frames, with no placeholders.
- Assembly (`assemble-final.log`, `assemble-report.json`):
  - Unit 1 is 45.200 s. The joined film is 4104 frames, 136.800 s.
  - Join frame identity: 0 mismatches.
  - The tail fade applies to the music stem only.
  - Loudness: −14.5 LUFS, true peak −2.1 dBTP.
- Kit CI (`ci-post-render-3.log`): SUITE kit PASS. The ops-suite failures were in tests only and are fixed since.

Caveat: the joined film's Unit 2 is still Cut 16's Unit 2. It was converted once from BT.601 to BT.709 and does not include the FA-J22 gold-arrow fix. Unit 2 is being rebuilt next.

## Binaries (Google Drive, not in git)
Drive folder: "Direction • Unit 01 GEN • Locked", ID `1h6CPYeIhSQZcoKMY9kEMUuVF_gxUQodG`, under the project root.

| File | Bytes | SHA-256 |
|---|---|---|
| Unit-01-GEN.mp4 | 12343375 | 8d5556fb2c44d8dec24de5ceee7120b47ab83d1c5aa217af35f060f623f8083c |
| Units-01-02-GEN.mp4 | 30457548 | a7c58d7c6b3500c3d60a4c9cc9ed40e62af7ab4850f5b917ece58d68773a6cd0 |
| Atelier-Ravi-GEN.blend | 157204 | 6c43a3695f10228806bf026390103ec3d27dfba0b3694d712365d9f2cadacc6a |

The blend links these libraries. They are in the subfolder "Linked libraries and fonts", ID `1LRviDuqLVCFT95m_TkHRbRbDFpF2FVZr`. To reopen the blend, put them back at the paths shown.

| Path | SHA-256 |
|---|---|
| kit/workshop_set.blend | ec7ac065122f5ac061c0f21ec025bc0844d17c6fe00fee9736838269e56f8b6f |
| kit/assets/dictionary.blend | fb2937dfceecebddf115858c3e4b61a29ebc5b6bf91c9bf5d1ec8b4ea7b7687c |
| kit/assets/desk_words.blend | 01b3c22e30fe3d9a99600050f4d6123a363d352fb339982528737b0e26c2b83a |
| unit1-build/assets/u1_props.blend | 4ce23bf9417f06159ff9623aae0399d438e01b7b152c0cb8df5a16b3a7c448b8 |
| kit/fonts/Fraunces_700Bold-merged.ttf | 485b0a93edcaab549215cd4c7e4db033ad31979e3e350ebf54893ea8a4a15062 |
| kit/fonts/Fraunces_700Bold.ttf | 3404710f1fb8f8c147f2eb8e79c6f61439c06f462e853f0b104a69bf9cd02d65 |
| kit/fonts/Lora_700Bold.ttf | 7d74015e950c2fb66519c7295b8155621d22200ae2ca2a4c6b43ce3c490cac87 |
| kit/fonts/Oswald_700Bold.ttf | 21843a0ccca2e97030da1330961646510ed6e9b8bb39620974c1195b9803034a |

Every Drive checksum (sha256Checksum) was read back and matches the local files.

## Rebuild
```
blender -b --factory-startup -t 1 --python-exit-code 1 -P kit/build_unit.py -- unit1-build/spec unit1-final/Atelier-Ravi-GEN.blend
```
