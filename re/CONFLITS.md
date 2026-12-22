# Conflits de zones connus (mis à jour le 2026-12-22)

Trois parties : ce qui compte aujourd'hui pour **Hyper + Arcade refait** (§ 1), l'état de la liste automatique (§ 2), puis
les conflits de l'ancienne construction (§ 3 et suivants, gardés pour mémoire). Quand un conflit est réglé : corriger
`allocations.tsv`, relancer `python3 re/outils/zones.py --verifie`, puis mettre à jour la ligne ici.

## 1. Hyper + Arcade refait : conflits ouverts (relevé du 2026-12-22)

Relevé complet, 64 lignes dont 13 fortes : `<workspace>/work/repasse_plan/conflits.tsv` (numéros C-01 à C-64, sans rapport
avec les numéros de défauts « C-nn » du journal). Mesures sur la construction 94dfb7d9 (dépôt : 8734c1e), avant le lot « tests perdus ». Ici, les 13 fortes et
ce qui a changé depuis.

| n° | donnée | qui se la dispute | situation | contrôle | statut |
|---|---|---|---|---|---|
| C-01 | image `$3A0000-$3BFFFF` | code des MAX ; détours de l'Arcade | l'ancienne version réservait la plage aux MAX (D3) ; la zone des détours refaite `$3BC000-$3BFFFF` est dedans | la zone des détours doit être vide à la construction ; rien pour le code MAX | MESURÉ, à décider avant les MAX |
| C-04 | table des adresses de code, `$640000`, 16 384 places | tous les lots de code | 77 % pleine, 92 % une fois le lot 1 copié (SIMULÉ). **Ne coûte presque rien en jeu** : 148 recherches en 123 960 images, 934 cycles au pire. À plus de 16 384 clés, la construction ne finit pas (LU) | aucun | fort sur la place, pas sur la vitesse |
| C-13 | codes de tuiles `$D000-$FFEF`, emplacement 1 (2e plan) | Arcade ; MAX ; fonds PSP | table remplie d'office par les plans d'Upper : « pleine » ne veut pas dire employée (10 117 codes sur 42 240 portés par les images relevées) ; pas prouvée libre | arrêt si le 2e plan d'Hyper change de taille ; rien sur l'écrasement | MESURÉ |
| C-18 | bases des plans `$804200-$804205`, couches | Arcade ; VERSUS ; décors ; fins ; menus | chaque jeu croit ses tuiles en place | règle R1, détecteur de conflits | tenu par R1, à étendre aux fins et aux décors importés |
| C-20 | `$102` / `$103` / `$116` / `$117` du joueur | Arcade ; versions ; MAX ; fins | perso de base chez Upper, numéro étendu chez Hyper | règle R4 ; une lecture non déclarée arrête la construction | MESURÉ ; 10 lectures connues fausses, déclarées |
| C-21 | joueurs 3 et 4 : `$D03` / `$1103` contre `$D17` / `$1117` | combats à deux adversaires ; fins | la scène écrit les uns, le détour « ids » recopie les autres : deux Ryu au lieu de Juli et Juni, combat sans fin | déclarés « connus » | MESURÉ, à corriger avec ces combats |
| C-23 | numéros de perso `$26` / `$27` / `$2D` / `$2E` | MAX ; grille d'Hyper | `$26-$29` = cases « ? » de la grille ; `$27` garde d'anciennes valeurs de Juli dans 31 tables | aucun | décidé (D1 revue, § 5) ; contrôle à écrire |
| C-25 | faux numéros `$28-$2C` | MAX ; fins | entrées 40 à 44 des tables agrandies, lues par le jeu d'origine ; une valeur posée là a déjà cassé une fin d'Upper avec MAX | aucun | MESURÉ (Upper avec MAX) |
| C-26 | tables par numéro de perso à 40 entrées | MAX ; versions ; fins | 82 tables débordées par `$2D` / `$2E`, 72 sûres (environ 29 Ko), 10 à lire | proposé, pas écrit | MESURÉ |
| C-41 | place vide lue à la place d'une variable d'Upper | tout code copié | 4 fautes déjà trouvées (`$C3BE`…) ; à refaire à chaque ajout de code | recherche à la main | MESURÉ |
| C-53 | valeurs prises pour des adresses au déplacement des données | corrections du traducteur ; fins ; MAX | Kikosho de Chun-Li (4 jeux) et 3 explosions des fins d'Upper : corrigés (e033b51, clé `CASES_NOMBRES`). Toute nouvelle table copiée peut en amener | **arrêt** : `cases_nombres.py` et `registres/cases_nombres.tsv` | corrigé pour les cas connus, risque gardé pour les fins et les MAX |
| C-55 | traducteur commun | les 4 jeux et toutes les marches | une correction change les octets de SFA3, Upper, Hyper et du jeu refait ; les copies d'Upper en héritent | clés à 0 pour les jeux figés | MESURÉ |
| C-64 | ce registre lui-même | tous | aucune cible propre au jeu refait : ses lignes sont rangées sous `ext_ro9`, `image68k_ro9`, `ram68k_ro9`… avec celles d'Hyper seul ; `occupation.tsv` décrit l'ancienne construction | voir § 2 | MESURÉ |

