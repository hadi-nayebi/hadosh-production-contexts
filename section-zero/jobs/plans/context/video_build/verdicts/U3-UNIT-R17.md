# Verdict U3-UNIT-R17 — PASS 86

- verdict_id: U3-UNIT-R17
- subject: UNIT · unit: U3 (B022-B035.1, film 140.658-266.029 s)
- score: 86 / 100
- reviewer: 4c075eec-193a-42f6-a025-c82de6d97313 independent non-maker (build-review lane); built, edited, captured, gated or fixed none of this
- maker: U3-PERFECT-1430 (8a3a744f, continuation e9fe2115)
- reviewed_at: 2026-12-20 17:07 EST
- staging base: muse/sz-next 33dec1d8b9c + edited tree ~/workspace/scratch/u3-perfect/tree/ (not yet landed; staging b026-030/b031-035 still carry 56b053e2 tags, so beats count again only after the batch lands)
- references: approved U3 v5 PDF panels P1-P31 (no unit-03 HADI_DESCRIPTION.md; approved PDF is the description), VISUAL_NARRATION_v5, Hadi 2026-12-20 04:10/04:12/14:07
- registry/tags/pictures: OBJECTS.json u3-size-arrows + u3u4-boat-rays source_sha256 1634ad0b; edited tree fragments carry 76x1634ad0b tags, 0x56b053e2 (my count); asset diff vs base = only 50 head/morph PNGs differ, 26 shaft/stripe/core/halo byte-identical (my sha256 diff)
- gate: vb_gate gate2/ B022-B035.1 all exit 0, G1-G8 PASS each, G8 fail=0 every beat (warn-only runabout chips)
- motion: w2 b031-morph PASS, w3 b034-join PASS, w4 tag-slide+tag-return PASS (J/R/Z/S/D all 0); w1 b022-entry FAIL only D room+table layering (known checker false positive, MOTION-CHECKER-CALIB FAIL 45), J/R/Z/S 0; w5 U3->U4 seam J residual 12.9 at 266.133s = U4 b036-world entry, pre-existing, byte-identical before/after frame 07989, flagged for U4 owner, not a U3 change
- entry frames checked (real player, opened and looked at; sheet ~/workspace/scratch/build-review-u3/after2-sheet.jpg, phone-size downscales + crops same folder):
  - after2/05460.png t=182.00s sha256:105e1a1a86e699d985c6123d429c41d5d24c00b38db0fc3538beba2558fccd8c
  - after2/05667.png t=188.90s sha256:8793653b64c27e6203bb3e4230bb8902215435c4bf8a96c5df7e6be0784325e4
  - after2/05874.png t=195.80s sha256:03e79c82fa88e988b44af6979c466cc82c6dbb69c4ea29a8fbc3e08e0a3bcbfe
  - after2/05892.png t=196.40s sha256:12080b480cb8eb5f610ee37b7a9501dfc38d1fabbc5aaa6d65989b803be64bba
  - after2/05910.png t=197.00s sha256:b179132ad997f1ce51b437a22dd1a4d08d956a35093938d196d383c7459feae6
  - after2/06168.png t=205.60s sha256:ffe7528e292c66e9c25420193c3805c91b328359f8d96ba658a25c3f3e771ef1
  - after2/06240.png t=208.00s sha256:194cd213b88962761204db774b32380587fda3ffee2e99e6e7e534ede93f65bc
  - after2/06270.png t=209.00s sha256:c1c18d06572d46782c7ede72428d27c62f37d21ea13f5543199942c7d4028540
  - after2/06300.png t=210.00s sha256:acb6247ec739a6dbf1b39ff36f6b2057e5a990ca0b52dd9d8a007e1212b916eb
  - after2/06330.png t=211.00s sha256:820aadd9a16d1a99f06ee51566502e52ed24b240fc137150945cd789c32d6a85
  - after2/06375.png t=212.50s sha256:a919cd4abbd48f8b1b760896cb6d71c31621702219c4263ffd74f7f1cf990f2a
  - after2/06471.png t=215.70s sha256:90159781fcb162914d402879775f5f2c90d2f6c719b3955b047466af09b8344f
  - after2/06480.png t=216.00s sha256:8834d5bd83ec7432f3e9d25134ac934228b004a69a55eca0da6d38c36b7dc7a6
  - after2/06510.png t=217.00s sha256:833a9724d45a7b4f2d2f5d790ce6d44861b5a299a8faeacb7aecfca4b0023cef
  - after2/06660.png t=222.00s sha256:15ea17d8912625c590d92baf43d7141e9194784f0c85d4173d241a75d3c8e5a8
  - after2/06840.png t=228.00s sha256:2dfb0cba9432de782c1d718ba28f3f06763a1736a6daef658a6ed8f021188828
  - after2/07212.png t=240.40s sha256:c3482df37af39c42e4b84b04f24c8b5d39c1490fe50dd98fc9f820c7a2eb5731
  - after2/07350.png t=245.00s sha256:234f12d3c1ccd1a76d0bee0e52d2001d00164c29c82cba70eec3938b9df7caaf
  - after2/07692.png t=256.40s sha256:fa4bf889a64035475992d47b5bde69e93349dd2992fe3ab826a3f02efb88a857
  - after2/07716.png t=257.20s sha256:861b2d9d0f5c405c2a3aecf32c74c5b21cafff6c8f27efb3e0da542d061cba2c
  - after2/07785.png t=259.50s sha256:861b2d9d0f5c405c2a3aecf32c74c5b21cafff6c8f27efb3e0da542d061cba2c

