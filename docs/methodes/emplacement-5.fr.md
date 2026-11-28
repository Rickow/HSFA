# Emplacement 5 : la banque HSFA (patch 0036 du cœur)

**English: [emplacement-5.md](emplacement-5.md)**

## Ce que c'est

Sur PS2, un objet porte un code de tuile **local** à un emplacement de banque (bits 13-15 du mot Y de la liste brute).
Le cœur (et le banc) le traduisent par la table de cet emplacement (`HsfaEmplacements`,
[coeur-fbneo](../architecture/coeur-fbneo.fr.md) §5.1). L'emplacement 5 n'avait pas de table : ses tuiles étaient
retirées. Avec le patch 0036, la clé `commun_hsfa=<N>` de la config donne à l'emplacement 5 la table `f<N>` de l'archive.

L'origine n'émet jamais l'emplacement 5 (mesuré le 22/11 sur les parties du banc de la greffe, avec et sans les
persos MAX : 85 fins, Arcade, VERSUS, CONTINUE, GAME OVER, J2, couleurs, décors ; menus et attraction en partie
seulement ; non joués : japonais, super rares, fins secrètes, Dramatic Battle). Ses 65 536 codes locaux sont donc
**séparés de ceux de l'origine par construction**, alors que les codes « libres » d'une banque partagée (f545, f351) ne
sont prouvés que pour une construction : un code émis hors table peut bouger d'une construction à l'autre.

## Règle

- L'emplacement 5 sert aux objets **ajoutés** par la construction : objets des décors importés, menus, plaques, fonte
  des options, aperçus de sélection : des objets dont l'emplacement est une donnée que nous écrivons.
- **Jamais le HUD : un objet de HUD en emplacement 5 glisserait avec le décor en 16:9** (pas de marquage HUD, voir
  plus bas). Ni une frame mêlée à des enregistrements natifs (type `$04`, HUD d'Hyper et des persos MAX) : il
  faudrait un test sur un chemin natif (≈ 48 cycles par tuile native, raison de l'abandon de l'emplacement 5 en L2 des
  persos MAX). Le HUD reste en emplacement 1 (`plan2`).
- 16:9 : l'emplacement 5 n'a pas le marquage HUD (patch 0023) ; en vue calée sur le décor (`stage`), il suit la scène,
  comme les emplacements 0, 2-4 (juste pour les objets de décor ; les menus sont hors combat). Un objet d'emplacement 5
  qui devrait rester fixe à l'écran PENDANT un combat en vue `stage` demanderait le marquage (une ligne) : non fait, à
  décider quand un tel objet existera.

## Comment une construction le déclare

1. Tuiles : posées par la construction dans `<construction>/decors_gfx/` + `plan.tsv` (comme `fleches_menus.pose_gfx`),
   jamais au dépôt.
2. Table et déclaration : `emplacement5.pose(<construction>/banques_hx, {code local: code global de tuile})`
   (`tools/greffe-arcade/construction/ro9a41/greffe/etape3/emplacement5.py`) écrit `banques_hx/f4000.bin` (un u32 par
   code local, petit-boutiste, `$FFFFFFFF` = vide) et `banques_hx/emplacement5.txt` (une ligne `commun_hsfa=4000`).
   `N` = 4000 : sous 4096 (`HSFA_MAXFILE` du cœur), hors des fichiers de l'ISO et des banques MAX (`38xx`).
3. Objets : bits 13-15 de Y = 5. Pour les frames de types `$00-$06`, l'emplacement est `$1A` de l'objet, ajouté à Y
   par un OU : `MOVE.W #$A000,$1A(A6)` sur un objet à nous (prouvé sur la flèche de la liste des versions, 22/11 : le
   jeu remet `$1A` à zéro en fin de phase). Autres types de frame : à lire type par type avant emploi.
4. Archive : `paquet_fbneo.py` (`emplacement5()`) lit la déclaration, ajoute `commun_hsfa=<N>` à l'entrée `config` et
   exige `f<N>` (`HSFA_STRICT`). Sans le fichier, `hsfa_tab.bin` est identique à l'octet.
5. Banc : `banc_sprites.lua` prend `N` dans `BANC_COMMUN_HSFA`, sinon dans `banques_hx/emplacement5.txt` (les parties
   du banc lisent les tables de la construction : rien à ajouter à `banc_ref`). La déclaration et `f<N>` entrent dans
   l'empreinte de la construction.

## Cœurs anciens

Un cœur sans 0036 ignore la clé : objets d'emplacement 5 non dessinés (retirés comme toute tuile sans entrée), rien
d'autre ne change, pas de plantage, états justes (vérifié sur les cœurs publiés du 12/11b). Une archive qui emploie
l'emplacement 5 doit donc être livrée avec des cœurs qui ont 0036.
