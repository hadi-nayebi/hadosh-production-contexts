# REV-CUT-CHECK — DO LATER findings

Below `RISK_BAR = 9` in `job_types/review_check.py` (Hadi 2026-12-15 18:31: two buckets, DO NOW ≥ bar is fixed, DO LATER is archived here).
A finding here never blocks an accept. It becomes work only when a real run hits it, or when its score is raised with evidence.
**Status of the 2026-12-15 18:35 lines: reviewer-side scores only, awaiting the owner's reply** (Hadi 18:33: severity is agreed between the leads). They are parked provisionally; the owner answers each in `_reviews/<TYPE>-<owner>-resp<N>.md` with `agree` or `counter major|minor LxI why evidence`, and `dispute_state.py <TYPE>` shows each line's state.
Score = L (likelihood a real instance hits it, 1–5) × I (impact, 1–5). Initial scores 2026-12-15 18:35 are class estimates by keyword (FINDING_QUALITY_20261215.md §7); reviewers append new `later:` lines with their own score.

Format: `- [L×I=score] class · why · source` then the finding text.

- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L255
  > Producer body bound-key scan misses two rendered spellings: a code-span body line `lifecycle: CANCELLED` and an HTML-entity body line &#108;ifecycle: CANCELLED both exit 0 in cut-check beside the honest DONE front matter, while bold, blockquote, equals, bracket, heading, list-item, unclosed-second-block and ---- paired-block forms of the same line all exit 3, and the entity spelling inside front matter exit 3 as unparseable YAML. A producer instance rendered as markdown/HTML can still carry a visible contradictory lifecycle in code-span or entity form.
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L256
  > Maker fold misses two respellings: reviewer Cyrillic-ghe гun-m (U+0433) and soft-hyphen run<U+00AD>m against maker run-m both exit 0, while fullwidth hyphen, variation selector and ZWJ respellings exit 3. Dot (run.m) and double-dash (run--m) also exit 0 but read as distinct run ids, so they are not counted here.
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L257
  > Gap free-text embedded-key scan misses decorated colons: gap lines embedding verdict with a fullwidth colon, a zero-width space before the colon, or an HTML-entity colon (verdict&#58; at-parity) all exit 0 beside verdict below-cut, while equals, bold and bare lowercase failed forms exit 3.
- [L1×I4=4] text tricks · adversarial text form; no real producer in the pipeline emits it · _plan_jobs/HARDENING.archive-20261215-1835.md#L258
  > Submit-note result gate only negates before the first positive word and misses entity colons: result "checked done but never compared against cut" exit 0 on the full deliverable 2 chain, and result embedding verdict&#58; at-parity exit 0 on the full chain, while fullwidth-colon and zero-width embedded keys exit 3 on the chain (asset_checks note folds them; cut-note alone exit 0 on those two, so the chain, not cut-note, is what refuses them today).
