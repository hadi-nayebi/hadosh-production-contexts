"""Aggregate needs-row state from its LISTED members only (counter fix 2026-12-20 05:16).

Bug: status_update.py counted u08-tag-words from every registry row starting 'u08-tag-', so u08-tag-river
(dropped from ASSET_NEEDS-U8 members 25 -> 24 at 05:06, no panel in the v38 final PDF serves it) still
counted as a fail. Rule: an aggregate row's state comes only from the ids in its needs-table `members` list;
registry rows outside that list are ignored; a listed member with no registry row means the row is not built.
"""


def member_ids(row):
    return [m['id'] if isinstance(m, dict) else str(m) for m in (row.get('members') or [])]


def aggregate_state(row, reg):
    """(built, review) for an aggregate needs row; reg = {registry id: status}. (None, None) when not built."""
    ids = member_ids(row)
    if not ids or any(i not in reg for i in ids):
        return (None, None)
    sts = [reg[i] for i in ids]
    if all(v in ('review-pass', 'landed') for v in sts):
        return ('built', 'review-pass')
    return ('built', 'review-fail' if any(v == 'review-fail' for v in sts) else 'built')


def selftest():
    row = {'id': 'u08-tag-words', 'members': [{'id': 'u08-tag-english'}, {'id': 'u08-tag-age'}]}
    reg = {'u08-tag-english': 'review-pass', 'u08-tag-age': 'landed', 'u08-tag-river': 'review-fail'}
    cases = [
        ('dropped member u08-tag-river (review-fail, not listed) is ignored -> review-pass',
         aggregate_state(row, reg) == ('built', 'review-pass')),
        ('listed member failing -> review-fail',
         aggregate_state(row, dict(reg, **{'u08-tag-age': 'review-fail'})) == ('built', 'review-fail')),
        ('listed member missing from registry -> not built',
         aggregate_state(row, {'u08-tag-english': 'review-pass'}) == (None, None)),
        ('no members list -> not built (never invent a pass)', aggregate_state({'id': 'x'}, reg) == (None, None)),
    ]
    ok = True
    for n, c in cases:
        print(('PASS ' if c else 'FAIL ') + n); ok &= c
    print('SELFTEST', 'OK' if ok else 'FAILED')
    return ok


if __name__ == '__main__':
    import sys
    sys.exit(0 if selftest() else 1)
