# tldr_dash mirror (CHART-JOBFLOW-2255)
Copy of the TLDR chart's JOB SYSTEM section tools. The running copies live in the goal folder
(tldr/dash/); this mirror exists so the code is versioned on muse/sz-jobs.
- jobflow.py: collector -> hidden_files/tldr/jobflow.json (classification rules R1-R6 in its docstring)
- jobflow_chart.py: draws the section (who ran jobs, workers launched, idle heatmap, flow + backlog, who reviews)
- jobflow_save_db.py: saves db-tool output for jobflow_runs.sql / jobflow_spawns.sql (spawns SQL not mirrored: it names an internal chat id)
- trend_gate.py: refuses a chart without the section (--check-jobflow, --built)
