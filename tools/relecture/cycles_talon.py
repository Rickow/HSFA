#!/usr/bin/env python3
"""cycles_talon.py BUILD NAME:ADR:DECISIONS ... : 68000 cycles of a talon / routine, path by path, computed on the WORDS
PRODUCED by the build (capstone disassembly of its program ROMs): start address (hex) + decisions of the conditional
branches in order (T = taken, N = not taken), calls followed (JSR / BSR), end at the RTS of level 0; DETAIL=1 prints
each instruction. Times: MC68000 User's Manual tables (§8, byte / word); only the forms met so far are known (refusal
otherwise: add the form with its table entry). From work/menus_hyper/plaques/outils/cycles_talon.py (22/11, found a wrong
branch index). The cycles of CONV_A0 itself are evaluated inside the build by portraits_v2_intro._cycles_conv
(tools/greffe-arcade/construction/ro9a41/greffe/etape3/portraits_v2_intro.py). Rule: a talon on a common path must be
cycle-equal to the original path (17/11: 56 cycles shifted 10 endings out of 85)."""
import sys, os, re
import image68k as I
C = sys.argv[1]
img = bytearray(I.image(C))
md = I.desassembleur()
def ins(a): return next(md.disasm(bytes(img[a:a + 10]), a))
def ea(o, long=False):
    o = o.strip()
    if re.fullmatch(r'[ad]\d', o): t = 0
    elif o.startswith('#'): t = 4
    elif re.fullmatch(r'\(a\d\)\+?', o): t = 4
    elif re.fullmatch(r'-\(a\d\)', o): t = 6
    elif re.fullmatch(r'\$[0-9a-f]+\(a\d\)', o): t = 8
    elif re.fullmatch(r'\(a\d, d\d\.w\)', o) or re.fullmatch(r'\$[0-9a-f]+\(a\d, d\d\.w\)', o): t = 10
    elif re.fullmatch(r'\$[0-9a-f]+\.l', o): t = 12
    else: raise ValueError('ea ' + o)
    return t + (4 if long and t else 0)
def dst(o):
    o = o.strip()
    if re.fullmatch(r'[ad]\d', o): return 0
    if re.fullmatch(r'\$[0-9a-f]+\(a\d\)', o): return 8
    raise ValueError('dst ' + o)
def ops(s):
    p, d, cur = [], 0, ''
    for ch in s:
        if ch == ',' and d == 0: p.append(cur); cur = ''; continue
        d += ch == '('; d -= ch == ')'; cur += ch
    return p + [cur]
def temps(i, pris):
    m, o = i.mnemonic, ops(i.op_str)
    if m in ('jsr', 'bsr.w', 'bsr.b'): return 20 if m == 'jsr' else 18
    if m == 'jmp': return 12
    if m == 'rts': return 16
    if m in ('bra.b', 'bra.w'): return 10
    if re.fullmatch(r'b(eq|ne|cc|cs|ge|lt|pl|mi|gt|le|hi|ls)\.(b|w)', m): return 10 if pris else (8 if m.endswith('.b') else 12)
    if m == 'moveq': return 4
    if m in ('move.b', 'move.w'): return 4 + ea(o[0]) + dst(o[1])
    if m in ('move.l', 'movea.l') and all(re.fullmatch(r'\s*[ad]\d', x) for x in o): return 4
    if m in ('cmp.b', 'cmp.w'): return 4 + ea(o[0])
    if m in ('cmpi.b', 'cmpi.w'): return 8 + (0 if re.fullmatch(r'\s*d\d', o[1]) else ea(o[1]))
    if m in ('addq.b', 'subq.b', 'clr.b'): return 4 if re.fullmatch(r'\s*d\d', o[-1]) else 8 + ea(o[-1])
    if m in ('andi.b', 'eori.b'): return 8 if re.fullmatch(r'\s*d\d', o[1]) else 12 + ea(o[1])
    if m in ('add.w',): return 4 + ea(o[0])
    if m == 'adda.w': return 8 + ea(o[0])
    if m == 'tst.b': return 4 + ea(o[0])
    if m == 'lea.l': return {'$': 12, '(': 12}[o[0].strip()[0]] if o[0].strip().endswith('.l') or 'd' in o[0] else 8
    if m == 'lsl.w' and o[0].strip().startswith('#'): return 6 + 2 * int(o[0].strip()[2:], 16)
    raise ValueError('temps %s %s' % (m, i.op_str))
def chemin(a, dec):
    dec = list(dec); pile = []; tot = 0; lignes = []
    while True:
        i = ins(a); m = i.mnemonic
        cond = re.fullmatch(r'b(eq|ne|cc|cs|ge|lt|pl|mi|gt|le|hi|ls)\.(b|w)', m)
        pris = dec.pop(0) == 'T' if cond else None
        t = temps(i, pris); tot += t
        lignes.append('%06x %-8s %-28s %3d%s' % (a, m, i.op_str, t, '' if pris is None else (' pris' if pris else ' non pris')))
        cible = int(i.op_str.strip().lstrip('$').split('.')[0], 16) if m in ('jsr', 'jmp', 'bsr.w', 'bsr.b', 'bra.b', 'bra.w') or cond else None
        if m in ('jsr', 'bsr.w', 'bsr.b'): pile.append(a + i.size); a = cible
        elif m in ('jmp', 'bra.b', 'bra.w') or (cond and pris): a = cible
        elif m == 'rts':
            if not pile: break
            a = pile.pop()
        else: a += i.size
    assert not dec, 'décisions en trop'
    return tot, lignes
if __name__ == '__main__':
    for spec in sys.argv[2:]:
        nom, a, dec = spec.split(':'); tot, L = chemin(int(a, 16), dec)
        print('== %s : %d cycles' % (nom, tot))
        if os.environ.get('DETAIL'): print('\n'.join(L))
