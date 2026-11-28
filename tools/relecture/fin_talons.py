#!/usr/bin/env python3
"""fin_talons.py BUILD ZONE[,ZONE...] [--entrees ADR,...]: checks that every talon (code entered by a JMP / JSR abs.L
from anywhere in the image or the external blocks, target inside ZONE = hex 'start-end') ENDS with an unconditional
end (RTS / RTE / RTR / JMP / BRA) before falling into the next entry, into zero padding or out of the zone (decors E2,
21/11: a terminal 'j' not translated, the talon fell into the following code). Linear walk, branches not followed.
Output: one line per entry (OK + end instruction, or ALERT); exit code 1 if a talon has no end or falls through another entry. Read only; capstone."""
import argparse
import struct
import sys
import image68k as I

FINS = ('rts', 'rte', 'rtr', 'jmp', 'bra', 'bra.b', 'bra.w', 'bra.s', 'bra.l')
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('build'); ap.add_argument('zones'); ap.add_argument('--entrees', default='')
ap.add_argument('--max', type=int, default=400, help='instructions at most per talon')
a = ap.parse_args()
Z = [tuple(int(x, 16) for x in z.split('-')) for z in a.zones.split(',')]
dans = lambda x: any(lo <= x < hi for lo, hi in Z)
M = I.memoire(a.build)
md = I.desassembleur()
E = {}                                       # entry -> sites
for b, d in M:
    for op in (b'\x4e\xf9', b'\x4e\xb9'):    # JMP abs.L / JSR abs.L
        k = d.find(op)
        while k >= 0:
            if k % 2 == 0 and k + 6 <= len(d):
                t = struct.unpack_from('>I', d, k + 2)[0] & 0xFFFFFF
                if t % 2 == 0 and dans(t):
                    E.setdefault(t, []).append(b + k)
            k = d.find(op, k + 1)
for x in a.entrees.split(','):
    if x:
        E.setdefault(int(x, 16), []).append(None)
ent = sorted(E)
nko = nal = 0
for e in ent:
    pc, n, fin, alerte = e, 0, None, None
    while n < a.max:
        if not dans(pc):
            alerte = 'SANS FIN : sort de la zone en $%06x' % pc; break
        if pc != e and pc in E:
            alerte = 'TOMBE dans l entrée $%06x (talon suivant, ou étiquette du même talon : à lire)' % pc
        w = I.lit(M, pc, 4)
        if w == b'\x00\x00\x00\x00':
            alerte = 'SANS FIN : bourrage nul en $%06x' % pc; break
        try:
            i = next(md.disasm(I.lit(M, pc, 10), pc))
        except StopIteration:
            alerte = 'SANS FIN : mot non décodable en $%06x' % pc; break
        n += 1
        if i.mnemonic in FINS:
            fin = '%06x %s %s' % (pc, i.mnemonic, i.op_str); break
        pc += i.size
    sites = ' '.join('%06x' % s for s in E[e][:4] if s is not None) or 'donnée'
    if fin and not alerte:
        print('OK      $%06x  %3d instr.  fin %s  (sites %s)' % (e, n, fin, sites))
    else:
        grave = True                         # no end, or fell through another entry
        nko += grave; nal += 1
        print('%s $%06x  %3d instr.  %s%s  (sites %s)' % ('ALERTE ', e, n, alerte or 'pas de fin en %d instructions' % a.max,
                                                          (' ; fin ' + fin) if fin else '', sites))
print('# %d entrées dans %s ; %d en alerte' % (len(ent), a.zones, nko))
sys.exit(1 if nko else 0)
