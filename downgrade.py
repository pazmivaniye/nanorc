#!/usr/bin/env python3
"""Downgrade NanoRC syntax to support older versions"""

__all__ = ['main']

import pathlib as _pathlib
import re as _re
import signal as _signal
import sys as _sys

_default_line = 'color white,black ".*"'
_gs_pattern = '(un)?set guidestripe'
_light_pattern = '(i?color) (bold,)?(italic,)?light'
_color_pattern = '(i?color) (bold,)?(italic,)?'
_normal_pattern = '(i?color) normal,normal '
_char_pattern = 'i?color \\S+ "\\[\\^ -~\\]"$'

def _get_contents(path: _pathlib.Path) -> list[str]:
    try:
        with path.open() as in_file:
            lines = in_file.read().splitlines()
    except Exception as e:
        raise type(e)('Failed to read from file: %s'%(e))
    if not lines:
        raise ValueError('File "%s" is empty.'%(path))
    return lines

def _dump_contents(path: _pathlib.Path, lines: list[str]) -> None:
    try:
        with path.open('w') as out_file:
            for line in lines:
                out_file.write(line)
                out_file.write('\n')
    except Exception as e:
        raise type(e)('Failed to write to file: %s'%(e))

def _downgrade_main_file(path: _pathlib.Path) -> None:
    lines = _get_contents(path)
    num_lines = len(lines)
    for i in range(num_lines):
        if _re.match(_gs_pattern, lines[i]):
            lines[i] = '#' + lines[i]
    _dump_contents(path, lines)

def _downgrade_syntax_file(path: _pathlib.Path) -> None:
    lines = _get_contents(path)
    lines = [n for n in lines if not _re.match(_char_pattern, n)]
    if _default_line not in lines:
        lines.insert(1, _default_line)
    num_lines = len(lines)
    for i in range(num_lines):
        m = _re.match(_light_pattern, lines[i])
        if m:
            lines[i] = m.group(1) + ' bright' + lines[i][m.end():]
            continue
        m = _re.match(_normal_pattern, lines[i])
        if m:
            lines[i] = m.group(1) + ' white,black ' + lines[i][m.end():]
            continue
        m = _re.match(_color_pattern, lines[i])
        if m:
            lines[i] = m.group(1) + ' ' + lines[i][m.end():]
    _dump_contents(path, lines)

def _cerr(msg: str) -> None:
    print(msg, file = _sys.stderr, flush = True)

def main(args: list[str] | None = None) -> int:
    if args is None:
        args = _sys.argv[1:]
    if args:
        _cerr('ValueError: Script does not take arguments.')
        return 1
    dir = _pathlib.Path(__file__).parent
    path = dir / 'nanorc'
    try:
        _downgrade_main_file(path)
    except Exception as e:
        _cerr('%s: Failed to downgrade "%s": %s'%(type(e).__name__, path, e))
        return 1
    for path in dir.glob('*.nanorc'):
        try:
            _downgrade_syntax_file(path)
        except Exception as e:
            _cerr('%s: Failed to downgrade "%s": %s'%(type(e).__name__, path,
                e))
            return 1
    return 0

if __name__ == '__main__':
    if hasattr(_signal, 'SIGPIPE'):
        _signal.signal(_signal.SIGPIPE, _signal.SIG_DFL)
    raise SystemExit(main())
