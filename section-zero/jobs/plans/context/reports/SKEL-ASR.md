# SKEL-ASR: skeleton voice words vs. transcript (speech-to-text check)

Run 2026-12-11 EST, read-only. Audio: skeleton Ravi placeholder wavs at muse/sz-next@fa19b6f (local worktree skel-wt). Model: faster-whisper small.en (CTranslate2 int8, one CPU thread, beam 5), sequential. Tool: plans/context/skel_asr.py.
Compare: normalised words (lower case, punctuation removed, digits→words, hyphens split, apostrophes dropped) vs. beat `written.narration`. WER = word edit distance ÷ transcript words.

**Result: 85 beats checked, 79 pass, 6 fail** (fail = WER >10% or any missing/substituted content word).

Caveat: ASR can mishear an inflection (e.g. travel/traveled). A single-word substitution is a candidate, so confirm by ear before a re-take. B040 was re-taken after this audio snapshot (SKEL-FIX-B040, sz-next dacffb7); this check covers the fa19b6f take.

## Worst five

| Beat | WER | Missing / substituted | Extra |
|---|---|---|---|
| B094f | 20.0% | ness→nest, houseness→ness | house |
| B094j | 9.1% | ness→nass, way→away | - |
| B086a | 6.2% | casa→kasa | - |
| B073 | 5.6% | homes→holmes | - |
| B054 | 5.3% | travel→traveled | - |

## Failures

- **B054** (b051-055) WER 5.3% — content words: travel
  - script: On the workshop tile, those arrowheads looked far apart. From here, we can see how closely they travel together.
  - heard: On the workshop tile, those arrowheads looked far apart. From here, we can see how closely they traveled together.
- **B073** (b072-075a) WER 5.6% — content words: homes
  - script: The houseboat pointed us toward homes. The cutter has a different purpose. Where does the cutter's step point?
  - heard: The houseboat pointed us toward Holmes. The cutter has a different purpose. Where does the cutter's step point?
- **B082b** (b081-082d) WER 5.3% — content words: sail
  - script: Other steps do the same: among things people make, boat to boats; among things people do, sail becomes sailed.
  - heard: Other steps do the same. Among things people make, boat to boats. Among things people do, sale becomes sailed.
- **B086a** (b083-086a) WER 6.2% — content words: casa
  - script: That step is a translation. Take the same step from house, and you land on casa.
  - heard: That step is a translation. Take the same step from house and you land on Kasa.
- **B094f** (b094e-094j) WER 20.0% — content words: ness, houseness
  - script: Take boat away, and the ness part is left. Move that part to house: houseness.
  - heard: Take boat away, and the nest part is left. Move that part to house, house-ness.
- **B094j** (b094e-094j) WER 9.1% — content words: ness, way
  - script: Small and quick join too. Every ness arrow points one far way: the quality of being. That's where boatness pointed all along.
  - heard: Small and quick join too. Every nass arrow points one far away, the quality of being. That's where boatness pointed all along.

## All beats

