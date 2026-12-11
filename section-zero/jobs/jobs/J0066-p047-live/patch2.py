p = '/home/hatch/workspace/section-zero/polish/pipeline/jobs/p047-wt/system/compiler/v2/live.js'
s = open(p).read()
old = """    const loadUrl = o.spec ? URL.createObjectURL(new Blob([JSON.stringify(spec0)], { type: 'application/json' })) : o.sceneUrl;"""
new = """    // A failed picture was swapped for a transparent pixel in spec0; without o.spec the player would re-fetch the scene
    // and decode the broken file again (which stops the film), so then the prepared scene is handed over as well,
    // with every asset path made absolute first.
    if (!o.spec && failed) for (const a of Object.values(spec0.assets || {})) if (a && a.src) a.src = new URL(a.src, sceneBase).href;
    const loadUrl = (o.spec || failed) ? URL.createObjectURL(new Blob([JSON.stringify(spec0)], { type: 'application/json' })) : o.sceneUrl;"""
assert old in s
s = s.replace(old, new)
open(p, 'w').write(s)
print('patched')
