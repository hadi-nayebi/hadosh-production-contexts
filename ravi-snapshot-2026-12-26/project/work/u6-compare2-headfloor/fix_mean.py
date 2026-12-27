"""U6-HEAD-FLOOR real film fixes at source in spec/arrows.json:
Mean head base 10.891 px (census GEN 1-702) -> shaft_d 0.000255246 ->
0.000300 (head base_d = 0.8*8.5*shaft_d scales with it, predicted base
px printed); Mean shaft edge width 0.941 px -> edge shaft_d 0.000382869
-> 0.000700 (predicted width px printed); edge head dims scaled by the
head factor so the outline keeps its proportion. Compare declarations
for the Mean pairs updated to the predicted geometry (head origin inset
= -8.5*new shaft_d; shaft/edge norm ratio drops by the head_len delta
over the reference norm; tip-edge origin_along shifts by the
head_len - edge_head_len delta). Census on the existing GEN dump still
shows the old values until redraw."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
arrows_p = os.path.join(ROOT, 'unit6-build/spec/arrows.json')
arrows = json.load(open(arrows_p))
mean = next(it for it in arrows['tip_arrows']['items'] if it['id'] == 'mean')
old_sd, new_sd = mean['shaft_d'], 0.000300
old_edge_sd, new_edge_sd = mean['edge']['shaft_d'], 0.000700
assert old_sd == 0.000255246 and old_edge_sd == 0.000382869, (old_sd, old_edge_sd)
head_factor = new_sd / old_sd
edge_factor = new_edge_sd / old_edge_sd
mean['shaft_d'] = new_sd
mean['edge']['shaft_d'] = new_edge_sd
mean['edge']['head_len'] *= head_factor
mean['edge']['head_base_d'] *= head_factor
arrows['_status'] += ('; U6-HEAD-FLOOR Dec 26 2026: mean shaft_d '
                      '0.000255246 -> 0.000300 (head base floor), mean edge '
                      'shaft_d 0.000382869 -> 0.000700 (edge width floor), '
                      'edge head dims scaled with head')
with open(arrows_p, 'w') as fh:
    json.dump(arrows, fh, indent=1, ensure_ascii=False)
    fh.write('\n')
print('mean shaft_d', old_sd, '->', new_sd, 'factor %.6f' % head_factor)
print('mean head_len %.9g -> %.9g head_base_d %.9g -> %.9g'
      % (8.5 * old_sd, 8.5 * new_sd, 0.8 * 8.5 * old_sd, 0.8 * 8.5 * new_sd))
print('predicted Mean head base px %.3f (census 10.891 x factor)'
      % (10.891 * head_factor))
print('mean edge shaft_d', old_edge_sd, '->', new_edge_sd,
      'factor %.6f' % edge_factor)
print('predicted Mean shaft edge width px %.3f (census 0.941 x factor)'
      % (0.941 * edge_factor))
print('mean edge head_len %.9g head_base_d %.9g'
      % (mean['edge']['head_len'], mean['edge']['head_base_d']))

# compare declarations follow the predicted geometry
measured = {p['object']: p for p in json.load(open(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), 'measured.json')))['pairs']}
d_head_len = 8.5 * (new_sd - old_sd)
spec_p = os.path.join(ROOT, 'unit6-build/spec/intended-differences.json')
doc = json.load(open(spec_p))
for e in doc['entries']:
    if e['object'] == 'Head | mean':
        e['origin_along'] = -8.5 * new_sd
        print('Head | mean origin_along ->', e['origin_along'],
              'norm_ratio unchanged', e['norm_ratio'])
    elif e['object'] in ('Shaft | mean', 'Mean \u2022 shaft edge'):
        m = measured[e['object']]
        new_ratio = (m['gen_norm_median'] - d_head_len) / m['ref_norm_median']
        print(e['object'], 'norm_ratio %.9g -> %.9g (predicted, shaft '
              'shortens by head_len delta %.6g)'
              % (e['norm_ratio'], new_ratio, d_head_len))
        e['norm_ratio'] = new_ratio
    elif e['object'] == 'Mean \u2022 tip edge':
        delta = (8.5 * new_sd - mean['edge']['head_len']) \
            - (8.5 * old_sd - mean['edge']['head_len'] / head_factor)
        e['origin_along'] += delta
        print('Mean tip edge origin_along -> %.9g (delta %.3g)'
              % (e['origin_along'], delta))
with open(spec_p, 'w') as fh:
    json.dump(doc, fh, indent=1, ensure_ascii=False)
    fh.write('\n')
print('SUMMARY mean shaft_d 0.000300 edge shaft_d 0.000700 '
      'predicted base px %.3f predicted edge px %.3f'
      % (10.891 * head_factor, 0.941 * edge_factor))
