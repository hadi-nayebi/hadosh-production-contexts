#!/usr/bin/env python3
"""Run a pinned compare and record every file it opens (KIT-BUILD-NO-CI-GATE-4).

Usage (film_gate / pin_compare call it; nobody else needs to):
    python3 -I -X pycache_prefix=<fresh dir> draft/trace_open.py TRACE.json SCRIPT ARGS...

Why: a compare's verdict comes from its script AND every data file it reads (Unit 2: intended-differences.json,
layout, fades, look, render). REV-KIT-BUILD-NO-CI-GATE-3 flipped PASS->FAIL by editing one flight span with script and
pin unchanged. A hand list of inputs can miss one; this records what the compare ACTUALLY opened, via a Python audit
hook (PEP 578: io.open / os.open / io.open_code all raise the 'open' event; os.listdir/os.scandir/glob raise their own;
subprocess/os.system/exec/spawn are recorded because a child's reads would be untraced). film_gate refuses a PASS when
the compare read any project file not in the pin, read a non-system file outside the project, or started a process. Folder listings are recorded, not judged (names only). Bytecode reads under the -X pycache_prefix
folder fixed at start are dropped. The trace is written even on a crash; a missing trace (os._exit, kill) is a FAIL.

Trace JSON: {"script": abs, "cwd": abs, "reads": [abs paths opened for reading], "writes": [...], "listings": [...],
             "processes": [...], "exit": code}
"""
import json
import os
import runpy
import sys

_state = {'busy': False, 'reads': [], 'writes': [], 'listings': [], 'processes': []}
_PROC_EVENTS = ('subprocess.Popen', 'os.system', 'os.exec', 'os.posix_spawn', 'os.spawn', 'os.fork', 'os.forkpty',
                'pty.spawn', 'os.startfile')


def _abs(p):
    if isinstance(p, bytes):
        p = os.fsdecode(p)
    if not isinstance(p, (str, os.PathLike)):
        return None
    return os.path.abspath(os.fspath(p))


def _hook(event, args):
    if _state['busy']:
        return
    if event == 'open':
        path, mode, flags = (list(args) + [None, None, None])[:3]
        p = _abs(path)
        if p is None:          # an int fd: already opened by a recorded open
            return
        if isinstance(mode, str):
            rd = 'r' in mode or '+' in mode
            wr = any(c in mode for c in 'wax+')
        else:
            acc = (flags or 0) & os.O_ACCMODE
            rd = acc in (os.O_RDONLY, os.O_RDWR)
            wr = acc in (os.O_WRONLY, os.O_RDWR)
        if rd:
            _state['reads'].append(p)
        if wr:
            _state['writes'].append(p)
    elif event in ('os.listdir', 'os.scandir', 'glob.glob', 'glob.glob/2'):
        p = args[0] if args else '.'
        p = _abs(p if p is not None else '.')
        _state['listings'].append(p if p is not None else repr(args[0]))
    elif event.startswith(_PROC_EVENTS):
        _state['processes'].append('%s %r' % (event, args[:2]))


def main():
    if len(sys.argv) < 3:
        print('usage: trace_open.py TRACE.json SCRIPT ARGS...', file=sys.stderr)
        return 2
    trace, script = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    sys.argv = [script] + sys.argv[3:]
    sys.path.insert(0, os.path.dirname(script))   # as `python3 SCRIPT` would (-I leaves it out)
    code = 0
    pyc = os.path.abspath(sys.pycache_prefix) + os.sep if sys.pycache_prefix else None   # fixed before the script runs
    sys.addaudithook(_hook)
    try:
        runpy.run_path(script, run_name='__main__')
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    except BaseException as e:  # noqa: BLE001 - a crash is a FAIL, still traced
        import traceback
        traceback.print_exc()
        code = 1
    finally:
        _state['busy'] = True
        keep = lambda ps: sorted({p for p in ps if not (pyc and p.startswith(pyc))})
        rec = {'script': script, 'cwd': os.getcwd(), 'pycache_prefix': pyc, 'reads': keep(_state['reads']),
               'writes': keep(_state['writes']), 'listings': sorted(set(_state['listings'])),
               'processes': _state['processes'], 'exit': code}
        tmp = trace + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(rec, f, indent=1)
        os.replace(tmp, trace)
    return code


if __name__ == '__main__':
    sys.exit(main())
