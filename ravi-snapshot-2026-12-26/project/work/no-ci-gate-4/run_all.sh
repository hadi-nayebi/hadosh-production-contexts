#!/bin/bash
# KIT-BUILD-NO-CI-GATE-4 evidence run (one critical cpu.lock hold): full selftest, adapted reviewer probes, round-3 known-bads.
cd "$(dirname "$0")/../.."
W=work/no-ci-gate-4
timeout 1800 python3 draft/selftest_draft.py > $W/selftest.log 2>&1; echo "EXIT $?" >> $W/selftest.log
timeout 1800 bash $W/probes4.sh > $W/probes4.log 2>&1; echo "EXIT $?" >> $W/probes4.log
timeout 1800 bash $W/known_bads_4.sh > $W/known_bads_4.log 2>&1; echo "EXIT $?" >> $W/known_bads_4.log
python3 $W/kb_catalogue.py assert > $W/kb_catalogue.log 2>&1; echo "EXIT $?" >> $W/kb_catalogue.log
