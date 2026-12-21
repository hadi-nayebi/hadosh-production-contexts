#!/usr/bin/env python3
"""add_asset: register ONE new local asset in its owning unit file (or the root for a film-level asset).

  python3 edit_ops/add_asset.py --tree <scenes_dir> --id <new id> --file <file> --owner <unit id|film>
                                --reason "<why no existing asset can serve>" [--dest <rel path>] [--kind 2D|3D|video|audio]
                                [--dry-run]

Hadi 2026-12-20 21:18/21:20: a new asset needs a written reason that no existing asset can serve. The reason is
stored on the entry ("why_new"). The file is copied into the tree (default dest assets/<owner>/<file name>).
Refusals (exit 2): no/short --reason; id already registered anywhere; the same bytes already registered under another
id (reuse it); owner unit has no unit file; dest exists with other bytes. Audio assets are refused (they need
dur_s/speech_s from the audio tooling, and a voice is placed by the audio route).
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _content_helpers as H

MIN_REASON_WORDS = 6   # source: a reason must name what is needed and why existing assets fail; fewer words cannot


def main(argv=None):
    ap = H.common_args(argparse.ArgumentParser(description=__doc__.split('\n')[0]))
    ap.add_argument('--id', required=True); ap.add_argument('--file', required=True)
    ap.add_argument('--owner', required=True, help='unit id from the root units[] (e.g. U04) or "film"')
    ap.add_argument('--reason'); ap.add_argument('--dest'); ap.add_argument('--kind')
    a = ap.parse_args(argv)
    if not a.reason or len(a.reason.split()) < MIN_REASON_WORDS:
        raise H.Refuse(f'--reason is required (>= {MIN_REASON_WORDS} words): say why no existing asset can serve '
                       '(Hadi 2026-12-20: a new asset needs a written reason)')
    T = H.Tree(a.tree, H.load_cfg(a.config))
    src = os.path.abspath(os.path.expanduser(a.file))
    if not os.path.isfile(src):
        raise H.Refuse(f'file {src} does not exist')
    if src.lower().endswith(('.wav', '.mp3', '.m4a', '.ogg', '.flac')) or a.kind == 'audio':
        raise H.Refuse('audio assets are placed by the audio route (dur_s/speech_s), not add_asset')
    allas = T.all_assets()
    if a.id in allas:
        raise H.Refuse(f'asset id {a.id} is already registered (in {T.asset_owner(a.id)})')
    sha = H.sha256_file(src)
    dup = [k for k, v in allas.items() if isinstance(v, dict) and v.get('sha256') == sha]
    if dup:
        raise H.Refuse(f'these bytes are already registered as {dup}: reuse that asset (Hadi: reuse assets, no clutter)')
    if a.owner == 'film':
        owner = T.root
    else:
        uf = T.unit_files()
        if a.owner not in uf:
            raise H.Refuse(f'unit {a.owner} has no unit file (known: {sorted(uf)})')
        owner = uf[a.owner]
    d = T.doc(owner)
    if not isinstance(d.get('assets'), dict):
        raise H.Refuse(f'{owner} has no "assets" object')
    dest = a.dest or os.path.join('assets', a.owner.lower(), os.path.basename(src))
    if os.path.isabs(dest) or dest.startswith('..'):
        raise H.Refuse(f'--dest must be relative to the scenes dir: {dest}')
    dp = T.p(dest)
    if os.path.exists(dp) and H.sha256_file(dp) != sha:
        raise H.Refuse(f'dest {dest} exists with other bytes; choose another --dest')
    entry = {'src': dest, 'sha256': sha, 'why_new': a.reason}
    if a.kind:
        entry['kind'] = a.kind
    d['assets'][a.id] = entry
    if not os.path.exists(dp):
        T.copies.append((src, dp))
    T.commit({owner: [('insert', ['assets'], a.id, entry)]}, dry=a.dry_run)
    print(f'{"DRY " if a.dry_run else ""}add_asset {a.id} -> {owner} ({a.owner}) src {dest} sha {sha[:12]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
