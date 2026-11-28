#!/usr/bin/env python3
"""union_lots.py BASE K NOM1=A1[:BASE1] NOM2=A2[:BASE2] ... (consolide, 22/11 ; généralise portraits_v2/intro/outils/union.py
à N lots, chacun avec sa base) : pour l'image programme 68K (8 ROM) et chaque fichier binaire commun (b9/ext_*.bin,
banques_hx/*.bin, decors_gfx/*.bin, zone_*.bin, greffe_donnees.bin, ro9a_module.bin), les octets changés de BASE -> K
sont-ils exactement l'union des octets changés BASEi -> Ai ? Recouvrements entre lots signalés (même valeur = partagé,
ex. SPRITE_VERSION dans deux lots ; valeur différente = CONFLIT). Fichier absent d'une base = base vide.
Sortie : une ligne par fichier, puis les plages hors union (128 premières). Code 0 si tout est l'union sans conflit."""
import sys, os, glob
R = ('sz3ud.03c', 'sz3ud.04c', 'sz3.05c', 'sz3.06c', 'sz3.07c', 'sz3.08c', 'sz3.09c', 'sz3.10b')
def lit(c, f):
    if f == '@prog':
        d = os.path.join(c, 'b9', 'roms_ro9', 'sfa3ud'); return b''.join(open(os.path.join(d, x), 'rb').read() for x in R)
    p = os.path.join(c, f); return open(p, 'rb').read() if os.path.exists(p) else b''
def diff(x, y):
    if x == y: return {}
    n = max(len(x), len(y)); return {i: (y[i] if i < len(y) else None) for i in range(n)
                                     if (x[i] if i < len(x) else None) != (y[i] if i < len(y) else None)}
def plages(s):
    s = sorted(s); out = []
    for i in s:
        if out and i == out[-1][1] + 1: out[-1][1] = i
        else: out.append([i, i])
    return out
base, K = sys.argv[1], sys.argv[2]
lots = []
for a in sys.argv[3:]:
    n, p = a.split('=', 1); b = base
    if ':' in p: p, b = p.split(':', 1)
    lots.append((n, p, b))
pat = ('b9/ext_*.bin', 'banques_hx/*.bin', 'decors_gfx/*.bin', 'zone_*.bin', 'greffe_donnees.bin', 'ro9a_module.bin')
fich = {'@prog'}
for c in [base, K] + [p for _, p, _ in lots]:
    for g in pat: fich |= {os.path.relpath(x, c) for x in glob.glob(os.path.join(c, g))}
tout_ok = True
for f in sorted(fich):
    B = lit(base, f); Dk = diff(B, lit(K, f)); D = {}
    for n, p, b in lots: D[n] = diff(lit(b, f), lit(p, f))
    att, conf, part = {}, set(), set()
    for n in D:
        for i, v in D[n].items():
            if i in att:
                part.add(i)
                if att[i] != v: conf.add(i)
            att[i] = v
    if not Dk and not att: continue
    hors = set(Dk) ^ set(att); vald = {i for i in Dk if i in att and Dk[i] != att[i]}
    ok = not hors and not vald and not conf; tout_ok &= ok
    print('%-28s K %7d o | %s | partagés %d, conflits %d, hors union %d, valeurs autres %d : %s' % (
        f, len(Dk), ', '.join('%s %d' % (n, len(D[n])) for n in D), len(part), len(conf), len(hors), len(vald),
        'UNION' if ok else 'ÉCART'))
    for nom, s in (('partagés', part - conf), ('conflits', conf), ('hors union', hors), ('valeurs autres', vald)):
        if s and (nom != 'partagés' or not ok or os.environ.get('UNION_DETAIL')):
            pl = plages(s)
            print('   %s : %d plages : %s' % (nom, len(pl), ' '.join('%x-%x' % (a, b) for a, b in pl[:128])))
            if nom == 'partagés':
                print('     lots : %s' % ' '.join('%x:%s' % (a, '+'.join(n for n in D if a in D[n])) for a, _ in pl[:64]))
print('BILAN :', 'UNION EXACTE' if tout_ok else 'ÉCARTS (voir ci-dessus)')
sys.exit(0 if tout_ok else 1)
