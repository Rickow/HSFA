#!/usr/bin/env python3
"""cycles_talons.py CANDIDATE REFERENCE -- 68000 cycles of every path of the match-entry stubs vs_decor (Arcade) and d4_vs
(VERSUS) of two graft builds, path by path (exit 1 if a native path differs). Proof 2 of docs/methodes/ajouter-un-decor-importe.md.
"""
# Detail (from work/prepub_decors/outils/cycles_talons.py, 24/11/2026 ; French):
# (prepub_decors, 24/11, P4 de la relecture E3) Cycles 68000 des chemins des talons d'entrée de match vs_decor (Arcade) et
# d4_vs (VERSUS) d'une construction, comparés à une référence (ro9a50 = g50 / ro9a50b_fige), chemin par chemin.
# Lit la carte traduite (b9/carte_image.txt, bornes par greffe.json synth), exécute le talon sur un petit état ($100, $174,
# $C201, D0 = valeur de la table D4) avec la table des temps du 68000 (Motorola, M68000UM tableaux 8-x) pour les seules formes
# présentes ; forme inconnue = arrêt. Sortie : par chemin, suite (longueur, instruction, cycles) et total des deux côtés.
# Usage : cycles_talons.py CANDIDAT REFERENCE  (dossier ro9a41_fige ou dossier de construction c/<nom>)
import sys, os, re, json

def carte_talon(c, nom):
    g = json.load(open(os.path.join(c, 'greffe.json'), encoding='utf-8')); S = sorted((int(v, 16) - 0x1F0000, k) for k, v in g['synth'].items())
    a = dict((k, v) for v, k in S)[nom]; z = min([v for v, _ in S if v > a] + [10 ** 9])
    L = []
    for l in open(os.path.join(c, 'b9', 'carte_image.txt'), encoding='utf-8', errors='replace'):
        p = l.rstrip('\n').split(None, 2)
        try: i, v = int(p[0], 16), int(p[1], 16)
        except (ValueError, IndexError): continue
        if a <= v < z: L.append((i, v, p[2]))
    L.sort(); out = []
    for k, (i, v, t) in enumerate(L):
        i2 = L[k + 1][0] if k + 1 < len(L) else i + 2
        if i2 != i: out.append(dict(img=i, mips=v, n=i2 - i, t=t))
    return out

# temps du 68000 (cycles) des formes de ces talons ; (d16,An) = 4 + 4 (mot d'extension + lecture) etc.
def cycles(ins, pris):
    t, n = ins['t'], ins['n']
    if t.startswith(('BCS', 'BEQ', 'BNE', 'BCC', 'BMI', 'BPL')):
        if n == 2: return 10 if pris else 8
        if n == 4: return 10 if pris else 12
    if t.startswith('BRA'): return 10
    if re.match(r'CMPI\.[BW] #\$[0-9a-f]+,\$[0-9a-f]+\(A5\)$', t) and n == 6: return 16
    if re.match(r'CMPI\.W #\$[0-9a-f]+,D0$', t) and n == 4: return 8
    if re.match(r'MOVE\.[BW] #\$[0-9a-f]+,\$[0-9a-f]+\(A5\)$', t) and n == 6: return 16
    if re.match(r'MOVE\.B \$[0-9a-f]+\(A5\),D0$', t) and n == 4: return 12
    if t == 'EXT.W D0' and n == 2: return 4
    if re.match(r'MOVE\.W D0,\$[0-9a-f]+\(A5\)$', t) and n == 4: return 12
    if re.match(r'MOVE\.W \$[0-9a-f]+\(A5\),\$[0-9a-f]+\(A5\)$', t) and n == 6: return 20
    if re.match(r'CLR\.L \$[0-9a-f]+\(A5\)$', t) and n == 4: return 24
    if t == 'RTS' and n == 2: return 16
    if t.startswith('JMP') and n == 2: return 'JMP'          # sortie (même saut des deux côtés : non compté)
    if t.startswith('MOVE.B T_fe0000(PC,D0.W),D0'): return 'T_D4[%d o]' % n   # suite composée de la lecture de table, commune
    raise SystemExit("forme inconnue : %s (%d o)" % (t, n))

