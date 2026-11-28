#!/usr/bin/env python3
"""13_formes.py BUILD_A BUILD_B [--max N] -- static: instruction forms (length, mnemonic) of two graft builds whose code moved,
keyed by origin (Upper copy, family copy, stub, Hyper); lists the keys whose form changes. Proof 3 of
docs/methodes/ajouter-un-decor-importe.md."""
# Detail (from work/decors_e2/essais/13_formes.py, 21/11/2026 ; French):
# (decors_e2, 21/11, statique) Formes des instructions de deux constructions de la greffe dont le code est DÉCALÉ et dont
# les copies d'Upper ont BOUGÉ (copies de famille insérées en zone 2) : chaque ligne de b9/carte_image.txt reçoit une clé
# stable : copie d'Upper -> (« U », va d'Upper) par greffe.json « blocs » ; copie de famille -> (« F », famille, va d'Upper)
# par greffe.json decors_fam.copies_famille ; sinon (« H », va). Longueur = adresse image suivante - la sienne (la forme se
# lit sur la longueur, consigne du 21/11) ; mnémonique = 1er mot. Liste les clés dont la longueur ou le mnémonique change,
# les tables en ligne dont le nombre d'entrées change, et les lignes d'un seul côté.
#   13_formes.py CONSTR_A CONSTR_B [--max N]   (A = candidat, B = référence)
import sys, os, json, bisect, re, collections
def charge(c):
    g = json.load(open(os.path.join(c, 'greffe.json'), encoding='utf-8'))
    B = sorted((int(n, 16), int(a, 16), int(b, 16)) for a, b, n in g['blocs'])
    F = sorted((int(n, 16), int(a, 16), int(b, 16), f) for f, a, b, n in g.get('decors_fam', {}).get('copies_famille', []))
    BN = [x[0] for x in B]; FN = [x[0] for x in F]
    S = sorted((int(a, 16) - 0x1F0000, n) for n, a in g.get('synth', {}).items()); SN = [x[0] for x in S]   # talons (exec -> fichier)
    def cle(v):
        k = bisect.bisect_right(FN, v) - 1
        if k >= 0 and F[k][0] <= v < F[k][0] + F[k][2] - F[k][1]: return ('F', F[k][3], F[k][1] + v - F[k][0])
        k = bisect.bisect_right(BN, v) - 1
        if k >= 0 and B[k][0] <= v < B[k][0] + B[k][2] - B[k][1]: return ('U', B[k][1] + v - B[k][0])
        k = bisect.bisect_right(SN, v) - 1                # talons (après les copies : jamais une copie d'Upper)
        if k >= 0 and v >= S[k][0] and v < S[k][0] + 0x4000 and (k + 1 == len(S) or v < S[k + 1][0]): return ('S', S[k][1], v - S[k][0])
        return ('H', v)
    L = []
    for l in open(os.path.join(c, 'b9', 'carte_image.txt'), encoding='utf-8', errors='replace'):
        p = l.rstrip('\n').split(None, 2)
        if len(p) < 3: continue
        try: L.append((int(p[0], 16), int(p[1], 16), p[2]))
        except ValueError: continue
    L.sort(); out = {}
    for (i, v, t), (i2, _, _) in zip(L, L[1:] + [(L[-1][0], 0, '')]):
        if i2 == i: continue
        out[cle(v)] = (i2 - i, t)
    return out
a = [x for x in sys.argv[1:] if not x.startswith('--')]; mx = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 80
A, B = charge(a[0]), charge(a[1]); com = sorted(set(A) & set(B), key=str)
mn = lambda t: re.sub(r'\s.*', '', t)
tb = lambda t: (re.search(r'\[table de (\d+) entrees\]', t) or [None, None])[1]
dif = [k for k in com if A[k][0] != B[k][0] or mn(A[k][1]) != mn(B[k][1])]
seulA = collections.Counter(k[0] if k[0] != 'F' else 'F%d' % k[1] for k in set(A) - set(B)); seulB = collections.Counter(k[0] for k in set(B) - set(A))
print("clés communes : %d ; seulement A : %s ; seulement B : %s ; forme ou longueur différente : %d" % (len(com), dict(seulA), dict(seulB), len(dif)))
for k in dif[:mx]:
    print("  %-22s %3d o -> %3d o | A %s | B %s" % (' '.join('%x' % x if isinstance(x, int) else str(x) for x in k), B[k][0], A[k][0], A[k][1][:64], B[k][1][:64]))
