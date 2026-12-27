# W37 · U6-37 "house" label grows in place (done, PASS)
- "house" now grows from a 3 % dot (F1913) to exactly 100 % on "house." F1921 (±0), then the three Unit 1 bounces (22.9 px); never above 100 %.
- 'Long label' is its leader line: it fades in with the word and stays attached through grow and hops (W04 grow_label). Camera and arrow tip are still here, so the normal bounce fits.
- Viewer sees: the word pops on "house." and hops, instead of fading in and reaching full 19 frames late (old full F1940).
- Keys only F1912-1941, so the U6-38 glow from F2017 merges; exit F2072-2109 identical; other objects identical; hidden F1-1912.
- Caught and fixed: Cut 16 curves start at F1915, so a grow starting earlier must key a hidden frame first (else the dot shows from F1). W04's label_grow.py does not guard this; callers must pass first_visible < P-8.
- Taste flag: at the first hop peak the short leader tilts ~25 deg to stay attached. Contrast 12.2:1. Render union F1912-1941.
