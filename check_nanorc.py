#!/usr/bin/env python3
"""Check NanoRC files for consistency"""

__all__ = ['main']

import re as _re
import signal as _signal
import sys as _sys

_first_line = 'syntax "(default|([A-Za-z_0-9-]+)" ".+)"'
_second_line = 'header ".+"'
_third_line = 'comment ".*"'
_char_line = 'color black,white "[^ -~]"'
_body_line = 'i?color (normal|(bold,)?(italic,)?(light)?(white|black))?(,(norm'\
    'al|white|black))? (".*"|start=".*" end=".*")'
_comment_line = 'i?color italic,lightblack (start=".*" end=)?".*"'
_last_line = 'color ,white "\\s+$"'
_valid_name = '[a-z][a-z0-9]*'

def _cout(msg: str) -> None:
    print(msg, flush = True)

def _cerr(msg: str) -> None:
    print(msg, file = _sys.stderr, flush = True)

def main(args: list[str] | None = None) -> int:
    if args is None:
        args = _sys.argv[1:]
    if not args:
        return 0
    if args[0] in ['-v', '--verbose']:
        verbose = True
        paths = args[1:]
        _cout('Checking %i NanoRC files'%(len(paths)))
    else:
        verbose = False
        paths = args
    failed = False
    for path in paths:
        if verbose:
            _cout('Checking "%s"'%(path))
        with open(path) as in_file:
            lines = in_file.read().splitlines()
            num_lines = len(lines)
            if num_lines < 3:
                failed = True
                _cerr('%s:%i: File is too short.'%(path, num_lines))
                continue
            m = _re.fullmatch(_first_line, lines[0])
            if m and len(m.groups()) == 2:
                if m.group(2) is not None:
                    name = m.group(2)
                    if not _re.match(_valid_name, name):
                        failed = True
                        _cerr('%s:%i: Invalid syntax name.'%(path, 1))
                        continue
                    if path != name + '.nanorc':
                        failed = True
                        _cerr('%s:%i: Filename and syntax name do not match.'%(
                            path, 1))
                        continue
                elif path != 'default.nanorc':
                    failed = True
                    _cerr('%s:%i: File for syntax "default" should be named "de'
                        'fault.nanorc".'%(path, 1))
                    continue
            else:
                failed = True
                _cerr('%s:%i: Pattern mismatch.'%(path, 1))
                continue
            header_len = 1
            if _re.fullmatch(_third_line, lines[1]):
                header_len = 2
            elif _re.fullmatch(_second_line, lines[1]):
                header_len = 3
            else:
                header_len = 1
            if header_len < 2:
                failed = True
                _cerr('%s:%i: Missing required header lines.'%(path,
                    header_len))
                continue
            if not _re.fullmatch(_third_line, lines[header_len - 1]):
                failed = True
                _cerr('%s:%i: Pattern mismatch.'%(path, header_len))
                continue
            if header_len == 3 and not _re.fullmatch(_second_line, lines[1]):
                failed = True
                _cerr('%s:%i: Pattern mismatch.'%(path, 2))
                continue
            if _char_line not in lines:
                failed = True
                _cerr('%s:%i: Missing non-ASCII character highlighting rule.'%(
                    path, num_lines))
                continue
            char_rule = lines.index(_char_line)
            for i in range(header_len, num_lines - 1):
                if not lines[i] or lines[i][0] == '#':
                    continue
                if not _re.fullmatch(_body_line, lines[i]):
                    failed = True
                    _cerr('%s:%i: Pattern mismatch.'%(path, i + 1))
                    break
                if _re.fullmatch(_comment_line, lines[i]) and i < char_rule:
                    failed = True
                    _cerr('%s:%i: Non-ASCII character highlighting rule comes a'
                        'fter first comment highlighting rule.'%(path, i + 1))
                    break
            if failed:
                continue
            if lines[-1] != _last_line:
                failed = True
                _cerr('%s:%i: Pattern mismatch.'%(path, num_lines))
    return int(failed)

if __name__ == '__main__':
    if hasattr(_signal, 'SIGPIPE'):
        _signal.signal(_signal.SIGPIPE, _signal.SIG_DFL)
    raise SystemExit(main())
