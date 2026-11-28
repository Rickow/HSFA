#!/usr/bin/env python3
"""compare_arbres.py A B -- compares two folders (two constructions, a construction and its frozen copy): symbolic links
followed, text files also compared after CRLF -> LF (copies made on Windows). Output: identical, identical except CRLF,
different (names), only in A / only in B ; exit code 0 if nothing differs (CRLF-only differences admitted), else 1.
  compare_arbres.py A B [--ignore NAME ...]     e.g. --ignore env.sh --ignore PROVENANCE.txt (files expected to differ)
(outillage 2, 17/11/2026: from work/v0112_soir/outils/cmp_arbres.py)
"""
import argparse
import os
import sys


def liste(r, ignore):
    return {os.path.relpath(os.path.join(d, f), r) for d, _, fs in os.walk(r, followlinks=True) for f in fs
            if f not in ignore}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('A')
    ap.add_argument('B')
    ap.add_argument('--ignore', action='append', default=[], help='file name set aside (repeatable)')
    a = ap.parse_args()
    la, lb = liste(a.A, a.ignore), liste(a.B, a.ignore)
    ident = crlf = 0
    diff = []
    for n in sorted(la & lb):
        x = open(os.path.join(a.A, n), 'rb').read()
        y = open(os.path.join(a.B, n), 'rb').read()
        if x == y:
            ident += 1
        elif x.replace(b'\r\n', b'\n') == y.replace(b'\r\n', b'\n'):
            crlf += 1
        else:
            diff.append(n)
    print('common %d: identical %d, identical except CRLF %d, different %d%s' % (
        len(la & lb), ident, crlf, len(diff), (' (set aside: %s)' % ', '.join(a.ignore)) if a.ignore else ''))
    for n in diff:
        print('  DIFFERENT', n)
    for n in sorted(la - lb):
        print('  only in A', n)
    for n in sorted(lb - la):
        print('  only in B', n)
    return 1 if diff or la != lb else 0


if __name__ == '__main__':
    sys.exit(main())
