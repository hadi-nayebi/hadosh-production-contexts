#!/usr/bin/env python3
"""v102 gate: SIGTERM during a panelcache flush must exit fast, never re-dump (planted)."""
import subprocess, sys, os, signal, time
code = '''
import panelcache as pc, json
pc._caches["big"] = {str(i): "x"*2000 for i in range(30000)}
pc._dirty.add("big")
print("ready", flush=True)
pc._flush()
print("flushed", flush=True)
'''
D = os.path.dirname(os.path.abspath(__file__))
p = subprocess.Popen([sys.executable, "-c", code], cwd=D, stdout=subprocess.PIPE, text=True)
assert p.stdout.readline().strip() == "ready"
time.sleep(0.3); t0 = time.time(); p.send_signal(signal.SIGTERM)
rc = p.wait(timeout=10); dt = time.time() - t0
assert dt < 5, f"SIGTERM during flush took {dt:.1f}s (re-dump)"
print(f"test_v102 PASS sigterm-during-flush exit {dt:.2f}s rc={rc}")
