"""Turn a playback position into a local Blender editing address."""
from pathlib import Path
import argparse, csv, decimal

def lookup(position):
    parts = position.strip().split(':')
    if len(parts) > 3:
        raise ValueError('Expected seconds, MM:SS.sss or HH:MM:SS.sss')
    total = decimal.Decimal(0)
    for i, part in enumerate(parts):
        number = decimal.Decimal(part)
        if not number.is_finite() or number < 0 or (i and number >= 60):
            raise ValueError('Invalid time')
        total = total * 60 + number
    return 1 + int(total * 30)

def address(frame):
    with Path(__file__).with_name('Edit-index.csv').open(encoding='utf-8-sig') as src:
        for cue in csv.DictReader(src):
            first, last = int(cue['Master first']), int(cue['Master last'])
            if first <= frame <= last:
                return cue, int(cue['Local first']) + frame - first
    raise ValueError('Choose a frame between 1 and 10125, or a time before 05:37.500')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    query = parser.add_mutually_exclusive_group(required=True)
    query.add_argument('--at', help='Time from the start, e.g. 02:40.000')
    query.add_argument('--frame', type=int, help='One-based frame in the opening')
    opts = parser.parse_args()
    try:
        f = opts.frame if opts.frame is not None else lookup(opts.at)
        c, local = address(f)
    except (ValueError, decimal.InvalidOperation) as e:
        parser.error(str(e))
    print('Master frame', f, ' /  Unit', c['Unit'], ' /  Local frame', local, ' / ', c['Cue'])
    print('Picture  ', c['Picture'])
    print('With mix ', c['Master'])
    print('Cue spans local frames', c['Local first'], 'through', c['Local last'])
    print(c['Words'])
    if c['Unit'] == '1':
        print('Unit 1 is a separate study. The original V3 remains locked.')
