#!/usr/bin/env python3
"""v108 planted: flush prunes unseen keys; periodic flush interval >=120s."""
import os, sys, json, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panelcache as PC
PC._caches['t'] = {f'k{i}': i for i in range(2000)}
PC._seen['t'] = {f'k{i}' for i in range(1500)}
PC._DIR = tempfile.mkdtemp()
PC._flush_names(['t'])
saved = json.load(open(os.path.join(PC._DIR, 't.json')))
assert len(saved) == 1500, len(saved)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'panelcache.py')).read()
assert '> 120:' in src and '> 10:' not in src
print('test_v108 PASS pruned 2000->1500, flush interval 120s')
