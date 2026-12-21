#!/usr/bin/env python3
"""add_unit: new unit file (skeleton, same keys as the other unit files) + the root $include lines for it.
The root is edited by text-span insertion only (its bytes elsewhere are untouched; the parsed result is checked
against the expected structure). Sections included = the depth-1 fragments the other loaded unit files are included
with (e.g. unit, scenes, beats, assets, cues, signals); per-run audio and picture-node includes come later with the
beats that own them. Each include goes after the last entry of a unit numbered below the new one, so order follows
unit order. Refuses when the unit id already exists (inline in the root or in any unit file) or the file exists.

Usage: add_unit.py --tree <scenes> --id U15 --name NAME [--purpose TEXT] [--dry-run]"""
import argparse, copy, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import editlib as E


def unum(x):
    m = re.search(r'(\d+)', x or ''); return int(m.group(1)) if m else None


def elem_units(T, e):
    """unit numbers an entry of a root list/include array belongs to."""
    if isinstance(e, str) or (isinstance(e, dict) and isinstance(e.get('$include'), str)):
        ref = e if isinstance(e, str) else e['$include']
        f, _, frag = ref.partition('#')
        p = os.path.join(T.scenes, f)
        if not os.path.exists(p):
            return set()
        v = T.load(p)
        for k in [k for k in frag.split('/') if k]:
            v = v.get(k) if isinstance(v, dict) else None
        items = v if isinstance(v, list) else list(v.values()) if isinstance(v, dict) else []
        out = {unum(i.get('unit') or i.get('id')) for i in items if isinstance(i, dict) and re.fullmatch(r'U\d+', str(i.get('unit') or i.get('id') or ''))}
        if not out and p in T.unit_files():
            out = {unum(os.path.basename(f))}
        return out
    if isinstance(e, dict):
        u = e.get('unit') or e.get('id')
        return {unum(u)} if re.fullmatch(r'U\d+', str(u or '')) else set()
    return set()


MIN = ('unit', 'scenes', 'beats')   # structure_gate S1 minimum; per-run audio_runs/nodes includes come with their content


def main():
    ap = argparse.ArgumentParser()
    for k in ('--tree', '--id', '--name'):
        ap.add_argument(k, required=True)
    ap.add_argument('--purpose', default=''); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--scene'); ap.add_argument('--beat'); ap.add_argument('--hold-s', type=float, default=2.0)
    ap.add_argument('--full', action='store_true', help='also include every other depth-1 section the last unit file uses')
    a = ap.parse_args()
    T = E.Tree(a.tree); n = unum(a.id); path = T.unit_path(a.id); rel = T.unit_rel(a.id)
    root = T.root()
    if os.path.exists(path):
        raise E.Refuse(f'{rel} already exists')
    if any((x.get('id') == a.id) for x in root.get('units', []) if isinstance(x, dict)):
        raise E.Refuse(f'unit {a.id} is defined inline in the root (adopting an inline unit = a migration row, not add_unit)')
    if any(T.unit_of_file(p) == a.id for p in T.unit_files()):
        raise E.Refuse(f'unit {a.id} already has a unit file')
    loaded = T.loaded_unit_files()
    if not loaded:
        raise E.Refuse('no loaded unit file to copy the form from')
    tmpl = T.load(loaded[-1]); trel = os.path.relpath(loaded[-1], T.scenes)
    secs = []                                   # depth-1 fragments the template file is included with
    def walk(v, p):
        if isinstance(v, dict):
            inc = v.get('$include')
            for s in ([inc] if isinstance(inc, str) else inc or []):
                f, _, fr = s.partition('#')
                if f == trel and fr.count('/') == 1 and (fr[1:], p) not in secs and (a.full or fr[1:] in MIN):
                    secs.append((fr[1:], p))
            for k, x in v.items():
                walk(x, p + [k])
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, p)
    walk(root, [])
    sk = {'_readme': f'Unit file for {a.id} (created by edit_ops/add_unit.py). Same keys as every unit file.'}
    for k, v in tmpl.items():
        if k == '_readme':
            continue
        sk[k] = [] if isinstance(v, list) else {}
    sk['unit'] = [{'id': a.id, 'name': a.name, 'purpose': a.purpose, 'beats': []}] if isinstance(tmpl.get('unit'), list) \
        else {'id': a.id, 'name': a.name, 'purpose': a.purpose, 'beats': []}
    if a.scene and a.beat:                   # optional first scene + silent first beat (picture added by its own rows)
        for x in (sk['unit'] if isinstance(sk['unit'], list) else [sk['unit']]):
            x['beats'] = [a.beat, a.beat]
        sk['scenes'] = [{'id': a.scene, 'unit': a.id, 'beats': [a.beat, a.beat]}]
        sk['beats'] = [{'id': a.beat, 'unit': a.id, 'scene_id': a.scene, 'timing': {'hold_s': a.hold_s}}]
        if E.consumers(T, a.beat, False) or E.consumers(T, a.scene, False):
            raise E.Refuse(f'{a.beat} or {a.scene} already used')
    text = T.root_text(); exp = copy.deepcopy(root); notes = []
    for sec, p in secs:
        ref = f'{rel}#/{sec}'
        cont = root
        for k in p:
            cont = cont[k]
        if isinstance(cont, list):            # list of entries: {"$include": ...} or inline objects
            idx = [i for i, e in enumerate(cont) if any(x is not None and x < n for x in elem_units(T, e))]
            tpl = next(i for i, e in enumerate(cont) if isinstance(e, dict) and isinstance(e.get('$include'), str) and e['$include'].startswith(trel))
            s0, e0 = E.value_span(text, p + [tpl]); new = text[s0:e0].replace(trel + '#', rel + '#')
            at = idx[-1] if idx else len(cont) - 1
            text = E.insert_after_element(text, p, at, new); E_cont = exp
            for k in p:
                E_cont = E_cont[k]
            E_cont.insert(at + 1, {'$include': ref})
        else:                                 # dict section with an "$include": [..] array
            arr = cont['$include'] if isinstance(cont['$include'], list) else None
            if arr is None:
                raise E.Refuse(f'root {"/".join(p)}.$include is a single string; cannot add a sibling without restyling')
            idx = [i for i, e in enumerate(arr) if any(x is not None and x < n for x in elem_units(T, e))]
            at = idx[-1] if idx else len(arr) - 1
            text = E.insert_after_element(text, p + ['$include'], at, json.dumps(ref, ensure_ascii=False))
            E_cont = exp
            for k in p:
                E_cont = E_cont[k]
            E_cont['$include'].insert(at + 1, ref)
        notes.append(f'root include {ref} at /{"/".join(p)}')
    if json.loads(text) != exp:
        raise E.Refuse('root text insertion did not produce the expected structure; nothing written')
    txn = E.Txn([path, T.root_path])
    style = {'indent': 1, 'ensure_ascii': False, 'nl': True}
    try:
        style = E.read(loaded[-1])[1]
    except SystemExit:
        pass
    E.write(path, sk, style)
    open(T.root_path, 'w', encoding='utf-8').write(text)
    notes.append(f'{len(secs)} root include line(s) added for {a.id}')
    return E.finish(T, txn, notes, a.dry_run)


if __name__ == '__main__':
    E.main_wrap(main)