## Verdict: PASS

fixed_findings:
- U3-UNIT-R16 PASS 84 m1 (wash/vignette hard-starts at B022): fixed — edge-transition rewritten 0.06->0 over 0.45s matching U2 fade-out, carry-vignettes held across joins, join-glows/edge-dips/u3-handover removed (ROOT_NODES_diff verified); motion w1 J/R/Z/S all 0.
- U3-UNIT-R16 m3 (B035 tag ends on dot): fixed — tag 8.9px lower, chip top just under centre dot, amber ray re-aimed; frames 07692/07716, motion w4 PASS.
- G8 recount 15:33 (U3 16->5): fixed in edited tree — heads/morph re-rendered, 76 tags 1634ad0b, gate B022-B035.1 all PASS G8 fail=0. Registry/tags/pictures agree; counts restore on landing.
- Extra animation (Hadi 14:07/04:10): removals verified in JSON track diff (size-line-echo, ghost-canoe/kayak, yacht swell, 5 join-glows, 4 edge-dips, u3-handover); word pulses, galleon circle, P12 projections, P18 chevron, P19 loop, B031 morph, B033 flash all kept and visible in frames.
- Arrowheads deliberate/visible: size 32x28, rays 18x15, B034 pair 20x17, consistent within family, tips on targets, readable at 390px phone width (downscales checked).

## Minors (not blocking)
- m2 P12 axis bars solid-vs-dashed taste call unchanged. m4 runabout warn-only chips remain.
- w1 D finding is checker false positive (room+table layering). w5 seam J 266.133s is U4 b036-world entry, pre-existing, for U4 owner.
- Not landed yet: verdict judges edited tree on base 33dec1d8b9c; landing batch + fresh-git verify + counter restore still owed. No publish judged here.


