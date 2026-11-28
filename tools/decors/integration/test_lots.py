#!/usr/bin/env python3
"""test_lots.py — essai SANS donnée de jeu du convertisseur des décors et de son contrôle (CI du constructeur, 3 systèmes).

  python3 tools/decors/integration/test_lots.py [--garde DOSSIER] [-v]

1. fabrique des entrées d'extraction SYNTHÉTIQUES (SFA1 et SFA2 : décors, plans, objets, animations, tuiles ; valeurs
   tirées d'un générateur congruentiel fixe : rien ne vient d'un jeu) ;
2. les convertit (convertit_decors.py --greffe, base et premier code de la greffe) deux fois, avec deux PYTHONHASHSEED :
   mêmes octets ; empreintes = REFERENCE (les mêmes sur Linux, Windows et macOS) ;
3. verifie_lot_upper.py accepte les deux lots ;
4. contre-essais : chaque contrôle de verifie_lot_upper.py refuse un lot abîmé exprès pour lui (DÉFAUT attendu).
Code de sortie 0 si tout passe. --garde : garde les entrées et les lots fabriqués."""
import hashlib, json, os, shutil, struct, subprocess, sys, tempfile
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import verifie_lot_upper as V

# lots de la greffe (= decors_lots.LOTS) : jeu -> (base 68K, premier $100, premier code OBJ)
LOTS = {"sfa1": (0x537300, 0xA0, 0xA000), "sfa2": (0x552000, 0x50, 0x8000)}
# empreintes md5 attendues (lot, banque OBJ) : les mêmes sur les 3 systèmes ; à refaire si le convertisseur ou ce
# générateur change volontairement (--refaire les imprime)
REFERENCE = {
    "sfa1_lot.bin": "3cc818a14c9080993911a6ec80507b6c",
    "sfa1_obj.bin": "a6daed9c197a6c92c9a29a2e04a566df",
    "sfa2_lot.bin": "0743bc07d1cef085071b740e0fda28fb",
    "sfa2_obj.bin": "83a7db1dd2889f217bd2088a18a24afa",
}
ECHECS = []


class Gen:
    """générateur congruentiel 32 bits (mêmes nombres partout, indépendant de random / numpy)"""
    def __init__(self, s): self.s = s & 0xFFFFFFFF
    def n(self, m):
        self.s = (self.s * 1664525 + 1013904223) & 0xFFFFFFFF
        return (self.s >> 8) % m


def hexmots(g, n): return "".join("%04x" % g.n(0x8000) for _ in range(n))


def ecrit_json(p, v):
    with open(p, "w", encoding="utf-8", newline="\n") as f: json.dump(v, f)


def bib(g, nblocs, npaires, ncodes):
    return b"".join(struct.pack(">HH", g.n(ncodes), g.n(0x100)) for _ in range(nblocs * npaires))


