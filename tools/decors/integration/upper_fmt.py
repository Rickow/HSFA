#!/usr/bin/env python3
"""upper_fmt.py — animations des objets de décor SFA1 / SFA2 (extractions de l'ISO) au FORMAT QUE LIT le moteur d'objets de
décor d'Upper traduit dans la greffe (le moteur de SFA3 / Upper : pose et pas, types de cadres). Bibliothèque de
convertit_decors.py (sections ANIM et TU05 des lots --greffe) ; aucune donnée de jeu.

Le tampon est écrit en vue 68K (gros-boutiste) ; convertit_decors.py le remet en ordre PS2 (mots échangés, longs
étiquetés $01) avant de le poser dans le lot. Pointeurs = adresses 68K du lot (Lot.base).

Formats écrits (ceux du moteur, mesurés sur le moteur traduit : aucun champ neuf) :
- pas de 8 o, alignés sur 4 (le long en +4 est lu sans réalignement) : +0 drapeaux (bit 7 : saut, le long en +8 est le
  pas suivant ; bit 6 : fin, cadre tenu), +1 durée (1-255), +2 mot 0, +4 long = cible (cadre ou bloc) ;
- table d'animations : n mots de décalage relatifs à la racine (lecture `move.w (a0,d0.w)` puis `lea (a0,d0.w)`) ;
- bloc de tuiles : mot0, lignes - 1, colonnes - 1, puis lignes x colonnes paires (code - ajout du moteur, attr),
  colonne par colonne ;
- cadres de sprites : type 0 [0, n, attr] / type 2 [2, n, n - 1], puis le long des positions à l'adresse RÉALIGNÉE sur 4
  (« A0 <- (A0 + 3) & ~3 » du moteur ; alignement de l'adresse 68K, pas du tampon), puis n codes (type 0) ou n paires
  (code, attr) (type 2) ; vide = type $12 ; positions : n x (dx, dy). Codes OBJ : banque OBJ relogée par rangées de 16,
  code = 1er code + rangée x 16 + (c & 15).

Durées :
- SFA2 (images) : copiées ; > 255 découpées en plusieurs pas du même cadre (exact) ; 0 = tenu (bit 6) ;
- SFA1 (tics, 8 tics pour 7 images) : converties en images par arrondi CUMULÉ sur la boucle (bornes floor(7 T / 8 + 1/2)),
  au moins 1 image par cadre ; puis découpage > 255."""
import struct

AJOUT = {"s1": 0x0000, "s2": 0x6C00, "s3": 0x0B00}   # ajouts des moteurs de tuiles de SFA3 ($1B98C, $1B9EA, $1BA48)
TYPE_VIDE = 0x12


class Lot:
    def __init__(self, base=0):
        self.base = base; self.b = bytearray(); self.fix = []   # (pos, étiquette) pointeurs à résoudre
        self.lab = {}

    def adr(self): return self.base + len(self.b)
    def al(self, n=2):                       # alignement de l'ADRESSE (base + position)
        while (self.base + len(self.b)) % n: self.b.append(0)
    def u8(self, v): self.b.append(v & 0xFF)
    def u16(self, v): self.b += struct.pack(">H", v & 0xFFFF)
    def s16(self, v): self.b += struct.pack(">h", v)
    def u32(self, v): self.b += struct.pack(">I", v & 0xFFFFFFFF)
    def ptr(self, etiq):
        self.fix.append((len(self.b), etiq)); self.u32(0)
    def pose(self, etiq): self.lab[etiq] = self.adr()
    def resout(self):
        for pos, e in self.fix:
            struct.pack_into(">I", self.b, pos, self.lab[e])
        return bytes(self.b)


def decoupe(d):
    """durée (images) -> liste de durées d'octets ; 0 -> tenu."""
    if d == 0: return [255], True
    out = []
    while d > 255: out.append(255); d -= 255
    out.append(d); return out, False