## Citation pass (d801e210, independent non-maker citation worker, 2026-12-20 17:3x EST)
- Added after landing; judgment and score above unchanged. Reviewer's own after2 frames, copied byte-identical into the counter's evidence root (sha256 re-verified, 21/21 match):
  - `evidence/U3-R17/after2/05460.png` sha256 `105e1a1a86e699d985c6123d429c41d5d24c00b38db0fc3538beba2558fccd8c` (t=182.00s)
  - `evidence/U3-R17/after2/05667.png` sha256 `8793653b64c27e6203bb3e4230bb8902215435c4bf8a96c5df7e6be0784325e4` (t=188.90s)
  - `evidence/U3-R17/after2/05874.png` sha256 `03e79c82fa88e988b44af6979c466cc82c6dbb69c4ea29a8fbc3e08e0a3bcbfe` (t=195.80s)
  - `evidence/U3-R17/after2/05892.png` sha256 `12080b480cb8eb5f610ee37b7a9501dfc38d1fabbc5aaa6d65989b803be64bba` (t=196.40s)
  - `evidence/U3-R17/after2/05910.png` sha256 `b179132ad997f1ce51b437a22dd1a4d08d956a35093938d196d383c7459feae6` (t=197.00s)
  - `evidence/U3-R17/after2/06168.png` sha256 `ffe7528e292c66e9c25420193c3805c91b328359f8d96ba658a25c3f3e771ef1` (t=205.60s)
  - `evidence/U3-R17/after2/06240.png` sha256 `194cd213b88962761204db774b32380587fda3ffee2e99e6e7e534ede93f65bc` (t=208.00s)
  - `evidence/U3-R17/after2/06270.png` sha256 `c1c18d06572d46782c7ede72428d27c62f37d21ea13f5543199942c7d4028540` (t=209.00s)
  - `evidence/U3-R17/after2/06300.png` sha256 `acb6247ec739a6dbf1b39ff36f6b2057e5a990ca0b52dd9d8a007e1212b916eb` (t=210.00s)
  - `evidence/U3-R17/after2/06330.png` sha256 `820aadd9a16d1a99f06ee51566502e52ed24b240fc137150945cd789c32d6a85` (t=211.00s)
  - `evidence/U3-R17/after2/06375.png` sha256 `a919cd4abbd48f8b1b760896cb6d71c31621702219c4263ffd74f7f1cf990f2a` (t=212.50s)
  - `evidence/U3-R17/after2/06471.png` sha256 `90159781fcb162914d402879775f5f2c90d2f6c719b3955b047466af09b8344f` (t=215.70s)
  - `evidence/U3-R17/after2/06480.png` sha256 `8834d5bd83ec7432f3e9d25134ac934228b004a69a55eca0da6d38c36b7dc7a6` (t=216.00s)
  - `evidence/U3-R17/after2/06510.png` sha256 `833a9724d45a7b4f2d2f5d790ce6d44861b5a299a8faeacb7aecfca4b0023cef` (t=217.00s)
  - `evidence/U3-R17/after2/06660.png` sha256 `15ea17d8912625c590d92baf43d7141e9194784f0c85d4173d241a75d3c8e5a8` (t=222.00s)
  - `evidence/U3-R17/after2/06840.png` sha256 `2dfb0cba9432de782c1d718ba28f3f06763a1736a6daef658a6ed8f021188828` (t=228.00s)
  - `evidence/U3-R17/after2/07212.png` sha256 `c3482df37af39c42e4b84b04f24c8b5d39c1490fe50dd98fc9f820c7a2eb5731` (t=240.40s)
  - `evidence/U3-R17/after2/07350.png` sha256 `234f12d3c1ccd1a76d0bee0e52d2001d00164c29c82cba70eec3938b9df7caaf` (t=245.00s)
  - `evidence/U3-R17/after2/07692.png` sha256 `fa4bf889a64035475992d47b5bde69e93349dd2992fe3ab826a3f02efb88a857` (t=256.40s)
  - `evidence/U3-R17/after2/07716.png` sha256 `861b2d9d0f5c405c2a3aecf32c74c5b21cafff6c8f27efb3e0da542d061cba2c` (t=257.20s)
  - `evidence/U3-R17/after2/07785.png` sha256 `861b2d9d0f5c405c2a3aecf32c74c5b21cafff6c8f27efb3e0da542d061cba2c` (t=259.50s)
- supersedes FAIL U3-UNIT-SR3 (2026-12-20 05:30). fixed_findings:
  - U3-SCENE-SR3 FAIL: superseded by U3-SCENE-R16 PASS (cites SR3 with fixed findings; verdict_rules judge PASS).
  - 10 beats fail G8: vb_status G8 scan 2026-12-20 17:17 on staging refreshed to landed b13e6bd8edd: U3 beats_g8_fail = [] (0/16).
  - B027 fault not in sz-next: B027 fix landed sz-next b13e6bd8edd (fresh-git byte-identical); see U3-B027-R16 citation of U3-B027-R14.
