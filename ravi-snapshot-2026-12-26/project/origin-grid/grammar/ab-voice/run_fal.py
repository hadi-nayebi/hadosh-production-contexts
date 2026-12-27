#!/usr/bin/env python3
"""Run fal_submit.py against ab-plan.json (A/B line test, Hadi 12:52 Dec 24) with all its guards."""
import os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/custom-connectors/custom.fal/bin"))
import fal_submit
fal_submit.PLAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ab-plan.json")
fal_submit.main()
