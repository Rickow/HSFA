# Greffe Arcade : construction depuis l'ISO (jeu `hyperarcade` de `hsfa_build.py`)

**ro9a52** (22/12/2026, branche de maintenance de la v0.1.13 ; construit par défaut : `HA_RECETTE = "vars_ro9a52.txt"`) = ro9a51 +
`SIGNE_ECH=1 JALR_TABLE=1 BIT_LONG=1` (corrections du traducteur e47, 0 par défaut dans le code). Programme `sz3ud.03c`
`a3a33e61…`. Sans ces trois clés (`HSFA_CLES=` vide) : programme de ro9a51 à l'octet.

**ro9a51** (28/11/2026 ; v0.1.13 : `HA_RECETTE = "vars_ro9a51.txt"`, code et relevés de
ro9a41 ; dossier de la construction du constructeur `ro9a51_fige`) : recette `ro9a41/greffe/vars_ro9a51.txt` =
`vars_ro9a50_decors64.txt` (paragraphe « ro9a50_decors64 » plus bas : décor `$64` de Bison SFA2 complet, plans, objets, rayons,
RESULT, `DECORS_VICT_MARQUE`, `DECORS_CONT_MARQUE` (CONTINUE / GAME OVER d'Upper après un match sur un décor importé), règle D4 ;
lots v4 faits depuis l'ISO par l'étape `decors` du constructeur) + les interrupteurs du code des décors qui ne valent pas 0 par
défaut, écrits explicitement (`D4_REPLI=1 DECORS_UPPER=tous DECORS_BUDGET=2000` : mêmes octets, la recette dit tout) +
`CPU_68K=140` (clé `cpu_68k` de `greffe.json`, écrite par `paquet_fbneo.py` dans la config du zip : le 68000 tourne à 140 % tant
que l'option CPU clock du cœur est sur Auto, patch 0038 ; décisions de l'utilisateur des 23 et 24/11). Le décor `$64` n'est joué
qu'en Arcade, par le défi d'un challenger (aucun adversaire de la machine ne le reçoit) et en VERSUS par la règle D4. Programme
`sz3ud.03c` `22a77f3c…`, `sz3ud.04c` `1ba8ca5f…`, `sz3.09c` `81e07ab4…` ; les autres ROM programme changent aussi. Sans la clé
(`CPU_68K=0` en fin de recette) : le candidat de l'atelier (`<workspace>/work/prepub_decors2`, construction `p52`) à l'octet ;
avec la clé : seul `greffe.json` change (et, dans le zip, la table `config` de `hsfa_tab.bin`). La variante MAX (`sfa3hamhsfa`)
n'est PAS proposée dans la v0.1.13 (décision du 28/11 : elle viendra, consolidée, dans une prochaine version ; le constructeur
la refuse) ; `hsfa_build.py --jeux hyperarcademax` la construit encore, sur ro9a45 sans décors importés, à 140 % :
`HA_RECETTE_MAX = "vars_ro9a45_max_140.txt"` = `vars_ro9a45_max.txt` + `CPU_68K=140` (la clé est lue dans le `greffe.json` de la
greffe AVEC les MAX ; la base `HA_RECETTE_MAX_BASE = "vars_ro9a45.txt"` n'est pas empaquetée ; `vars_ro9a45_max.txt` reste la
recette témoin). Contrôle du constructeur (`<workspace>/work/integration_v0113/ETAT.md`) : 6 archives depuis l'ISO, deux
constructions de suite = mêmes zips, les 4 autres jeux inchangés.

