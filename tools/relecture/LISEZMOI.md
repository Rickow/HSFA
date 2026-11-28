# Boîte à outils du relecteur (`tools/relecture/`)

Outils en lecture seule pour la relecture indépendante d'une construction de la greffe (procédure : `work/CARTE/CARTE.md`
§6, liste de contrôle du relecteur). Ceux qui désassemblent demandent `capstone` (≥ 5) : lancer avec le venv du projet
(`~/hsfa/venv/bin/python`). CONSTRUCTION = chemin d'une construction, ou nom d'une copie figée de
`work/greffe_arcade/constructions` (`ro9a45` ou `ro9a45_fige`, avec `HSFA_WORKSPACE` posé).

| outil | question à laquelle il répond | usage |
|---|---|---|
| `dis_image.py` | que contient l'image 68K figée à cette adresse ? | `dis_image.py CONSTR ADR N` (N instructions) ; `CONSTR find HEX` (motif) ; `CONSTR hex ADR N` (octets) |
| `cmp_cartes.py` | deux constructions ont-elles les mêmes instructions, bloc d'origine par bloc d'origine (texte neutralisé ET longueur), quand le code a bougé ? | `cmp_cartes.py A B` (dossiers de construction) |
| `union_lots.py` | le lot consolidé K est-il exactement l'union des lots relus, octet par octet (image et fichiers communs) ? recouvrements, conflits | `union_lots.py BASE K NOM1=A1[:BASE1] NOM2=A2[:BASE2] …` ; code 0 = union exacte |
| `cycles_talon.py` | combien de cycles 68000 coûte ce talon, chemin par chemin, sur les mots PRODUITS ? | `cycles_talon.py CONSTR NOM:ADR:DÉCISIONS …` (T / N par branchement conditionnel ; `DETAIL=1`) ; une forme inconnue est refusée |
| `fin_talons.py` | chaque talon finit-il par RTS / RTE / RTR / JMP / BRA, sans tomber dans le code suivant ? | `fin_talons.py CONSTR DÉBUT-FIN[,…] [--entrees ADR,…]` ; entrées = cibles des JMP / JSR abs.L ; code 1 si alerte |
| `image68k.py` | (module commun : lecture de l'image et des blocs `b9/ext_*.bin`, désassembleur) | `import image68k` |

Repères :
- Cycles : règle du 17/11 — un talon sur un chemin commun doit être à cycles égaux au chemin d'origine (56 cycles ont
  décalé 10 fins sur 85). Les cycles de `CONV_A0` eux-mêmes sont calculés dans la construction par
  `portraits_v2_intro._cycles_conv` (`tools/greffe-arcade/construction/ro9a41/greffe/etape3/`).
- Témoins (22/11, ro9a45_fige) : `cycles_talon.py ro9a45 fleche:87728:TT` = 114 cycles (valeur des plaques) ;
  `fin_talons.py ro9a45 800-1000` = 16 entrées, 0 alerte ; même image avec le RTS de `$000B18` remplacé par un NOP :
  ALERTE « tombe dans l'entrée $000B1A ».
- Pour comparer des parties jouées, voir le banc unique (`tools/bancs/banc_ref.py`) : `--listes` (liste d'objets image
  par image), `--pile` (marge de pile des 16 tâches), `--sonde LUA`.
