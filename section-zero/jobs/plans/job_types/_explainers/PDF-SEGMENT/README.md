# PDF-SEGMENT: proven-job explainer (job 1)

**The job in one line:** cuts one unit's locked transcript into pages (segments) and panels, at most `panels_per_page` panels a page, every beat in exactly one panel, never splitting a sentence.

- Infographic: [job01-PDF-SEGMENT.png](job01-PDF-SEGMENT.png) (two perspectives: the type for any video ↔ this job, Section Zero Unit 6)
- Audio script: [job01-PDF-SEGMENT.md](job01-PDF-SEGMENT.md)
- Audio: `ravi-explainer-job01-PDF-SEGMENT.mp3` (4:44; kept out of git, in Ravi's workspace voice folder)
- Version proven: v10 (both runs passed on Unit 6, cross-reviewed: Ravi r-873, Noema n-1939) → v11 (fixes the two divergences: canonical unit spelling `unit-06` pinned at mint; panel-sharing rule, share only when the picture stays the same)
- Runs: `job_instances/PDF-SEGMENT-U6-ravi` (3 segments, 8 panels, 1.1 min) · `job_instances/PDF-SEGMENT-U6-noema` (4 segments, 10 panels, 0.2 min seal-only)
- Built by: goal `hidden_files/explainers/make_explainer.py` + `facts/job01-PDF-SEGMENT.json`

Context for a worker picking up this type: the two runs show where the type text was ambiguous on real input. Read the infographic's amber rows before running it.
