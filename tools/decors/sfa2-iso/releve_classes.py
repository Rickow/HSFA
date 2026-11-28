#!/usr/bin/env python3
"""releve_classes.py (decors_e2 E3, 23/11/2026) — OUTIL D'ATELIER, jamais lancé par le constructeur. Son ENTRÉE est un relevé
fait sur l'ARCADE SFA2 sous MAME (sfa2u, ROM d'arcade ; lua/anim_sfa2.lua de l'atelier decors_sfa2_iso) : outil de MESURE
accepté (décision du 23/11, ATTENTES) ; seuls des NUMÉROS en sortent (décor, classe, sous-type, table, animation), versés au
dépôt dans tools/decors/integration/classes_mesurees.tsv, que le convertisseur LIT (il ne lance jamais ce relevé).
Table « objets à gestionnaire » d'UN décor, tirée d'un RELEVÉ CHRONO de l'arcade (MAME : lua/anim_sfa2.lua
ou anim2.lua de SFA1, lignes « o k pool fente actif classe sous cadre durée x y ») : pour chaque objet de décor de classe SANS
équivalent générique d'Upper (tout sauf A00), l'animation qu'il joue en boucle pendant la fenêtre du relevé (combat, caméra
fixe). Un cadre d'arcade est ramené au module PS2 par le décalage de sa table (json des animations : « arcade » / « ro2 » de
chaque table, mêmes données relogées) ; l'objet est RÉSOLU si tous ses cadres vus sont des pas d'une SEULE animation de la
table. Sinon NON RÉSOLU (plusieurs animations = comportement à événement, cadre hors table, objet jamais vu).
Usage : releve_classes.py JEU D4 CHRONO ANIMS_JSON DECORS_JSON [--sortie classes.tsv (ajout)]
  -> lignes au format de classes_mesurees.tsv sur la sortie standard, puis « # non résolus : ... »."""
import sys, json, collections, argparse, time
ap = argparse.ArgumentParser(); ap.add_argument("jeu"); ap.add_argument("d4"); ap.add_argument("chrono"); ap.add_argument("anims")
ap.add_argument("decors"); a = ap.parse_args()
A = json.load(open(a.anims, encoding="utf-8")); D = json.load(open(a.decors, encoding="utf-8"))
dec = [d for d in D["decors"] if d.get("d4") == a.d4]; assert len(dec) == 1, "décor %s : %d entrées" % (a.d4, len(dec)); dec = dec[0]
# cadres (pas) de chaque animation, en adresses du module ; décalage arcade -> module par table
pas = {}; dec_tab = {}
for T, t in A["tables"].items():
    dec_tab[T] = int(t["ro2"], 16) - int(t["arcade"].lstrip("$"), 16)
    for n, an in t["anims"].items():
        for c in an["cadres"]: pas.setdefault(int(c["adr"], 16), set()).add((T, int(n)))
# objets du relevé : (pool, fente, classe, sous) -> cadres d'arcade vus
vus = collections.defaultdict(set)
for l in open(a.chrono, encoding="utf-8", errors="replace"):
    p = l.split()
    if not p or p[0] != "o" or len(p) < 11: continue
    _, k, pool, fente, actif, cls, sub, cadre = p[:8]
    if actif == "00": continue
    vus[(pool, int(cls, 16), int(sub, 16))].add(int(cadre, 16) & 0xFFFFFF)
lignes, non = [], []
for o in dec["objets"]:
    cl = o.get("classe") or ""
    if cl == "A00" or not cl: continue
    pool, ncl, st = cl[0], int(cl[1:], 16), o.get("sous_type")
    cad = set().union(*[v for (pl, c, s), v in vus.items() if pl == pool and c == ncl and s == st]) if any(
        pl == pool and c == ncl and s == st for (pl, c, s) in vus) else set()
    if not cad: non.append("%s/%d (jamais vu)" % (cl, st)); continue
    # (23/11, relecture) ancre de l'objet DÉPENDANTE DE LA CAMÉRA : la formule de pose de l'arcade ($13028, decors_sfa2_iso
    # RAPPORT §7) ajoute $144(A6) à X quand l'octet $8 de l'objet (octet 9 de l'enregistrement) vaut 4 ou moins ; le
    # gestionnaire le calcule à chaque image (sur $64 : 3 petits objets B03 près du soleil) : un relevé à caméra fixe ne le voit pas
    if bytes.fromhex(o["brut"])[9] <= 4:
        non.append("%s/%d (ancre dépendante de la caméra : octet 9 = %d <= 4, + $144(A6))" % (cl, st, bytes.fromhex(o["brut"])[9])); continue
    cands = None
    for c in cad:
        m = set()
        for T, dlt in dec_tab.items(): m |= pas.get(c + dlt, set())
        cands = m if cands is None else cands & m
    if not cands or len(cands) != 1:
        non.append("%s/%d (%s)" % (cl, st, "plusieurs animations ou cadre hors table : %d cadres vus, candidates %s" % (len(cad), sorted(cands or []))))
        continue
    (T, n), = cands
    lignes.append("%s\t%s\t%s\t%d\t%s\t%d\treleve_classes.py %s sur %s (arcade sfa2u sous MAME) : %d cadres vus ($%06X-$%06X), boucle de l'animation %d de %s" % (
        a.jeu, a.d4, cl, st, T, n, time.strftime("%d/%m/%Y"), a.chrono.split("/")[-1], len(cad), min(cad), max(cad), n, T))
for l in sorted(set(lignes)): print(l)
print("# non résolus : %s" % (", ".join(non) or "aucun"))
