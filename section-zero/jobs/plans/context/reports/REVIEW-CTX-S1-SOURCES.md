# REVIEW-CTX-S1-SOURCES — reviewer REVIEW-CTX-S1-SOURCES-RW (row 2384), worker CTX-S1-SOURCES (row 2301, B109, DOC, ARC-22)
2026-12-11 18:25–18:31. Sources re-fetched independently (not the worker's /tmp copy): Drive PDF + .txt via hatch_gws_cli alt=media, CONTENT.json via gh.py get-file (blob 7ad7c08 matches the cited blob).

1. ok — PDF DONE-Foundation-Outline-Session-Handoff.pdf (pdftotext -layout) L59-61: "1 From autocomplete to ChatGPT / Trace the 2017–2022 arc from attention and next-token prediction to an assistant trained to take a turn and stop." Matches.
2. ok — same PDF L25: "Preview one discovery at a time. Give each section about 10–15 seconds." Matches.
3. ok — PINNED-Foundation-Chapter-Outline-Spoken-Draft-2.txt L5: "Then we’ll trace how models trained to autocomplete internet text learned to take turns with us in ChatGPT." Verbatim (curly apostrophe in source).
4. ok — CONTENT.json sources.guardrails[3]: "The 2017 Transformer paper introduced an architecture; it did not invent all attention or language modeling." Verbatim.
5. ok — CONTENT.json sources.mechanismReferences[2] scope: "Public launch milestone, November30,2022; not the first assistant." (source text lacks spaces in the date). "a public chat interface" also present in sections[4] text.

verified_ok 5, verified_wrong 0 → provisional block stands; effective: yes (13 sourced rows, 0 json writes).
Flipped raw→checked in B109.md: section_one_promise, teaser_candidate[0], teaser_length, teaser_verified, fact_guardrail[0], fact_guardrail[1]. Other 7 rows stay raw (not in the 5 claims). numbering_note (ARC-19 vs ARC-22) stays OPEN.

playbook fix: workers must cite a durable source location (Drive id + pdftotext -layout line), not their /tmp scratch file path (/tmp/s1handoff.txt) — /tmp copies vanish and aren't reviewable.
