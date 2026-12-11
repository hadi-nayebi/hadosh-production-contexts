p = '/home/hatch/workspace/section-zero/polish/pipeline/jobs/p047-wt/system/compiler/v2/live.js'
s = open(p).read()
old = """      m.classList.toggle('tap', !!onTap); m.onclick = onTap ? (e => { e.stopPropagation(); onTap(); }) : null; };"""
new = """      m.classList.toggle('tap', !!onTap); m.onclick = onTap ? (e => { e.stopPropagation(); onTap(); }) : null;
      // sit just under the version header so it is never hidden behind it
      let top = 12; for (const b of [$('ml-badge'), o.badge]) if (b && b.getBoundingClientRect) { const r = b.getBoundingClientRect(); if (r.height && r.top < innerHeight / 3) top = Math.max(top, r.bottom + 8); }
      m.style.top = Math.round(top) + 'px'; };"""
assert old in s
s = s.replace(old, new)
open(p, 'w').write(s)
print('patched3')
