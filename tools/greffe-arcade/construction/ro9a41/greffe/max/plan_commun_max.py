#!/usr/bin/env python3
"""(L2 des MAX dans la greffe) plan_commun_max : place des tuiles d'habillage MAX (max_portraits_gfx puis max_plus_gfx :
portraits, noms, bandeaux, HUD), partagé par fait_gfx_max.py (tuiles, tables) et la préparation / l'intégration (codes des
frames et des tables d'Hyper).

Méthode d'Upper MAX (tables seulement, aucun talon de rendu) : EMPLACEMENT 1 (plan2), comme le « plan2 prolongé » d'Upper.
plan2 de la greffe est plein (65 536 entrées : Hyper $0000-$5AFF, puis les tuiles des plans d'Upper) ; la suite
$B570-$FFFF (19 088 entrées) n'est portée par AUCUNE frame du module d'Upper (r/outils/recense_plan2_upper.py) et n'a été
dessinée dans aucun essai (recensement dynamique : 85 fins, 40 décors, VERSUS ; r/outils/libres_plan2.py ; les fins de
$21 / $22 / $23 Z3 emploient $B3D0-$B560) : non vue par 125 essais, NON PROUVÉE libre. Les tuiles MAX y sont placées
depuis P2_BASE = $D000 (en haut : 12 288 places pour 10 391 tuiles des 4 persos, 6 800 entrées intactes au-dessus de
$B560), local = P2_BASE + rang. Base déplaçable par cette SEULE constante (la préparation la lit ici). Le code porté par une frame ou une table d'Hyper vaut
local - $1000 (les routines de rendu d'Hyper ajoutent $1000). Correspondance AFFINE (rang = g - G0), ne dépend que du cache
de la session MAX (régénéré depuis l'ISO). Les aperçus de sélection vont en emplacement 0 (f545 prolongée, comme Upper).
Aucune donnée de jeu : seulement des rangs."""
import os
P2_BASE = 0xD000
P2_FIN = 0x10000

def local(g, G0): return P2_BASE + g - G0
def code(g, G0): return local(g, G0) - 0x1000          # code d'une frame / d'une table d'Hyper (rendu : + $1000)

def plan(n_portraits, n_plus):
    """-> liste (local, source, rang) ; source = 'portraits' (max_portraits_gfx) ou 'plus' (max_plus_gfx)"""
    L = [(P2_BASE + d, 'portraits', d) for d in range(n_portraits)] + [(P2_BASE + n_portraits + d, 'plus', d) for d in range(n_plus)]
    assert P2_BASE + n_portraits + n_plus <= P2_FIN, 'plan2 : %d tuiles MAX pour %d places' % (n_portraits + n_plus, P2_FIN - P2_BASE)
    return L

# (L3, pas 4, 22/11) POSE FINALE DU GÉNÉRIQUE des MAX (acteur $4E/00, listes $E / $F de T_674C00, rang = id ; session MAX :
# converti/pose_generique_max.s, MAXPOSE_xx -> pas de 8 o et frame FDxx_n du décor de la fin, codes LOCAUX de l'emplacement 4).
# Upper MAX force l'emplacement 4 par un talon sur le site de la classe $4E (chemin commun : interdit dans la greffe). Ici la
# frame est RECOPIÉE avec des codes de l'EMPLACEMENT 1 (celui que l'acteur $4E emploie pour tous) : places fixes de plan2
# en haut de la suite libre, un bloc FIXE par rang (POSE_PLACES : 38 / 161 / 138 / 139 / 102 tuiles mesurées le 22/11, arrondies
# au-dessus), dont l'entrée vaut la tuile globale de la table des décors de la fin (fait_gfx_max) ; code de la frame = place -
# POSE_DELTA (0, voir plus bas). Les tuiles d'habillage (plan()) doivent finir sous POSE_BASE.
POSE_PLACES = ((0x26, 48), (0x27, 176), (0x2D, 144), (0x2E, 144), (0x3D, 112))
POSE_BASE = P2_FIN - 640
# code porté par la frame = place - POSE_DELTA (rendu des objets du module des fins, frame de type 2 : index de plan2 = code) ;
# essais du 22/11 sur la fin d'Eagle (captures contre E5) : delta $1000 (règle des tables d'Hyper) et $1C00 (portraits de type 8
# d'Upper MAX) dessinent d'autres tuiles ; delta 0 dessine la pose (captures 264-271 = E5)
POSE_DELTA = 0
def pose_place(rang, j):
    d = POSE_BASE
    for r, n in POSE_PLACES:
        if r == rang:
            assert j < n, 'pose du générique $%x : plus de %d tuiles' % (rang, n)
            return d + j
        d += n
    raise AssertionError('pose du générique : rang $%x inconnu' % rang)

def poses_generique(converti, blocs):
    """{rang : dict(pas=4 octets, frame=nom, en_tete=4 mots, pos=nom des positions, codes=[...], attrs=[...])} lus dans
    converti/pose_generique_max.s et blocs/decor_fin_*_upper.s de la préparation (texte assembleur, aucune donnée de jeu ici)"""
    import re, glob
    t = open(os.path.join(converti, 'pose_generique_max.s'), encoding='utf-8').read()
    src = ''.join(open(f, encoding='utf-8', errors='replace').read() for f in sorted(glob.glob(os.path.join(blocs, 'decor_fin_*_upper.s'))))
    out = {}
    for m in re.finditer(r"^MAXPOSE_([0-9A-F]{2}):[^\n]*\n\s+dc\.b\s+([^\n;]+)\n\s+dc\.l\s+(\w+)", t, re.M):
        rang = int(m.group(1), 16); fr = m.group(3)
        pas = bytes(int(x.strip().lstrip('$'), 16) for x in m.group(2).split(','))
        f = re.search(r"^%s:\n\s+dc\.w\s+([^\n;]+)\n\s+dc\.w\s+\((\w+)\)&\$FFFF[^\n]*\n((?:\s+dc\.w\s+\$[0-9a-fA-F]+,\s*\$[0-9a-fA-F]+[^\n]*\n)+)" % fr, src, re.M)
        assert f, 'frame %s absente des décors de fin de la préparation' % fr
        et = [int(x, 0) for x in f.group(1).split(',')]
        cs = re.findall(r"dc\.w\s+\$([0-9a-fA-F]+),\s*\$([0-9a-fA-F]+)", f.group(3))
        assert len(pas) == 4 and et[0] == 2 and et[1] == len(cs), 'frame %s : forme inattendue (%s, %d codes)' % (fr, et, len(cs))
        out[rang] = dict(pas=pas, frame=fr, en_tete=et, pos=f.group(2), codes=[int(a, 16) for a, b in cs], attrs=[int(b, 16) for a, b in cs])
    return out
