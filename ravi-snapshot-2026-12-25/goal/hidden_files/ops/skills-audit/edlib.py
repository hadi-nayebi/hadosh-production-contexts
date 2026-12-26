"""Exact-line edit helpers for SKILLS-RIGHT-WAY-AUDIT. Every edit asserts it hits exactly one line."""
import os
SK = os.path.expanduser('~/workspace/custom-skills')

def path(s):
    return os.path.join(SK, s, 'SKILL.md')

def load(s):
    return open(path(s), encoding='utf-8').read().split('\n')

def save(s, lines):
    open(path(s), 'w', encoding='utf-8').write('\n'.join(lines))

def find(lines, prefix):
    hits = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    assert len(hits) == 1, (prefix[:80], hits)
    return hits[0]

def rl(lines, prefix, new):
    """Replace the one line starting with prefix by new (str or list); None deletes it (and a doubled blank)."""
    i = find(lines, prefix)
    if new is None:
        del lines[i]
        if 0 < i < len(lines) and lines[i - 1].strip() == '' and lines[i].strip() == '':
            del lines[i]
    elif isinstance(new, list):
        lines[i:i + 1] = new
    else:
        lines[i] = new
    return lines

def ins_after(lines, prefix, block):
    i = find(lines, prefix)
    lines[i + 1:i + 1] = block
    return lines

def ins_before(lines, prefix, block):
    i = find(lines, prefix)
    lines[i:i] = block
    return lines

def tidy_tail(lines):
    """Remove blank lines directly before the final appended lesson and keep one trailing newline."""
    while lines and lines[-1] == '':
        lines.pop()
    last = lines.pop()
    while lines and lines[-1] == '':
        lines.pop()
    lines += [last, '']
    return lines
