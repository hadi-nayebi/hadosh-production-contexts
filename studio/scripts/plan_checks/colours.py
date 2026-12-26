"""Revision 4: contrast of the grammar colours (WCAG 2.2 relative luminance).
Board notes problem 9 (cream on the honey base) and the director's K11 note (the
attention arcs on the white board). Run: python3 colours.py"""
def lum(hexs):
    c = [int(hexs[i:i+2], 16)/255 for i in (1, 3, 5)]
    c = [x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la+0.05)/(lb+0.05)
PAIRS = [('cream text', '#F3E6C8', 'honey #E8A94A (revision 3.1 base)', '#E8A94A'),
         ('cream text', '#F3E6C8', 'deck underside, deep honey #8A5A14 (revision 4 cap)', '#8A5A14'),
         ('honey bead', '#E8A94A', 'deck underside #8A5A14', '#8A5A14'),
         ('ink glyph #3A2E26', '#3A2E26', 'honey capsule core', '#E8A94A'),
         ('ink glyph #3A2E26', '#3A2E26', 'capsule centre #FFF4E0', '#FFF4E0'),
         ('"cup" #8A5A14', '#8A5A14', 'board #F2F0EA', '#F2F0EA'),
         ('arcs #E8A94A (revision 3.1)', '#E8A94A', 'board #F2F0EA', '#F2F0EA'),
         ('arcs #B9772A (revision 4)', '#B9772A', 'board #F2F0EA', '#F2F0EA'),
         ('marker ink #3A2E26', '#3A2E26', 'board #F2F0EA', '#F2F0EA')]
if __name__ == '__main__':
    for a, ca, b, cb in PAIRS:
        print(f'{a:28s} on {b:52s} {ratio(ca, cb):5.2f}:1')
    print(f'deep honey #8A5A14 relative luminance {lum("#8A5A14"):.3f} (the underside cap behind cream text: 0.15)')
