"""Step-5 hash-existence + chain check for the B040 photograph apply
(U4-PHOTO-C2-REDO, REV-U4-PHOTO-C2 must-fixes 1 and 3).

kit/photo_apply.py check_record judges manifest/image hashes only if the
files exist, so a record passes with the exposure files deleted (named
hole; kit fix owner U4-PHOTO-APPLY-CHECK-FIX, between units). This script
is the mandatory procedural closure: every file must EXIST and hash to
the value the apply record / manifest bound at production time, and the
whole chain is judged in one recorded command, never prose:

  pristine pre-apply blend sha == manifest blend_sha256
                               == record blend_sha256_before
                               == extraction record blend_sha256
  manifest file sha == record exposure_manifest_sha256
  exposure image sha == record image_sha256 == manifest images[kind] sha
  old-packed.png sha == extraction record sha; extraction old_image.name
  == record old_image.name and != exposure image name
  applied blend sha == record blend_sha256_after; spec sha == record
  retime (optional, mandatory for a retimed draft/final): retime report
  src_sha256 == record blend_sha256_after, dst_sha256 == retimed blend
  sha, report src/dst name the given blends, and the basis still frame
  maps through kit/retime_scene.py's own order_from_pauses (via
  draft/film_gate.retime_order, never a copy) to the printed retimed
  frame; a dropped basis frame refuses by name.

Wrong-type JSON (non-object manifest / old-packed record / retime
report, JSON null included) and a missing old_image name on either
side FAIL by name; no check group is silently skipped
(REV-U4-PHOTO-C2-REDO, -REDO2: load_json's missing/unreadable
sentinel is distinct from a loaded JSON null, so null reaches the
same unconditional isinstance-dict FAIL as every other non-object).

Note: photo_apply check on the RETIMED blend is expected to FAIL
(blend_sha256_after is the pre-retime blend) -- do not run it there;
this chain check is the retimed judgement.

Usage (from PROJ), draft after apply + retime:
  python3 work/u4-photo-c2/hash_check.py --spec unit4-build/spec/photo.json \
      --kind draft --blend unit4-build/Picture-04-GEN-whole.blend \
      --pristine-blend unit4-build/Picture-04-GEN-whole-preapply.blend \
      --retimed-blend unit4-build/Picture-04-GEN-whole-retimed.blend \
      --retime-report unit4-build/Picture-04-GEN-whole-retimed.retime.json \
      --still-frame-basis 750
Exit 0 PASS (prints retimed_still_frame when asked), 1 FAIL by name.
"""
import argparse
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.join(ROOT, 'draft'))
import photo_apply as pa  # noqa: E402

problems = []


def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name, detail)
    if not cond:
        problems.append(name)
    return cond


# Distinct from every JSON value (null included): a missing/unreadable
# file already FAILed by name in load_json, while a loaded null is a
# wrong-type value that must reach the caller's isinstance-dict FAIL.
MISSING = object()


def load_json(path, what):
    if not os.path.isfile(path):
        check(what + '_exists', False, 'missing: %s' % path)
        return MISSING
    try:
        with open(path) as f:
            return json.load(f)
    except (ValueError, OSError) as e:
        check(what + '_readable', False, '%s (%s)' % (path, e))
        return MISSING


