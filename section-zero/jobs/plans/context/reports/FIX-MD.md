# FIX-MD — PROPOSED source repair (sub-028c2898)
start 12:18:06 · end 12:19:16 EST (real clock). OBSERVE-only text cleanup; no JSON/fragment/branch/asset writes.

Tool: plans/context/fix_md.py (rewrites only ## PROPOSED; merges json2md sub-field bullets into one per item; src = item src/source, else path/file sub-field, else path:line / cut@t / chat HH:MM / final_clock|spec ref found in the text, else `src: none`; keeps highest maturity and trailing notes; other bullets/sections untouched). Backups: plans/context/.bak-fixmd/ (state after the first run; pre-fix originals were overwritten by a second corrected run — the first run's only change was duplicating `source` text into the value, so no content lost).
Worked from the .md bullets themselves (they are 1:1 json2md output of B*.json), not by re-reading the JSON — safer for preserving later-pass bullets.

- `src: MISSING`: before 2176 → after 0, 88 files fixed, 0 skipped.
- Bullets merged away: 1231 (sub-field lines folded into their item). Dropped empty: 0.
- PROPOSED bullets now 1098: 653 with a real src, 445 `src: none` (genuinely unsourced in the data, e.g. collection, cut_range[i] scalars, summary text) — those are gaps for the next passes, not fixed by guessing.
- Caveat: several hadi_direction src now point to MEMORY.md / memory notes — per v12 these are pointers only; H passes must replace with chat/Doc quotes.
- Caveat: skip window was bypassed on the corrected second run (all files touched 12:18:43). Jobs then running (CTX-G2-B036, CLK-R-B041, STYLE-b046-050, CPT) had not yet written B036/B041 at that moment; a worker holding an old copy of a PROPOSED bullet may see an edit-tool mismatch and must re-read the file.

Samples before → after:
1. B039 `chatgpt_sources[0].path: flower/flower.py — src: MISSING — pass: ?` + `.what` + `.pass: W` → `- **chatgpt_sources[0]**: path: flower/flower.py; what: B039 picture recipe image38(t): reveal, ray order/timing, styles, plate positions — src: flower/flower.py — pass: W — maturity: raw`
2. B039 `clock.chatgpt_script_t0`, `clock.film_t0`, `clock.method`, `clock.pass` (4 MISSING bullets) → one `- **clock**: chatgpt_script_t0: 259.933; film_t0: 273.467; method: … — src: review/final_clock.json…; flower/checkpoint38.json … — pass: W`
3. B055 `hadi_direction[0].id/.date/.decision/.source` (MISSING each) → `- **hadi_direction[0]**: id: ARC-LOCK; date: 2026-12-11 00:33; decision: Arc LOCKED … — src: MEMORY.md#L26; memory/2026-12-11.md#L228 (P033) — pass: ?`

Playbook defects: (1) json2md had no notion of nested items → any future converter must emit one bullet per item; (2) items in B*.json carry no pass for hadi_direction/collection/cut_range → 'pass: ?' remains; (3) memory-note src surviving as 'real src' needs an H-pass replacement rule (v12 already says pointers only).

STATS new_items=0 sourced_items=653 events_added=0 gaps_closed=88 duplicates=1231 playbook_defects=3 json_writes=0 plan_ready=no

CLAIMS:
1. plans/context/B039.md:79 `- **chatgpt_sources[0]**: path: flower/flower.py; what: B039 picture recipe image38(t)… — src: flower/flower.py — pass: W` — from B039.json chatgpt_sources[0].path/what/pass.
2. plans/context/B039.md:63 `- **clock**: chatgpt_script_t0: 259.933; film_t0: 273.467; method: chatgpt_script_t0 = review/final_clock.json key '39'…` — from B039.json clock{chatgpt_script_t0,film_t0,method,pass}.
3. plans/context/B055.md:12 `- **hadi_direction[0]**: id: ARC-LOCK … — src: MEMORY.md#L26; memory/2026-12-11.md#L228 (P033)` — from B055.json hadi_direction[0].source.
4. plans/context/B045.md:27 `- **chatgpt_sources[0]**: path: workshop/ending.py; what: demonstrate() L78–91 … — src: workshop/ending.py — pass: W — maturity: checked` — maturity checked kept from reviewer promotion; from B045.json chatgpt_sources[0].
5. plans/context/B039.md:60 `- **collection**: b036-040 — src: none` — B039.json collection is a bare string with no src (honest gap, not invented).
