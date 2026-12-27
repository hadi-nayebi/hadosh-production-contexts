#!/usr/bin/env python3
"""Counts quoted in README, derived from the stored logs beside it."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
for name in ("probe-before.log", "probe-after.log",
             "test-evidence.log"):
    lines = open(os.path.join(HERE, name)).read().splitlines()
    print(name, "PASS", sum(1 for l in lines if l.startswith("PASS ")),
          "FAIL", sum(1 for l in lines if l.startswith("FAIL ")))
