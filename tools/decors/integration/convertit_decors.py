#!/usr/bin/env python3
"""convertit_decors.py — convertisseur COMMUN SFA1 / SFA2 -> lot « HSFADC01 » posé par la greffe ro9a dans la zone des
décors (DECORS_LOTS, decors/decors_lots.py), et banque OBJ des sprites de décor. Version 4 (E3 des décors, 23/11/2026).

Usage :
  convertit_decors.py sfa1 ENTREES SORTIE --greffe [--base 0x537300 --obj-code 0xA000]
  convertit_decors.py sfa2 ENTREES SORTIE --greffe --ro2 RO2 [--effets F] [--parallaxe F] [--inits F] [--classes F]
  ENTREES : sortie de ../sfa1-iso/extrait_sfa1.py ou ../sfa2-iso/extrait_sfa2.py (<jeu>_decors.json, <jeu>_anims.json,
            bib_*.bin, cel_s1.bin (SFA2), pixels_obj.npz, renum.json (SFA2)) ;
  --ro2   : module ro2 décompressé (X_DATA e224, MWo3) : tables d'animations qui se chevauchent (SFA2) ;
  --effets / --parallaxe / --inits (SFA2) : rowscroll (section EFFT), parallaxes X des plans (PARA), positions de départ
            des plans s1 / s3 (INI1 / INI3) ; défaut : effets_sfa2.tsv, parallaxe_sfa2.tsv, inits_sfa2.tsv à côté de ce script ;
  --classes : objets de classes sans équivalent générique dont la boucle de combat est relevée (défaut :
            classes_mesurees.tsv à côté de ce script ; produite par ../sfa2-iso/releve_classes.py) ;
  Ces quatre tables sont des NUMÉROS mesurés une fois sur l'arcade (sfa2u), versés par exception accordée par l'utilisateur
  (docs/ATTENTES-ET-DECISIONS.md, 23-24/11/2026 ; provenance en tête de chaque fichier) et lus tels quels : aucun octet
  d'arcade n'entre dans le lot ;
  SORTIE  : <jeu>_lot.bin (à poser en --base, adresse 68K de la zone), <jeu>_obj.bin (banque OBJ, format MAME / FBNeo,
            premier code --obj-code), <jeu>_annexe_chaines.json (chaînes descriptives, non greffées), <jeu>_lot.txt (carte),
            <jeu>_objets_omis.tsv (objets sans équivalent générique).
Lancé par scripts/construction/hsfa_build.py (étape « decors ») quand la recette de la greffe pose DECORS_LOTS=1.
Aucune donnée de jeu dans ce script : tout vient des entrées (ISO du joueur).

Lot = en-tête + sections ; ORDRE PS2 (petit-boutiste), pointeurs étiquetés $01xxxxxx (format_zone.py).
v2 (--v2) : tables par décor BIAISÉES (décalage + premier $100 de la famille, rangé en +$1E de l'en-tête) ; cellules s1
en ordre (attr, code) comme les données d'Upper ; sections TYP1 / C174 / C176 / INI1 / INI3 / CPSB ; codes OBJ LOCAUX de
l'emplacement 0 (SFA2 $8000, SFA1 $A000). --greffe : le lot que lit la greffe = v2 + section CEL1 alignée sur 64 o
(numéro de super-tuile = (adresse - base SUP1) / 64). Depuis la version 4 du convertisseur (toujours, quelle que soit
l'option) : objets au format que LIT le moteur d'objets d'Upper traduit
(upper_fmt.py : pas [drapeaux, durée] alignés sur 4, long des cadres 0 / 2 réaligné sur 4 ; octet +6 des enregistrements
OBJU = couche d'Upper 0 / 2) et objets de classes relevées (--classes) ; verifie_lot_upper.py contrôle ce format.
Partie « plans » au format des tables par décor d'Upper ; partie « animations » au format commun HSFADC, rythme par
table (0 = par image, 1 = par tic, 2 = une image sur deux)."""
import os, sys, json, struct, argparse, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from format_zone import Ecrivain, TAG, tlv_ecrit, encode

MOTEURS = {"sprite": 0, "tuiles_s1": 1, "tuiles_s2": 2, "tuiles_s3": 3, "palette": 4}
FAMILLE = {"sfa1": 4, "sfa2": 3}
# rythme des tables (mesuré sur l'arcade à l'extraction) : SFA1 tout par tic ; SFA2 par image, sauf classes $23, $4B, C$17, C$19 (par tic) et
# $4A (une image sur deux). Le rythme dépend de la CLASSE qui joue la table, pas de la table : rangé par classe (CLAS).
RYTHME_CLASSE_SFA2 = {"A23": 1, "A4B": 1, "C17": 1, "C19": 1, "A4A": 2}
SFA1_ADD_S2, SFA1_ADD_S3, SFA1_ADD_OBJ = 0xD400, 0x3D00, 0x400
PREMIER_100 = {"sfa1": 0xA0, "sfa2": 0x50}              # numérotation unique (règle D4) : $100 du 1er décor de la famille


def ro(s): return int(s, 16) if isinstance(s, str) else s


def _json(p):
    with open(p, encoding="utf-8") as f: return json.load(f)


def _desc(A, ptr):
    """descripteur de cadre de sprite ; absent = défaut des entrées (arrêt : jamais de cadre vide implicite)"""
    d = A["descripteurs"].get(ptr)
    if d is None: raise SystemExit("convertit_decors : cadre %s sans descripteur dans les animations extraites" % ptr)
    return d


def _lit(p):
    with open(p, "rb") as f: return f.read()


ICI = os.path.dirname(os.path.abspath(__file__))
# tables de NUMÉROS mesurées sur l'arcade, versées par exception (en-tête de chaque fichier : provenance), lues telles quelles
CLASSES_DEFAUT = os.path.join(ICI, "classes_mesurees.tsv")
EFFETS_DEFAUT, PARALLAXE_DEFAUT, INITS_DEFAUT = (os.path.join(ICI, n) for n in ("effets_sfa2.tsv", "parallaxe_sfa2.tsv", "inits_sfa2.tsv"))


def _tsv(p):
    """lignes d'un TSV versé : en-tête « # » et ligne des noms de colonnes sautés ; [{colonne: texte}]"""
    with open(p, encoding="utf-8") as f: L = [l.rstrip("\n").split("\t") for l in f if not l.startswith("#")]
    return [dict(zip(L[0], l + [""] * (len(L[0]) - len(l)))) for l in L[1:] if l != [""]]


def classes_mesurees(jeu, p=CLASSES_DEFAUT):
    """(v4, E3) table des classes relevées (défaut : classes_mesurees.tsv à côté de ce script) : {(d4, classe, sous-type):
    (table, anim)} du jeu"""
    assert os.path.exists(p), "table des classes relevées introuvable : %s" % p
    return {(c["d4"], c["classe"], int(c["sous_type"])): (c["table"], int(c["anim"])) for c in _tsv(p) if c["jeu"] == jeu and c["d4"]}


