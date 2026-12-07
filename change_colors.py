#!/usr/bin/env python3
"""Change Nano color scheme from B&W to color"""

__all__ = ['main']

import pathlib as _pathlib
import re as _re
import signal as _signal
import sys as _sys

_comment_color = 'green'
_keyword_color = 'yellow'
_warning_color = 'cyan'

_swaps = {
    'italic,lightblack': 'italic,' + _comment_color,
    'bold,lightwhite': 'bold,light' + _keyword_color,
    'black,white': 'black,' + _warning_color,
    ',white': ',' + _warning_color,
}

_all_pattern = 'i?color (' + '|'.join(n for n in _swaps) + ') '

def _cerr(msg: str) -> None:
    print(msg, file = _sys.stderr, flush = True)

def main(args: list[str] | None = None) -> int:
    if args is None:
        args = _sys.argv[1:]
    if args:
        _cerr('ValueError: Script does not take arguments.')
        return 1
    dir = _pathlib.Path(__file__).parent
    for path in dir.glob('*.nanorc'):
        try:
            with path.open() as in_file:
                lines = in_file.read().splitlines()
        except Exception as e:
            _cerr('%s: Failed to read from file: %s'%(type(e).__name__, e))
            return 1
        if not lines:
            _cerr('Warning: File "%s" is empty.'%(path))
            continue
        num_lines = len(lines)
        for i in range(num_lines):
            m = _re.match(_all_pattern, lines[i])
            if not m:
                continue
            color = m.group(1)
            color = _swaps[color]
            head = lines[i][0:m.start(1)]
            tail = lines[i][m.end(1):]
            lines[i] = head + color + tail
        try:
            with path.open('w') as out_file:
                out_file.write('\n'.join(lines))
                out_file.write('\n')
        except Exception as e:
            _cerr('%s: Failed to write to file: %s'%(type(e).__name__, e))
            return 1
    return 0

if __name__ == '__main__':
    if hasattr(_signal, 'SIGPIPE'):
        _signal.signal(_signal.SIGPIPE, _signal.SIG_DFL)
    raise SystemExit(main())
