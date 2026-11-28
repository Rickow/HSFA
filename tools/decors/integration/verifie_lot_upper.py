#!/usr/bin/env python3
"""verifie_lot_upper.py — contrôle STATIQUE d'un lot HSFADC01 de la greffe (convertit_decors.py --greffe) contre le format
que lit le moteur d'objets d'Upper traduit. S'ARRÊTE AU PREMIER DÉFAUT (message « DÉFAUT : ... », code 1) ; sinon un bilan,
code 0. Aucune donnée de jeu ici ; lancé par l'étape « decors » de scripts/construction/hsfa_build.py.

Usage : verifie_lot_upper.py JEU LOT.bin BASE(hexa) P100(hexa)
  BASE : adresse 68K du lot dans la zone des décors ; P100 : premier $100 de la famille (biais des tables par décor).

Contrôles (lot en ordre PS2 : mots échangés, longs = mots (bas, haut), étiquette $01 en tête) :
- en-tête : « HSFADC01 », version 2, biais = P100, pointeur de fin = base + taille, taille multiple de 16 ; répertoire :
  sections étiquetées, dans le lot, en ordre croissant ; sections ORNG, OBJU, ANIU, ANIM présentes ;
- OBJU : par décor, liste d'enregistrements de 16 o terminée par un mot négatif, entièrement dans la section ;
  classe 00 (couche, octet 68K +6, dans {0, 2} ; sous-type = entrée NON NULLE de la racine du décor) ou 05 (tuiles :
  sous-type = entrée non nulle de la table TU05) ;
- ANIU : racine de chaque décor dans ANIM, paire ; une racine s'étend jusqu'à la suivante (la dernière : jusqu'au plus
  grand sous-type demandé) ; entrée nulle = repli (jamais demandée par un objet) ; sinon 1er pas avant les racines ;
- pas (8 o) : alignés sur 4 ; octet 68K +0 = drapeaux dans {$00, $40 tenu, $80 saut} ; +1 = durée >= 1 ; mot +2 nul ;
  long +4 = cadre ; saut : long +8 = pas suivant, aligné, dans la zone des pas, suivi ; tenu : fin ;
- cadres : type $12 (vide), 0 [0, n, attr] ou 2 [2, n, n - 1] ; 1 <= n <= 256 ; long des positions à l'adresse
  réalignée sur 4 ; positions (n x 4 o) et codes (n mots / n paires) dans le lot ; chaque tuile (code + colonnes + 16 x
  lignes de l'attribut) dans la banque OBJ du lot (premier code de l'en-tête, ORNG : nombre de rangées de 16) ;
- TU05 (SFA1) : 3 longs vers la même table ; pas comme ci-dessus ; cibles = blocs [mot0, lignes - 1, colonnes - 1,
  paires] dans la section."""
import os, struct, sys

TAG = 0x01000000


class Defaut(Exception):
    pass


def defaut(msg, *a):
    raise Defaut(msg % a if a else msg)


def sections(lot, base):
    """répertoire du lot (n en +32, n x (nom 4 o, pointeur étiqueté) en +36) -> {nom: (décalage, taille)}"""
    n = struct.unpack_from("<H", lot, 32)[0]; S = []
    if not 0 < n <= 64 or 36 + 8 * n > len(lot): defaut("répertoire : %d sections", n)
    for i in range(n):
        nom = lot[36 + 8 * i:40 + 8 * i].decode("ascii", "replace"); p = struct.unpack_from("<I", lot, 40 + 8 * i)[0]
        if p & 0xFF000000 != TAG or not base <= p & 0xFFFFFF < base + len(lot): defaut("section %s : pointeur $%08X", nom, p)
        S.append(((p & 0xFFFFFF) - base, nom))
    if [o for o, _ in S] != sorted(o for o, _ in S): defaut("répertoire : sections hors d'ordre")
    fin = struct.unpack_from("<I", lot, 16)[0] - TAG - base
    return {nom: (o, (S[i + 1][0] if i + 1 < len(S) else fin) - o) for i, (o, nom) in enumerate(S)}