def hash_of(path, what):
    if not os.path.isfile(path):
        check(what + '_exists', False, 'missing: %s' % path)
        return None
    return pa.sha256_file(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--spec', required=True)
    ap.add_argument('--kind', required=True)
    ap.add_argument('--blend', required=True, help='applied blend (pre-retime)')
    ap.add_argument('--record', help='default <blend>.photo-apply.json')
    ap.add_argument('--pristine-blend')
    ap.add_argument('--retimed-blend')
    ap.add_argument('--retime-report')
    ap.add_argument('--still-frame-basis', type=int)
    ap.add_argument('--root', default=ROOT,
                    help='project root spec paths are relative to (plants)')
    a = ap.parse_args()
    root = os.path.abspath(a.root)

    def rp(p):
        return p if os.path.isabs(p) else os.path.join(root, p)

    try:
        spec_path = rp(a.spec)
        spec = pa.load_spec(spec_path)
        pa.validate_kind(a.kind)
    except pa.PhotoApplyError as e:
        print('HASH-CHECK REFUSE:', e)
        return 1
    blend = rp(a.blend)
    record = load_json(rp(a.record) if a.record else blend + '.photo-apply.json',
                       'apply_record')
    if record is MISSING:
        print('HASH-CHECK FAIL apply record missing/unreadable')
        return 1
    if not isinstance(record, dict):
        print('HASH-CHECK FAIL apply record is not a JSON object: %r'
              % type(record).__name__)
        return 1

    check('record_kind', record.get('kind') == a.kind,
          '%r vs %r' % (record.get('kind'), a.kind))
    check('record_capture', record.get('capture_frame') == spec['capture_frame'],
          '%r vs spec %r' % (record.get('capture_frame'), spec['capture_frame']))
    check('spec_sha', hash_of(spec_path, 'spec') == record.get('spec_sha256'))
    check('applied_blend_sha', hash_of(blend, 'applied_blend')
          == record.get('blend_sha256_after'),
          'blend sha must equal record blend_sha256_after')

    manifest_rel = os.path.join(spec['exposure_dir'], spec['manifest'])
    image_rel = os.path.join(spec['exposure_dir'], spec['images'][a.kind])
    check('record_manifest_path', record.get('exposure_manifest') == manifest_rel,
          '%r vs %r' % (record.get('exposure_manifest'), manifest_rel))
    check('record_image_path', record.get('image') == image_rel,
          '%r vs %r' % (record.get('image'), image_rel))
    manifest_sha = hash_of(rp(manifest_rel), 'exposure_manifest')
    check('manifest_sha', manifest_sha is not None
          and manifest_sha == record.get('exposure_manifest_sha256'))
    image_sha = hash_of(rp(image_rel), 'exposure_image')
    check('image_sha', image_sha is not None
          and image_sha == record.get('image_sha256'))
    manifest = load_json(rp(manifest_rel), 'exposure_manifest')
    if manifest is not MISSING and not isinstance(manifest, dict):
        check('exposure_manifest_is_object', False,
              'manifest is not a JSON object: %r' % type(manifest).__name__)
    if isinstance(manifest, dict):
        check('manifest_capture', manifest.get('capture_frame')
              == spec['capture_frame'])
        check('manifest_blend_is_record_before',
              manifest.get('blend_sha256') == record.get('blend_sha256_before'),
              'manifest binds the pristine pre-apply blend')
        images = manifest.get('images')
        entry = images.get(a.kind) if isinstance(images, dict) else None
        if not isinstance(entry, dict):
            check('manifest_image_entry_is_object', False,
                  'manifest images[%r] is not a JSON object: %r'
                  % (a.kind, type(entry).__name__))
            entry = {}
        check('manifest_image_sha', entry.get('sha256') == image_sha
              and entry.get('sha256') == record.get('image_sha256'))
        check('manifest_image_resolution',
              entry.get('resolution') == spec['resolutions'][a.kind],
              '%r vs spec %r' % (entry.get('resolution'),
                                 spec['resolutions'][a.kind]))
    if a.pristine_blend:
        check('pristine_blend_sha',
              hash_of(rp(a.pristine_blend), 'pristine_blend')
              == record.get('blend_sha256_before'),
              'pristine copy must hash to record blend_sha256_before')

    old_png_rel = os.path.join(spec['exposure_dir'], 'old-packed.png')
    old_rec_rel = os.path.join(spec['exposure_dir'], 'old-packed.json')
    old_sha = hash_of(rp(old_png_rel), 'old_packed_image')
    old_rec = load_json(rp(old_rec_rel), 'old_packed_record')
    if old_rec is not MISSING and not isinstance(old_rec, dict):
        check('old_packed_record_is_object', False,
              'old-packed record is not a JSON object: %r'
              % type(old_rec).__name__)
    if isinstance(old_rec, dict):
        check('old_packed_sha', old_sha is not None
              and old_sha == old_rec.get('old_packed_sha256'))
        check('old_packed_blend_is_record_before',
              old_rec.get('blend_sha256') == record.get('blend_sha256_before'))
        rec_oi = record.get('old_image')
        ext_oi = old_rec.get('old_image')
        rec_old = rec_oi.get('name') if isinstance(rec_oi, dict) else None
        ext_old = ext_oi.get('name') if isinstance(ext_oi, dict) else None
        check('old_image_name_present',
              isinstance(rec_old, str) and bool(rec_old)
              and isinstance(ext_old, str) and bool(ext_old),
              'record old_image.name %r, extraction old_image.name %r'
              % (rec_old, ext_old))
        check('old_image_name_matches_record', ext_old == rec_old,
              'extraction %r vs record %r' % (ext_old, rec_old))
        check('old_image_is_not_exposure',
              ext_old not in (spec['images']['draft'], spec['images']['final']),
              '%r' % (ext_old,))

    if bool(a.retimed_blend) != bool(a.retime_report):
        check('retime_args_pair', False,
              '--retimed-blend and --retime-report come together')
    if a.retimed_blend and a.retime_report:
        report = load_json(rp(a.retime_report), 'retime_report')
        retimed_sha = hash_of(rp(a.retimed_blend), 'retimed_blend')
        if report is not MISSING and not isinstance(report, dict):
            check('retime_report_is_object', False,
                  'retime report is not a JSON object: %r'
                  % type(report).__name__)
        if isinstance(report, dict):
            check('retime_src_is_applied_blend',
                  report.get('src_sha256') == record.get('blend_sha256_after'),
                  'retime src must be the applied blend')
            check('retime_dst_sha', retimed_sha is not None
                  and report.get('dst_sha256') == retimed_sha)
            src = report.get('src')
            check('retime_src_path',
                  isinstance(src, str) and bool(src)
                  and os.path.realpath(src) == os.path.realpath(blend),
                  '%r vs %r' % (src, blend))
            dst = report.get('dst')
            check('retime_dst_path',
                  isinstance(dst, str) and bool(dst)
                  and os.path.realpath(dst)
                  == os.path.realpath(rp(a.retimed_blend)),
                  '%r vs %r' % (dst, a.retimed_blend))
            check('retime_curve_mismatches', report.get('curve_mismatches') == 0,
                  '%r' % (report.get('curve_mismatches'),))
            if a.still_frame_basis is not None:
                import film_gate as fg
                try:
                    order = fg.retime_order(report['old_frames'], report['pauses'])
                except Exception as e:  # named refusal, never a traceback pass
                    check('retime_order', False, str(e))
                    order = []
                if a.still_frame_basis in order:
                    print('retimed_still_frame', order.index(a.still_frame_basis) + 1,
                          'basis', a.still_frame_basis,
                          'pauses', report.get('pauses'),
                          'frames', report.get('old_frames'),
                          '->', report.get('new_frames'))
                else:
                    check('still_frame_not_dropped', False,
                          'basis frame %d is dropped by pauses %r'
                          % (a.still_frame_basis, report.get('pauses')))
    elif a.still_frame_basis is not None:
        check('still_frame_needs_retime', False,
              '--still-frame-basis without retime chain proves nothing')

    print('HASH-CHECK', 'FAIL ' + str(problems) if problems else
          'PASS kind=%s blend=%s' % (a.kind, a.blend))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
