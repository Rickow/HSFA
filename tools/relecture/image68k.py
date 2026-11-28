#!/usr/bin/env python3
"""image68k.py: shared reader of the 68000 program image of a graft build (the 8 program ROMs of b9/roms_ro9/sfa3ud,
16-bit words swapped back) and capstone disassembler (capstone >= 5, M68000 mode; the project venv has it).
Used by dis_image.py, cycles_talon.py, fin_talons.py. Read only."""
import os
import sys

ROMS = ('sz3ud.03c', 'sz3ud.04c', 'sz3.05c', 'sz3.06c', 'sz3.07c', 'sz3.08c', 'sz3.09c', 'sz3.10b')


def resout(c):
    """build path, or a frozen build name under $HSFA_WORKSPACE/work/greffe_arcade/constructions (with or without _fige)"""
    if os.path.isdir(c):
        return c
    w = os.environ.get('HSFA_WORKSPACE')
    if not w:
        sys.exit('build not found: %s (a name needs HSFA_WORKSPACE, or give the build path)' % c)
    for n in (c, c + '_fige'):
        p = os.path.join(w, 'work', 'greffe_arcade', 'constructions', n)
        if os.path.isdir(p):
            return p
    sys.exit('build not found: %s' % c)


def image(c):
    """68000 program image (bytes, big endian) of build c"""
    d = os.path.join(resout(c), 'b9', 'roms_ro9', 'sfa3ud')
    sw = b''.join(open(os.path.join(d, n), 'rb').read() for n in ROMS)
    out = bytearray(len(sw))
    out[0::2], out[1::2] = sw[1::2], sw[0::2]
    return bytes(out)


def memoire(c):
    """program image at 0 plus the external blocks b9/ext_<hex address>.bin served by the core / the bench at their
    address -> sorted list of (base, bytes)"""
    import glob
    import re
    M = [(0, image(c))]
    for f in glob.glob(os.path.join(resout(c), 'b9', 'ext_*.bin')):
        m = re.match(r'ext_([0-9a-fA-F]+)\.bin$', os.path.basename(f))
        if m:
            M.append((int(m.group(1), 16), open(f, 'rb').read()))
    return sorted(M)


def lit(M, a, n):
    """n bytes at address a from memoire() (b'' outside every block)"""
    for b, d in M:
        if b <= a < b + len(d):
            return d[a - b:a - b + n]
    return b''


def desassembleur():
    try:
        import capstone
    except ImportError:
        sys.exit('capstone missing: run with the project venv (e.g. ~/hsfa/venv/bin/python)')
    md = capstone.Cs(capstone.CS_ARCH_M68K, capstone.CS_MODE_BIG_ENDIAN | capstone.CS_MODE_M68K_000)
    md.skipdata = True
    return md


def instr(md, img, a):
    """one instruction at address a"""
    return next(md.disasm(img[a:a + 10], a))
