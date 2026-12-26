"""Locate a picture cue, a phrase, or a local frame in Direction, Cut 10.

Run from the package folder with Python 3. Examples:
  python3 Guide/locate.py --at 06:51.433
  python3 Guide/locate.py --frame 10126
  python3 Guide/locate.py --cue B021
  python3 Guide/locate.py --find "what makes a boat a boat"
"""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
import re

def read_rows(filename):
    with Path(__file__).with_name(filename).open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))

def frame_at(value):
    parts = value.strip().split(':')
    if not 1 <= len(parts) <= 3:
        raise ValueError('Use seconds, MM:SS.sss or HH:MM:SS.sss')
    seconds = Decimal(0)
    for i, part in enumerate(parts):
        if not re.fullmatch(r'\d+(?:\.\d+)?', part) or (i < len(parts)-1 and '.' in part):
            raise ValueError('Use seconds, MM:SS.sss or HH:MM:SS.sss')
        n = Decimal(part)
        if i > 0 and n >= 60:
            raise ValueError('Seconds and minutes after a colon must be below 60')
        seconds = seconds * 60 + n
    # Timestamps in the index are rounded to milliseconds. Snap back to the
    # frame boundary only when the difference is within half a millisecond.
    frame = seconds * 30
    if abs(frame - round(frame)) <= Decimal('0.015'):
        frame = round(frame)
    return 1 + int(frame)

def normalize(txt):
    return re.findall(r"\w+(?:'\w+)*", txt.casefold().replace("’", "'"))

def describe(row, frame, phrase=False):
    a = int(row['Master first'])
    local = int(row['Local first']) + frame - a
    print(f"Unit {row['Unit']} · {row['Cue']} · {row['Picture']}")
    print(f"Master frame {frame} · Local frame {local}" + (" · estimated word onset" if phrase else ""))
    print(f"Picture {row['Start']}–{row['End']} · Local frames {row['Local first']}–{row['Local last']}")
    if row['Audio']:
        print(f"Voice {row['Audio']} · Local frames {row['Voice local first']}–{row['Voice local last']}")
    print(row['Words'])
    print()

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    opts = parser.add_mutually_exclusive_group(required=True)
    opts.add_argument('--at', help='Elapsed time in the full film')
    opts.add_argument('--frame', type=int, help='One-based master frame')
    opts.add_argument('--cue', help='Cue label, e.g. B053.1')
    opts.add_argument('--find', help='Word or phrase in the narration')
    args = parser.parse_args()
    rows = read_rows('Cues.csv')
    if args.find is not None:
        words = read_rows('Words.csv')
        query = normalize(args.find)
        tokens = [(token, w) for w in words for token in normalize(w['Word'])]
        keys = [token for token,w in tokens]
        matches = [w for i, (_, w) in enumerate(tokens) if query and keys[i:i+len(query)]==query]
        if not matches:
            parser.error('No matching phrase')
        by_cue = {(r['Unit'],r['Cue']):r for r in rows}
        for w in matches:
            print(w['Start'])
            describe(by_cue[w['Unit'],w['Cue']], int(w['Master frame']), True)
    elif args.cue is not None:
        matches = [r for r in rows if r['Cue']==args.cue.strip().upper()]
        if not matches:
            parser.error('Unknown cue label')
        for r in matches:
            describe(r, int(r['Master first']))
    else:
        try:
            f = frame_at(args.at) if args.at is not None else args.frame
        except (ValueError, InvalidOperation) as exc:
            parser.error(str(exc))
        for r in rows:
            if int(r['Master first']) <= f <= int(r['Master last']):
                describe(r, f)
                return
        parser.error(f"Choose a frame from 1 through {rows[-1]['Master last']}, or a time before {rows[-1]['End']}")

if __name__ == '__main__':
    main()
