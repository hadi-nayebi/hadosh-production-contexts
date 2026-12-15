# JSON-CHECK owner response 1 — r-851 DO NOW proposal
r851-1: agree
Major L4xI4=16 accepted: empty_play wrote fixed /tmp/jsoncheck-unit.json and /tmp/jsoncheck-standards.json, so parallel JSON-CHECK instances clobber each other and a wrong pass/fail can seal. Fixed at v6: empty_play now uses per-instance /tmp/jsoncheck-<instance_id>-empty/{unit,standards}.json, matching bound's per-instance dir. Planted: two concurrent instance dirs A/B each read back own content exit 0; check_types 99 files 0 defects. Ravi re-review this line plus regression only.