def execute(T, etat, d4):
    """exécute le talon T ; etat = dict décalage -> valeur ; d4 = valeur de la table D4 (lecture du VERSUS)"""
    par_mips = sorted((x['mips'], k) for k, x in enumerate(T))
    def cible(t):
        m = re.search(r'cible ([0-9a-f]+)', t); c = int(m.group(1), 16)
        return next(k for v, k in par_mips if v >= c)
    k, D0, fl, trace, tot, sym = 0, 0, None, [], 0, []
    for _ in range(200):
        x = T[k]; t = x['t']; pris = False; suiv = k + 1
        m = re.match(r'CMPI\.([BW]) #\$([0-9a-f]+),\$([0-9a-f]+)\(A5\)$', t)
        if m:
            v = etat.get(int(m.group(3), 16), 0); im = int(m.group(2), 16)
            fl = (v < im, v == im)
        m = re.match(r'CMPI\.W #\$([0-9a-f]+),D0$', t)
        if m: im = int(m.group(1), 16); fl = (D0 < im, D0 == im)
        m = re.match(r'MOVE\.[BW] #\$([0-9a-f]+),\$([0-9a-f]+)\(A5\)$', t)
        if m: etat[int(m.group(2), 16)] = int(m.group(1), 16)
        if t.startswith('MOVE.B T_fe0000'): D0 = d4
        m = re.match(r'MOVE\.W D0,\$([0-9a-f]+)\(A5\)$', t)
        if m: etat[int(m.group(1), 16)] = D0
        m = re.match(r'MOVE\.W \$([0-9a-f]+)\(A5\),\$([0-9a-f]+)\(A5\)$', t)
        if m: etat[int(m.group(2), 16)] = etat.get(int(m.group(1), 16), 0)
        for cc, f in (('BCS', lambda: fl[0]), ('BEQ', lambda: fl[1]), ('BNE', lambda: not fl[1]), ('BRA', lambda: True)):
            if t.startswith(cc):
                pris = f()
                if pris: suiv = cible(t)
        c = cycles(x, pris)
        trace.append((x['n'], re.sub(r'\s*\(cible [0-9a-f]+\)', '', t.split('  [')[0]) + (' (pris)' if pris and not t.startswith('BRA') else ''), c))
        if isinstance(c, int): tot += c
        else: sym.append(c)
        if t == 'RTS' or t.startswith('JMP'): return tot, sym, trace, etat
        k = suiv
    raise SystemExit("boucle")

CHEMINS = {'vs_decor': [('décor d\'Upper ($100 = $00)', {0x100: 0x00}, 0), ('décor d\'Upper ($100 = $4E)', {0x100: 0x4E}, 0),
                        ('repli SFA2 ($100 = $52)', {0x100: 0x52}, 0), ('repli SFA2 ($100 = $72)', {0x100: 0x72}, 0),
                        ('repli SFA1 ($100 = $A4)', {0x100: 0xA4}, 0), ('décor activé ($100 = $64)', {0x100: 0x64}, 0)],
           'd4_vs': [('hors VERSUS ($C201 = 0)', {0xC201: 0}, 0x00), ('VERSUS, décor d\'Upper (D4 = $00)', {0xC201: 1}, 0x00),
                     ('VERSUS, décor d\'Upper (D4 = $4E)', {0xC201: 1}, 0x4E),
                     ('VERSUS, repli SFA2 (D4 = $52)', {0xC201: 1}, 0x52), ('VERSUS, repli SFA2 (D4 = $72)', {0xC201: 1}, 0x72),
                     ('VERSUS, repli SFA1 (D4 = $A4)', {0xC201: 1}, 0xA4), ('VERSUS, décor activé (D4 = $64)', {0xC201: 1}, 0x64)]}

def dossier(c):
    return c if os.path.exists(os.path.join(c, 'greffe.json')) else os.path.join(c, 'outils/greffe/constructions/ro9a41_fige')

if __name__ == '__main__':
    A, B = dossier(sys.argv[1]), dossier(sys.argv[2])
    ko = 0
    for nom, ch in CHEMINS.items():
        TA, TB = carte_talon(A, nom), carte_talon(B, nom)
        print("## %s : candidat %d instructions / %d o ; référence %d / %d o" % (nom, len(TA), sum(x['n'] for x in TA), len(TB), sum(x['n'] for x in TB)))
        for lib, et, d4 in ch:
            ca, sa, tra, ea = execute(TA, dict(et), d4); cb, sb, trb, eb = execute(TB, dict(et), d4)
            natif = '$64' not in lib
            eq = (ca == cb and sa == sb)
            res = {k: ea.get(k) for k in (0x100, 0x174, 0xFE10, 0xFE11, 0xFE12) if k in ea}
            resb = {k: eb.get(k) for k in (0x100, 0x174, 0xFE10, 0xFE11, 0xFE12) if k in eb}
            mot = [(n, t) for n, t, _ in tra] == [(n, t) for n, t, _ in trb]
            verdict = ('CYCLES ÉGAUX' + (' ET MOT POUR MOT' if mot else ' (instructions différentes)')) if eq else 'ÉCART %+d CYCLES' % (ca - cb)
            if natif and not eq: ko += 1
            print("\n### %s : candidat %d cycles, référence %d cycles (+ %s) : %s%s" % (lib, ca, cb, ' '.join(sa) or '-', verdict, '' if natif else ' (chemin NON natif)'))
            print("    état de sortie : candidat %s ; référence %s" % (' '.join('$%X=%02X' % kv for kv in res.items()), ' '.join('$%X=%02X' % kv for kv in resb.items())))
            for k in range(max(len(tra), len(trb))):
                a = tra[k] if k < len(tra) else (0, '', 0); b = trb[k] if k < len(trb) else (0, '', 0)
                print("    %-48s %4s | %-48s %4s%s" % ('%d %s' % (a[0], a[1]), a[2], '%d %s' % (b[0], b[1]), b[2], '' if a == b else '  *'))
    print("\nBILAN : %s" % ('chemins natifs à cycles égaux' if ko == 0 else '%d chemin(s) natif(s) en ÉCART' % ko))
    sys.exit(1 if ko else 0)
