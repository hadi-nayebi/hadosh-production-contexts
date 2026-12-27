"""Census of tip arrows judged by U5-ARROW-3D-2 (counts read from spec + logs)."""
import json, re
items = json.load(open('unit5-build/spec/arrows.json'))['tip_arrows']['items']
ids = sorted(i['id'] for i in items)
bl = sorted(set(re.findall(r'^(\w+) \{"max_tail_err"', open('work/u5-arrow-3d-2/blender_continuity_NEW.log').read(), re.M)))
print('source_count', len(ids)); print('judged_count', len(bl)); print('named_unjudged_count', len(set(ids) - set(bl)))
print('unjudged', sorted(set(ids) - set(bl)))
print('plan_probe_judged', len(ids), 'PROBES', re.search(r'PROBES (\S+)', open('work/u5-arrow-3d-2/probe.log').read()).group(1))