**ro9a50** (23/11/2026 ; construit par défaut du 23/11 au 28/11 : `HA_RECETTE = "vars_ro9a50.txt"`, code et relevés de
ro9a41 ; dossier de la construction du constructeur `ro9a50_fige`, copie figée de l'atelier `ro9a50b_fige` : la première
copie `ro9a50_fige` de l'atelier est PÉRIMÉE) : recette `ro9a41/greffe/vars_ro9a50.txt` = `vars_ro9a49.txt` +
`RESULT_COUCHES=1` (décision de l'utilisateur du 23/11) : l'écran RESULT du VERSUS est celui de la PS2 (fond noir et
tableau sur les 40 décors d'Upper ; oracle PS2 conforme ; paragraphe « Candidat ro9a50 » ci-dessous, §258). Programme
`sz3ud.03c` `7ed24720…`, `sz3ud.04c` `c5d685ac…`, `sz3.09c` `cedb8e2d…` ; `sz3.06c` et `sz3.10b` changent aussi (le code
suivant le talon bouge de 6 o) ; `sz3.05c`, `sz3.07c`, `sz3.08c` = ro9a49. Les décors E2 restent HORS service ; les
recettes MAX (`HA_RECETTE_MAX_BASE`, `HA_RECETTE_MAX`) restent sur ro9a45 : `sfa3hamhsfa` garde le RESULT brun pour
l'instant. Contrôle du constructeur (`<workspace>/work/bascule_ro9a50/ETAT.md`) : ROM programme du zip = `ro9a50b_fige`,
deux constructions de suite = mêmes zips, les 4 autres jeux inchangés.

**ro9a49** (22/11/2026 ; construit par défaut du 22/11 au 23/11 : `HA_RECETTE = "vars_ro9a49.txt"`, code et relevés de
ro9a41, construction `ro9a49_fige`) : recette `ro9a41/greffe/vars_ro9a49.txt` = `vars_ro9a48_portraits.txt` +
`SPRITE_VERSION=1 MODES_SHADALOO=1` + quatre sous-interrupteurs à 1 écrits explicitement (voir plus bas) (accord de l'utilisateur du 21/11 pour UNE bascule portraits + sprite, plaques
ajoutées le 22/11 ; essayés par l'utilisateur : zips d'essai ro9a47bs, modes 4fe56c9b, consolidé 07fd4395). Réunit les
trois candidats ci-dessous, sans rien de plus : portraits V2 (paragraphes « ro9a48_portraits », « ro9a47_portraits »,
« ro9a46_portraits »), sprite gardé au choix de la version (« ro9a45_sprite »), modes cachés SHADALOO (« ro9a45_modes »).
`SPRITE_VERSION_LISTE`, `SPRITE_VERSION_APPUI`, `SPRITE_VERSION_FLECHE` (`sprite_version.py`) et `PORT_COULEUR_VICT`
(`port_couleur.py`) valent 1 PAR DÉFAUT dans le code (antérieurs à la règle « nouvel interrupteur à 0 ») ; la recette les
écrit EXPLICITEMENT à 1 (même valeur, mêmes octets : la recette dit tout), `PORT_COULEUR_SEL_VERSION` reste 0. Les décors E2
(`vars_ro9a45_decors*.txt`) restent HORS service ; les recettes MAX (`HA_RECETTE_MAX_BASE`, `HA_RECETTE_MAX`) restent sur
ro9a45. Programme `sz3ud.03c` `07f17b40…`, `sz3ud.04c` `ec94ad2e…`, `sz3.09c` `eb7d6e74…` (autres ROM programme = ro9a45) ;
changent aussi `b9/ext_61a000.bin` (palettes V2, 67 584 o), `banques_hx/f545.bin` (codes `$6FF0-$6FFF`) et
`decors_gfx/menus_hsfa.bin` (16 tuiles des menus). Octets = UNION EXACTE des deux essais (base ro9a45_fige ; portraits +
sprite `ro9a48bs_fige`, modes + sprite `ro9a45mvs_fige`) : seuls les octets du sprite sont communs, aucun conflit, rien
hors union. Banc unique COMPLET contre ro9a45_fige (jumelle `TIRAGE_CPU=0`) : « différences attendues seulement » (`ro9a49_complet`, attendus = ceux des trois lots + une ligne de combinaison pour la fin 05_Z) : training, Arcade, 40 décors identiques ; VERSUS : journal identique, 26 / 90 captures = écrans VS des portraits V2 ; continue, game over, 2e joueur : 2 captures de la sélection (portrait V2 et sprite gardé) ; 85 fins : journaux, durées et 9 547 / 9 547 captures identiques, seules les sentinelles de la sélection et de l'écran des modes changent : par routine, exactement les comptes des bancs des trois lots (sprite `sv1_contre_45`, modes `md3_complet`, portraits `t1_contre_45`), et fin par fin les images différentes sont l'union de celles des trois bancs (85 / 85). Copies figées `ro9a49_fige` et `ro9a49_jumelle_fige` (`TIRAGE_CPU=0`). Constructeur de bout en bout (5 jeux depuis l'ISO, sortie vide) : ROM programme du zip = `ro9a49_fige` ; delta avant / après identique à celui de l'atelier ; les 4 autres zips inchangés ; deux constructions de suite = mêmes zips à l'octet. Mesures : `<workspace>/work/bascule_ro9a49/ETAT.md`.

**ro9a45** (16/11/2026 ; construit par défaut du 16/11 au soir au 22/11 : `HA_RECETTE = "vars_ro9a45.txt"`, code et relevés
de ro9a41, construction `ro9a45_fige`) : recette `ro9a41/greffe/vars_ro9a45.txt` = `vars_ro9a44.txt` + `DONNEES_BRUTES=1`
(détail et mesures : paragraphe « ro9a45 » ci-dessous, §243). Programme `sz3ud.03c` `37799f69…` (= ro9a44) ; seules les
données changent (235 octets dans `ext_4e8000.bin`, `ext_c70000.bin`, `ext_d0c000.bin` et le module).

**ro9a44** (16/11/2026 ; construit par défaut du 16/11 après-midi au 16/11 soir : `HA_RECETTE = "vars_ro9a44.txt"`, code
et relevés de ro9a41, construction `ro9a44_fige`) :
recette `ro9a41/greffe/vars_ro9a44.txt` = `vars_ro9a44_generique.txt` + `MENU_CURSEUR_ARCADE=1 PORT_COULEUR=1`
(`PORT_COULEUR_SEL_VERSION` reste à 0), soit ro9a43 + les fins (étape ro9a44_fins ci-dessous), le budget du générique
(variante ro9a44_generique), le menu sur ARCADE (candidat ro9a43_menu) et les portraits V1b (candidat ro9a43_portraits).
Programme `sz3ud.03c` `37799f69…`, `sz3ud.04c` `f818fa11…`. Contre `vars_ro9a44_generique.txt` (même code) : 1 octet du
module (menu), 1 octet de `sz3ud.03c` (`$010126`), les 4 retouches des portraits dans `sz3ud.04c` et le talon de 20 o en
`$37FF94` (`sz3.09c`), rien d'autre (blocs, banques, bloc de données identiques) ; les trois interrupteurs trouvent leurs
sites par va (assertions d'octets), les sites des portraits tombent aux mêmes adresses d'image que sur ro9a43 (sous la
plage décalée par `GENERIQUE_BUDGET`). Mesures (`<workspace>/work/ro9a44/ETAT.md`) : VERSUS (Lua du menu) : `vs.log`
identique à ro9a43, 90 / 90 captures = portraits seuls, 70 / 90 contre ro9a43 (les 20 VS des paires ZERO 3) ; TRAINING :
`vs.log` identique ; partie Arcade par Start, Start : dialogue au 5e combat et primes ; 40 décors : journaux et 160
captures = ro9a44_generique ; 85 fins : journaux, sondes et 9 547 / 9 547 captures = ro9a44_generique (seule la ligne
de sentinelle de l'image 337, le menu, change) ; contre ro9a43 : 7 940 identiques, 1 002 plus proches d'Upper, 259 plus
loin (générique d'un tic, explosions au hasard de 04).

**ro9a45** (16/11/2026, candidat retenu le 16/11 au soir : `HA_RECETTE = "vars_ro9a45.txt"`) : recette
`ro9a41/greffe/vars_ro9a45.txt` = `vars_ro9a44.txt` + `DONNEES_BRUTES=1` (`ro9a41/greffe/etape2/donnees2.py`). La classe
« ram » du relogement des données copiées d'Upper prenait pour un pointeur de la RAM d'Upper tout long pair compris entre
`$A00000` et `$A7FFFF` (relogé de +`$180000`) ; dans ro9a44, 283 longs, dont 235 sont des DONNÉES (un mot `$00A0`-`$00A7`
à côté d'un autre mot, lu en mots / octets / couleurs par le code d'Upper : X / Y d'objets, tables de mots, couleurs des
banques de palettes T_619110, décalages de palette, scripts d'IA, enregistrements d'anims, images des fins). À 1 : les
235 cases de `donnees/ram_donnees.txt` restent comme chez Upper, les 48 pointeurs RAM / vidéo de
`donnees/ram_pointeurs.txt` (45 prouvés par le journal des conversions ou par le lecteur, 3 déduits) restent relogés, et toute autre
case « ram » est relogée comme avant mais comptée (`ram non classee` dans `stat_donnees`, adresse affichée) pour être
classée. À 0 = ro9a44 à l'octet (témoin : 34/35, `env.sh`). À 1 : 235 octets changent (un par case, l'octet bas du mot
haut `$B8`.. -> `$A0`..), dans `ext_4e8000.bin` (24), `ext_c70000.bin` (21), `ext_d0c000.bin` (190) et le module ;
aucune taille ni adresse ne bouge, `sz3ud.03c` inchangé (`37799f69…`) ; `a5_inconnus` passe de 30 à 12 (les 18 retirés
venaient de ces données). Mesures (`<workspace>/work/reloges_293/ETAT.md`, banc unique contre ro9a44_fige) : VERSUS,
training, Arcade, continue, game over, 2e joueur et 40 décors (jumelle `TIRAGE_CPU=0`) identiques ; 85 fins : 85 / 85
abouties, journaux, sondes et durées identiques, 77 fins identiques, 8 avec des captures différentes (0F ×3, 10 ×3, 19,
1A : 56 captures) ; effets visibles trouvés : (1) la séquence de la base (fins 0F, 10, 19, 1A) place ses explosions avec les Y de
T_61A180 (`$A0`, et non `$B8` = 24 px plus bas) ; dans la boîte qui change, 47 de ces captures sont plus près d'Upper,
8 plus loin, 1 égale (part de hasard des explosions, relevée par fins_restes) ; capture 0046 de la fin 0F identique au
pixel à Upper ; (2) en combat sur le décor de Zangief (route 0D), le décalage de palette de T_917BE0 (`0x917C02` :
`$A0`, et non `$B8` = palette mal alignée) : la machine derrière les tuyaux n'a plus de couleurs fausses (captures
denses ro9a44 contre ro9a45 ; le banc des décors, 4 images par décor, ne le voyait pas).

Candidat **ro9a45_sprite** (21/11/2026, basculé le 22/11 dans ro9a49 (ci-dessus)) : recette
`ro9a41/greffe/vars_ro9a45_sprite.txt` = `vars_ro9a45.txt` + `SPRITE_VERSION=1` (décision de l'utilisateur du 21/11,
mise en page A) : à l'écran des versions de la sélection (ALPHA / ALPHA2 / ALPHA26 / ALPHA3), le petit sprite du perso et
le bandeau de son nom restent affichés jusqu'à la validation de la version (Hyper les fait sortir dès la validation du
perso) et le sprite prend tout de suite la palette de la version survolée pour le bouton choisi (`etape3/sprite_version.py`).
Sites (sélection seulement, rien en combat, rien par image sur la grille) : dans les objets du sprite et du bandeau,
`BTST #0,$3D(A4)` -> `BTST #4,$3D(A4)` sur place (mêmes taille et cycles ; inchangé pour un perso sans version) ; à
l'arrivée à l'écran des versions et à chaque déplacement du curseur, un `JSR` vers deux talons (`$364000`, 112 o,
`re/allocations.tsv`) qui refont les instructions d'origine puis chargent la palette avec le chargeur d'Hyper : id =
`T_5c5380[$117 x 4 + colonne]` (l'id qu'Hyper écrit dans `$103` au déplacement), couleur = `$129 AND T_5c5550[id]`
(masque appliqué à la validation) : 1re palette de combat de la version (même table, même index que le chargeur de
combat), aucune couleur ajoutée ; les tables y des étiquettes et du curseur (données, seuls lecteurs) resserrent la
liste au-dessus du sprite (centres 36 / 52 / 68 / 84 px ; à la place d'origine ALPHA26 / ALPHA3 couvrent le sprite).
Ajouts du 21/11 après-midi (retour de l'utilisateur) : `SPRITE_VERSION_APPUI` (défaut 1) : dès le bouton du perso, le
sprite prend la palette de la version sur laquelle le curseur arrivera (plus de « flash » ZERO 3), par un talon dans la
seule branche de RECHARGEMENT du suiveur ; `SPRITE_VERSION_FLECHE` (défaut 1) : petite flèche sur la liste des versions
(la phase des versions de l'objet flèche prend NOTRE script et deux copies des cadres d'Hyper aux codes d'emplacement 0
`$6FF0` / `$6FF1` ; listes des modes et des ismes inchangées) ; tuiles faites à la construction depuis l'ISO par une règle
de réduction (`etape3/fleches_menus.py`, réutilisable : plaques SHADALOO), dans `decors_gfx/menus_hsfa.bin` (`$284F000`,
lu par `paquet_fbneo.py` et par les bancs via `plan.tsv`) et `banques_hx/f545.bin` prolongée.
`SPRITE_VERSION=garde` (témoin : sprite et bandeau gardés seuls ; non utilisé, le banc n'a rien eu à séparer) ;
`SPRITE_VERSION_LISTE=0` : liste à sa place (essayé sur prototype : ALPHA26 / ALPHA3 et la flèche couvrent le sprite).
Indépendant de `PORT_COULEUR` (construit avec `PORT_COULEUR=2` : ro9a46_portraits + ces sites seulement ;
`PORT_COULEUR=0` : non construit). Changent : `sz3ud.04c`, `sz3.09c`,
`banques_hx/f545.bin` et le nouveau `decors_gfx/` ; à 0 : ro9a45 à l'octet. Mesures (`<workspace>/work/menus_hyper/sprite_version/ETAT.md`) : palette au
survol = 1re palette de combat de J1 pour la version validée, 8 / 8 ; les 20 persos à versions de la grille survolés
(bouton 1) ; VERSUS : J2 de même, 2e sélection comprise ; banc unique contre ro9a45_fige « différences
attendues seulement » (attendus `<workspace>/work/menus_hyper/sprite_version/attendus/ro9a45_sprite_contre_ro9a45.tsv`) :
VERSUS `vs.log` identique, 90 / 90 captures ; training, Arcade identiques ; continue, game over, 2e joueur : journaux
identiques, 2 captures de la sélection chacun (sprite et bandeau gardés) ; 40 décors identiques ; 85 fins : journaux,
graines, durées et 9 547 / 9 547 captures identiques, seules des sentinelles de l'écran de sélection changent (images
427-593). Avec la petite flèche et la couleur dès l'appui (banc `sv2_contre_45`) : mêmes différences, rien de plus ;
`banc_ref.py` déclare ces parties NON COMPARABLES (sa ligne de contexte `HSFA_GFX` contient en plus le fichier de tuiles de
la construction) : verdict rendu par `<workspace>/work/menus_hyper/sprite_version/outils/compare_banc.py` (mêmes règles
et attendus, ligne `HSFA_GFX` comparée hors fichiers de la construction). Palette au survol = combat 8 / 8. Copie figée :
`greffe_arcade/constructions/ro9a45s2_fige` (la première, sans flèche ni appui : `ro9a45s_fige`).

Candidat **ro9a48_portraits** (22/11/2026, basculé le 22/11 dans ro9a49 (ci-dessus)) : recette
`ro9a41/greffe/vars_ro9a48_portraits.txt` = `vars_ro9a47_portraits.txt` + `PORT_COULEUR_SELECTION=1` (défaut 0). Le grand
portrait de la sélection prend la palette V2 de la version d'arrivée de la liste (colonne 0) dès l'appui du perso, y
compris quand le bouton garde la couleur déjà en place (MP au 1er choix, bouton du match précédent ; vu par l'utilisateur
avec Dan et Rolento au bouton HK) : talon `v2_valid` (`portraits_v2_image.pose_valid`) juste après l'écriture de `$129` à
la validation du perso (va `0x31A5F8`, une fois par validation) : 4 palettes V2 copiées dans la case 4 x `$100`(joueur)
(J1 0-3, J2 4-7, sondé en Arcade, VERSUS, après un continue, défi J2, Arcade lancée côté 2P) ; le crochet du suiveur (`pose_sel`) reste : il
recharge les mêmes palettes quand `$129` change. Coût hors combat, chemin commun (calculé à la construction) : +270 cycles par validation (ZERO 3),
+534 + copie (version) ; profondeur de pile des tâches inchangée ; suiveur +44 / +72 / ≈ +150 par rechargement. Mesures : `<workspace>/work/portraits_v2/ETAT.md`.

Candidat **ro9a45_modes** (22/11/2026, basculé le 22/11 dans ro9a49 (ci-dessus)) : recette
`ro9a41/greffe/vars_ro9a45_modes.txt` = `vars_ro9a45.txt` + `MODES_SHADALOO=1` (décisions de l'utilisateur des 21/11) :
à l'écran des modes (NORMAL / MAZI / SAIKYO / CLASSIC), gauche ou droite fait passer le mode sous le curseur à son mode
caché SHADALOO de même couleur et retour (NORMAL ↔ STALKER, MAZI ↔ SF III, SAIKYO ↔ SF II', CLASSIC ↔ MVSC) ; la plaque
choisie porte alors le nom du mode caché (lettres du jeu, T / E / F / V et le prime dessinés) ; deux petites flèches
encadrent la plaque choisie (la grande flèche grise disparaît) ; haut / bas restent bloqués sur un mode caché comme dans
Hyper ; J2 de même (`etape3/modes_shadaloo.py`). Sites (écran des modes seulement, rien en combat) : le `BEQ` qui exige
Start avant gauche / droite devient `NOP` (Start n'est plus regardé : Start + gauche / droite bascule aussi ; même table
de transitions qu'Hyper, d'où le blocage de haut / bas et la règle de SF II' réservé aux 12 persos de SF2') ; lignes 4-7
des tables y de la flèche et palettes des plaques (données, seuls lecteurs) ; dans l'objet plaque, un `JSR` par image
(chemin d'Hyper : 7 instructions) qui donne le rang du curseur et fait passer la plaque du mode caché sur NOTRE script
(mêmes drapeaux, copies de ses deux cadres avec le nom caché) ; au début de la phase « modes » de l'objet flèche, notre
script (cadre de 8 entrées : la petite flèche de part et d'autre, calque au-dessus des plaques) ; à chaque image de
l'objet flèche (phases 2 / 4 / 6), après sa routine d'origine, la visibilité des petites flèches (décisions du 22/11) :
seulement plaques en place (phase 4 de la flèche depuis 8 images : c'est un DÉLAI, les panneaux des plaques s'arrêtent
3 à 4 images après la flèche, mesuré J1 Arcade, J1 / J2 VERSUS ; tables de glissade vérifiées à la construction ;
rien pendant les glissades d'entrée et de sortie) et pas sur SAIKYO pour un perso sans SF II' (test du curseur
d'Hyper) ; cachée = y `$FFF0` (le « pas de flèche » d'Hyper) ; compteur = octet `$7F` de l'objet flèche (0 hors phase 4) ;
coût (mots produits, par flèche et par image, écran des modes seulement) : +72 à +230 cycles. Talons `$364200`
(1 044 o, `$364200-$3647FF`, `re/allocations.tsv` ; gardes : bloc nul, au-dessus de la dernière instruction traduite, et `sprite_version.garde_tables` commune avec `SPRITE_VERSION` : fin des données natives non nulles sous `$364000` + 1 Ko ; tables de glissade lues depuis le code, aucune adresse d'image en dur : la construction suit le déplacement des données par les décors E2). Noms faits à la construction depuis l'ISO (lettres des plaques d'Hyper, banque 545) :
seules leurs tuiles non vides, 14, + les 2 de la petite flèche = les 16 codes réservés `$6FF0-$6FFF` (numéros
provisoires, constantes de `fleches_menus.py`, en attendant la carte d'occupation), posés par UN appel
(`fleches_menus.pose_menus`, aussi utilisé par `SPRITE_VERSION` : mêmes octets qu'avant sans `MODES_SHADALOO`).
Changent : `sz3ud.03c`, `sz3ud.04c`, `sz3.09c`, `banques_hx/f545.bin`, `decors_gfx/` ; à 0 : ro9a45 à l'octet (et
`vars_ro9a45_sprite` = ro9a45s2 à l'octet). Mesures (`<workspace>/work/menus_hyper/plaques/ETAT.md`) : même mode caché
lancé que par Start + droite d'Hyper (RAM au 1er combat, 4 modes x aller / aller-retour) ; codes jamais émis par le jeu
d'origine (objets retirés par la conversion du banc, VERSUS + Arcade : 0 ; témoin positif) ; listes d'objets image par
image (VERSUS témoin, Arcade) : identiques hors de l'écran des modes ; banc unique contre ro9a45_fige « différences
attendues seulement » (attendus `<workspace>/work/menus_hyper/plaques/attendus/ro9a45_modes_contre_ro9a45.tsv`) : VERSUS,
training, Arcade, continue, game over, 2e joueur identiques (captures comprises) ; 85 fins : journaux, durées et
9 547 / 9 547 captures identiques, seules les sentinelles de l'objet flèche de l'écran des modes changent (octet de calque) ;
40 décors identiques (le décor 36, abîmé par un disque plein pendant le banc, rejoué à part : identique). Après la
visibilité des petites flèches (22/11 après-midi) : banc ciblé `md2_cible` contre ro9a45_fige « différences attendues
seulement » (VERSUS, training, Arcade, continue, game over, 2e joueur identiques ; 7 fins : les mêmes 5 sentinelles que
md1, attendu resserré aux valeurs mesurées fin par fin) ; RAM au 1er combat : comme avant (un octet de la file de dessin,
`$FFF0E4`, dans 5 cas sur 8) ; captures avant / après des glissades J1 / J2 et de SAIKYO sans SF II' ; banc COMPLET `md3_complet` (construction de cette branche) contre ro9a45_fige : « différences attendues seulement » (85 fins : 52 identiques, 33 attendues, 9 547 / 9 547 captures ; 40 décors identiques ; VERSUS, training, Arcade, continue, game over, 2e joueur identiques). Copies figées :
`greffe_arcade/constructions/ro9a45mv_fige` (candidat) ; essai avec `SPRITE_VERSION=1` : `ro9a45mvs_fige` (les
précédentes `ro9a45m_fige` / `ro9a45ms_fige` restent : preuves du 1er banc). MAX (plus tard) : la préparation MAX ne doit
pas réécrire `banques_hx/f545.bin` APRÈS `fleches_menus.pose_menus` (les 16 codes `$6FF0-$6FFF` seraient perdus sans
message ; `prolonge_e0` refuse seulement un code déjà pris).

Candidat **ro9a47_portraits** (21/11/2026, non basculé ; `HA_RECETTE` inchangé) : recette
`ro9a41/greffe/vars_ro9a47_portraits.txt` = `vars_ro9a46_portraits.txt` + `PORT_COULEUR_INTRO=1 PORT_COULEUR_BANDEAU_GI=1`
(sous-interrupteurs de `PORT_COULEUR=2`, défaut 0 : `vars_ro9a46_portraits.txt` garde ses octets ; à 1 sans
`PORT_COULEUR=2` : construction refusée). INTRO (`etape3/portraits_v2_intro.py`) : le grand portrait de l'introduction de
l'Arcade (8 palettes du fichier « anim » du perso, `$C0BC(A5)` + 4 + `$129` x `$100`) prend pour une version une palette
créée (règles apprises sur les palettes de ce fichier, écran `intro` de `portraits_v2.py`) ; données en T2
`$61A000-$62A7FF` (`ext_61a000.bin`, 6 couleurs par id ; T2 non déclarée zone 68K directe, lue par le seul talon) ; le
site est un chemin COMMUN : talon à cycles égaux à l'original sur ses trois chemins (ZERO 3 : 130 cycles + CONV_A0 ;
version : table + attente ; version en X-isme : pointeur d'origine sans CONV_A0 + attente), cycles calculés à la
construction sur les mots produits et sur l'arbre CONV construit (coût et décalage de CONV_A0 identiques pour tous les
fichiers anim, sinon arrêt). BANDEAU_GI (décision de l'utilisateur, 21/11 soir) : le bandeau de Ryu suit le gi sur tous
les écrans, comme dans Upper (0 : bandeau rouge du 17/11). SÉLECTION (`PORT_COULEUR_SELECTION`, `pose_sel`, hors de la
recette) : entre l'appui du perso et celui de la version, palette V2 de la version d'arrivée (colonne 0) pour le grand
portrait qui glisse hors de l'écran ; LIMITE vue en jeu : sans changement de `$129` à l'appui (MP au 1er choix, même
bouton qu'au match précédent) le suiveur ne recharge pas, donc pas de V2 ; coût par rechargement (hors combat) +44 / +72 /
≈ +150 cycles. Usage autonome de `port_couleur.py` (prototype sur une copie figée) : sans `PORT_COULEUR_INTRO` (l'intro
a besoin des fichiers anim de la construction). Mesures : `<workspace>/work/portraits_v2/ETAT.md`.

Candidat **ro9a50** (22-23/11/2026, basculé le 23/11 : paragraphe « ro9a50 » en tête ; copie figée `ro9a50b_fige`) : recette
`ro9a41/greffe/vars_ro9a50.txt` = `vars_ro9a49.txt` + `RESULT_COUCHES=1` (défaut 0, indépendant de tout `DECORS_*`).
Défaut corrigé (décisions de l'utilisateur des 22/11 soir et 23/11) : l'écran RESULT du VERSUS (scène E d'Hyper) dessine
son tableau en scroll1 et vide scroll2 / scroll3 avec les codes d'Hyper, mais n'écrit pas les bases des plans : après un
match sur un décor d'Upper (ou importé), elles restent celles du décor, et les codes « vides » montrent des tuiles d'Upper
(motif brun) ; sur 24 décors (ordres CPSB `$2D00`, `$2700`, `$3900`), le tableau est même caché. Sur la PS2 et dans Hyper
seul, le fond est noir (oracle PS2, 23/11 : Hyper seul a aussi `$32` = `$2D0E` à cet écran, avec ses bases). Talon sur
l'entrée de la scène E de la table des scènes d'Hyper (le même que `DECORS_RESULT`, qu'il remplace quand les deux sont
posés) : décor d'Upper ou importé (`$FE10` non nul) -> bases des plans d'Hyper (`$300/$340/$3A0`) ; décor d'Hyper : rien
d'écrit. Hors combat, chaque image de l'écran RESULT seulement (coûts au registre des contournements).

Essai **ro9a45_decors64** (jalon B des décors, 22/11/2026, HORS SERVICE) : recette `ro9a41/greffe/vars_ro9a45_decors64.txt`
= `vars_ro9a45_decors.txt` + `DECORS_OBJ=1 DECORS_LISTE=64 DECORS_D4=1 PLANS_DECOR_U=6400,4440,44a0 DECORS_RAYONS=1
DECORS_RESULT=1` :
décor de M. Bison de SFA2 (`$64`) activé.
`DECORS_OBJ=1` : table des objets de décor T_950CE0 unifiée en T3 (`$6A5300`, genre `dec:liste`), liste VIDE pour un décor
importé activé (plans seuls, aucun objet ; 2 constantes, 0 instruction). `DECORS_D4=1` : les talons d'entrée de match
(vs_decor, d4_vs) gardent un décor activé (`$FE10` = `$80`, `$FE12` = famille) : la règle D4 l'atteint en jeu (VERSUS : J2 =
Bison / Cammy en ZERO 2 / ALPHA ; Arcade : un CHALLENGER dans ces versions, seul chemin de l'Arcade, car le tirage choisit le
décor du perso de base et le boss final n'est jamais tiré ; la table `T_D4A` écrite pour le tirage n'est lue par aucun code) ;
change les matchs concernés. Cycles (24/11, relecture E3 P4) : sur un décor d'Upper, chemins mot pour mot ceux sans D4 ; sur
un repli (décor SFA1 / SFA2 non activé), mêmes cycles que sans D4 (vs_decor : le test du décor activé prend la case du
`CMPI.W #$50 ; BCS` du repli, jamais pris avec `DECORS_UPPER=tous` ; d4_vs : `CMPI.W #v,D0 ; BNE` + `CMPI.W #$A0,D0` et une
copie de la queue par repli au lieu du `BRA`) ; le bloc du décor activé de d4_vs est après son `RTS` (le `BNE.B` de tête ne
l'enjambe pas) ; UN SEUL décor activé (assertion ; au-delà, une table par décor). `DECORS_VICT_MARQUE=1` (24/11, exige `DECORS_BASES=ordre`) :
après un combat sur un décor importé, la branche « importé » de plans_vict pose scroll1 = base s1 de la famille | `$8000`
(marque du cœur 0017 : tuiles de la famille, banque commune d'Upper pour les objets) au lieu de `$400` (scroll1 du décor en
tuiles d'Upper : victoire, « CONTINUE? » du vaincu d'un défi, « HERE COMES A NEW CHALLENGER ») ; immédiats des blocs hors ligne
seulement. `DECORS_CONT_MARQUE=1` (28/11, exige `DECORS_VICT_MARQUE`) : même voie pour le CONTINUE / GAME OVER d'Upper
(scènes 6 / 8, talons plans_s6 / plans_s8), atteints sur un décor importé par un défi sans vainqueur (deux humains) : `BMI` sur le
bit 7 de `$FE10` vers un bloc famille hors ligne (s1 = famille | `$8000`, s2 / s3 de la famille) ; coût accordé : +8 cycles par image
de ces scènes sur un décor d'Upper (`BMI` non pris), décor d'Hyper mot pour mot. Gardes : `DECORS_D4` + `DECORS_LISTE` exigent
`DECORS_VICT_MARQUE` et `DECORS_CONT_MARQUE` ; la construction s'arrête si un id ZERO 3 mène à un décor activé ou si un talon émis
lit `T_D4A` (`garde_t_d4a`, après l'assemblage des talons : seules les bases biaisées des tables de mode y sont admises) (fin après
un combat final sur un décor importé : non corrigée, inatteignable ; `docs/methodes/ajouter-un-decor-importe.fr.md` §5). Avec une liste non
vide, `greffe.json` porte `decors_fam.bases_import` et `paquet/paquet_fbneo.py` l'écrit dans la configuration du cœur
(patch 0037 du cœur : bases des plans d'un décor importé aux transitions ; ignorée par un cœur sans 0037). La règle de 0037 remplace une base égale
à celle de `PLANS_DECOR_U` tant que le bit 7 de `$FE10` est posé ; ce bit reste posé après le match (carte, face-à-face,
VS, fins) : avec `DECORS_LISTE`, `PLANS_DECOR_U` doit donc prendre des valeurs à lui (alias `$6400/$4440/$44A0` = mêmes
tuiles que `$400/$440/$4A0` une fois l'adresse masquée ; assertion de `greffe3.py`), écrites par les seuls groupes
« combat » de plans_auto / plans_vs (12 octets d'immédiats, 0 cycle) ; les scènes CONTINUE / GAME OVER, qui gardent le
décor du combat, prennent les alias de scroll2 / scroll3 (scroll1 reste `$400`, banque commune d'Upper) : après une défaite
sur un décor importé, leur fond est celui de la famille. `DECORS_RAYONS=1` : fond de la fin par super du jeu
sur les décors importés (données seulement) : copie de la section BIB3 de chaque famille en T3 (`$6A6300`, `$6A7680`) avec
les 2 pages de rayons du jeu, entrées 4 / 5 des listes LST3 importées vers ces pages, constante BIB3 des copies de famille
vers la copie ; SFA1 adresse les tuiles d'Upper depuis sa base s3, SFA2 ne les atteint pas (codes du scroll3 sur 14 bits) :
128 tuiles copiées depuis les plans d'Hyper (`rayons_sfa2.bin`, `$2FF0000`, fin de la réserve `$2C50000-$2FFFFFF`). `DECORS_RESULT=1` (exige `DECORS_LISTE`) : écran RESULT
du VERSUS (scène E d'Hyper, qui garde les bases et l'ordre des couches `$32` du décor) : talon sur l'entrée de la scène E
de la table des scènes d'Hyper ; décor importé : scroll1 `$4400` (police d'Upper, laissé par 0037) et `$32` = `$1B0E` (ordre
de la sélection d'Hyper), sinon rien ; hors combat, +46 cycles par image du RESULT (décor non importé), +80 (importé).
(Le sous-interrupteur `DECORS_RESULT_UPPER` est retiré : il touchait les 40 décors d'Upper ; voir `RESULT_COUCHES`.)

Essai **ro9a50_decors64** (E3 des décors : OBJETS du décor importé, 23/11/2026 ; EN SERVICE depuis le 28/11 dans ro9a51, paragraphe en tête) : recette
`ro9a41/greffe/vars_ro9a50_decors64.txt` = `vars_ro9a50.txt` + les interrupteurs du jalon B (`DECORS_RESULT=0` écrit :
`RESULT_COUCHES` le remplace) + `DECORS_OBJETS=1`. Entrée : `DECORS_DONNEES` = lots du convertisseur **v4** (pas d'animation
[drapeaux, durée] alignés sur 4, longs des cadres réalignés sur 4, octet +6 des enregistrements = couche d'Upper 0 / 2 ; avec
les lots v3, les objets meurent à leur première image). Ces lots sont produits depuis l'ISO par l'étape `decors` du
constructeur (`hsfa_build.py`, dès que la recette pose `DECORS_LOTS=1` : `tools/decors/integration/`, 24/11). `DECORS_OBJETS=1` (exige
`DECORS_OBJ` ; défaut 0 = à l'octet) : données seulement, aucune instruction, aucun cycle :
- OBJ : les listes d'un décor importé activé sont la section OBJU de son lot (classe 00 seule ; mot +$A = `$1A` de l'objet
  REMPLACÉ par `$A000`, emplacement 5) ;
- ANIO `T_971E70` (ligne `ANIO`, genre `dec:anio`) unifiée à 93 entrées en T3 : bloc d'Upper (tête, racines, suites de pas ;
  fermeture vérifiée à la construction par `suites_pas`) et sections ANIU+ANIM des deux lots copiés à l'octet. Ses deux
  lecteurs (0xFDC10, 0x2135A0) lisent la copie : même instruction, mêmes octets pour les 40 décors d'Upper. Un objet importé
  est un objet de classe 00 d'Upper : même code, mêmes cycles ;
- emplacement 5 (patch 0036 : cœur consolidé obligatoire) : `banques_hx/f4000.bin` reçoit les codes locaux des lots
  (SFA2 `$8000-$9F6F`, SFA1 `$A000-$A32F`) ; f545 n'est plus prolongée. Palettes : PALO (rangs `$0F-$14` = PLOB du lot).
Objets de classes sans équivalent générique d'Upper : ceux dont le relevé chrono de l'arcade montre une boucle fixe pendant le
combat deviennent des objets de classe 00 (table `classes_mesurees.tsv` du convertisseur, produite par
`tools/decors/sfa2-iso/releve_classes.py` : sur `$64`, les deux soldats A43) ; les autres sont omis et listés (sur `$64`, les
trois B03, dont l'ancre dépend de la caméra). Coût d'image sur le décor importé seulement (objets en plus).

Candidat **ro9a45_decors** (E2 des décors, jalon A, 21/11/2026, HORS SERVICE : `HA_RECETTE*` inchangés) : recettes
`ro9a41/greffe/vars_ro9a45_decors.txt` et `vars_ro9a45_max_decors.txt` = base + `DECORS_LOTS=1 DECORS_FAM=1
DECORS_BASES=ordre DECORS_68K=1 DECORS_LOTS_F351=0`. Entrée à donner à la construction : `DECORS_DONNEES` = dossier des
lots des convertisseurs (SFA2 en « v3 », section CEL1 alignée sur 64 o ; ces lots v3 étaient faits hors dépôt ; le
constructeur produit aujourd'hui les lots v4, étape `decors`). Interrupteurs (0 par défaut = ro9a45 à
l'octet) : `DECORS_FAM` (exige DECORS_LOTS, X2_TABLES, FENETRES : tables lues par `$100` unifiées à 93 entrées en T3
`$668000-$6A52FF`, `decors/decors_tables.{py,tsv}` ; 6 tables de sauts prolongées ; copies de famille des routines de plans
s2 / s3, `decors/decors_copies.py` ; T3 et la zone des décors déclarées en une zone 68K `$4E8000-$700000` ; base des
données de l'image fixée à `$C2000`, assertion si le code la dépasse) ; `DECORS_LISTE` (décors importés activés : valeurs
seulement ; exige DECORS_BASES=ordre et, pour un gestionnaire en 68K, DECORS_68K) ; `DECORS_BASES=ordre` (talon d'ordre de
famille dans ORDRE + 3e branche de plans_vict ; la valeur 1, voie (A), est refusée : elle changeait la cadence du combat) ;
`DECORS_68K` (gestionnaire s3 de Bison SFA2 en 68K à `$380000`) ; `DECORS_LOTS_F351=0` (f351, banque des écrans d'Upper,
non prolongée : un objet de la fin de `$1D` de code `$88EC`, retiré dans la base, y était dessiné). Liste vide : aucun match
ne change. Mesures (`<workspace>/work/decors_e2/ETAT.md`, `RELECTURE.md`) : porte des sondes image par image (6 parties) ;
banc unique contre ro9a45_fige sur les deux pilotes, constructions des recettes ci-dessus (fins + versus + décors) :
différences attendues seulement (sentinelles des fins ; captures 9 547/9 547 identiques, versus 90/90, décors 160/160) ;
le banc complet antérieur (A2 / vA2, avant DECORS_LOTS_F351=0) montrait la fin 1d_Z3 « à qualifier ». Non couvert : partie « japonais », combinaisons avec PORT_COULEUR=2,
SPRITE_VERSION et les portraits en T2, persos MAX sur les tables unifiées.

Candidat **ro9a46_portraits** (17/11/2026, non basculé ; `HA_RECETTE` inchangé) : recette
`ro9a41/greffe/vars_ro9a46_portraits.txt` = `vars_ro9a45.txt` avec `PORT_COULEUR=2` (V1 + V2) : le portrait (dessin de
SFA3, le seul qu'Hyper affiche) d'un perso en version ZERO / ZERO 2 / ALPHA prend une palette **créée** à partir de la
palette de sprite de la version et du bouton (`etape3/portraits_v2.py` : règle apprise par perso sur les 6 couleurs
d'Upper, exceptions à la main `etape3/portraits_v2_exceptions.tsv`, sans aucune couleur ; palettes calculées à la
construction depuis les modules de l'ISO). Écrans : VS d'Hyper (talon `talon_vs2` à la place de `talon_vs`), carte et
face-à-face de l'Arcade (talon traduit `port_carte` de PORT_VERSION, chemin des versions seulement, par un `BNE.W`
vers un tremplin de 6 o posé après la dernière instruction traduite ; `v2_carte` a les mêmes cycles que le chemin
d'origine : un appel sur le chemin commun décalait le déroulement de 10 fins sur 85), victoire (talon traduit
`port_vict`, chemin des versions ; `PORT_COULEUR_VICT=0` : sans, ≈ 33 Ko au lieu de 87). Non couverts : la sélection (le portrait n'y est visible qu'avant le
choix de la version) et le grand portrait de l'introduction de l'Arcade (palettes du fichier PS2 chargé, ni PORT_VERSION
ni V2). Place : 86 844 o juste sous les talons de V1 (`$36AC40-$37FF7B`, `re/allocations.tsv`), marge restante 48 028 o ;
seuls `sz3ud.04c` et `sz3.09c` changent (blocs, banques et `greffe.json` identiques). À 1 : ro9a45 à l'octet. Mesures
(`<workspace>/work/portraits_v2/ETAT.md`) : banc unique contre ro9a45_fige « différences attendues seulement »
(attendus `<workspace>/work/portraits_v2/attendus/ro9a46_portraits_contre_ro9a45.tsv`) : VERSUS `vs.log` identique, 26
écrans VS changés (paires avec un joueur en version) ; training, Arcade, continue, game over, 2e joueur identiques ; 40
décors identiques ; 85 fins : 84 identiques, 9 547 / 9 547 captures identiques, 1 évènement de sentinelle en plus (05_Z,
victoire d'une version, journal identique) ; parcours d'Arcade choisis (ZERO / ZERO 2 / ALPHA) : journaux identiques,
seules la carte, le face-à-face et la victoire changent.

Candidat **ro9a43_portraits** (16/11/2026, non basculé) : recette `ro9a41/greffe/vars_ro9a43_portraits.txt` =
`vars_ro9a43.txt` + `PORT_COULEUR=1` (`ro9a41/greffe/etape3/port_couleur.py`) : à la sélection et au VS d'Hyper, le
portrait d'un perso en version ZERO 3 prend la couleur du bouton (règle d'Upper ; ZERO / ZERO 2 / ALPHA restent en
couleur 2, comme Hyper) ; 3 retouches dans le code d'Hyper (chargeur va `0x31FA24`, objet de sélection `0x33BE70`, objet
du VS `0x3313A4`) et un talon de 20 o en `$37FF94` (`re/allocations.tsv`). `PORT_COULEUR_SEL_VERSION=1` ajoute le talon
par image de la sélection (`0x33BEC8`, `$37FF80`), sans effet visible : laissé à 0. À 0 = ro9a43 à l'octet ; à 1, seuls
`sz3ud.04c` et `sz3.09c` changent. Mesures (`<workspace>/work/portraits_v1/ETAT.md`) : VS de 7 paires identiques au
pixel à Upper v161 joué avec les mêmes persos et boutons, portraits de sélection identiques ; VERSUS : `vs.log`
identique à ro9a43 ; banc des 85 fins identique à ro9a43 (journaux, sondes, sentinelles et 9 569 / 9 569 captures). Avec les MAX (recette `vars_ro9a41_max.txt` + `PORT_COULEUR=1`) :
le portrait d'Eagle suit aussi le bouton (accroche L2-04, bloc de 6 couleurs), identique au pixel à Upper MAX aux 6
boutons.

Depuis le 16/11 (même interrupteur, site S5) : à la sélection, le **petit sprite** du perso prend aussi la couleur du
bouton, comme dans Upper (objet suiveur d'Hyper va `0x339AEC` : `MOVEQ #2,D2` en va `0x339EB8` -> `EXT.W D2`, sur place,
mêmes cycles ; 4e retouche, toujours dans `sz3ud.04c`). Mesures (`<workspace>/work/portraits_v1b/ETAT.md`) : palettes
08 / 09 chargées à la sélection identiques à Upper v161 pour 18 / 18 (9 paires Ryu / Sagat / Chun-Li / Ken / Rose, 6
boutons, J1 et J2) ; essai des boutons et VERSUS : `vs.log` identique à ro9a43 et à la V1 précédente ; 4 fins
identiques à ro9a43 ; Eagle (MAX) : les 15 premiers mots de chaque palette identiques à Upper MAX ; le 16e (un numéro,
pas une couleur) vaut couleur × 5 chez les natifs (Upper et greffe) et dans la table d'Eagle de la greffe, la couleur
seule dans Upper MAX. `$129` reste dans 0..5 (bouton 0..5 ; miroir : +1 puis 6 -> 0 en va `0x31FB70`, vu sur Ryu HK /
Ryu HK, mêmes palettes que dans Upper).

Candidat **ro9a43_menu** (16/11/2026, non basculé) : recette `ro9a41/greffe/vars_ro9a43_menu.txt` = `vars_ro9a43.txt` +
`MENU_CURSEUR_ARCADE=1` : le curseur du menu des modes est posé sur ARCADE (et non plus VERSUS) à chaque arrivée depuis
l'écran titre ; titre, Start, Start lance donc une partie Arcade, BAS une fois redonne VERSUS. Un seul mot du module :
l'immédiat de `addiu v1,zero,1` (fichier `0x6296C`, tâche du menu `0x2526E0` : `CMPI.B #5,$C201(A5) ; BEQ ;
MOVE.B #1,$C201(A5)`) passe à 0 ; en 68K, un octet de `sz3ud.03c` (image `$010126`, `MOVE.B #$1` → `#$0`). Le retour
d'OPTION / EXIT (curseur 5) est inchangé. Interrupteur à 0 (défaut) = ro9a43 à l'octet. Le nom `MENU_ARCADE` était déjà
pris (entrée ARCADE du menu, défaut 1).

Étape **ro9a44_fins** (16/11/2026 ; recette renommée `ro9a41/greffe/vars_ro9a44_fins.txt`, elle s'appelait `vars_ro9a44.txt` au §241) =
`vars_ro9a43.txt` + `FINS_IMAGES=1 SCRIPTS_FIN_BRUTS=1 CARTES_FIN_BRUTES=1 FIN_SECOUSSE=1` (§241) : les trois lecteurs de
T_674C00 du module des fins lisent une copie de la table X2 aux images d'Upper là où celles d'Hyper diffèrent (41 images,
codes d'emplacement 1 décalés de $200 chez Hyper : portraits des fins $20, $21, $22…) ; aucun long des 42 scripts de fin
ni des structures T_60B700 / T_60B7B0 n'est relogé (attentes $00A0-$00A6 prises pour des pointeurs de RAM : +24 images,
palette décalée ; fondu de la fin 1A ; carte de blocs du plan 2 de la fin 03) ; 0x214630 (secousse de la fin 03) greffée
(exige `CARTES_FIN_BRUTES=1`, la construction échoue sinon). Programme `sz3ud.03c` `68d0cf87…` ; les quatre à 0 =
ro9a43 à l'octet. Mesures : 85 / 85 fins abouties, durées de 04, 08, 0E, 1A = Upper (± 1), 8 455 / 9 547 images
identiques à ro9a43, 956 plus proches d'Upper, 12 plus loin (colonne du générique, explosions placées au hasard) ;
VERSUS 90/90 et `vs.log` identiques ; 40 décors : journaux et 160 captures identiques à ro9a43.
Variante **ro9a44_generique** (`vars_ro9a44_generique.txt` = ro9a44_fins + `GENERIQUE_BUDGET=1`, retenue le 16/11 dans ro9a44) : les lignes
du générique décomptent le budget de sprites comme Upper (un par lettre) au lieu de réserver $C0 par objet : texte de
dialogue rendu pendant le générique (fins 21, 22) ; coûts : code d'Hyper décalé de $A octets au plus entre 0x39DCB8 et
0x3BF110 dans l'image 68K, une image de ralentissement de plus çà et là (générique d'un tic en retard : 06, 0A, 09, 15,
1D). Programme `sz3ud.03c` `571acf08…` ; VERSUS, décors identiques ; détail §241.

Candidat **ro9a43_pointeurs** (15/11/2026, non basculé : `HA_ETAT` reste `ro9a41`) : recette
`ro9a41/greffe/vars_ro9a43_pointeurs.txt` = `vars_ro9a42.txt` + `PREUVES=@HA_G@/donnees/pointeurs_prouves_union.txt
DECOR_E0_MIN=700` : les cases de pointeurs prouvées sont l'UNION des journaux de conversions mesurés sur l'ancien oracle
d'Upper (`fige/ro5`, traducteur v153, 30 580 cases = `pointeurs_prouves.txt`) et sur le nouveau (`fige/ro5_v161` = Upper
publié, mêmes 44 parties, 30 670 cases) : 33 299 cases (relevé `releves_ro9a41/greffe/donnees/pointeurs_prouves_union.txt.tsv`) ;
`DECOR_E0_MIN=700` fait échouer la construction si le recodage des objets de décor perd des trames (correctif DECOR_E0, 5e4e6b0). Les autres
relevés restent ceux mesurés sur l'ancien oracle (les re-mesurer change l'échantillon des combats, pas la justesse).
Programme `sz3ud.03c` `195d29d2…` ; contre ro9a42 : 03c 24 octets, 04c 133, 05c-10b identiques, bloc de données +3 104 o.
Mesures (15/11, contre la copie figée de ro9a42) : VERSUS 90/90 captures et `vs.log` identiques ; décors 39/40 identiques
(mêmes journaux aux pointeurs du bloc près, mêmes captures), décor 40 corrigé (objets $12 / $14 comme chez Upper, plus de
soldat parasite près du score) ; 85 / 85 fins abouties aux mêmes durées, 9 565 / 9 569 images identiques, les 4 autres
(20 Z3, 13740-13920) sans l'objet parasite du haut, comme Upper. Les nouvelles cases seules (sans l'union) plantent la fin
1b Z3 : la partie de conversions de 1b, plus longue sur le nouvel oracle, est coupée par NF avant la fin de la fin.

Candidat **ro9a42** (14/11/2026, non basculé : `HA_ETAT` reste `ro9a41`) : recette `ro9a41/greffe/vars_ro9a42.txt` =
`vars_ro9a41.txt` + `FINS_A=1 GENERIQUE_TITRES=1` : 26 routines d'acteurs de fin d'Upper greffées au lieu d'homologues
d'Hyper sans rapport (`etape3/force3.py`, groupes `a1`, `sagat`, `1c`, `a2`) et les deux pointeurs impairs des titres du
générique (`T_9590C0`) relogés (`etape2/donnees2.py`) ; programme `sz3ud.03c` `ca3d87d2…` ; les deux à 0 = ro9a41 à
l'octet (§233).

État figé : **ro9a41** (13/11/2026 ; programme `sz3ud.03c` md5 `be88f3f9…` (inchangé), `sz3ud.04c` `ae411424…`, zip de
référence CRC `C9107FC2`) : ro9a40 + `PAIRES_CODE=1` : 10 longs du bloc de données de la greffe, paires de mots signés
(dx, dy) de tables décrites dans `re/` (T_615AC0 [0] [6], T_60DAE0, T_6139A4, T_613BA0, T_615940), n'y sont plus relogés comme des
pointeurs de code (liste `ro9a41/greffe/donnees/ptr_exclus_paires.txt`) ; 14 longs changent (avec la copie X2 de
T_615AC0), aucun n'est lu dans les parties d'essai (§230). Recette `ro9a41/greffe/vars_ro9a41.txt` = `vars_ro9a40.txt`
+ `PAIRES_CODE=1` ; à 0 = ro9a40 à l'octet.
Précédent : ro9a40 (13/11, `be88f3f9…`, CRC `68B5EE56`, recette `vars_ro9a40.txt`) : ro9a39 + quatre correctifs,
interrupteurs à 0 dans le code et à 1 dans la recette : `PAL_VERSION` et `COUL_CPU_VERSION`
(un CPU ou un joueur en ZERO / ZERO 2 / ALPHA garde la couleur de sa version du face-à-face à la fin, §225),
`PORT_VERSION` (portraits de la carte, du face-à-face et de la victoire d'une version en couleur 2, comme dans Hyper,
§226), `BARRE_LOGO_FACE` (plus de bande de morceaux de lettres quand la transition « logo » finit sur l'écran de dialogue
d'un rival ZERO 3 ou du combat final, §227) ; tous à 0 = ro9a39 à l'octet (§228).
Précédents : ro9a39 (12/11, `2459b5a5…`, CRC `D31889B0`, recette `vars_ro9a39.txt`) : ro9a38 + étape L1 de l'intégration
des persos MAX, **invisible pour le joueur** (§224) : `X2_TABLES=1` (54 tables par perso, liste
`ro9a41/greffe/etape3/x2_tables.tsv`, recopiées à 48 entrées dans la fenêtre des données de la greffe, ≤ 112 Ko ; entrées
40-44 = octets qui suivent la table, 45 / 46 = entrée 0, 47 = entrée 39 ; lecteurs copiés redirigés) et
`D4_REGLE=regle_d4_l1.tsv` (Yun / Ingrid en `$2D` / `$2E` dans la table D4). `X2_VALEURS` (valeurs des MAX) reste vide.
Rien n'est encore posé pour les MAX : ROM graphique `$5400000-$5FFFFFF` (5 segments, emplacement 5 « commun MAX »), code
`$3A0000-$3BFFFF`, T4 / T5 et RAM `$FF7F00-$FF7FFF` sont seulement réservés ; le format prévu de la liste des segments
est `greffe/max/segments.tsv` (règles M2, M4, M6 : sans objet en L1).
Précédents : ro9a38 (12/11, `2dfdb15c…`, CRC `AC7D9F00`, recette `vars_ro9a38.txt`) : ro9a37 + quatre correctifs de la
revue (R3 `R3_CREUX`, `R3_CIBLES` ; X6 `X6_FINS` ; A2a `A2A_VS` ; E2b `E2B_DEFI`), §223.
Précédents : ro9a37 (12/11, `627c98c4…`, CRC `51882820`, recette `ro9a41/greffe/vars_ro9a37.txt`) : ro9a36 traduite par
le traducteur de la greffe v161 (`e47/untranspile3_v161`) ; ro9a36 (11/11, `93e88fee…`, CRC `31F7E170`, recette
`vars_ro9a36.txt`) ; ro9a35b (08/11, `650b1bec…`, CRC `4D6E1D2D`, recette `vars_ro9a35b.txt`) (`HA_VARS`).
Expérimental.

## Contenu

| chemin | rôle |
|---|---|
| `greffe_ha.py` | étape « greffe » : matérialise le code et les relevés, puis enchaîne la greffe comme l'atelier (`construit_e3.sh`) : plan seul → table A5 → module, bloc, traduction. `--audit` : journal de tous les fichiers ouverts. |
| `fige35.py` | `materialiser` : recopie en remplaçant les marques `@HA_*@` par les chemins de la construction ; une marque non donnée devient un chemin absent (toute fuite vers l'atelier échoue). (`figer` ne sert qu'à l'atelier.) |
| `ro9a41/greffe/` | code de la greffe à l'état ro9a41 (`etape2`, `etape3`, `outils`, traducteurs de la greffe `e47/untranspile3_v161` et, pour les recettes précédentes, `e42/untranspile3_v160`) et décisions (adresses, interrupteurs) ; `vars_ro9a37.txt` = recette (celle de ro9a36 avec `TRAD=@HA_G@/e47/untranspile3_v161` ; ro9a36 = ro9a35b + `DECOR_E0=1 CONT_SORTIE=1 CONT_CHIFFRE=1`, exclusion `64b380`). |
| `ro9a41/carto/` | `commun.py` et analyses communes (code). |
| `ro9a41/paquet/paquet_fbneo.py` | paquet de la greffe (entrée `ro9a`, pilote `sfa3hahsfa`), inchangé depuis ro9a36. |

Aucune donnée de jeu. `releves_tsv.py` : tableaux des relevés (ci-dessous). Le traducteur de référence est celui du dépôt (`src/hsfa`, marque `@HA_UT@`).

## Relevés (`releves_ro9a41/`, tableaux TSV)

La greffe lit aussi des **relevés** de l'atelier, tirés de passes MAME sur le jeu et d'analyses statiques. Ils ne
contiennent que des adresses, des numéros (images, tailles, compteurs), des drapeaux et des étiquettes : aucun octet
du jeu. Ils sont versionnés en TSV (accord du 08/11, comme les tables de la Rosette des MAX), 19 tableaux, 4,7 Mo (dont
`greffe/donnees/pointeurs_prouves_union.txt.tsv`, 15/11, lu seulement par la recette `vars_ro9a43_pointeurs.txt`) :

- `greffe/traces/journaux_{u_lu,defi_lu,objets_lu}.tsv` : union des 65 journaux d'adresses lues par Upper sous MAME
  (la construction n'en lit que l'union et les noms), en plages « début-fin » ;
- `greffe/traces/*/ram.txt.tsv` : cartes RAM d'Hyper et d'Upper (adresse, 1re / dernière image lue et écrite), en plages ;
- `greffe/donnees/*.tsv`, `eu/*.tsv` : analyses (routines, décisions, homologues, variables A5, couverture).

Chaque tableau commence par un en-tête « # » : origine, mesure, format. `releves_tsv.py reconstituer` redonne les
fichiers lus par les outils (`greffe_ha.py` le fait seul) ; `releves_tsv.py verifier` compare à des relevés d'origine.
Les relevés n'ont pas changé depuis ro9a35b (79 fichiers identiques à l'octet ; ro9a37 à ro9a41 : simple renommage). Preuve :
greffe depuis ces tableaux = ro9a41 à l'octet. `--greffe-releves DOSSIER` permet d'en donner d'autres.

## Entrées venues de la construction

`HA_EXTRACT` (modules ro5 / ro9 décompressés), `HA_ANIMS` (cache des anims), `HA_XDATA`, `HA_MODULES_SON` (module ro9
corrigé + bloc `$E70000` si la table du rejeu est donnée, sinon module d'Hyper d'origine : voix de SFA3),
`HA_MAME_RO9` / `HA_MAME_RO5` (banques d'Hyper et d'Upper). Tout est produit par `hsfa_build.py` depuis l'ISO.

## Portabilité

Python + NumPy seulement (pas de MAME, pas de vasm). La greffe relance le traducteur par `sys.executable` (le
constructeur tout-en-un sert de « python ») ; liens symboliques remplacés par des copies si le système les refuse.

## Nouvelle livraison de la greffe

`hsfa_build.py` lit l'état dans deux constantes : `HA_ETAT` (code `<HA_ETAT>/`, relevés `releves_<HA_ETAT>/`) et
`HA_RECETTE` (recette `<HA_ETAT>/greffe/<HA_RECETTE>` ; le nom de la construction, `HA_NOM`, en dérive :
`vars_ro9a44.txt` -> `ro9a44_fige`, celui de la copie figée de l'atelier, écrit dans `hsfa_info.txt`). La greffe avec
les persos MAX (`hyperarcademax`) a ses propres recettes, `HA_RECETTE_MAX_BASE` et `HA_RECETTE_MAX` (`vars_ro9a45.txt` et
`vars_ro9a45_max.txt` depuis L3, 21/11 : base MAX de L3 sur ro9a45 ; l'Arcade d'Eagle, `MAX_ARCADE`, reste hors recette) ; elles
ne suivent pas `HA_RECETTE` : depuis ro9a49 (22/11), `hyperarcade` est ro9a49 et `hyperarcademax` reste ro9a45.
Une livraison qui ne change que la recette (même code, mêmes relevés, comme ro9a44) ne change que `HA_RECETTE`.
Sinon, reporter le diff du code de l'atelier (pas une nouvelle copie : elle perdrait les correctifs de portabilité),
écrire la recette, vérifier que les relevés lus n'ont pas changé (sinon `releves_tsv.py exporter`), renommer les deux
dossiers, changer `HA_ETAT` et `HA_RECETTE`, puis prouver : greffe seule = construction figée de l'atelier à l'octet, et zip complet = zip livré hors
`hsfa_info.txt` (BUILD §11).