class Convertisseur:
    def __init__(self, jeu, E, base, ajout, obj_code, v2=False, ro2=None, effets=EFFETS_DEFAUT, parallaxe=PARALLAXE_DEFAUT,
                 inits=INITS_DEFAUT, classes=CLASSES_DEFAUT, greffe=False):
        """E : dossier des entrées (extraction ISO) ; ro2, effets, parallaxe, inits, classes : fichiers (voir l'usage)"""
        self.jeu = jeu; self.E = E; self.base = base; self.ajout = ajout; self.obj_code = obj_code; self.v2 = v2
        self.RO2, self.f_effets, self.f_parallaxe, self.f_inits, self.f_classes = ro2, effets, parallaxe, inits, classes
        self.greffe = greffe
        self.biais = PREMIER_100[jeu] if v2 else 0          # pas x1 : décalage + premier $100 de la famille
        self.D = _json(os.path.join(E, "%s_decors.json" % jeu))
        self.A = _json(os.path.join(E, "%s_anims.json" % jeu))
        self.w = Ecrivain(base); self.sections = []
        self.renum = _json(os.path.join(E, "renum.json")) if jeu == "sfa2" else None
        # SFA2 : $24 / $26 (décors 18-19, non repris : hors de la famille de tuiles) restent dans l'annexe
        self.nb = 18 if jeu == "sfa2" else len(self.D["decors"])
        manque = [i for i, d in enumerate(self.D["decors"][:self.nb]) if "d4" not in d]
        if manque: raise SystemExit("convertit_decors : décors sans clé d4 (numéro D4) dans l'extraction : %s" % manque)

    # ------------------------------------------------------------------ codes de tuiles (famille de plans)
    def code_famille(self, plan, code):
        if self.jeu == "sfa1":
            return (code + (SFA1_ADD_S2 if plan == 2 else SFA1_ADD_S3)) & 0xFFFF
        return self.renum["s%d" % plan][str(code)]

    # ------------------------------------------------------------------ banque OBJ (rangées de 16 tuiles conservées)
    def banque_obj(self):
        z = np.load(os.path.join(self.E, "pixels_obj.npz"))
        if self.jeu == "sfa1":
            cles = [("obj", int(c)) for c in z["codes"]]; px = z["pixels"]
        else:
            cles = [(str(b), int(c)) for b, c in zip(z["banque"], z["codes"])]; px = z["px"]
        self.tuiles = dict(zip(cles, px))
        rangs = sorted({(b, c >> 4) for b, c in cles})
        self.rang = {r: i for i, r in enumerate(rangs)}          # (banque, rangée d'origine) -> rangée de la banque OBJ
        blob = bytearray()
        vide = np.full((16, 16), 15, np.uint8)
        for (b, r) in rangs:
            for k in range(16):
                blob += encode(self.tuiles.get((b, 16 * r + k), vide))
        self.obj_bin = bytes(blob); self.rangs = rangs
        return blob

    def code_obj(self, banque, code):
        """code de tuile d'origine (déjà en numérotation OBJ) -> code relatif à la banque OBJ (u16)"""
        return 16 * self.rang[(banque, code >> 4)] + (code & 15)

    # ------------------------------------------------------------------ sections
    def section(self, nom):
        assert len(nom.encode()) == 4, nom                       # le répertoire range des noms de 4 octets
        self.w.aligne(64 if (nom == "CEL1" and self.greffe) else 16)   # --greffe : CEL1 sur 64 o (numéros de super-tuiles)
        self.w.etiquette(("sec", nom)); self.sections.append(nom)

    def table_decalages(self, nom, blocs):
        """table d'Upper : nb × s16 (décalage depuis le début de la table) puis données ; blocs identiques partagés"""
        self.section(nom); t0 = self.w.ici(); pos = self.w.ici()
        for _ in blocs: self.w.u16(0)
        self.w.aligne(4); vus = {}
        for i, b in enumerate(blocs):
            if b not in vus:
                vus[b] = self.w.ici() - t0; self.w.octets(b)
            d = vus[b] + self.biais; assert d < 0x8000, (nom, d)     # v2 : décalage depuis la base BIAISÉE
            self.w.poke16(pos + 2 * i, d)

    def plans(self):
        D = self.D; dec = D["decors"][:self.nb]; w = self.w; j1 = self.jeu == "sfa1"
        # numérotation dense des blocs (union des listes des décors repris) : indice de bibliothèque -> n° d'origine (BNUM)
        union = {p: sorted({b for d in dec for b in d.get("liste_s%d" % p, []) + (d.get("liste_s2_suite", []) if p == 2 else [])})
                 for p in (1, 2, 3)}
        self.dense = {p: {b: i for i, b in enumerate(union[p])} for p in (1, 2, 3)}
        for p in (1, 2, 3): assert len(union[p]) <= 256, p
        self.section("BNUM")
        for p in (1, 2, 3):
            w.u16(len(union[p]))
        for p in (1, 2, 3):
            for b in union[p]: w.u8(b)
        # TYPE : types s1/s2/s3 par décor ($FFFF = plan absent : SFA1 n'a pas de scroll1 de décor)
        self.section("TYPE")
        for d in dec:
            for p in (1, 2, 3): w.u16(d.get("type_s%d" % p, 0xFFFF))
        # LST1/2/3 : listes (n° denses), 128 o chacune (la routine d'Upper copie 128 o) ; longueur réelle dans LLEN
        self.section("LLEN")
        for d in dec:
            for p in (1, 2, 3): w.u8(len(d.get("liste_s%d" % p, [])))
            w.u8(len(d.get("liste_s2_suite", [])))
        for p in (1, 2, 3):
            blocs = []
            for d in dec:
                L = [self.dense[p][b] for b in d.get("liste_s%d" % p, [])]
                if p == 2 and "liste_s2_suite" in d: L += [self.dense[2][b] for b in d["liste_s2_suite"]]
                assert len(L) <= 128
                blocs.append(bytes(L) + bytes(128 - len(L)))
            self.table_decalages("LST%d" % p, blocs)
        # bibliothèques (format d'Upper) : s1 128 o (64 n° de cellule), cellule 64 o (16 × (code, attr)) ; s2 768 o
        # (256 codes puis 256 attr octets) ; s3 192 o (64 codes, 64 attr) ; code rangé = code famille − ajout du moteur
        if not j1:
            b1 = _lit(os.path.join(self.E, "bib_s1.bin")); c1 = _lit(os.path.join(self.E, "cel_s1.bin"))
            cels = sorted({struct.unpack_from(">H", b1, 128 * b + 2 * k)[0] for b in union[1] for k in range(64)})
            self.cel_dense = {c: i for i, c in enumerate(cels)}
            self.section("BIB1")
            for b in union[1]:
                for k in range(64): w.u16(self.cel_dense[struct.unpack_from(">H", b1, 128 * b + 2 * k)[0]])
            self.section("CNUM")
            w.u16(len(cels))
            for c in cels: w.u16(c)
            self.section("CEL1")
            for c in cels:
                for i in range(16):
                    code, at = struct.unpack_from(">HH", c1, 64 * c + 4 * i)
                    if self.v2: w.u16(at); w.u16((self.code_famille(1, code) - self.ajout[1]) & 0xFFFF)   # Upper : (attr, code)
                    else: w.u16((self.code_famille(1, code) - self.ajout[1]) & 0xFFFF); w.u16(at)
        for p, nom, nt in ((2, "bib_s2.bin", 256), (3, "bib_s3.bin", 64)):
            bib = _lit(os.path.join(self.E, nom)); taille = 4 * nt
            self.section("BIB%d" % p)
            for b in union[p]:
                paires = [struct.unpack_from(">HH", bib, taille * b + 4 * k) for k in range(nt)]
                for code, at in paires: w.u16((self.code_famille(p, code) - self.ajout[p]) & 0xFFFF)
                for code, at in paires:
                    assert at <= 0xFF, (p, b, at); w.u8(at)
        # palettes : 1 Ko par plan (32 palettes, mots 0RGB tels quels, luminosité 0 : le moteur fait OR $F000)
        def mots(h): return b"".join(struct.pack("<H", int(h[4 * i:4 * i + 4], 16)) for i in range(len(h) // 4))
        for p in (1, 2, 3):
            if all("pal_s%d" % p in d for d in dec):
                self.table_decalages("PAL%d" % p, [mots(d["pal_s%d" % p]) for d in dec])
        # palettes OBJ des objets de décor (telles quelles : SFA2 7 palettes ; SFA1 8 (24-31) + 16 (0-15))
        if j1:
            self.table_decalages("PLOB", [mots(d["pal_obj24"]) for d in dec])
            self.table_decalages("PLO0", [mots(d["pal_obj0"]) for d in dec])
        else:
            self.table_decalages("PLOB", [mots(d["pal_spr"]) for d in dec])
            self.section("CPSB")
            for d in dec:
                for v in d["cpsb"]: w.u16(int(v[1:], 16))
        # objets : par décor n puis enregistrements de 16 o (8 mots LE ; = « brut » mot à mot)
        blocs = []
        for d in dec:
            b = struct.pack("<H", len(d["objets"])) + bytes(2)
            for o in d["objets"]:
                r = bytes.fromhex(o["brut"]); b += b"".join(struct.pack("<H", x) for x in struct.unpack(">8H", r))
            blocs.append(b)
        self.table_decalages("OBJS", blocs)
        self.effets_parallaxe(dec)
        if self.v2:
            # TYP1 : T_747EE0 d'Upper (lb à l'index $100 : octet bas du mot) ; $FF = pas de scroll1 (famille 4)
            self.section("TYP1")
            for d in dec: w.u16(0x00FF if j1 or d.get("type_s1", 0xFFFF) == 0xFFFF else d["type_s1"] & 0xFF)
            # C174 / C176 : paramètres du sol d'Upper (T_6134E0 / T_613530) ; $FFFF = pas de sol paramétré (effet rts
            # ou routine propre) ; à remplir quand un sol passera par l'effet 0x13D530 d'Upper
            for nom in ("C174", "C176"):
                self.section(nom)
                for d in dec: w.u16(0xFFFF)
            # INI1 / INI3 : T_614600 (s1) / T_6146A0 (s3) d'Upper, paires (X0, Y0) par décor (pas x2 : biais double).
            # SFA2 : immédiats des états d'init des gestionnaires (--inits, inits_sfa2.tsv : decor D4, plan, X0, Y0) ;
            # SFA1 : s1 absent (0, 0), s3 = gest_s3 (x0, y0) de l'extraction
            ini = {}
            if not j1:
                for c in _tsv(self.f_inits): ini[(c["decor"], c["plan"])] = (int(c["X0"]), int(c["Y0"]))
            for nom, pl in (("INI1", "s1"), ("INI3", "s3")):
                self.section(nom)
                for i, d in enumerate(dec):
                    if j1: x0, y0 = (0, 0) if pl == "s1" else (d["gest_s3"]["x0"], d["gest_s3"]["y0"])
                    else: x0, y0 = ini[("$%02X" % (PREMIER_100["sfa2"] + 2 * i), pl)]
                    w.s16(x0); w.s16(y0)
            if j1:
                # CPSB SFA1 : sfa $1A72E (équivalent de 0x15ACB0 d'Upper) pose ($3A & $E) | $06C0 et $4A = $1234
                # (-> $400004), constants pour les 13 décors ($0D80 / $3124 seulement si $2E24, comme $125 chez Upper)
                self.section("CPSB")
                for d in dec: w.u16(0x06C0); w.u16(0x1234)
            if not j1: self.objets_upper(dec); self.anims_upper(dec)
            else: self.objets_upper_sfa1(dec); self.anims_upper(dec); self.tuiles_upper_sfa1(dec)

    def anims_upper(self, dec):
        """ANIU + ANIM : T_971E70 d'Upper par décor (table biaisée, s16) -> racine du décor = table d'animations
        d'Upper indexée par le SOUS-TYPE de la classe 00 (0xFD830 -> 0xFDC10 -> pose 0xAFA58) ; entrée st = décalage
        (depuis la racine) du 1er pas de l'animation (anim, table) de classe0.sous_types[st] (SFA2, objets A00).
        Animations converties par upper_fmt.Conv (pas de 8 o, cadres type 0 / 2), codes LOCAUX (premier = obj_code,
        rangées = celles de la banque OBJ du lot), palettes p -> $0F + p ; puis remises en ORDRE PS2 (mots LE ; longs
        LE étiquetés $01xxxxxx). Sous-type non résolu (sous-tables qui se chevauchent) : listé, entrée = racine."""
        import upper_fmt as UF
        A, besoin, racines = self._selection_anims(dec); w = self.w
        # ANIU (placée avant ANIM : décalages s16 depuis la base biaisée)
        self.section("ANIU"); pos = self.w.ici()
        for _ in dec: w.u16(0)
        self.section("ANIM"); a0 = self.w.ici(); base68 = self.base + a0
        # coexistence avec les persos MAX : aucune trame de décor de type $04 / $08 / $0A / $0C (sites de rendu
        # d'Hyper où L2 lit le bit 15) : seuls les types 0 / 2 / vide sont produits
        for T in besoin:
            for n_ in besoin[T]:
                for c in A["tables"][T]["anims"][n_]["cadres"]:
                    assert _desc(A, c["ptr"])["type"] in (0, 2, 10), ("type de cadre", T, n_, c["ptr"])
        C = UF.Conv(self.jeu, A, set(self.tuiles), self.obj_code); C.rang = self.rang
        C.positions = []; C.L.base = base68
        for T in sorted(besoin):
            C.table(T, {n_: A["tables"][T]["anims"][n_] for n_ in sorted(besoin[T], key=int)}, lambda p_: C.frame(p_, _desc(A, p_)),
                    unite=getattr(self, "unite_anims", "images"))
        L = C.L; rac = {}
        for i in range(len(dec)):
            L.al(2); rac[i] = L.adr(); L.pose("R%d" % i)
            m = racines.get(i, {})
            for k in range(max(m) + 1 if m else 1):
                if k in m: L.fix.append((len(L.b), ("REL", "R%d" % i, "S%s_%d_0_0" % m[k])))
                else: L.fix.append((len(L.b), ("REL", "R%d" % i, "R%d" % i)))
                L.u16(0)
        longs = [pos_ for pos_, e in L.fix if not (isinstance(e, tuple) and e[0] in ("REL", "SRC"))]
        be = C.finit()
        ps2 = bytearray(len(be) + (len(be) & 1))
        for k in range(0, len(be) - 1, 2): ps2[k], ps2[k + 1] = be[k + 1], be[k]
        for q in longs:
            v = struct.unpack_from(">I", be, q)[0]; assert v >= base68, hex(v)
            struct.pack_into("<I", ps2, q, TAG | v)
        w.octets(ps2)
        for i in range(len(dec)):
            d_ = rac[i] - (self.base + pos) + self.biais; assert 0 <= d_ < 0x8000, ("ANIU hors de portée s16", i, d_)
            w.poke16(pos + 2 * i, d_)
        self.racines_anim = racines


    def _selection_anims(self, dec):
        """animations A00 retenues pour ANIU : (copie de A aux palettes remappées, {table: {anims}}, {décor: {st:
        (table, anim)}}) ; refus listés dans self.anims_non_resolues et exclus d'OBJU (self.st_refuses)"""
        if getattr(self, "_sel", None): return self._sel
        if self.jeu == "sfa1": return self._selection_anims_sfa1(dec)
        A = copy.deepcopy(self.A); st = A["classe0"]["sous_types"]
        self.anims_non_resolues = []; self.st_refuses = set(); besoin = {}; racines = {}
        for i, d in enumerate(dec):
            for o in d["objets"]:
                if o.get("classe") != "A00": continue
                e = st[o["sous_type"]]
                if str(e["anim"]) not in A["tables"][e["table"]]["anims"]:
                    # sous-tables qui se chevauchent : l'animation n de la racine T se lit dans ro2 (racine + s16[racine
                    # + 2n] = 1er pas) ; on prend l'animation extraite qui commence au même pas
                    e = self._resout_anim(A, e)
                    if e is None:
                        self.anims_non_resolues.append((d["d4"], o["sous_type"], st[o["sous_type"]]["table"], st[o["sous_type"]]["anim"]))
                        self.st_refuses.add((i, o["sous_type"])); continue
                an = A["tables"][e["table"]]["anims"][str(e["anim"])]
                # refus (objet omis, listé) : palette OBJ > 5 (6 rangs d'Upper), cadre de type 4 (ajout du type 8 du
                # portage non lu), fin par saut vers une autre animation (non suivie ici)
                pals = {sp["attr"] & 0x1F for c in an["cadres"] for sp in _desc(A, c["ptr"]).get("sprites") or []}
                typ = {_desc(A, c["ptr"]).get("type", 10) for c in an["cadres"]}
                # type 4 (n x (code, attr, x, y)) : réécrit en type 2 (cases + liste de positions), même rendu ; évite le
                # type 8 d'Upper (ajout du portage non lu) et les sites de rendu d'Hyper de L2 (C1 : types $08 $0A $0C)
                if max(pals | {0}) > 5 or not typ <= {0, 2, 4, 10} or an["fin"][0] == "saut":
                    self.anims_non_resolues.append((d["d4"], o["sous_type"], e["table"], e["anim"], "palettes %s types %s fin %s" % (sorted(pals), sorted(typ), an["fin"][0])))
                    self.st_refuses.add((i, o["sous_type"])); continue
                besoin.setdefault(e["table"], set()).add(str(e["anim"])); racines.setdefault(i, {})[o["sous_type"]] = (e["table"], e["anim"])
        # (v4, E3, 23/11) objets de classes SANS équivalent générique dont l'animation de combat a été MESURÉE (chronologie
        # MAME de l'arcade : le gestionnaire ne joue qu'une boucle fixe) : classes_mesurees.tsv -> objet de classe 00 d'Upper
        # dont le sous-type est une entrée de plus de la racine du décor (self.st_mesure[(décor, classe, sous-type)])
        self.st_mesure = {}; MES = classes_mesurees(self.jeu, self.f_classes)
        for i, d in enumerate(dec):
            for o in d["objets"]:
                k = (d["d4"], o.get("classe"), o.get("sous_type"))
                if k not in MES or (i,) + k[1:] in self.st_mesure: continue
                T, n_ = MES[k]; an = A["tables"][T]["anims"][str(n_)]
                pals = {sp["attr"] & 0x1F for c in an["cadres"] for sp in _desc(A, c["ptr"]).get("sprites") or []}
                typ = {_desc(A, c["ptr"]).get("type", 10) for c in an["cadres"]}
                assert max(pals | {0}) <= 5 and typ <= {0, 2, 4, 10} and an["fin"][0] != "saut", ("classes_mesurees", k, pals, typ)
                m = racines.setdefault(i, {}); stp = max(m) + 1 if m else 0; assert stp < 0x100, k
                m[stp] = (T, n_); besoin.setdefault(T, set()).add(str(n_)); self.st_mesure[(i,) + k[1:]] = stp
        # palettes OBJ : p -> $0F + p (6 rangs d'Upper), sur les seuls cadres des animations retenues
        for T, ns in besoin.items():
            for n_ in ns:
                for c in A["tables"][T]["anims"][n_]["cadres"]:
                    de_ = _desc(A, c["ptr"])
                    if de_.get("type") == 4: de_["type"] = 2
                    for sp in de_.get("sprites") or []:
                        if not sp.get("_remap"):
                            sp["attr"] = (sp["attr"] & ~0x1F) | (0x0F + (sp["attr"] & 0x1F)); sp["_remap"] = True
        self._sel = (A, besoin, racines)
        return self._sel

    def _resout_anim(self, A, e):
        """sous-tables qui se chevauchent : le 1er pas de l'animation e se lit dans ro2 (--ro2) ; animation extraite qui
        commence au même pas, sinon None"""
        assert self.RO2, "--ro2 manquant (animation %s %s à résoudre dans ro2)" % (e["table"], e["anim"])
        if not hasattr(self, "_ro2"): self._ro2 = _lit(self.RO2)
        r = int(e["table"], 16); cible = r + struct.unpack_from("<h", self._ro2, r - 0x1F0000 + 2 * e["anim"])[0]
        for T, t in A["tables"].items():
            for n, an in t["anims"].items():
                if an["cadres"] and int(an["cadres"][0]["adr"], 16) == cible: return {"table": T, "anim": int(n)}
        return None

    def _selection_anims_sfa1(self, dec):
        """SFA1 : objets de classe $06 (sprites) -> classe 00 d'Upper ; sous-type -> classe06[st] = (table, anim) ;
        durées en TICS (upper_fmt : unite="tics", 8 tics = 7 images, arrondi cumulé) ; descripteurs SFA1 (codes / attrs /
        xy) mis au format des sprites ; codes + $400 (banque OBJ du lot) ; palettes 24 + q -> $0F + q (q <= 5), sinon refus.
        Renvoie la même forme que la sélection SFA2 ; les tables converties sont rangées sous "A1:<table>"."""
        A0 = self.A; c06 = A0["classe06"]
        self.anims_non_resolues = []; self.st_refuses = set(); besoin = {}; racines = {}
        A = {"descripteurs": {}, "tables": {}}
        def frame1(p):
            d = A0["descripteurs"][p]
            return {"type": d["type"], "sprites": [dict(code=(c + SFA1_ADD_OBJ) & 0xFFFF, attr=a_, x=x, y=y, banque="obj")
                                                   for c, a_, (x, y) in zip(d["codes"], d["attrs"], d["xy"])]}
        for i, d in enumerate(dec):
            for o in d["objets"]:
                if o["routine"][1:3] != "06": continue
                stp = int(o["routine"][3:5], 16); e = c06[stp]; T = e["table"]
                sq = A0["tables"][T]["anims"].get(str(e["anim"]))
                pals = {a_ & 0x1F for c in (sq or {"cadres": []})["cadres"] for a_ in A0["descripteurs"][c["ptr"]]["attrs"]}
                typ = {A0["descripteurs"][c["ptr"]]["type"] for c in (sq or {"cadres": []})["cadres"]}
                if sq is None or not pals <= set(range(24, 30)) or not typ <= {0, 2, 10}:
                    self.anims_non_resolues.append((d["d4"], stp, T, e["anim"], "palettes %s types %s" % (sorted(pals), sorted(typ))))
                    self.st_refuses.add((i, stp)); continue
                cle = "A1:" + T
                A["tables"].setdefault(cle, {"anims": {}})["anims"][str(e["anim"])] = {
                    "cadres": [dict(duree=c["duree"], drapeaux=c["drap"], ptr=c["ptr"]) for c in sq["cadres"]],
                    "fin": ["reprise", sq.get("reprise", 0)]}
                for c in sq["cadres"]:
                    if c["ptr"] not in A["descripteurs"]:
                        f_ = frame1(c["ptr"])
                        for sp in f_["sprites"]: sp["attr"] = (sp["attr"] & ~0x1F) | (0x0F + (sp["attr"] & 0x1F) - 24)
                        A["descripteurs"][c["ptr"]] = f_
                besoin.setdefault(cle, set()).add(str(e["anim"])); racines.setdefault(i, {})[stp] = (cle, e["anim"])
        self._sel = (A, besoin, racines); self.unite_anims = "tics"
        return self._sel

    def tuiles_upper_sfa1(self, dec):
        """T05 (SFA1 classe $14 -> classe 05 d'Upper) : table de la famille pour le talon adresse-fam de T_6120E0
        (0x10025C) : 3 longs étiquetés (tables d'animations de tuiles des plans s1, s2, s3, index = plan ($E) − 4 / 4),
        tous vers la table s2 (SFA1 n'anime que s2) ; table d'animations d'Upper indexée par le sous-type = n° d'animation
        de `tuiles_s2` ; pas de 8 o vers des blocs (mot0, lignes − 1, colonnes − 1, paires (code − ajout, attr) colonne
        par colonne) ; code de la famille SFA1 (+$D400) moins l'ajout s2 du PORTAGE ($1C00, 0xC9E48), et non celui de
        l'arcade ($6C00) que porte upper_fmt ; durées en tics -> images (upper_fmt)."""
        import upper_fmt as UF
        A0 = self.A; w = self.w; t = A0["tables"]["tuiles_s2"]
        ns = sorted({int(o["routine"][3:5], 16) for d in dec for o in d["objets"] if o["routine"][1:3] == "14"})
        an2 = {}
        for n in ns:
            sq = t["anims"][str(n)]
            an2[str(n)] = {"cadres": [dict(duree=c["duree"], drapeaux=c["drap"], ptr=c["ptr"]) for c in sq["cadres"]],
                           "fin": ["reprise", sq.get("reprise", 0)]}
        self.section("TU05"); a0 = w.ici(); base68 = self.base + a0
        C = UF.Conv("sfa1", {}, set(), 0); C.positions = []; C.L.base = base68
        L = C.L
        for _ in range(3): L.ptr("Ttuiles_s2")
        ancien = UF.AJOUT["s2"]; UF.AJOUT["s2"] = 0x1C00
        try:
            C.table("tuiles_s2", an2, lambda p_: C.bloc(p_, A0["blocs_tuiles"][p_], "s2", ajout_src=SFA1_ADD_S2), unite="tics")
        finally:
            UF.AJOUT["s2"] = ancien
        longs = [pos_ for pos_, e in L.fix if not (isinstance(e, tuple) and e[0] in ("REL", "SRC"))]
        be = C.finit()
        ps2 = bytearray(len(be) + (len(be) & 1))
        for k in range(0, len(be) - 1, 2): ps2[k], ps2[k + 1] = be[k + 1], be[k]
        for q in longs:
            v = struct.unpack_from(">I", be, q)[0]; assert v >= base68, hex(v)
            struct.pack_into("<I", ps2, q, TAG | v)
        w.octets(ps2)
        self.t05_anims = ns

    @staticmethod
    def couche_upper(v):
        """(v4) octet +6 de l'enregistrement = couche de dessin d'Upper ($08 de l'objet traduit) : le moteur (image $09C2F0 :
        TST.B $125(A5) ; MOVE.B $08(A6),D0 ; JMP T(PC,D0.W)) n'a que 2 entrées, 0 et 2 (natifs : 2 = 70 enregistrements de
        classe 00, 0 = 11, ceux du haut de l'écran) ; SFA2 +5 / SFA1 +$B (2 à $0E) : 0 sous 8 (objets du haut), 2 sinon"""
        return 0 if v < 8 else 2

    def objets_upper_sfa1(self, dec):
        """OBJU (SFA1) : création sfa $1BC9A -> enregistrement d'Upper (déduit champ par champ) : +0 classe
        00 << 8 | sous-type, +2 X, +4 Y, +6 ($09) = SFA1 +$B, +9 ($0B) = SFA1 +$A, +8 ($0E) = 0 (la classe 00 d'Upper pose
        $0E = 1), +$C ($18) = $E000 (valeur de presque tous les objets d'Upper et de SFA2 : DÉDUIT, à vérifier en E5),
        reste 0 ; $0D / $0F de SFA1 sans destination. Classe $14 (tuiles s2 -> classe 05) : omise (tables globales par
        plan T_6120E0, reste R3)."""
        blocs = []; self.omis_obj = []; self._selection_anims(dec)
        for i, d in enumerate(dec):
            b = b""
            for o in d["objets"]:
                r = bytes.fromhex(o["brut"]); rout = struct.unpack(">H", r[6:8])[0]
                if rout >> 8 == 0x14:
                    # classe $14 (tuiles s2 animées) -> classe 05 d'Upper : +8 ($0E) = plan 8 (s2), $09 = 0 comme les objets
                    # de classe 05 d'Upper (T_950CE0 : `0500 0170 00b0 0000 0800 …`), sous-type = n° d'animation (T05)
                    x, y = struct.unpack(">HH", r[:4])
                    rec = struct.pack(">HHHBBBBHHh", 0x0500 | (rout & 0xFF), x, y, 0, 0, 8, 0, 0, 0, 0)
                    b += b"".join(struct.pack("<H", v) for v in struct.unpack(">8H", rec)); continue
                if rout >> 8 != 0x06: self.omis_obj.append((d["d4"], "$%02X" % (rout >> 8), o.get("routine"))); continue
                if (i, rout & 0xFF) in self.st_refuses:
                    self.omis_obj.append((d["d4"], "$06 (animation refusée)", o.get("routine"))); continue
                x, y = struct.unpack(">HH", r[:4])
                rec = struct.pack(">HHHBBBBHHh", rout & 0xFF, x, y, self.couche_upper(r[11]), 0, 0, r[10], 0, 0xE000, 0)
                b += b"".join(struct.pack("<H", v) for v in struct.unpack(">8H", rec))
            b += struct.pack("<H", 0xFFFF) + bytes(14)
            blocs.append(b)
        self.table_decalages("OBJU", blocs)

    # classes d'objets reprises telles quelles par une classe générique d'Upper (classes_correspondance)
    CLASSES_UPPER_SFA2 = {"A00": 0x00}

    def objets_upper(self, dec):
        """OBJU : T_950CE0 d'Upper par décor (table biaisée) : enregistrements de 16 o lus par 0x4C1B0, liste terminée par
        un mot négatif. Champs (vue 68K, mots LE dans le lot) d'après les créations d'arcade SFA2 $1EB00 / SFA3 $1A5E8 :
        +0 classe << 8 | sous-type, +2 X, +4 Y, +6 octet ($09) = SFA2 +5, +7 ($3C) = 0, +8 ($0E) = SFA2 +9, +9 ($0B) =
        SFA2 +8, +$A ($1A), +$C ($18) tels quels, +$E ($26) = SFA2 +$F étendu. Les objets d'une classe sans équivalent
        générique sont OMIS et listés (self.omis_obj) ; le sous-type est gardé (index de la table ANIU du décor)."""
        blocs = []; self.omis_obj = []; self._selection_anims(dec)
        for i, d in enumerate(dec):
            b = b""
            for o in d["objets"]:
                r = bytes.fromhex(o["brut"]); cl = self.CLASSES_UPPER_SFA2.get(o.get("classe"))
                stm = self.st_mesure.get((i, o.get("classe"), o.get("sous_type")))   # (v4) classe mesurée -> classe 00
                if cl is None and stm is None: self.omis_obj.append((d["d4"], o.get("classe"), o.get("routine"))); continue
                if stm is None and (i, o.get("sous_type")) in self.st_refuses:
                    self.omis_obj.append((d["d4"], o.get("classe") + " (animation refusée)", o.get("routine"))); continue
                x, y, g4, o5, rout = struct.unpack(">HHBBH", r[:8]); b8, b9 = r[8], r[9]
                wa, wc = struct.unpack(">HH", r[10:14]); bf = r[15]
                assert rout >> 8 == int(o["classe"][1:], 16) or stm is not None, (o["classe"], hex(rout))
                if stm is not None: cl, rout = 0x00, stm
                rec = struct.pack(">HHHBBBBHHh", (cl << 8) | (rout & 0xFF), x, y, self.couche_upper(o5), 0, b9, b8, wa, wc, bf - 0x100 if bf & 0x80 else bf)
                b += b"".join(struct.pack("<H", v) for v in struct.unpack(">8H", rec))     # lot : mots LE (ordre PS2)
            b += struct.pack("<H", 0xFFFF) + bytes(14)                                   # fin : mot négatif en +0
            blocs.append(b)
        self.table_decalages("OBJU", blocs)

    def effets_parallaxe(self, dec):
        """EFFT : rowscroll par décor, 16 o : type u8 (0 = constant +$C0, 1 = sol SFA1 [base $3D8 + 24 lignes, « haut »
        lignes en dégradé, 216 − haut constantes], 2 = sol SFA2 [segments bas / haut / constant / remontée], 3 = vague
        (sinus de Gen, SINU)), division u8 (0 signée, 1 asr), k u16, 4 × u16 (SFA1 : haut ; SFA2 : segments), u16 0.
        PARA : par décor et par plan s1 / s2 / s3, 8 o : pente num u8, dén u8, arrondi u8 (0 bas, 1 haut), exact u8
        (1 = formule lue / écart 0), décalage ou X0 s16, Y0 ou mode s16 (SFA1 s2 : 1 = foule de Charlie). Valeurs MESURÉES
        par les agents d'extraction (--effets, --parallaxe de SFA2 ; gest_s2 / gest_s3 / effet de SFA1)."""
        w = self.w; j1 = self.jeu == "sfa1"
        if not j1:
            E = {c["decor"]: c for c in _tsv(self.f_effets)}            # effets_sfa2.tsv : modele aucun / sol / vague
            PX = {}                                                       # parallaxe_sfa2.tsv : par décor et plan
            for c in _tsv(self.f_parallaxe): PX.setdefault(c["decor"], {})[c["plan"]] = c
        self.section("EFFT")
        for d in dec:
            if j1:
                e = d["effet"]; ef = self.D["effets"].get(e)
                if ef is None: w.u8(0); w.u8(0); w.u16(0); seg = []
                else: w.u8(1); w.u8(0); w.u16(ef["k"]); seg = [ef["haut"]]
            else:
                e = E[d["val"]]; assert e["modele"] in ("aucun", "sol", "vague"), e
                if e["modele"] == "sol":
                    w.u8(2); w.u8(1 if e["division"] == "asr" else 0); w.u16(int(e["k"])); seg = [int(v) for v in e["segments"].split(",")]
                elif e["modele"] == "vague": w.u8(3); w.u8(0); w.u16(0); seg = []
                else: w.u8(0); w.u8(0); w.u16(0); seg = []
            seg = list(seg) + [0] * (4 - len(seg))
            for v in seg[:4]: w.u16(v)
            w.u16(0); w.u16(0)
        self.section("PARA")
        def frac(t):
            n, _, dd = t.partition("/"); return int(n), int(dd or 1)
        for d in dec:
            if j1:
                w.u8(0); w.u8(0); w.u8(0); w.u8(0); w.s16(0); w.s16(0)                      # pas de scroll1 de décor
                g = d["gest_s2"]; w.u8(1); w.u8(1); w.u8(0); w.u8(1); w.s16(g["init_x"]); w.s16(1 if g["mode"] == "charlie" else 0)
                g = d["gest_s3"]; n, dd = frac(g["pente_x"]); w.u8(n); w.u8(dd); w.u8(0); w.u8(1); w.s16(g["x0"]); w.s16(g["y0"])
            else:
                x = PX[d["val"]]
                for pl in ("s1", "s2", "s3"):
                    if pl == "s2": w.u8(1); w.u8(1); w.u8(0); w.u8(1); w.s16(0); w.s16(0); continue
                    q = x[pl]; n, dd = frac(q["pente"])
                    w.u8(n); w.u8(dd); w.u8(1 if q["arrondi"] == "ceil" else 0); w.u8(int(q["exact"]))
                    w.s16(int(q["decalage"])); w.s16(0)

    # ------------------------------------------------------------------ animations
    def animations(self):
        A = self.A; w = self.w; j1 = self.jeu == "sfa1"
        tables = A["tables"]
        # cibles : blocs de tuiles, entrées de palette (+ couleurs), descripteurs
        blocs = A["blocs_tuiles"] if j1 else A["blocs"]
        plan_bloc = {}
        for tk, t in tables.items():
            m = t.get("moteur") or ("tuiles_s2" if tk == "tuiles_s2" else "palette" if tk == "palettes" else "sprite")
            if m.startswith("tuiles"):
                for an in t["anims"].values():
                    for f in an["cadres"]: plan_bloc[f["ptr"]] = int(m[-1])
        self.section("BLOC")
        for k, b in blocs.items():
            w.aligne(4); w.etiquette(("cible", k)); p = plan_bloc[k]
            w.u32(ro(k)); w.u16(b["lignes"]); w.u16(b["colonnes"]); w.u16(b["mot0"]); w.u8(p)
            if j1:
                paires = list(zip(b["codes"], b["attrs"]))
                w.u8(0); w.u16(len(paires))
                for c, a in paires: w.u16(self.code_famille(p, c)); w.u16(a)
            else:
                w.u8(0); w.u16(len(b["paires"]))
                for c, a in b["paires"]: w.u16(self.code_famille(p, c)); w.u16(a)
        # couleurs (32 o, dédoublonnées)
        entrees = A["palettes"] if j1 else A["entrees_palette"]
        coul = {}
        for v in entrees.values():
            for e in v: coul.setdefault(tuple(e["couleurs"]), len(coul))
        self.section("COUL")
        for c, i in coul.items():
            w.etiquette(("coul", i))
            for x in c: w.u16(x)
        self.section("PALE")
        for k, v in entrees.items():
            w.aligne(4); w.etiquette(("cible", k)); w.u32(ro(k)); w.u16(len(v)); w.u16(0)
            for e in v:
                if j1:
                    w.u16(int(e["dest"][1:], 16)); w.u16(e["banque"]); w.u32(ro(e["source"]))
                    w.ptr(("coul", coul[tuple(e["couleurs"])])); w.u16({"s1": 1, "s2": 2, "s3": 3}[e["plan"]]); w.u16(e["pal"])
                else:
                    w.u16(e["dest"]); w.u16(e["banque"]); w.u32(e["source"])
                    w.ptr(("coul", coul[tuple(e["couleurs"])])); w.u16(0); w.u16(0)
        # descripteurs : type, n sprites résolus (code OBJ relatif à la banque, attr, x, y), puis mots d'origine (SFA2)
        self.section("DESC")
        for k, d in A["descripteurs"].items():
            w.aligne(4); w.etiquette(("cible", k)); w.u32(ro(k)); w.u16(d["type"])
            if j1:
                n = len(d["codes"]); w.u16(n); w.u16(d["total"]); w.u16(d["pos"])
                w.u16(d["attr"] if "attr" in d else 0xFFFF); w.u16(0)
                for c, a, (x, y) in zip(d["codes"], d["attrs"], d["xy"]):
                    w.u16(self.code_obj("obj", (c + SFA1_ADD_OBJ) & 0xFFFF)); w.u16(a); w.s16(x); w.s16(y)
            else:
                sp = d["sprites"]; w.u16(len(sp)); w.u16(0); w.u16(0); w.u16(0xFFFF); w.u16(len(d["mots"]))
                for s in sp:
                    b = s.get("banque", "e249")
                    w.u16(self.code_obj(b, s["code"]) | (0x8000 if "banque" in s else 0)); w.u16(s["attr"]); w.s16(s["x"]); w.s16(s["y"])
                for m in d["mots"]: w.u16(m)
        # séquences : en-tête 8 o (n cadres, fin, valeur) + cadres de 16 o
        #   cadre : durée u16, drapeaux u16, cible (ptr), dx s16, dy s16, origine u32 (adresse ro ; 0 si inconnue)
        #   fin : 0 = reprise au cadre n° valeur (SFA1), 1 = boucle au cadre n°, 2 = saut (valeur = ptr vers un cadre),
        #         3 = tenu ; bit 8 : cadres à dx/dy (tuiles SFA2)
        self.section("SEQS")
        adr_cadre = {}
        def seq(cle, an):
            w.aligne(4); w.etiquette(cle)
            fin = an.get("fin"); dxy = any("dx" in f for f in an["cadres"])
            w.u16(len(an["cadres"]))
            if fin is None: code, val = 0, an["reprise"]
            elif fin[0] == "boucle": code, val = 1, fin[1]
            elif fin[0] == "saut": code, val = 2, None
            elif fin[0] == "tenu": code, val = 3, 0
            else: raise ValueError(fin)
            w.u16(code | (0x100 if dxy else 0))
            if code == 2: self.sauts.append((w.ici(), fin[1])); w.u32(0)
            else: w.u32(val)
            for i, f in enumerate(an["cadres"]):
                if "adr" in f: adr_cadre[f["adr"]] = (cle, i, w.ici())
                w.u16(f["duree"]); w.u16(f["drap"] if j1 else f["drapeaux"])
                w.ptr(("cible", f["ptr"]) if f["ptr"] in self.cibles else None)
                if f["ptr"] not in self.cibles: self.ptr_bruts.append((w.ici() - 4, f["ptr"]))
                w.s16(f.get("dx", 0)); w.s16(f.get("dy", 0)); w.u32(ro(f.get("adr", 0)))
        self.cibles = set(blocs) | set(entrees) | set(A["descripteurs"]); self.sauts = []; self.ptr_bruts = []
        for tk, t in tables.items():
            for ak, an in t["anims"].items(): seq(("seq", tk, ak), an)
        if not j1:
            for lk, l in A["listes_palette"].items(): seq(("lpal", lk), l)
        for pos, cible in self.sauts:
            assert cible in adr_cadre, cible
            cle, i, p = adr_cadre[cible]; struct.pack_into("<I", w.b, pos, TAG | (self.base + p))
        assert not self.ptr_bruts, self.ptr_bruts[:5]
        # TABL : par table 16 o : origine, moteur u8, rythme u8, n anims u16, ptr vers les ptr de séquences, taille du cadre
        self.section("TABL")
        for tk, t in tables.items():
            m = t.get("moteur") or ("tuiles_s2" if tk == "tuiles_s2" else "palette" if tk == "palettes" else "sprite")
            w.etiquette(("table", tk))
            w.u32(ro(t.get("ro1") or t.get("ro2"))); w.u8(MOTEURS[m]); w.u8(1 if j1 else 0); w.u16(len(t["anims"]))
            w.ptr(("tptr", tk)); w.u16(t.get("taille_cadre", 0)); w.u16(0)
        for tk, t in tables.items():
            w.etiquette(("tptr", tk))
            for ak in t["anims"]: w.ptr(("seq", tk, ak))
        # NOMA : n° d'animation de chaque séquence (clés du JSON : « 0 », « 1 »… ; contrôle de l'ordre)
        self.section("NOMA")
        for tk, t in tables.items():
            for ak in t["anims"]: w.u16(int(ak))
        if not j1:
            self.section("LPAL")      # listes de palettes (canaux sans table de tête) : origine, ptr séquence
            for lk in A["listes_palette"]: w.u32(ro(lk)); w.ptr(("lpal", lk))
            # CLAS : classe -> rythme (0 image, 1 tic, 2 une image sur deux) ; SOUS : sous-types de la classe 0
            self.section("SOU0")
            st = A["classe0"]["sous_types"]; w.u16(len(st)); w.u16(0)
            for s in st: w.u16(s["anim"]); w.u16(0); w.ptr(("table", s["table"]))
            self.section("FIXE")      # cadres fixes (posés par le gestionnaire, hors tables)
            for k, c in A["cadres_fixes"].items():
                w.u32(ro(k)); w.u16(c["duree_ro2"]); w.u16(c["drapeaux_ro2"]); w.ptr(("cible", c["ptr"]))
            self.section("SINU")      # sinus de Gen (256 mots)
            for v in A["sinus_gen"]["valeurs"]: w.s16(v)
        else:
            self.section("SOU0")      # sous-types de la classe $06 : table, anim, a
            st = A["classe06"]; w.u16(len(st)); w.u16(0)
            for s in st: w.u16(s["anim"]); w.u16(s["a"]); w.ptr(("table", s["table"]))

    def classes(self):
        """CLAS : rythme par classe (SFA2) ; SFA1 : tout par tic"""
        self.section("CLAS")
        if self.jeu == "sfa2":
            cl = self.A["classes"]; self.w.u16(len(cl)); self.w.u16(0)
            for k in cl:
                self.w.u8(ord(k[0])); self.w.u8(int(k[1:], 16)); self.w.u8(RYTHME_CLASSE_SFA2.get(k, 0)); self.w.u8(0)
        else:
            self.w.u16(0); self.w.u16(0)

    # ------------------------------------------------------------------ reste (annexe TLV : nombres dans le lot)
    def reste(self):
        D = copy.deepcopy(self.D); A = copy.deepcopy(self.A)
        for d in D["decors"][:self.nb]:
            for k in ("type_s1", "type_s2", "type_s3", "liste_s1", "liste_s2", "liste_s3", "liste_s2_suite", "pal_s1", "pal_s2",
                      "pal_s3", "pal_spr", "pal_obj24", "pal_obj0", "cpsb"):
                d.pop(k, None)
            for o in d["objets"]: o.pop("brut")
        for t in A["tables"].values():
            t.pop("anims"); t.pop("moteur", None); t.pop("taille_cadre", None); t.pop("ro1", None); t.pop("ro2", None)
        for k in ("blocs_tuiles", "palettes", "descripteurs", "classe06") if self.jeu == "sfa1" else ("blocs", "entrees_palette", "descripteurs"):
            A.pop(k)
        if self.jeu == "sfa2":
            for l in A["listes_palette"].values(): l.pop("cadres"); l.pop("fin")
            A["classe0"].pop("sous_types")
            for c in A["cadres_fixes"].values():
                for k in ("duree_ro2", "drapeaux_ro2", "ptr"): c.pop(k)
            A["sinus_gen"].pop("valeurs")
        chaines = []
        tD = tlv_ecrit(D, chaines); tA = tlv_ecrit(A, chaines)
        self.section("ANXD"); self.w.u32(len(tD)); self.w.octets(tD)
        self.section("ANXA"); self.w.u32(len(tA)); self.w.octets(tA)
        self.chaines = chaines

    # ------------------------------------------------------------------ assemblage
    def construit(self):
        w = self.w
        w.octets(b"HSFADC01"); w.u16(2 if self.v2 else 1); w.u16(FAMILLE[self.jeu]); w.u16(self.nb); w.u16(1 if self.jeu == "sfa1" else 0)
        w.ptr(("fin",)); w.u32(self.obj_code); w.u16(self.ajout[1]); w.u16(self.ajout[2]); w.u16(self.ajout[3]); w.u16(self.biais)
        pos_n = w.ici(); w.u16(0); w.u16(0)
        pos_dir = w.ici()
        self.n_rep = 48 if self.v2 else 40                          # v2 : répertoire de 48 sections
        for _ in range(self.n_rep): w.octets(b"\0" * 4); w.u32(0)  # répertoire : n × (nom 4 o, ptr)
        self.banque_obj()
        self.section("ORNG")      # banque OBJ : rangée -> (banque d'origine 0 = obj/e249, 1 = e226 ; rangée d'origine)
        self.w.u16(len(self.rangs)); self.w.u16(0)
        for b, r in self.rangs: self.w.u16(1 if b == "e226" else 0); self.w.u16(r)
        self.plans(); self.animations(); self.classes(); self.reste()
        w.aligne(16); w.etiquette(("fin",))
        assert len(self.sections) <= self.n_rep
        w.poke16(pos_n, len(self.sections))
        for i, s in enumerate(self.sections):
            w.b[pos_dir + 8 * i:pos_dir + 8 * i + 4] = s.encode()
            w.fix.append((pos_dir + 8 * i + 4, ("sec", s)))
        return w.fin()


def ecrit(p, d):
    """fichier de sortie : octets tels quels, texte en UTF-8 avec fins de ligne \\n (mêmes octets sous Windows)"""
    if isinstance(d, str): d = d.encode("utf-8")
    with open(p, "wb") as f: f.write(d)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("jeu", choices=("sfa1", "sfa2")); ap.add_argument("entrees"); ap.add_argument("sortie")
    ap.add_argument("--ro2", help="module ro2 décompressé (SFA2)")
    ap.add_argument("--effets", default=EFFETS_DEFAUT, help="(SFA2) rowscroll par décor, section EFFT (défaut : %(default)s)")
    ap.add_argument("--parallaxe", default=PARALLAXE_DEFAUT, help="(SFA2) parallaxes X, section PARA (défaut : %(default)s)")
    ap.add_argument("--inits", default=INITS_DEFAUT, help="(SFA2, --v2 / --greffe) départ des plans s1 / s3, INI1 / INI3 (défaut : %(default)s)")
    ap.add_argument("--classes", default=CLASSES_DEFAUT, help="table des classes relevées (défaut : %(default)s)")
    ap.add_argument("--base", default=None, help="adresse 68K du lot dans la zone (défaut : plan de place)")
    ap.add_argument("--obj-code", default=None, help="1er code OBJ de la banque des sprites de décor (adresse graphique / 128)")
    ap.add_argument("--ajout", default="0,0x1C00,0", help="ajout du moteur d'Upper au code des plans s1,s2,s3")
    ap.add_argument("--v2", action="store_true", help="lot version 2 : tables biaisées, CEL1 (attr, code), TYP1/C174/C176, codes OBJ locaux")
    ap.add_argument("--greffe", action="store_true", help="lot lu par la greffe : --v2 + section CEL1 alignée sur 64 o")
    a = ap.parse_args()
    if a.greffe: a.v2 = True
    PLAN = {"sfa1": (0x537300, 0x4D50000 // 128), "sfa2": (0x550000, 0x2B50000 // 128)}   # lot v1 (étude)
    if a.v2: PLAN = {"sfa1": (0x537300, 0xA000), "sfa2": (0x552000, 0x8000)}            # = decors_lots.LOTS de la greffe ; codes LOCAUX, emplacement 0
    base = int(a.base, 16) if a.base else PLAN[a.jeu][0]
    obj = int(a.obj_code, 16) if a.obj_code else PLAN[a.jeu][1]
    aj = [int(x, 16) if x.startswith("0x") else int(x) for x in a.ajout.split(",")]
    C = Convertisseur(a.jeu, a.entrees, base, {1: aj[0], 2: aj[1], 3: aj[2]}, obj, a.v2, a.ro2, a.effets, a.parallaxe,
                      a.inits, a.classes, a.greffe)
    lot = C.construit()
    if a.greffe and "CEL1" in C.sections: assert (base + C.w.lab[("sec", "CEL1")]) % 64 == 0, "CEL1 non alignée sur 64"
    BUDGET = {"sfa1": 0x552000, "sfa2": 0x5D4000}                            # = decors_lots.LOTS (fin de budget) ; $5D4000 = fin de la zone
    if a.v2:
        assert base + len(lot) <= BUDGET[a.jeu], "lot %s v2 de %d o : fin $%06X > budget $%06X" % (a.jeu, len(lot), base + len(lot) - 1, BUDGET[a.jeu] - 1)
    os.makedirs(a.sortie, exist_ok=True)
    ecrit(os.path.join(a.sortie, "%s_lot.bin" % a.jeu), lot)
    ecrit(os.path.join(a.sortie, "%s_obj.bin" % a.jeu), C.obj_bin)
    ecrit(os.path.join(a.sortie, "%s_annexe_chaines.json" % a.jeu), json.dumps(C.chaines, ensure_ascii=False))
    lab = C.w.lab; secs = C.sections + ["fin"]
    lignes = ["%s : lot %d o en $%06X-$%06X (étiqueté $%08X) ; banque OBJ %d o (%d rangées de 16 tuiles), 1er code $%05X" % (
        a.jeu, len(lot), base, base + len(lot) - 1, TAG | base, len(C.obj_bin), len(C.rangs), obj)]
    for i, s in enumerate(C.sections):
        d = lab[("sec", s)]; f = lab[("sec", C.sections[i + 1])] if i + 1 < len(C.sections) else lab[("fin",)]
        lignes.append("  %s  +$%05X  %7d o" % (s, d, f - d))
    if a.v2 and getattr(C, "omis_obj", None) is not None:                     # objets sans classe générique d'Upper
        ecrit(os.path.join(a.sortie, "%s_objets_omis.tsv" % a.jeu),
              "decor_d4\tclasse\troutine\n" + "".join("%s\t%s\t%s\n" % t for t in C.omis_obj))
        lignes.append("  objets omis (classe sans équivalent générique) : %d -> %s_objets_omis.tsv" % (len(C.omis_obj), a.jeu))
        if getattr(C, "anims_non_resolues", None):
            lignes.append("  animations A00 refusées (palette > 5, type 4, saut, ou sous-tables qui se chevauchent) : %s" % C.anims_non_resolues)
    ecrit(os.path.join(a.sortie, "%s_lot.txt" % a.jeu), "\n".join(lignes) + "\n")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