def verifie(lot, base, p100):
    """contrôle complet ; lève Defaut au premier défaut ; rend le bilan (dict)"""
    if len(lot) < 64 or lot[:8] != b"HSFADC01": defaut("en-tête : magie %r", lot[:8])
    ver, fam, nb = struct.unpack_from("<HHH", lot, 8)
    fin, code0 = struct.unpack_from("<II", lot, 16); biais = struct.unpack_from("<H", lot, 30)[0]
    if ver != 2: defaut("en-tête : version %d (2 attendue)", ver)
    if biais != p100: defaut("en-tête : biais $%X, P100 $%X", biais, p100)
    if len(lot) % 16 or fin != TAG | (base + len(lot)): defaut("en-tête : fin $%08X pour %d o en $%06X", fin, len(lot), base)
    if not 0 < nb <= 128: defaut("en-tête : %d décors", nb)
    S = sections(lot, base)
    for s in ("ORNG", "OBJU", "ANIU", "ANIM"):
        if s not in S: defaut("section %s absente", s)
    fin68 = base + len(lot)

    def dans(a, n=1): return base <= a and a + n <= fin68
    def b68(a):                                                # octet 68K à l'adresse a
        if not dans(a): defaut("lecture hors du lot en $%06X", a)
        return lot[(a - base) ^ 1]
    def w(a):                                                  # mot (ordre PS2 = valeur)
        if a & 1 or not dans(a, 2): defaut("mot en $%06X (impair ou hors du lot)", a)
        return struct.unpack_from("<H", lot, a - base)[0]
    def sw(a): v = w(a); return v - 0x10000 if v & 0x8000 else v
    def l(a):                                                  # long étiqueté $01 vers le lot
        if a & 3 or not dans(a, 4): defaut("long en $%06X (non aligné ou hors du lot)", a)
        v = struct.unpack_from("<I", lot, a - base)[0]
        if v >> 24 != 1 or not dans(v & 0xFFFFFF): defaut("long $%08X en $%06X : hors du lot", v, a)
        return v & 0xFFFFFF
    def zone(nom): o, t = S[nom]; return base + o, base + o + t

    nrangs = w(zone("ORNG")[0]); codes_fin = code0 + 16 * nrangs
    # premiers : une adresse de chaque genre contrôlé (contre-essais de test_lots.py)
    bilan = dict(decors=nb, pas=0, cadres=0, objets=0, blocs=0, classes=set(), couches=set(), premiers={})
    P = bilan["premiers"]

    def tuiles(code, attr, ou):
        for j in range(((attr >> 12) & 15) + 1):
            for i in range(((attr >> 8) & 15) + 1):
                c = code + i + 16 * j
                if not code0 <= c < codes_fin: defaut("%s : tuile $%04X hors de la banque OBJ $%04X-$%04X", ou, c, code0, codes_fin - 1)

    cadres_vus = set()

    def cadre(c):
        if c in cadres_vus: return
        cadres_vus.add(c); ty = w(c); bilan["cadres"] += 1
        if ty == 0x12: return
        P.setdefault("cadre", c)
        if ty == 2: P.setdefault("cadre2", c)
        if ty not in (0, 2): defaut("cadre $%06X : type %d", c, ty)
        n = w(c + 2)
        if not 1 <= n <= 256: defaut("cadre $%06X : %d sprites", c, n)
        if ty == 2 and w(c + 4) != n - 1: defaut("cadre $%06X (type 2) : mot +4 = %d au lieu de n - 1 = %d", c, w(c + 4), n - 1)
        pa = (c + 6 + 3) & ~3; pos = l(pa)
        if not dans(pos, 4 * n): defaut("cadre $%06X : positions $%06X hors du lot", c, pos)
        for k in range(n):
            if ty == 0: tuiles(w(pa + 4 + 2 * k), w(c + 4), "cadre $%06X" % c)
            else: tuiles(w(pa + 4 + 4 * k), w(pa + 6 + 4 * k), "cadre $%06X" % c)

    def bloc(c, z):
        if c in cadres_vus: return
        cadres_vus.add(c); bilan["blocs"] += 1; P.setdefault("bloc", c)
        if c & 1 or not z[0] <= c or c + 6 > z[1]: defaut("bloc $%06X hors de TU05", c)
        nl, nc = w(c + 2) + 1, w(c + 4) + 1
        if c + 6 + 4 * nl * nc > z[1]: defaut("bloc $%06X (%d x %d) hors de TU05", c, nl, nc)

    vus = set()

    def suite(p, z, cible):
        """pas depuis p dans la zone z = [début, fin) ; cible(adresse) contrôle le cadre / bloc visé"""
        a = p
        while a not in vus:
            vus.add(a); bilan["pas"] += 1; P.setdefault("pas", a)
            if a & 3: defaut("pas non aligné en $%06X", a)
            if not (z[0] <= a and a + 8 <= z[1]): defaut("pas $%06X hors de la zone des pas $%06X-$%06X", a, z[0], z[1] - 1)
            fl, du = b68(a), b68(a + 1)
            if fl not in (0, 0x40, 0x80): defaut("pas $%06X : drapeaux $%02X", a, fl)
            if du == 0: defaut("pas $%06X : durée nulle", a)
            if w(a + 2): defaut("pas $%06X : mot +2 = $%04X", a, w(a + 2))
            cible(l(a + 4))
            if fl == 0x40: return
            if fl == 0x80:
                P.setdefault("saut", a)
                if a + 12 > z[1]: defaut("pas $%06X : saut hors de la zone", a)
                t = l(a + 8)
                if t & 3 or not z[0] <= t < z[1]: defaut("pas $%06X : saut vers $%06X hors de la zone des pas", a, t)
                a = t
            else: a += 8

    # OBJU : sous-types demandés, par (classe, décor)
    zo = zone("OBJU"); dem = {}; obj0 = {}
    for j in range(nb):
        q = zo[0] + sw(zo[0] + 2 * j) - p100
        if q & 1 or not zo[0] + 2 * nb <= q < zo[1]: defaut("OBJU décor %d : liste en $%06X hors de la section", j, q)
        while True:
            if q + 16 > zo[1]: defaut("OBJU décor %d : liste non terminée dans la section", j)
            if w(q) & 0x8000: break
            cl, st = w(q) >> 8, w(q) & 0xFF; bilan["classes"].add(cl); bilan["objets"] += 1
            if cl == 0:
                P.setdefault("objet", q); obj0.setdefault(j, q)
                cou = b68(q + 6); bilan["couches"].add(cou)
                if cou not in (0, 2): defaut("OBJU décor %d, objet $%06X : couche %d", j, q, cou)
            elif cl != 5: defaut("OBJU décor %d, objet $%06X : classe $%02X", j, q, cl)
            dem.setdefault((cl, j), set()).add(st); q += 16

    # ANIU / ANIM : racines par décor, pas, cadres
    zu, za = zone("ANIU"), zone("ANIM")
    rac = [zu[0] + sw(zu[0] + 2 * j) - p100 for j in range(nb)]
    for j, r in enumerate(rac):
        if r & 1 or not za[0] <= r < za[1]: defaut("ANIU décor %d : racine $%06X hors d'ANIM", j, r)
    R = sorted(set(rac)); zpas = (za[0], R[0])
    for j, r in enumerate(rac):
        st = dem.get((0, j), set())
        suiv = [x for x in R if x > r]
        n = (suiv[0] - r) // 2 if suiv else max(st | {0}) + 1
        if st and max(st) >= n: defaut("décor %d : sous-type %d demandé, racine de %d entrées", j, max(st), n)
        E = [sw(r + 2 * k) for k in range(n)]
        for s in st:
            if E[s] == 0: defaut("décor %d : sous-type %d demandé, entrée de repli (aucune animation)", j, s)
        for k, d in enumerate(E):
            if d: P.setdefault("entree", r + 2 * k); suite(r + d, zpas, cadre)
            elif j in obj0: P.setdefault("objet_repli", (obj0[j], k))
    # TU05 (SFA1 : tuiles animées des plans, objets de classe 05)
    if any(cl == 5 for cl, _ in dem):
        if "TU05" not in S: defaut("objets de classe 05 sans section TU05")
        zt = zone("TU05"); t = {l(zt[0] + 4 * k) for k in range(3)}
        if len(t) != 1: defaut("TU05 : les 3 longs ne visent pas la même table")
        T = t.pop()
        if T & 1 or not zt[0] + 12 <= T < zt[1]: defaut("TU05 : table $%06X hors de la section", T)
        E = []; borne = zt[1]
        while T + 2 * len(E) < borne:
            d = sw(T + 2 * len(E)); E.append(d)
            if d: borne = min(borne, T + d)
        st = set().union(*(v for (cl, _), v in dem.items() if cl == 5))
        if max(st) >= len(E): defaut("TU05 : sous-type %d demandé, table de %d entrées", max(st), len(E))
        for s in st:
            if E[s] == 0: defaut("TU05 : sous-type %d demandé, entrée de repli", s)
        for d in E:
            if d: suite(T + d, (T, zt[1]), lambda c: bloc(c, zt))
    return bilan


def main():
    if len(sys.argv) != 5: sys.exit(__doc__)
    jeu, f, base, p100 = sys.argv[1], sys.argv[2], int(sys.argv[3], 16), int(sys.argv[4], 16)
    with open(f, "rb") as f_: lot = f_.read()
    try:
        b = verifie(lot, base, p100)
    except Defaut as e:
        print("%s (%s) : DÉFAUT : %s" % (os.path.basename(f), jeu, e)); sys.exit(1)
    print("%s (%s) : %d décors, %d objets (classes %s, couches %s), %d pas, %d cadres, %d blocs ; 0 défaut" % (
        os.path.basename(f), jeu, b["decors"], b["objets"], sorted(b["classes"]), sorted(b["couches"]), b["pas"], b["cadres"], b["blocs"]))


if __name__ == "__main__":
    main()