| Beat | Batch | Words | WER | Result |
|---|---|---|---|---|
| B040 | b040-045 | 8 | 0.0% | pass |
| B041 | b040-045 | 9 | 0.0% | pass |
| B042 | b040-045 | 7 | 0.0% | pass |
| B043 | b040-045 | 19 | 0.0% | pass |
| B044 | b040-045 | 14 | 0.0% | pass |
| B045 | b040-045 | 19 | 0.0% | pass |
| B046 | b046-050 | 13 | 0.0% | pass |
| B047 | b046-050 | 17 | 0.0% | pass |
| B048 | b046-050 | 12 | 0.0% | pass |
| B049 | b046-050 | 23 | 0.0% | pass |
| B050 | b046-050 | 21 | 0.0% | pass |
| B051 | b051-055 | 21 | 0.0% | pass |
| B052 | b051-055 | 17 | 0.0% | pass |
| B053 | b051-055 | 24 | 0.0% | pass |
| B054 | b051-055 | 19 | 5.3% | FAIL |
| B055 | b051-055 | 26 | 0.0% | pass |
| B056 | b056-060 | 20 | 0.0% | pass |
| B057 | b056-060 | 18 | 0.0% | pass |
| B058 | b056-060 | 23 | 0.0% | pass |
| B059 | b056-060 | 20 | 0.0% | pass |
| B060 | b056-060 | 19 | 0.0% | pass |
| B061 | b061-065 | 25 | 0.0% | pass |
| B062 | b061-065 | 21 | 0.0% | pass |
| B063 | b061-065 | 23 | 0.0% | pass |
| B064 | b061-065 | 23 | 0.0% | pass |
| B065 | b061-065 | 18 | 0.0% | pass |
| B066 | b066-071 | 22 | 0.0% | pass |
| B067 | b066-071 | 15 | 0.0% | pass |
| B068 | b066-071 | 15 | 0.0% | pass |
| B071 | b066-071 | 19 | 0.0% | pass |
| B072 | b072-075a | 22 | 0.0% | pass |
| B073 | b072-075a | 18 | 5.6% | FAIL |
| B074 | b072-075a | 16 | 0.0% | pass |
| B075 | b072-075a | 16 | 0.0% | pass |
| B075a | b072-075a | 13 | 0.0% | pass |
| B076 | b076-080 | 22 | 0.0% | pass |
| B077 | b076-080 | 18 | 0.0% | pass |
| B078 | b076-080 | 19 | 0.0% | pass |
| B079 | b076-080 | 23 | 0.0% | pass |
| B079a | b076-080 | 17 | 0.0% | pass |
| B080 | b076-080 | 20 | 0.0% | pass |
| B081 | b081-082d | 20 | 0.0% | pass |
| B082 | b081-082d | 12 | 0.0% | pass |
| B082a | b081-082d | 25 | 0.0% | pass |
| B082b | b081-082d | 19 | 5.3% | FAIL |
| B082c | b081-082d | 15 | 0.0% | pass |
| B082d | b081-082d | 16 | 0.0% | pass |
| B083 | b083-086a | 22 | 0.0% | pass |
| B084 | b083-086a | 14 | 0.0% | pass |
| B085 | b083-086a | 18 | 0.0% | pass |
| B086 | b083-086a | 14 | 0.0% | pass |
| B086a | b083-086a | 16 | 6.2% | FAIL |
| B086b | b086b-087 | 16 | 0.0% | pass |
| B086c | b086b-087 | 16 | 0.0% | pass |
| B086d | b086b-087 | 16 | 0.0% | pass |
| B086e | b086b-087 | 18 | 0.0% | pass |
| B087 | b086b-087 | 14 | 0.0% | pass |
| B088 | b088-092b | 13 | 0.0% | pass |
| B089 | b088-092b | 8 | 0.0% | pass |
| B092 | b088-092b | 20 | 0.0% | pass |
| B092a | b088-092b | 20 | 0.0% | pass |
| B092b | b088-092b | 15 | 0.0% | pass |
| B093 | b093-094d | 23 | 0.0% | pass |
| B094 | b093-094d | 15 | 0.0% | pass |
| B094a | b093-094d | 16 | 0.0% | pass |
| B094b | b093-094d | 17 | 0.0% | pass |
| B094c | b093-094d | 12 | 0.0% | pass |
| B094d | b093-094d | 15 | 0.0% | pass |
| B094e | b094e-094j | 19 | 0.0% | pass |
| B094f | b094e-094j | 15 | 20.0% | FAIL |
| B094g | b094e-094j | 20 | 0.0% | pass |
| B094h | b094e-094j | 19 | 0.0% | pass |
| B094i | b094e-094j | 18 | 0.0% | pass |
| B094j | b094e-094j | 22 | 9.1% | FAIL |
| B095 | b095-099 | 22 | 0.0% | pass |
| B096 | b095-099 | 23 | 0.0% | pass |
| B097 | b095-099 | 28 | 0.0% | pass |
| B097a | b095-099 | 26 | 0.0% | pass |
| B099 | b095-099 | 24 | 0.0% | pass |
| B102 | b102-109 | 25 | 0.0% | pass |
| B105 | b102-109 | 16 | 0.0% | pass |
| B106 | b102-109 | 17 | 0.0% | pass |
| B107 | b102-109 | 17 | 0.0% | pass |
| B108 | b102-109 | 27 | 0.0% | pass |
| B109 | b102-109 | 33 | 0.0% | pass |