Réglé depuis ce relevé : **C-24** (`$28` / `$29` encore réservés aux MAX dans `allocations.tsv`), corrigé le 22/12.

**Qui possède quoi à l'exécution** : règles de partage R1 à R9 (écran, moteur de plans, joueurs, perso, parcours, fin de
manche, arrivée d'un joueur, variables d'Upper, format commun), contrôlées par le détecteur de conflits du banc :
`docs/methodes/ajout-du-mode-arcade.fr.md` (publié avec la prochaine version).

**Accord du porteur (22/12, ordre du plan)** : numéros et tables des MAX figés avant les fins, agrandis une seule fois au lot
des MAX ; une étape « place et contrôles » après le lot « tests perdus » (envoyé le 22/12, e033b51).

## 2. La liste automatique (`zones.py --verifie`)

Au 2026-12-22 : **139 chevauchements**, 239 informations. Ce n'est pas 139 problèmes : 137 opposent des lignes
de l'ancienne construction, d'anciens bancs ou de jeux différents. 2 seulement touchent une ligne du jeu refait, la même : la
table des adresses de code en `$640000`, posée dans d'anciennes réserves (`$61A000-$65FFFF` et zone des décors
`$4E8000-$6FFFFF`) ; à exclure du lot des décors.

| cibles | nombre | nature |
|---|---|---|
| `trous68k` | 51 | anciennes réserves de Hyper + Arcade, emboîtées (décors, portraits, MAX) ; 2 avec la nouvelle table des adresses |
| `sons` | 35 | plages déclarées par jeu ; jeux différents pour la plupart |
| `image68k_ro9a`, `ram68k_ro9a`, `ext_ro9a`, `exec_ro9a`, codes et tuiles `ro9a` | 30 | ancienne construction |
| `ro3`, `ro5`, `ram68k`, matériel, `z80_son`, `hsfa_gfx` | 23 | anciens bancs, ou ligne détaillée dans sa ligne d'ensemble |

