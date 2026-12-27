# REV-U6-FILM-GATE-TABLE — review of U6-FILM-GATE-TABLE

Verdict: **right way** for the preparation scope (chunk table + compare pin,
no PASS recorded, record pending redraw + interface fix). MUST-FIX: none.
Measured ~3 min (est 10), code-only, no blender.lock; fresh compare under
`render-slot/cpulock --job REV-U6-FILM-GATE-TABLE -- nice -n 15` (2.9 s).

## Independently verified (own script + reruns, not builder logs alone)

- Chunks vs `work/u6-gen-inputs/chunks.json`: exact match, all four —
  c01 1–702 B057,B058,B059,B059.1; c02 703–1319 B060,B061;
  c03 1320–1835 B062,B063; c04 1836–2323 B064,B065; frames 2323 =
  `gen_length`, contiguous, sum 2323.
- Shape, census of every live table/pin: `draft/u6/chunks.json` top keys
  {chunks,frames,source,unit} = u3 exactly (u4 adds optional `note`);
  chunk keys {beats,end,id,start}, no invented field (u3/u4 also allow
  chunk `note`). `draft/u6/compare.json` keys == film_gate `PIN_KEYS`
  exactly (= u2 pin shape; u3 pins omit only optional `note`). Sole args
  difference from u2/u3: `--ref {ref}` omitted — justified and proven:
  `compare_u6.py:388` defaults `--ref unit6-build/dump/v5g`, and my fresh
  run in pin-args form (no `--ref`) reproduced the FAIL below; film_gate
  would substitute the bare label `v5g`.
- Pin SHAs vs disk, all match: script `unit6-build/compare_u6.py`, all 5
  `inputs_sha256` files, all 5 `ref_files_sha256` files in
  `unit6-build/dump/` (none present in `dump-gen/`), `ref_source_sha256`
  == v5g header `sha256_before` == `sha256_after`; GEN header frames
  [1,702], `gen_seal_problem` None, `inputs_shape_problem` /
  `inputs_problem` None. Trace census: 14 project reads in
  `compare-trace-current.json`, every one accounted (script + 5 inputs +
  GEN dump files + reference dump files), no input unread, no processes.
- Consumer reruns from PROJ: `python3 work/u6-film-gate-table/validate.py`
  rc 0 (`validate_chunks problems []`, unit_frames 2323, draft_frames_argv
  c01 built, chunk_manifest c01 (1,702)); `python3
  work/u6-film-gate-table/probe.py` rc 0, all 6 known-bads refused
  (gap, overlap, frames-short, bad-beat, missing-chunk, unknown-key).
- Compare FAIL exactly 3 on the current dump, fresh run rc 1:
  kit-geometry-colour `Shaft | houseboat`, kit-geometry-colour
  `Head | houseboat`, kit-geometry-origin `Head | mean`, each frames
  1–702. No PASS recorded anywhere: no `film-checks.json` under
  `draft/u6/`, no PASS verdict in `draft/u6/*.json`; pin note and builder
  README both say preparation only / no PASS.

## Interface-gap claims: all accurate

- Record rc4: `read_pin('u6','c01')` refuses "compare pin script
  'unit6-build/compare_u6.py' is not a regular
  unit6-build/compare_gen_*.py file", matching record-attempt.log;
  `record()` returns that refusal via `_refuse` → `REFUSED = 4`
  (film_gate.py:71). I did not rerun `record` itself (it writes a log
  entry; this review changes nothing outside this README).
- Split dump dirs: GEN `unit6-build/dump-gen/gen.*`, reference
  `unit6-build/dump/v5g.*`. `compare_inputs` refuses "dump header
  v5g.json unreadable (FileNotFoundError)" (same as pin-compare-attempt
  .log); `trace_problem` on the builder trace refuses "compare read
  unit6-build/dump/v5g.col.f32, which is not in the pin inputs_sha256".
  pin_compare also refuses non-PASS by design (pin_compare.py:86-92).
- Proof fields: proof carries `frame_range`/`failures`, no `frames`/
  `n_fails`; `proof_problem` judges it "proof verdict 'FAIL' (n_fails
  None)".

## Spelling/shape evidence

Claim: chunk ids/beats vocabulary of `validate_chunks`. Census: 40 beats,
ids {c01..c06} across draft/u3,u4,u6 tables; 0 outside B###/B###.N and
cNN. Unseen plants (not in builder probe.py), all refused by name:
beat `B057.1.2`, beat `b057`, duplicate beat, id `C01`, id `c1`, chunk
unknown key `bogus`, `frames: true`.

## ARCHIVE (never blocks)

- Builder README "exact draft/u3/compare.json pin shape" is loose wording
  (u3 omits optional `note`; args omit `--ref`); the PIN_KEYS parenthetical
  and the args explanation on the same lines make it unambiguous.
  Disposition: dropped — prose nothing reads, no consumer misled.
- The exact re-pin command in the builder README passes bare `v5g` to
  pin_compare, which the interface fix must reconcile; builder already
  flags this ("that job updates this command") and names the proposed
  owner U6-FILMGATE-COMPARE-INTERFACE for Ravi to register. Disposition:
  job (that proposed interface job), already named by the builder.

Preparation is honest and complete: table usable today, pin bound to the
real files, FAIL named, nothing recorded as PASS, blockers owned by the
proposed interface job + C1 redraw.
