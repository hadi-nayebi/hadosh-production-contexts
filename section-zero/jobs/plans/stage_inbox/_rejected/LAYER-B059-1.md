# LAYER-B059-1 rejected 2026-12-12 22:59:22 EST
entry_hash: 10da1534bc50

- validator errors 0 -> 23 with the fragment; new: ERROR   beat B056: starts 362.966062 but B055 ends 368.063 (not contiguous) | ERROR   beat B061: starts 400.598 but B060 ends 396.05752 (not contiguous) | ERROR   asset b057-chip-houseboat: file missing assets/computer/b057/chip-houseboat.png | ERROR   asset b057-chip-cutter: file missing assets/computer/b057/chip-cutter.png | ERROR   asset b057-label-size: file missing assets/computer/b057/label-size.png | ERROR   asset b057-label-age: file missing assets/computer/b057/label-age.png | ERROR   asset b057-label-speed: file missing assets/computer/b057/label-speed.png | ERROR   asset b060-label-patrol: file missing assets/computer/b060/label-patrol.png | ERROR   asset b060-label-home: file missing assets/computer/b060/label-home.png | ERROR   asset b060-label-sport: file missing assets/computer/b060/label-sport.png | ERROR   asset b060-label-transport: file missing assets/computer/b060/label-transport.png | ERROR   asset b058-wire-houseboat: file missing assets/computer/b058/wire-houseboat.png

Fix: edit the entry in place (new hash) and it is re-read next tick, or rebuild on the current sz-next copy.


SUPERSEDED 2026-12-13 00:45:00 EST: this rejection was caused by Ravi's stale validator mirror (work/alt-wt, frozen 2026-12-11 21:15, no assets/), not by the entry. The entry landed: see _landed/LAYER-B059-1.json. (NOEMA-ROUTE-0030-1)
