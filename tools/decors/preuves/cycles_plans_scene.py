#!/usr/bin/env python3
"""cycles_plans_scene.py CANDIDATE REFERENCE -- 68000 cycles of the stubs plans_s6 / plans_s8 (Upper's CONTINUE / GAME OVER)
of two graft builds, path by path ($FE10 = 0 Hyper stage, 1 Upper stage, $80 imported) up to the JSR of the scene, and the
code after the JSR compared instruction by instruction (DECORS_CONT_MARQUE proof, docs/methodes/ajouter-un-decor-importe.md §5)."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cycles_talons import carte_talon, dossier

def cycles(t, n, pris):
    if re.match(r'B(EQ|NE|MI|PL|CS|CC)\b', t) and n == 2: return 10 if pris else 8
    if t.startswith('BRA') and n == 2: return 10
    if re.match(r'TST\.B \$[0-9a-f]+\(A5\)$', t) and n == 4: return 12
    if re.match(r'MOVE\.W #\$[0-9a-f]+,\$[0-9a-f]+\.L$', t) and n == 8: return 20
    raise SystemExit('forme inconnue : %s (%d o)' % (t, n))

def chemin(T, fe10):
    """executes the stub head with $FE10 = fe10 up to the JSR ; -> (cycles, trace, bases written)"""
    par = sorted((x['mips'], k) for k, x in enumerate(T))
    def cible(t):
        c = int(re.search(r'cible ([0-9a-f]+)', t).group(1), 16)
        return next(k for v, k in par if v >= c)
    k, z, tot, tr, bases = 0, None, 0, [], {}
    for _ in range(100):
        x = T[k]; t = x['t'].split('  [')[0]; suiv = k + 1; pris = False
        if t.startswith('JSR'): return tot, tr, bases, k
        if t.startswith('TST.B $fe10'): z = (fe10 == 0, fe10 >= 0x80)
        if t.startswith('TST.B $fe12'): z = (True, False)          # family byte $FE12 = 0 : SFA2 ($64)
        m = re.match(r'MOVE\.W #\$([0-9a-f]+),\$(80420[024])\.L$', t)
        if m: bases[m.group(2)] = m.group(1)
        if t.startswith('BEQ'): pris = z[0]
        if t.startswith('BMI'): pris = z[1]
        if t.startswith('BNE'): pris = not z[0]
        if t.startswith('BRA'): pris = True
        if pris: suiv = cible(t)
        c = cycles(re.sub(r'\s*\(cible [0-9a-f]+\)', '', t), x['n'], pris)
        tot += c; tr.append('%d %s%s' % (x['n'], re.sub(r'\s*\(cible [0-9a-f]+\)', '', t), ' (pris)' if pris and not t.startswith('BRA') else ''))
        k = suiv
    raise SystemExit('boucle')

if __name__ == '__main__':
    A, B = dossier(sys.argv[1]), dossier(sys.argv[2]); ko = 0
    for nom in ('plans_s6', 'plans_s8'):
        TA, TB = carte_talon(A, nom), carte_talon(B, nom)
        print('## %s : candidat %d instructions / %d o ; référence %d / %d o' % (nom, len(TA), sum(x['n'] for x in TA), len(TB), sum(x['n'] for x in TB)))
        for lib, f in (("décor d'Hyper ($FE10 = 0)", 0), ("décor d'Upper ($FE10 = 1)", 1), ('décor importé ($FE10 = $80)', 0x80)):
            ca, ta, ba, ja = chemin(TA, f); cb, tb, bb, jb = chemin(TB, f)
            mot = ta == tb
            print('\n### %s : candidat %d cycles, référence %d cycles : %s' % (lib, ca, cb, 'MOT POUR MOT' if mot else 'ÉCART %+d CYCLES' % (ca - cb)))
            print('    bases : candidat %s ; référence %s' % (' '.join('%s=%s' % kv for kv in sorted(ba.items())), ' '.join('%s=%s' % kv for kv in sorted(bb.items()))))
            for i in range(max(len(ta), len(tb))):
                a = ta[i] if i < len(ta) else ''; b = tb[i] if i < len(tb) else ''
                print('    %-44s | %-44s%s' % (a, b, '' if a == b else '  *'))
            if f in (0, 1) and ca - cb not in ((0,) if f == 0 else (0, 8)): ko += 1
        # code after the JSR (common part) : instruction by instruction (branch targets ignored)
        sa = [(x['n'], re.sub(r'\s*\(cible [0-9a-f]+\)', '', x['t'].split('  [')[0])) for x in TA[ja + 1:]]
        sb = [(x['n'], re.sub(r'\s*\(cible [0-9a-f]+\)', '', x['t'].split('  [')[0])) for x in TB[jb + 1:]]
        com = min(len(sa), len(sb))
        print('\n### après le JSR : %d / %d instructions ; %s' % (len(sa), len(sb), 'identiques' if sa[:com] == sb[:com] else 'DIFFÉRENTES'))
        if sa[:com] != sb[:com]: ko += 1
        for x in sa[com:]: print('    seulement candidat (hors ligne) : %d %s' % x)
    print('\nBILAN : %s' % ('décor d\'Hyper mot pour mot, décor d\'Upper +8 au plus (BMI non pris), suite identique' if ko == 0 else '%d écart(s) hors accord' % ko))
    sys.exit(1 if ko else 0)
