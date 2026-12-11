# CTX-W-B042 report  commits 86e0272, f1bc859  start=11:57:00 end=11:58:25 minutes=1.4
playbook defects: 1) unbuilt beats have no film time: say use review/final_clock.json as cut clock; 2) v7 schema lacks status + conflicts fields; 3) pass end time must be real clock after ctx_write.
STATS new_items=21 sourced_items=21 duplicates=0 playbook_defects=3
CLAIMS:
1. ChatGPT timing B042 = 271.833–274.067. src: review/final_clock.json "42"
2. Houseboat and cutter tags turn green by 272.0, others full strength. src: cut frame @272.0
3. At 272.5 other arrows/tags dim, houseboat+cutter arrows bright green. src: cut frame @272.5
4. pair.py yellow ring (255,231,151) at tips, houseboat 6.2 s, cutter 7.35 s; others fade 5.85–6.70 s. src: flower/pair.py lines 4–15
5. Houseboat pin [782.8,571.9] −1.14, cutter [789,569] −1.11, ~2.20°. src: flower/README.md L3, flower/vessels.json
