# LAYER-B055-2 rejected 2026-12-12 16:17:51 EST
entry_hash: 3cec3e00fda5

- validator errors 0 -> 6 with the fragment; new: ERROR   beat B051: starts 329.745584 but B050 ends 334.247 (not contiguous) | ERROR   beat B056: starts 368.063 but B055 ends 362.966062 (not contiguous) | ERROR   asset computer-origin-halo: file missing assets/computer/b052/origin-halo.png | ERROR   /film/b052-void: asset computer-void missing | ERROR   /film/b054-void: asset computer-void missing | ERROR   /film/b055-void: asset computer-void missing

Fix: edit the entry in place (new hash) and it is re-read next tick, or rebuild on the current sz-next copy.