def fabrique_sfa2(E):
    """entrées synthétiques au format de ../sfa2-iso/extrait_sfa2.py (20 décors, les 18 premiers convertis)"""
    g = Gen(2); os.makedirs(E)
    NB1, NB2, NB3, NCEL = 6, 8, 6, 12
    with open(os.path.join(E, "bib_s1.bin"), "wb") as f: f.write(b"".join(struct.pack(">H", g.n(NCEL)) for _ in range(NB1 * 64)))
    with open(os.path.join(E, "cel_s1.bin"), "wb") as f: f.write(b"".join(struct.pack(">HH", g.n(40), g.n(0x100)) for _ in range(NCEL * 16)))
    with open(os.path.join(E, "bib_s2.bin"), "wb") as f: f.write(bib(g, NB2, 256, 60))
    with open(os.path.join(E, "bib_s3.bin"), "wb") as f: f.write(bib(g, NB3, 64, 30))
    renum = {"s1": {str(c): 0x100 + c for c in range(40)}, "s2": {str(c): 0x1C40 + c for c in range(80)},
             "s3": {str(c): 0x300 + c for c in range(30)}}
    ecrit_json(os.path.join(E, "renum.json"), renum)
    # sprites : codes de deux banques ; tuiles = rangées de 16 complètes
    cles = [("e249", c) for c in range(0x100, 0x140)] + [("e226", c) for c in range(0x40, 0x50)]
    px = np.array([[[(g.n(16)) for _ in range(16)] for _ in range(16)] for _ in cles], np.uint8)
    np.savez_compressed(os.path.join(E, "pixels_obj.npz"), banque=np.array([b for b, _ in cles]),
                        codes=np.array([c for _, c in cles]), px=px)
    desc = {}
    def sprites(n, pal=None, banque=None):
        out = []
        for _ in range(n):
            s = dict(code=0x100 + g.n(0x30), attr=(g.n(2) << 8) | (g.n(2) << 12) | (pal if pal is not None else g.n(6)), x=g.n(64) - 32, y=g.n(64) - 32)
            if banque: s.update(code=0x40 + g.n(12), banque=banque)
            out.append(s)
        return out
    for k in range(10):                                   # types 0 (un attribut), 2, 4 (réécrit en 2), vide
        ty = (0, 2, 4, 10)[k % 4]; sp = sprites(1 + k % 3) if ty != 10 else []
        if ty == 0: sp = [dict(s, attr=sp[0]["attr"]) for s in sp]
        desc["0x%X" % (0x609000 + 0x40 * k)] = dict(type=ty, mots=[ty, len(sp)], sprites=sp)
    desc["0x60A000"] = dict(type=2, mots=[2, 2], sprites=sprites(2, pal=7))          # palette > 5 : animation refusée
    desc["0x60A040"] = dict(type=2, mots=[2, 1], sprites=sprites(1, banque="e226"))
    def cadres(base, ptrs, durees):
        return [dict(adr="0x%X" % (base + 8 * i), duree=d, drapeaux=0, ptr=p) for i, (p, d) in enumerate(zip(ptrs, durees))]
    D = sorted(desc)
    tables = {
        "0x6033F0": dict(arcade="$21B7B6", ro2="0x6033F0", moteur="sprite", role="essai", anims={
            "0": dict(cadres=cadres(0x603500, D[0:3], [4, 300, 1]), fin=["boucle", 0]),
            "1": dict(cadres=cadres(0x603520, D[3:5], [0, 6]), fin=["tenu", 0]),
            "2": dict(cadres=cadres(0x603540, D[5:8], [3, 3, 3]), fin=["boucle", 1]),
            "3": dict(cadres=cadres(0x603560, ["0x60A000"], [5]), fin=["boucle", 0])}),
        "0x6034EE": dict(arcade="$21B8A6", ro2="0x6034EE", moteur="sprite", role="essai", anims={
            "0": dict(cadres=cadres(0x603600, D[8:10] + ["0x60A040"], [2, 7, 9]), fin=["boucle", 0]),
            "4": dict(cadres=cadres(0x603620, D[1:4], [1, 1, 255]), fin=["boucle", 2])}),
        "0x562F20": dict(arcade="$06A000", ro2="0x562F20", moteur="tuiles_s2", role="essai", anims={
            "0": dict(cadres=cadres(0x562F40, ["0x562E18", "0x562E44"], [8, 8]), fin=["boucle", 0])}),
        "0x72BEE0": dict(arcade="$06B000", ro2="0x72BEE0", moteur="palette", role="essai", anims={
            "0": dict(cadres=cadres(0x72BF00, ["0x72C6F4"], [16]), fin=["boucle", 0])}),
    }
    blocs = {p: dict(mot0=10, lignes=2, colonnes=2, paires=[[g.n(80), g.n(0x20)] for _ in range(4)]) for p in ("0x562E18", "0x562E44")}
    entrees = {"0x72C6F4": [dict(dest=0x660, banque=4, source=0xA1, couleurs=[g.n(0x1000) for _ in range(16)])],
               "0x72C6FA": [dict(dest=0x680, banque=4, source=0xC1, couleurs=[g.n(0x1000) for _ in range(16)])]}
    A = dict(source="synthétique", tables=tables, blocs=blocs, entrees_palette=entrees, descripteurs=desc,
             listes_palette={"0x727A48": dict(arcade="$06D6C2", role="essai", cadres=cadres(0x727A48, ["0x72C6FA"], [4]), fin=["boucle", 0])},
             classe0=dict(ro2="0x729190", sous_types=[dict(anim=0, table="0x6033F0"), dict(anim=1, table="0x6033F0"),
                                                      dict(anim=2, table="0x6033F0"), dict(anim=3, table="0x6033F0"),
                                                      dict(anim=0, table="0x6034EE")]),
             classes={"A00": dict(genre="sprite"), "A23": dict(genre="sprite"), "A43": dict(genre="sprite")},
             cadres_fixes={"0x733DAC": dict(arcade="$06E010", classe="A4B", duree_ro2=1, drapeaux_ro2=0, ptr=D[2])},
             sinus_gen=dict(ro2="0x4CD470", valeurs=[g.n(512) - 256 for _ in range(256)]))
    ecrit_json(os.path.join(E, "sfa2_anims.json"), A)
    dec = []
    for i in range(20):
        objets = []
        for k in range(i % 4 + 1):                        # A00 (sous-types 0-4), une classe omise, une classe mesurée
            cl, st = ("A00", (k + i) % 5) if k < 3 else ("A23", 1)
            if i == 10 and k == 0: cl, st = "A43", 0
            rout = (int(cl[1:], 16) << 8) | st
            brut = struct.pack(">HHBBHBBHHBB", g.n(900), g.n(200), 4, 2 + g.n(13), rout, 0, 8, 0x6000, 0xE000, 0, g.n(256)).hex()
            objets.append(dict(x=0, y=0, routine="$%04X" % rout, brut=brut, classe=cl, sous_type=st))
        d = dict(decor=i, val="$%02X" % (2 * i), d4="$%02X" % (0x50 + 2 * i), perso="essai%d" % i,
                 type_s1=g.n(4), liste_s1=[g.n(NB1) for _ in range(1 + g.n(4))], pal_s1=hexmots(g, 512),
                 type_s2=g.n(4), liste_s2=[g.n(NB2) for _ in range(1 + g.n(8))], pal_s2=hexmots(g, 512),
                 type_s3=g.n(4), liste_s3=[g.n(NB3) for _ in range(1 + g.n(8))], pal_s3=hexmots(g, 512),
                 pal_spr=hexmots(g, 112), cpsb=["$%04X" % g.n(0x10000) for _ in range(2)], objets=objets)
        if i == 3: d["liste_s2_suite"] = [g.n(NB2), g.n(NB2)]
        dec.append(d)
    ecrit_json(os.path.join(E, "sfa2_decors.json"), dict(source="synthétique", decors=dec))
    with open(os.path.join(E, "classes.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# table de classes relevées SYNTHÉTIQUE (essai)\njeu\td4\tclasse\tsous_type\ttable\tanim\tsource\n"
                "sfa2\t$64\tA43\t0\t0x6034EE\t4\tessai\n")


def fabrique_sfa1(E):
    """entrées synthétiques au format de ../sfa1-iso/extrait_sfa1.py (13 décors)"""
    g = Gen(1); os.makedirs(E)
    NB2, NB3 = 6, 5
    with open(os.path.join(E, "bib_s2.bin"), "wb") as f: f.write(bib(g, NB2, 256, 0x100))
    with open(os.path.join(E, "bib_s3.bin"), "wb") as f: f.write(bib(g, NB3, 64, 0x40))
    codes = list(range(0x400, 0x430))                    # tuiles OBJ = code du descripteur + $400
    np.savez_compressed(os.path.join(E, "pixels_obj.npz"), codes=np.array(codes),
                        pixels=np.array([[[(g.n(16)) for _ in range(16)] for _ in range(16)] for _ in codes], np.uint8))
    desc = {}
    for k in range(6):
        ty = (0, 2, 10)[k % 3]; n = 0 if ty == 10 else 1 + k % 3
        at = 24 + g.n(6) | (g.n(2) << 8)
        attrs = [at] * n if ty == 0 else [24 + g.n(6) for _ in range(n)]
        desc["0x%X" % (0x40C800 + 0x40 * k)] = dict(type=ty, total=n, pos=0, codes=[g.n(0x20) for _ in range(n)], attrs=attrs,
                                                    xy=[[g.n(64) - 32, g.n(64) - 32] for _ in range(n)])
    D = sorted(desc)
    blocs = {"0x%X" % (0x40B800 + 0x30 * k): dict(lignes=2, colonnes=2, mot0=10, codes=[g.n(0x100) for _ in range(4)],
                                                   attrs=[g.n(0x20) for _ in range(4)]) for k in range(3)}
    B = sorted(blocs)
    A = dict(tables={
        "tuiles_s2": dict(ro1="0x4B0000", taille_cadre=8, anims={
            "0": dict(cadres=[dict(duree=8, drap=0, ptr=B[0]), dict(duree=8, drap=0, ptr=B[1])], reprise=0),
            "1": dict(cadres=[dict(duree=12, drap=0, ptr=B[2])], reprise=0)}),
        "palettes": dict(ro1="0x4B1000", taille_cadre=8, anims={
            "0": dict(cadres=[dict(duree=16, drap=0, ptr="0x4B7D3C")], reprise=0)}),
        "spr_ryu": dict(ro1="0x4B2000", taille_cadre=8, anims={
            "0": dict(cadres=[dict(duree=9, drap=0, ptr=D[0]), dict(duree=5, drap=0, ptr=D[1]), dict(duree=7, drap=0, ptr=D[2])], reprise=1),
            "1": dict(cadres=[dict(duree=4095, drap=0, ptr=D[3])], reprise=0),
            "2": dict(cadres=[dict(duree=3, drap=0, ptr=D[4]), dict(duree=6, drap=0, ptr=D[5])], reprise=0)})},
        blocs_tuiles=blocs,
        palettes={"0x4B7D3C": [dict(dest="$660", plan="s2", pal=3, banque=1, source="0x4B9000", couleurs=[g.n(0x1000) for _ in range(16)])]},
        descripteurs=desc, classe06=[dict(table="spr_ryu", anim=0, a=0), dict(table="spr_ryu", anim=1, a=0), dict(table="spr_ryu", anim=2, a=1)])
    ecrit_json(os.path.join(E, "sfa1_anims.json"), A)
    dec = []
    for i in range(13):
        objets = []
        for k in range(i % 3 + 1):
            rout = (0x06 << 8 | k % 3) if k < 2 else (0x14 << 8 | i % 2)
            if i == 5 and k == 0: rout = 0x0901                                  # classe sans équivalent : omise
            brut = struct.pack(">HHHHHHHH", g.n(900), g.n(200), 4, rout, 0, 8 + g.n(6), 0, 0).hex()
            objets.append(dict(x=0, y=0, reservoir=4, routine="$%04X" % rout, brut=brut))
        dec.append(dict(decor=i, val="$%02X" % (2 * i), d4="$%02X" % (0xA0 + 2 * i), perso="essai%d" % i,
                        type_s2=g.n(4), type_s3=g.n(4), liste_s2=[g.n(NB2) for _ in range(1 + g.n(6))],
                        liste_s3=[g.n(NB3) for _ in range(1 + g.n(8))], pal_s2=hexmots(g, 512), pal_s3=hexmots(g, 512),
                        pal_obj24=hexmots(g, 128), pal_obj0=hexmots(g, 256), objets=objets, effet=("A", "C", "D", "-")[i % 4],
                        gest_s2=dict(init_x=g.n(512), mode="charlie" if i == 3 else "-"),
                        gest_s3=dict(pente_x=("1/2", "3/4", "1")[i % 3], x0=g.n(512), y0=g.n(64))))
    ecrit_json(os.path.join(E, "sfa1_decors.json"), dict(source="synthétique", effets={"A": dict(k=88, haut=8), "C": dict(k=128, haut=40),
                                                                                        "D": dict(k=66, haut=24), "-": None}, decors=dec))


def convertit(jeu, E, S, graine):
    base, p100, code0 = LOTS[jeu]
    argv = [sys.executable, os.path.join(ICI, "convertit_decors.py"), jeu, E, S, "--greffe", "--base", "0x%X" % base,
            "--obj-code", "0x%X" % code0]
    if jeu == "sfa2": argv += ["--classes", os.path.join(E, "classes.tsv")]
    r = subprocess.run(argv, env=dict(os.environ, PYTHONHASHSEED=str(graine), PYTHONUTF8="1"), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode: sys.exit("convertit_decors %s : échec\n%s%s" % (jeu, r.stdout, r.stderr))
    return {n: hashlib.md5(open(os.path.join(S, "%s_%s.bin" % (jeu, n)), "rb").read()).hexdigest() for n in ("lot", "obj")}


def verifie(nom, ok, detail=""):
    print("%s %s%s" % ("ok  " if ok else "ECHEC", nom, (" : " + detail) if detail else ""))
    if not ok: ECHECS.append(nom)


# ---------------------------------------------------------------- contre-essais : un lot abîmé par contrôle
def abime(lot, base, a, v, taille):
    b = bytearray(lot); o = a - base
    if taille == 1: b[o ^ 1] = v
    elif taille == 2: struct.pack_into("<H", b, o, v)
    else: struct.pack_into("<I", b, o, v)
    return bytes(b)


def contre_essais(jeu, lot):
    base, p100, _ = LOTS[jeu]
    S = V.sections(lot, base); P = V.verifie(lot, base, p100)["premiers"]
    def w(a): return struct.unpack_from("<H", lot, a - base)[0]
    def l(a): return struct.unpack_from("<I", lot, a - base)[0]
    za = base + S["ANIM"][0]; zu = base + S["ANIU"][0]; zo = base + S["OBJU"][0]
    cas = [
        ("magie", lambda: bytes(b"X") + lot[1:], "magie"),
        ("version", lambda: abime(lot, base, base + 8, 3, 2), "version"),
        ("biais", lambda: abime(lot, base, base + 30, p100 + 2, 2), "biais"),
        ("fin du lot", lambda: abime(lot, base, base + 16, l(base + 16) + 16, 4), "fin"),
        ("répertoire", lambda: abime(lot, base, base + 40, 0x02000000 | base, 4), "pointeur"),
        ("OBJU liste hors section", lambda: abime(lot, base, zo, 0x7FF0, 2), "hors de la section"),
        ("OBJU classe", lambda: abime(lot, base, P["objet"], 0x0700 | (w(P["objet"]) & 0xFF), 2), "classe"),
        ("OBJU couche", lambda: abime(lot, base, P["objet"] + 6, 5, 1), "couche"),
        ("OBJU sous-type > racine", lambda: abime(lot, base, P["objet"], 0xC8, 2), "racine de"),
        ("OBJU sous-type sur repli", lambda: abime(lot, base, P["objet_repli"][0], P["objet_repli"][1], 2), "repli"),
        ("ANIU racine hors d'ANIM", lambda: abime(lot, base, zu, 0x7FFF, 2), "hors d'ANIM"),
        ("pas non aligné", lambda: abime(lot, base, P["entree"], w(P["entree"]) + 2, 2), "non aligné"),
        ("pas : drapeaux", lambda: abime(lot, base, P["pas"], 0x20, 1), "drapeaux"),
        ("pas : durée nulle", lambda: abime(lot, base, P["pas"] + 1, 0, 1), "durée nulle"),
        ("pas : mot +2", lambda: abime(lot, base, P["pas"] + 2, 1, 2), "mot +2"),
        ("pas : cadre hors du lot", lambda: abime(lot, base, P["pas"] + 4, 0x02000000 | base, 4), "hors du lot"),
        ("saut hors zone", lambda: abime(lot, base, P["saut"] + 8, 0x01000000 | base, 4), "saut"),
        ("cadre : type", lambda: abime(lot, base, P["cadre"], 5, 2), "type"),
        ("cadre : n nul", lambda: abime(lot, base, P["cadre"] + 2, 0, 2), "sprites"),
        ("cadre 2 : mot +4", lambda: abime(lot, base, P["cadre2"] + 4, w(P["cadre2"] + 2) + 3, 2), "n - 1"),
        ("cadre : positions hors du lot", lambda: abime(lot, base, (P["cadre"] + 9) & ~3, 0x01000000 | (base + len(lot) - 2), 4), "positions"),
        ("cadre : tuile hors banque", lambda: abime(lot, base, ((P["cadre2"] + 9) & ~3) + 4, 0xFFF0, 2), "banque OBJ"),
    ]
    if "TU05" in S:
        zt = base + S["TU05"][0]
        cas += [("TU05 : 3 longs", lambda: abime(lot, base, zt + 4, l(zt + 4) + 2, 4), "même table"),
                ("TU05 : bloc trop grand", lambda: abime(lot, base, P["bloc"] + 2, 0x7FFF, 2), "TU05")]
    for nom, f, attendu in cas:
        try:
            V.verifie(f(), base, p100); verifie("%s contre-essai « %s »" % (jeu, nom), False, "accepté")
        except V.Defaut as e:
            verifie("%s contre-essai « %s »" % (jeu, nom), attendu in str(e), str(e))


def main():
    garde = sys.argv[sys.argv.index("--garde") + 1] if "--garde" in sys.argv else None
    T = garde or tempfile.mkdtemp(prefix="hsfa_test_lots_")
    try:
        if os.path.isdir(os.path.join(T, "entrees")): shutil.rmtree(os.path.join(T, "entrees"))
        fabrique_sfa1(os.path.join(T, "entrees", "sfa1")); fabrique_sfa2(os.path.join(T, "entrees", "sfa2"))
        emp = {}
        for jeu in ("sfa1", "sfa2"):
            E = os.path.join(T, "entrees", jeu)
            a, b = convertit(jeu, E, os.path.join(T, "lots_a"), 0), convertit(jeu, E, os.path.join(T, "lots_b"), 4242)
            verifie("%s : deux conversions (PYTHONHASHSEED 0 / 4242) identiques" % jeu, a == b, "%s / %s" % (a, b))
            for n in ("lot", "obj"):
                k = "%s_%s.bin" % (jeu, n); emp[k] = a[n]
                if "--refaire" not in sys.argv: verifie("%s = référence" % k, REFERENCE[k] == a[n], "%s (attendu %s)" % (a[n], REFERENCE[k]))
            base, p100, _ = LOTS[jeu]
            lot = open(os.path.join(T, "lots_a", jeu + "_lot.bin"), "rb").read()
            try:
                bl = V.verifie(lot, base, p100)
                verifie("%s : verifie_lot_upper accepte le lot" % jeu, True, "%d objets, %d pas, %d cadres, %d blocs" % (bl["objets"], bl["pas"], bl["cadres"], bl["blocs"]))
            except V.Defaut as e:
                verifie("%s : verifie_lot_upper accepte le lot" % jeu, False, str(e)); continue
            contre_essais(jeu, lot)
        if "--refaire" in sys.argv:
            print("REFERENCE = {\n%s}" % "".join('    "%s": "%s",\n' % kv for kv in sorted(emp.items())))
    finally:
        if not garde: shutil.rmtree(T, ignore_errors=True)
    print("%d échec(s)" % len(ECHECS) if ECHECS else "OK")
    sys.exit(1 if ECHECS else 0)


if __name__ == "__main__":
    main()
