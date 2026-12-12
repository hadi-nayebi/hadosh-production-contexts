# LAYER-B055-2 rejected 2026-12-12 16:49:08 EST
entry_hash: 01ecbfc3896d

- STALE BASE system/scenes/section-zero/b051-055.json: built on 8a6ae2c5af2a462fd45d70ea6765ebafe7a32f55 but current sz-next/queued copy is 51a17763d3290b4e16fd2bba7c8ee4e1fad6ccc6 -> re-read sz-next, redo the edit on it, update base_blob

Fix: edit the entry in place (new hash) and it is re-read next tick, or rebuild on the current sz-next copy.
