#!/usr/bin/env python3
"""swap_asset: point one existing asset id at a new file (generic, any unit of any video).

  python3 edit_ops/swap_asset.py --tree <scenes_dir> --asset <id> --file <new file> [--dest <rel path under scenes>]
                                 [--note <text>] [--shared] [--dry-run]

What it changes: the asset entry's src + sha256 (and note if given) in the ONE file that registers it, and copies the
new file into the tree (default dest: the old src's folder, the new file's name; an existing different file there
is refused, the old file is never overwritten). Nothing else: every node/object that names the id follows by itself.
Refusals (exit 2):
  - the id is not registered, or registered twice (one owner)
  - the id is consumed outside its owning file (another unit, the root, a chunk) unless --shared; consumers listed
  - the entry is audio (dur_s/speech_s): a voice swap re-times beats, it is not an asset swap
  - same sha256 as now (no-op), or the new file already registered under another id (reuse that id instead)
  - the id is an object's current asset with baked_into copies (they would go stale: re-render first)
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _content_helpers as H


def main(argv=None):
    ap = H.common_args(argparse.ArgumentParser(description=__doc__.split('\n')[0]))
    ap.add_argument('--asset', required=True); ap.add_argument('--file', required=True)
    ap.add_argument('--dest'); ap.add_argument('--note'); ap.add_argument('--shared', action='store_true')
    a = ap.parse_args(argv)
    T = H.Tree(a.tree, H.load_cfg(a.config))
    aid, src = a.asset, os.path.abspath(os.path.expanduser(a.file))
    if not os.path.isfile(src):
        raise H.Refuse(f'new file {src} does not exist')
    owner = T.asset_owner(aid)
    entry = T.doc(owner)['assets'][aid]
    if 'dur_s' in entry or 'speech_s' in entry:
        raise H.Refuse(f'asset {aid} is audio (dur_s/speech_s): use the voice/audio route, not swap_asset')
    new_sha = H.sha256_file(src)
    if new_sha == entry.get('sha256'):
        raise H.Refuse(f'asset {aid}: new file has the same sha256 as the current one (no change)')
    dup = [k for k, v in T.all_assets().items() if isinstance(v, dict) and v.get('sha256') == new_sha]
    if dup:
        raise H.Refuse(f'the new file is already registered as {dup}: reuse that asset id instead of a swap')
    cons = T.consumers(aid)
    outside = [(f, p) for f, p in cons if f != owner]
    print(f'asset {aid}: owner {owner} ({T.unit_of_file(owner) or "fragment"}); {len(cons)} consumer(s):')
    for f, p in cons:
        print(f'  {"OUTSIDE " if f != owner else "        "}{f} :: {"/".join(map(str, p))}'
              + (f'  [{T.unit_of_file(f) or "fragment/film"}]' if f != owner else ''))
    if outside and not a.shared:
        raise H.Refuse(f'asset {aid} is used outside its owning file {owner} by {len(outside)} reference(s) in '
                       f'{sorted({f for f, _ in outside})}: the swap changes those too. Re-run with --shared to accept, '
                       f'or add a new asset (add_asset.py) for the owning unit only.')
    for oid, o in T.all_objects().items():
        if o.get('asset') == aid and o.get('baked_into'):
            raise H.Refuse(f'asset {aid} is the current asset of object {oid}, baked into '
                           f'{[b.get("node") for b in o["baked_into"]]}: those copies would go stale (object_continuity O3)')
    old_src = entry.get('src', '')
    dest = a.dest or os.path.join(os.path.dirname(old_src) or 'assets', os.path.basename(src))
    if os.path.isabs(dest) or dest.startswith('..'):
        raise H.Refuse(f'--dest must be a path relative to the scenes dir: {dest}')
    if dest == old_src:
        raise H.Refuse(f'dest {dest} is the current file: give the new file a new name (the old file stays for history)')
    dp = T.p(dest)
    if os.path.exists(dp) and H.sha256_file(dp) != new_sha:
        raise H.Refuse(f'dest {dest} exists with different bytes; choose another --dest')
    entry['src'], entry['sha256'] = dest, new_sha
    ops = [('patch', ['assets', aid, 'src'], dest), ('patch', ['assets', aid, 'sha256'], new_sha)]
    if a.note:
        if 'note' in entry:
            ops.append(('patch', ['assets', aid, 'note'], a.note))
        else:
            ops.append(('insert', ['assets', aid], 'note', a.note))
        entry['note'] = a.note
    if not os.path.exists(dp):
        T.copies.append((src, dp))
    T.commit({owner: ops}, dry=a.dry_run)
    print(f'{"DRY " if a.dry_run else ""}swap_asset {aid}: {old_src} -> {dest} sha {new_sha[:12]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