def tics_en_images(durs, num=7, den=8):
    """arrondi cumulé : bornes b_k = ⌊num·T_k/den + ½⌋ (T_k = tics cumulés) ; la DERNIÈRE borne reste exacte (pas de
    dérive d'une boucle à l'autre) ; un cadre ne peut pas durer 0 image (le pas d'Upper n'a pas de durée nulle) : la
    borne précédente recule alors d'une image (le cadre d'avant cède l'image)."""
    T, b = 0, []
    for d in durs:
        T += d; b.append((num * T * 2 + den) // (2 * den))
    for k in range(len(b) - 2, -1, -1):
        if b[k] >= b[k + 1]: b[k] = b[k + 1] - 1
    prev, out = 0, []
    for x in b:
        out.append(max(1, x - prev)); prev = x
    return out


class Conv:
    """tampon des animations converties (Lot) : cibles (cadres, blocs), tables et pas ; finit() résout les pointeurs."""

    def __init__(self, jeu, A, obj_cles, premier_code):
        self.jeu, self.A = jeu, A; self.L = Lot()
        self.premier = premier_code
        rangs = sorted({(b, c >> 4) for b, c in obj_cles}); self.rang = {r: i for i, r in enumerate(rangs)}
        self.rangs = rangs

    def code_obj(self, banque, code):
        return (self.premier + 16 * self.rang[(banque, code >> 4)] + (code & 15))

    # ---------------------------------------------------------------- cibles
    def bloc(self, ptr, b, plan, ajout_src=0):
        e = "B" + ptr
        if e in self.L.lab: return e
        L = self.L; L.al(2); L.pose(e)
        nl, nc = b["lignes"], b["colonnes"]
        L.u16(b.get("mot0", 0)); L.u16(nl - 1); L.u16(nc - 1)
        paires = b["paires"] if "paires" in b else list(zip(b["codes"], b["attrs"]))
        for c, at in paires:
            L.u16((c + ajout_src - AJOUT[plan]) & 0xFFFF); L.u16(at)
        return e

    def frame(self, ptr, d):
        e = "F" + ptr
        if e in self.L.lab: return e
        L = self.L; L.al(2); L.pose(e)
        spr = d.get("sprites") or []
        t = d["type"]
        if t == 10 or not spr:
            L.u16(TYPE_VIDE); return e
        codes = [(s.get("banque", "e249"), s["code"]) for s in spr]
        assert t in (0, 2), "cadre %s : type %d (seuls 0, 2 et vide sont écrits)" % (ptr, t)
        attrs = {s["attr"] for s in spr}
        pe = "Q" + ptr
        if t == 0 and len(attrs) == 1:
            L.u16(0); L.u16(len(spr)); L.u16(spr[0]["attr"]); L.al(4); L.ptr(pe)          # long réaligné sur 4
            for b, c in codes: L.u16(self.code_obj(b, c))
        else:
            L.u16(2); L.u16(len(spr)); L.u16(len(spr) - 1); L.al(4); L.ptr(pe)            # long réaligné sur 4
            for s, (b, c) in zip(spr, codes): L.u16(self.code_obj(b, c)); L.u16(s["attr"])
        self.positions.append((pe, [(s["x"], s["y"]) for s in spr]))
        return e

    # ---------------------------------------------------------------- séquences
    def table(self, nomT, anims, cible, unite="images"):
        """anims : {n: {"cadres": [{duree, drapeaux, ptr}], "fin": [...]}} -> table de décalages + pas de 8 o."""
        L = self.L
        for an in anims.values():                 # cibles d'abord (sinon elles s'écriraient au milieu d'un pas)
            for c in an["cadres"]: cible(c["ptr"])
        L.al(2); racine = "T" + nomT; L.pose(racine)
        ns = sorted(int(k) for k in anims)
        for n in range(max(ns) + 1):
            L.fix.append((len(L.b), ("REL", racine, "S%s_%d_0_0" % (nomT, n) if n in ns else racine))); L.u16(0)
        for n in ns:
            an = anims[str(n)]; cad0 = an["cadres"]; fin = an["fin"]
            seq = [(k, 0, c) for k, c in enumerate(cad0)]          # (cadre source, copie, cadre)
            durs = [c["duree"] for c in cad0]
            if unite == "tics":
                # boucle DÉROULÉE u fois pour que la période en images soit entière (8 tics = 7 images), puis
                # arrondi cumulé sur la suite déroulée : aucune dérive à long terme, écart ≤ 1 image par changement
                r = fin[1] if fin[0] in ("boucle", "reprise") else len(cad0)
                P = sum(durs[r:]); u = 1
                # boucle d'UN seul cadre : rien à dérouler (le cadre se répète, aucune image visible ne
                # change) ; évite les cadres « tenus » de 4 095 tics déroulés x8 (28 665 images, lot SFA1 trop grand)
                while P and (7 * P * u) % 8 and len(cad0) - r > 1: u += 1
                seq = [(k, 0, c) for k, c in enumerate(cad0[:r])] + [(k, q, cad0[k]) for q in range(u) for k in range(r, len(cad0))]
                durs = tics_en_images([c["duree"] for _, _, c in seq])
            for j, ((k, q, c), d) in enumerate(zip(seq, durs)):
                morceaux, tenu = decoupe(d)
                if c["duree"] == 0: morceaux, tenu = [255], True
                for m, dm in enumerate(morceaux):
                    L.al(4); et = "S%s_%d_%d_%d" % (nomT, n, k, m) + ("_c%d" % q if q else ""); L.pose(et)
                    dernier = (j == len(seq) - 1 and m == len(morceaux) - 1)
                    dr = 0
                    if dernier: dr = 0x40 if fin[0] == "tenu" else 0x80
                    if tenu and m == len(morceaux) - 1: dr = 0x40
                    L.u8(dr); L.u8(dm); L.u16(0); L.ptr(cible(c["ptr"]))   # [drapeaux, durée] comme le moteur d'Upper
                    if dr & 0x80:
                        if fin[0] in ("boucle", "reprise"): L.ptr("S%s_%d_%d_0" % (nomT, n, fin[1]))
                        else: raise ValueError("animation %s %d : fin %r (saut vers une autre animation : non suivi)" % (nomT, n, fin))
        return racine

    def finit(self):
        """positions des cadres, alignement de fin, puis pointeurs (longs) et décalages relatifs (REL) résolus"""
        L = self.L
        for pe, xy in self.positions:
            L.al(2); L.pose(pe)
            for x, y in xy: L.s16(x); L.s16(y)
        L.al(32)                                 # fin alignée sur 32 o (place d'une banque de couleurs, vide ici)
        for pos, e in L.fix:
            if isinstance(e, tuple) and e[0] == "REL":
                struct.pack_into(">h", L.b, pos, L.lab[e[2]] - L.lab[e[1]])
            else:
                struct.pack_into(">I", L.b, pos, L.lab[e])
        return bytes(L.b)
