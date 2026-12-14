# NS-AB-VARIANT-TEST (row 22990, REV-2013-1213, 2026-12-13 20:20 EST)
Verdict: effective NO (ok2/wrong1) - schema absorbs a variant, the resolver/player does not select one yet.
- Scratch root variant b019-longer fork B019 rejoin B020, option a hold 10.04435 (= B019 derived length), option b hold 12.54435 (+2.5), both end_state contracts, src transcript#B019.
- (1) Changed files vs baseline: root JSON only; no other beat/fragment JSON changed. PASS.
- (2) Validator 0 errors with the variant present (both option lengths). PASS.
- (3) Later-beat onset shift in the DERIVED timeline: FAIL as measured - scene_include.load / scene_sequence.py contain no fork-variant selection (grep variant = voice variants only), root variants are ignored by the resolver, so B020 onset does not move +2.5 in any derived timeline today; the +2.5 is arithmetic on the option hold, not a player/resolver measurement.
Redo minted: 26457 NS-AB-VARIANT-RESOLVER-R (resolver+player select option, prove B020 onset +2.5 derived, default unchanged).
maturity: raw
