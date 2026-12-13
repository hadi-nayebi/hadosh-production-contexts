# planted: negative age when source read after NOW=collect-start (v124)
src=open("collect.py").read()
assert "VERSION = 124" in src
for site in ["headline_age = max(0,", "log_age = max(0,", "_sq_age = max(0,", "stale_age_min'] = max(0,", "_lja = max(0,"]:
    assert site in src, site
# planted bad case: completion 5 min after NOW read as -5 before v124
now_ts, end_ts = 1000000, 1000000+300
assert round((now_ts-end_ts)/60) == -5
assert max(0, round((now_ts-end_ts)/60)) == 0
print("test_v124 PASS")
