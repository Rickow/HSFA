#!/usr/bin/env python3
"""relecture : compare deux cartes d'image par cle canonique (bloc d'Upper + va, talon + decalage, natif Hyper),
texte neutralise ET longueur de chaque instruction. Lecture seule.  cmp_cartes.py A B"""
import sys, os, re, json, bisect, collections
RX = [(re.compile(r"\[table de \d+ entrees\]"), "[table]"), (re.compile(r"T_[0-9a-f]{5,8}"), "T_"),
      (re.compile(r"\[PS2 [0-9a-f]+\]"), ""), (re.compile(r"\[RETAG24[^\]]*\]"), "[RETAG24]"), (re.compile(r"\$?[0-9a-f]{5,8}\b"), "#")]
def neutre(t):
    for rx, r in RX: t = rx.sub(r, t)
    return t.strip()
def charge(c):
    g = json.load(open(os.path.join(c, "greffe.json"), encoding="utf-8"))
    B = sorted((int(x, 16), int(a, 16), int(b, 16)) for a, b, x in g["blocs"])   # (place, a, b)
    S = sorted((int(v, 16) - 0x1F0000, n) for n, v in g["synth"].items())
    F = sorted((int(x, 16), int(a, 16), int(b, 16), f) for f, a, b, x in g.get("decors_fam", {}).get("copies_famille", []))
    def cle(va):
        for x, a, b, f in F:
            if x <= va < x + b - a: return ("F%d" % f, a + va - x)
        i = bisect.bisect_right([x for x, _, _ in B], va) - 1
        if i >= 0:
            x, a, b = B[i]
            if x <= va < x + b - a: return ("U", a + va - x)
        i = bisect.bisect_right([x for x, _ in S], va) - 1
        if i >= 0 and va - S[i][0] < 0x4000 and va >= 0xE10000: return ("S:" + S[i][1], va - S[i][0])
        return ("H", va)
    L = []
    for l in open(os.path.join(c, "b9", "carte_image.txt"), encoding="utf-8", errors="replace"):
        p = l.rstrip("\n").split(None, 2)
        if len(p) < 3: continue
        try: o = int(p[0], 16); va = int(p[1], 16)
        except ValueError: continue
        L.append((o, va, p[2]))
    D = collections.OrderedDict()
    for i, (o, va, t) in enumerate(L):
        n = L[i + 1][0] - o if i + 1 < len(L) else 0
        D.setdefault(cle(va), []).append((neutre(t), n, o, t))
    return D
A, B = charge(sys.argv[1]), charge(sys.argv[2])
seul_a = [k for k in A if k not in B]; seul_b = [k for k in B if k not in A]
print("cles : %d / %d ; d'un seul cote : %d / %d" % (len(A), len(B), len(seul_a), len(seul_b)))
cnt = collections.Counter()
for k in A:
    if k not in B: continue
    a, b = A[k], B[k]
    if [(x[0], x[1]) for x in a] == [(x[0], x[1]) for x in b]: continue
    if [x[0] for x in a] == [x[0] for x in b]: cnt["LONGUEUR"] += 1; g = "LONGUEUR"
    else: cnt["TEXTE"] += 1; g = "TEXTE"
    print("%s %s %x\n  A %s\n  B %s" % (g, k[0], k[1], " | ".join("%06x %s (%d)" % (x[2], x[3][:90], x[1]) for x in a), " | ".join("%06x %s (%d)" % (x[2], x[3][:90], x[1]) for x in b)))
print(dict(cnt))
def resume(ks, D, nom):
    c = collections.Counter(k[0] for k in ks); print(nom, dict(c))
    for k in ks:
        if k[0] in ("U", "H"): print("   %s %x : %s" % (k[0], k[1], " | ".join(x[3][:80] for x in D[k])))
resume(seul_a, A, "seul A"); resume(seul_b, B, "seul B")
