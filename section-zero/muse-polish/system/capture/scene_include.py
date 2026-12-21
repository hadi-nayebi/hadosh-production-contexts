"""Generic scene includes for Python tools (same rules as MuseScene.resolveIncludes in compiler/v2/player.js).

A muse-scene/2 film may be split into a small ROOT file plus FRAGMENT files:
  in an ARRAY:  {"$include": "file.json#/json/pointer"}  -> replaced in place by the elements of that array
  in an OBJECT: "$include": "file.json#/ptr" | [...]       -> keys of the target object(s) merged in after the
                object's own keys; a key defined twice is an error (one owner per entry)
File paths are relative to the ROOT scene file (in fragments too; asset srcs likewise). RFC 6901 pointers.

  load(path)          -> the joined scene (dict)
  fragment_files(path) -> every file the scene pulls in (root first), for allow-lists / cache keys
"""
import copy, json, pathlib

# Tools may remove the capture directory from sys.path before resolve().
# The structure gate's non-composition fixtures ship only the two legacy modules.
compose = None
if pathlib.Path(__file__).with_name('compose_units.py').is_file():
    if __package__:
        from .compose_units import compose
    else:
        from compose_units import compose

INC = '$include'


def _is_inc(v):
    return isinstance(v, dict) and INC in v


def _refs(v, out):
    if isinstance(v, list):
        for e in v: _refs(e, out)
    elif isinstance(v, dict):
        if INC in v:
            r = v[INC]
            out.extend(r if isinstance(r, list) else [r])
        for k, x in v.items():
            if k != INC: _refs(x, out)
    return out


def resolve(spec, root_path):
    root_path = pathlib.Path(root_path).resolve()
    files = {}

    def file_of(ref):
        return (root_path.parent / str(ref).split('#')[0]).resolve()

    def at(ref):
        ref = str(ref)
        ptr = ref.split('#', 1)[1] if '#' in ref else ''
        v = files[file_of(ref)]
        for p in ptr.split('/')[1:]:
            k = p.replace('~1', '/').replace('~0', '~')
            if isinstance(v, list) and k.isdigit(): k = int(k)
            if not isinstance(v, (dict, list)) or (isinstance(v, dict) and k not in v):
                raise ValueError(f'include {ref}: no "{k}"')
            v = v[k]
        return copy.deepcopy(v)

    def expand(v):
        if isinstance(v, list):
            out = []
            for e in v:
                if _is_inc(e):
                    g = at(e[INC])
                    if not isinstance(g, list): raise ValueError(f'include {e[INC]} inside an array must point at an array')
                    out.extend(g)
                else:
                    out.append(expand(e))
            return out
        if isinstance(v, dict):
            out = {k: expand(x) for k, x in v.items() if k != INC}
            if INC in v:
                for r in (v[INC] if isinstance(v[INC], list) else [v[INC]]):
                    g = at(r)
                    if not isinstance(g, dict): raise ValueError(f'include {r} inside an object must point at an object')
                    for k, x in g.items():
                        if k in out: raise ValueError(f'include {r}: "{k}" is defined twice')
                        out[k] = x
            return out
        return v

    for rnd in range(18):
        refs = _refs(spec, [])
        if not refs:
            if isinstance(spec, dict) and spec.get('composition') is not None:
                if compose is None:
                    raise ImportError('composition requires capture/compose_units.py')
                return compose(spec)
            return spec
        for f in {file_of(r) for r in refs}:
            if f not in files: files[f] = json.loads(f.read_text())
        spec = expand(spec)
    raise ValueError('includes nested too deep (a loop?)')


def load(path):
    path = pathlib.Path(path)
    spec = resolve(json.loads(path.read_text()), path)
    if spec.get('sequence'):            # beat compartments: derive every film time (scene_sequence.py)
        if __package__:
            from . import scene_sequence
        else:
            import scene_sequence
        spec = scene_sequence.resolve(spec)
    return spec


def fragment_files(path):
    """Root file plus every fragment file reachable from it."""
    path = pathlib.Path(path).resolve()
    seen, todo = [path], [path]
    while todo:
        f = todo.pop()
        for r in _refs(json.loads(f.read_text()), []):
            g = (path.parent / str(r).split('#')[0]).resolve()
            if g not in seen: seen.append(g); todo.append(g)
    return seen
