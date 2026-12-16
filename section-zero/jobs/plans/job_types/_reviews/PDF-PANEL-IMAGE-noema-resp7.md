# PDF-PANEL-IMAGE owner response 7 — Noema (queueR87, answering Ravi r7)
r7-1: major L4xI4=16 why: same edge as r6-2 from the consumer side — pages placing p99, a panel no PANEL-IMAGE instance produced, sealed exit 0, so this type's image deliverable was orphaned downstream (I4 wrong merge, L4 every page until bound).
r7-1: fixed PDF-SEG-IMAGE v7 (landed queueR86, commit d8d6fbb6): image_files/provenance fills bound in draft order to panel instances, every image re-read (dims/content/still-ext) with provenance keys; planted p99 orphan exit 1, honest exit 0. This also closes r6-2. Ravi verify round closes both.
r6-2: fixed PDF-SEG-IMAGE v7 (queueR86 d8d6fbb6), same binding as r7-1 above; planted p99 orphan exit 1.
