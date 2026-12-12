import sys
# CTX-PLANREADY-MOVE-2310 (2026-12-11 23:3x EST): this script is a HARD-CODED 17:47 snapshot ("0 beats plan-ready",
# "162 done of 2,320") — every run re-draws stale numbers. Disabled; live numbers come from completeness.py
# (plan-ready, average) and rolling.py (moving windows). Run with --force-stale only to re-draw the 17:47 picture.
if '--force-stale' not in sys.argv:
    sys.exit('tldr_dash.py is a stale 17:47 snapshot; use completeness.py / rolling.py for live numbers')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(10.8, 15))
fig.patch.set_facecolor('white')
ax.set_xlim(0, 10); ax.set_ylim(0, 15); ax.axis('off')

def text(x, y, s, size=20, bold=False, color='#111'):
    ax.text(x, y, s, fontsize=size, fontweight='bold' if bold else 'normal',
            color=color, ha='left', va='top', family='DejaVu Sans')

def bar(y, frac, color):
    ax.add_patch(mpatches.FancyBboxPatch((0.3, y), 9.4, 0.42, boxstyle='round,pad=0.02,rounding_size=0.15', fc='#e5e7eb', ec='none'))
    if frac > 0:
        ax.add_patch(mpatches.FancyBboxPatch((0.3, y), 9.4*frac, 0.42, boxstyle='round,pad=0.02,rounding_size=0.15', fc=color, ec='none'))

text(0.3, 14.9, 'SECTION ZERO - CONTEXT JOBS', 22, True)
text(0.3, 14.45, 'Fri 11 Dec 2026 - 17:47 EST', 16, False, '#555')

text(0.3, 14.0, '162', 46, True)
text(0.3, 13.25, 'done of 2,320  (7%)', 16, False, '#444')
text(3.6, 14.0, '81', 46, True, '#b45309')
text(3.6, 13.25, 'done, UNREVIEWED', 16, False, '#444')
text(6.9, 14.0, '0', 46, True, '#b91c1c')
text(6.9, 13.25, 'beats plan-ready', 16, False, '#444')

bar(12.3, 162/2320, '#16a34a')
ax.add_patch(mpatches.FancyBboxPatch((0.3+9.4*162/2320, 12.3), 9.4*81/2320, 0.42, boxstyle='round,pad=0.02,rounding_size=0.15', fc='#f59e0b', ec='none'))
text(0.3, 12.1, 'green done - amber unreviewed - grey pending 1,936', 14, False, '#555')

text(0.3, 11.5, 'EFFECTIVE  74 / 94 reviewed  =  79%', 20, True)
bar(10.8, 74/94, '#16a34a')
text(0.3, 10.2, 'WRONG CLAIMS  15 / 610 checked  =  2.5%', 20, True, '#b91c1c')
bar(9.5, 15/610, '#b91c1c')

text(0.3, 8.9, 'SPEED  median 1.7 min - mean 2.4 - max 13', 20, True)
text(0.3, 8.4, 'Last 5 min: Noema 18 jobs (unverified) - Ravi 0 reviewed', 16, False, '#444')
text(0.3, 8.0, 'JSON vs markdown: 8 old JSON writes - all new context in .md only', 16, False, '#444')

text(0.3, 7.5, 'BEATS B001-B109  (green reviewed - amber Noema only - grey none)', 16, True)
reviewed = {1,2,3,4,5,6,10,11,15,16,20,21,25,26,30,31,32,33,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,74,82}
noema = set(range(4,74))
cols = 11
cw, ch = 0.82, 0.52
x0, y0 = 0.3, 7.15
for i in range(1, 110):
    r, c = divmod(i-1, cols)
    x = x0 + c*cw; y = y0 - r*ch
    if i in reviewed: col='#16a34a'
    elif i in noema: col='#f59e0b'
    else: col='#e5e7eb'
    ax.add_patch(mpatches.FancyBboxPatch((x, y-0.4), cw-0.06, 0.4, boxstyle='round,pad=0.01,rounding_size=0.08', fc=col, ec='none'))
    ax.text(x+(cw-0.06)/2, y-0.2, f'{i:03d}', fontsize=8.5, ha='center', va='center', color='#111' if col!='#e5e7eb' else '#666')

text(0.3, 1.45, 'STILL GARBAGE', 20, True, '#b91c1c')
text(0.3, 1.0, '- 0 beats plan-ready - review backlog 81, Noema +18 in 5 min unverified', 15, False, '#111')
text(0.3, 0.6, '- STATS_LATEST.md stale since 15:37 - Noema CSV stops at N-270 (HQ: N-488)', 15, False, '#111')
text(0.3, 0.2, '- 2 ghost jobs running - 3 jobs over 5-min cap (13, 13, 12 min)', 15, False, '#111')

plt.savefig('/home/hatch/workspace/your_files/sz-ctx-dash-20261211-1747.png', dpi=110, bbox_inches='tight', facecolor='white')
print('saved')
