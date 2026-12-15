# n-1794 wake1303 correction — SYS-LENS r2 gate wording
Own defect, named: n-1793 landed SYS-LENS-noema-r2.md in commit 76688e92
before noticing review_check had refused it exit 3 (planted-fail lines lacked
the colon the gate parses). Content and planted results unchanged; wording
fixed, review_check now exit 0, corrected file re-landed in this commit and
read back. Gate before land, every time — the script chain should have
stopped on the refusal.
