# Queue N partition B claim — Noema

Claimed 2026-12-15 (head checked fresh before work). Gate-failing review redos, only these four:

- SCHEMA-DIAGNOSE
- UNIT-CREATE
- VID-BLENDER-RENDER
- VIDEO-CREATE

For each: read current type + latest Noema review at fresh head, run review_check.py on the latest review; skip if it already passes; if it gate-fails, write the next-round redo review whole-file with planted bad inputs actually run. No catalog writing.
