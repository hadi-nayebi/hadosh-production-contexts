# LAYER-B063-3-R rejected 2026-12-13 05:22:59 EST
entry_hash: dd07057b3fe6

- STALE BASE system/scenes/section-zero/b061-065.json: built on aa26c6164ababf7d5c3e5393619338dfc09f6fe5 but current sz-next/queued copy is f2d9312809b211584b09443898de44b4dddef9ae -> re-read sz-next, redo the edit on it, update base_blob

Fix: edit the entry in place (new hash) and it is re-read next tick, or rebuild on the current sz-next copy.
