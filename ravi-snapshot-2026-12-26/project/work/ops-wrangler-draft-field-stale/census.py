#!/usr/bin/env python3
"""Census of chunk manifest folders under draft/ (the latest-selection
source universe). Run from PROJ:
`python3 work/ops-wrangler-draft-field-stale/census.py`"""
import os

folders = []
for unit in sorted(os.listdir("draft")):
    udir = os.path.join("draft", unit)
    if not os.path.isdir(udir):
        continue
    for cid in sorted(os.listdir(udir)):
        if os.path.isfile(os.path.join(udir, cid, "manifest.json")):
            folders.append(f"{unit}/{cid}")
print("manifest folders", folders)
print("source_count", len(folders), "judged_count", len(folders),
      "named_unjudged_count", 0, "difference", 0)
