# LAYER-B065-2 rejected 2026-12-13 04:32:42 EST
entry_hash: dd9b26b69e1e

- STALE BASE system/scenes/section-zero/b061-065.json: built on ac22be5e4202766ab3657c718438170f0d1d6ba2 but current sz-next/queued copy is d1e7fe605b604ce55ce7000b0a4172d439f74fcf -> re-read sz-next, redo the edit on it, update base_blob

Fix: edit the entry in place (new hash) and it is re-read next tick, or rebuild on the current sz-next copy.