Limites à connaître avant de croire un outil de place sur le jeu refait (MESURÉ le 22/12) :
- `place_libre.py` s'arrête sur la zone des détours ;
- `occupation.py` rend 1 869 refus faux (1 868 morceaux des données de l'image, que le registre croit commencer plus haut) ;
- `max_place.py` ne connaît que les cibles d'Upper avec MAX : il ne compare pas aux lignes `ext_ro9` du jeu refait (LU) ;
- « libre prouvé » vaut pour le jeu et la date de la ligne : `ext_ro9 $D0C000-$EFFFFF` n'est libre que dans Hyper seul.

## 3. Ancienne construction : conflits n° 1 à 10 (octobre 2026)

L'ancienne Hyper + Arcade est figée et consultative (19/12) : les n° 1 à 4 ne sont plus à traiter chez elle, mais le besoin
revient avec les décors importés de la nouvelle. Les n° 5 à 8 (SFA3) attendent un chantier de décors, et les n° 9 et 10
le lot des MAX.

| # | cible | zones en conflit | gravité | responsable | décision / action |
|---|---|---|---|---|---|
| 1 | `ext_ro9a` | greffe, 2ᵉ fenêtre réservée `$C30000-$C83FFF` / bloc son d'Hyper `$C2C200-$C30EFF` (utilisé) | **réglé** (2026-10-17) | greffe (voie B) | fenêtre `$C30000` abandonnée : la 2ᵉ fenêtre est `$C38000-$C83FFF`, au-dessus de la fin réelle d'`ext_940000` + son ; une assertion de `mame_test.py` le vérifie (`GREFFE-ETAPE4.md` §8.1). Réservation `$C30000` retirée d'`allocations.tsv`, lignes de l'étape 4 versées (2026-10-24) |
| 2 | `exec_ro9a` | talon de la greffe `$BFFF00-$BFFF04` dans la plage d'exécution du module Hyper `$B80000-$BFFFFF` | **réglé** (2026-10-17) | greffe | voulu : adresses PS2 de la RAM d'Hyper (+`$7FF00`) que `HWREG` détourne vers le registre `$804200` ; jamais lues ni écrites en mémoire, aucune instruction de ro5 / ro9 n'accède à +`$7FF00..$7FF05` (`GREFFE-ETAPE4.md` §8.3). La ligne d'`allocations.tsv` le dit (« s'excluent ») |
| 3 | `ext_ro9a` | bloc de données de la greffe `$D10000-$EDF427` (+ réserve `$DD0000`) / plan des décors d'Upper dans Hyper `$D10000-$EFFFFF` et `$BD0000-$C83FFF` | plan à refaire | futur chantier « décors d'Upper dans Hyper » | replanifier les décors après la greffe (zone hors `$F00000` : RAM du portage) |
| 4 | `ext_ro5` | MAX dans Upper `$E00000-$EC5B3B` (utilisé) / plan des décors d'Upper `$E00000-$EFFFFF` (réservé) | plan à refaire | futur chantier décors | replanifier les décors ; les zones MAX restent |
| 5 | `ext_ro3` | décor SFA2 `$C80000-$C8F7CD` / décors 16:9 `$C80000-$CE961F` | deux essais incompatibles | futur chantier décors (fusion SFA2 + 16:9) | répartir les deux injections dans un plan commun avant de les combiner |
| 6 | `gfx_rom_ro3`, `plans_ro3_s1/s2/s3` | décor SFA2 / décors 16:9 : même zone `$3000000` de la ROM graphique et mêmes codes de tuiles libres des plans | idem | idem | idem |
| 7 | `ext_ro3` | décor SFA2 `$B00000-$B69F3F` / ancien banc MAX de SFA3 `$B00000-$BFFFFF` (réservé, en pause) | faible | décors | le banc MAX de SFA3 est abandonné (MAX va dans Upper) : libérer la réserve si confirmé |
| 8 | `image68k_ro3` | trampoline du décor SFA2 `$000C40-$000C4F` dans la disposition commune du traducteur `$000B00-$000FFF` | à vérifier | décors | vérifier que `$C40` est libre dans la disposition commune ; sinon déplacer |
| 9 | `sons` | voix MAX d'Ingrid en page `$05` (`$051A-$051F`, `$0533-$0536`, `$057E-$057F`, `$05B9-$05BF`, `$05F9-$05FD`) / plage `$0500-$06FF` d'Upper | à vérifier | intégration MAX | vérifier qu'aucune commande d'Upper ne vise ces numéros (voix MAX v2, `VOIX-MAX.md`) ; la plage d'Upper est peut-être déclarée trop large |
| 10 | `sons` | `$0540-$055F` d'Hyper dans `$0500-$06FF` d'Upper | information | — | jeux différents : pas un conflit réel (à préciser dans `allocations.tsv`) |

État au 2026-10-24, après le report des n° 1 et 2 : `zones.py --verifie` passait de 30 à 27 conflits (139 au 22/12, voir § 2).
Les n° 1 et 2 restent dans le tableau pour mémoire.

Pièges associés (mises en garde de `quoi.py`) : 11 zones dites « libres » de ro9a sont dans la table des tâches ;
`0xE70000` (bloc de données du son d'Hyper) est une adresse d'exécution PS2, pas 68K.

## 4. Ajouts du 2026-10-18 (fusion des re_ajouts)

| zones | gravité | décision |
|---|---|---|
| ext_ro9a `$C38000-$C83FFF` et `$D0C000-$EFFFFF` (greffe, utilisé) contre décors d'Upper dans Hyper (réservé) | à replanifier | même cas que les décors futurs de ro9a : le plan GREFFE-DECORS sera recalé au chantier des décors |
| ram68k `$FF7F00-$FF7F77` (table de transparence MAX) dans `$FF0000-$FFFFFF` (disposition commune du traducteur) | aucune | trou de RAM mesuré libre (jamais non nul sur 2 VERSUS de 12 000 images et une partie Arcade ; aucun accès A5 entre `$C3AA` et `$FFFF` dans Upper) |

## 5. Décisions du 2026-10-21 (D1 à D3, voir `docs/rapports/POINT-ETAPE-2026-10-21.md` §3)

Prises au nom de l'utilisateur en octobre. **Où elles en sont au 22/12** : D1 revue le 07/11 (note sous le tableau),
registre corrigé le 22/12 ; D2 appliquée (`$FF7E00-$FF7E02` au jeu refait, `$FF7F00-$FF7FFF` laissé aux MAX) ; D3 appliquée
dans l'ancienne construction, **à reprendre** dans la nouvelle (C-01 : la zone des détours est dans cette plage).

| # | zones | décision | à faire par |
|---|---|---|---|
| D1 | ids MAX dans Hyper : `$26-$29` réservés (`allocations.tsv:210-213`) contre numéros d'Upper `$26`, `$27`, `$2D`, `$2E` | **Hyper : Eagle `$26`, Maki `$27`, Yun `$28`, Ingrid `$29`. Upper garde `$26`, `$27`, `$2D`, `$2E`.** Pourquoi : seules les 4 cases « ? » de la grille d'Hyper (`0x5C5650`) visent `$26-$29`, et la recette `BLOC-HYPER` §4 est prouvée pour ces index. Dans Hyper, `$28` et `$29` ne sont pas des pseudo-ID. `$2D`/`$2E` y déborderaient encore plus loin de la grille des versions (38 lignes, débordement vers la grille Start `0x5C5420`). Dans Upper, `$28`/`$29` sont des pseudo-ID (table des musiques). `$2A-$2F` restent libres dans Hyper | session MAX : une table de correspondance unique « id Upper → id Hyper » dans la conversion vers Hyper, appliquée partout où un id apparaît (tables par id, constantes du code MAX, sons et voix, propriétaire de banque) ; écraser le bloc du perso `$1E` que les 3 tables d'Hyper ont en `$27` |
| D2 | ram68k_ro9a `$FF7F00` : drapeau « partie Arcade » de la greffe (`allocations.tsv:146`) contre table de transparence MAX `$FF7F00-$FF7F77` et variable `$FF7F84-$FF7F87` (`:347`, `:353`, Upper) | **La greffe déplace son drapeau en `$FF7E00` (`$FE00(A5)`). MAX garde `$FF7F00-$FF7FFF` dans les deux jeux.** Partage de la zone A5 libre d'Hyper `$FF43BE-$FF7FFF` : relogés de la greffe vers le haut depuis `$FF43BE` (fin actuelle `$FF4CA2`) jusqu'à `$FF7DFF` au plus ; variables fixes de la greffe `$FF7E00-$FF7EFF` ; MAX `$FF7F00-$FF7FFF`. Pourquoi : un octet seul à déplacer, contre une table que le code MAX lit dans les deux jeux | session greffe : `depart_arcade` et l'effacement en scène C ; mettre `allocations.tsv:146` à jour et y réserver `$FF7F00-$FF7FFF` pour MAX |
| D3 | image68k_ro9a `$3A0000-$3BFFFF` : tables d'animation natives d'Upper posées par la greffe (`$37DF00-$3BDB4F`, `allocations.tsv:42`) contre code MAX (`$3A0000-$3BFFFF` dans Upper, `:20-22`, `:354`) | **Le code MAX garde `$3A0000-$3BFFFF` dans ro9a comme dans Upper. Les tables natives (des données) descendent de `$20000`**, par le même moyen que `MAX=1` dans Upper (« le plafond des données est abaissé d'autant », `allocations.tsv:20`), le surplus partant dans le bloc externe `$940000`. Pourquoi : la ROM programme est la seule zone exécutable, alors que les données peuvent sortir | session greffe : vérifier qu'il reste `$20000` o dans le bloc externe de ro9a ; à défaut, données vers les trous de la carte (patch 0009), jamais le code MAX |

> **D1 revue le 2026-11-07** (MAX dans la greffe Hyper + Arcade) : les persos MAX y prennent les **ids d'Upper** `$26`, `$27`, `$2D`, `$2E` (ZERO 3 seul) ; les réservations `$28-$29` d'Hyper ne servent plus aux MAX (détail : `docs/ATTENTES-ET-DECISIONS.md`, dépôt privé). Confirmée pour la nouvelle construction : numéros `$26`, `$27`, `$2D`, `$2E` gardés, les 4 cases « ? » de la grille disparaissent (plan de l'étape 6).
