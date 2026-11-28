# Ajouter un décor importé (SFA1 / SFA2) à la greffe Hyper + Arcade

**English: [ajouter-un-decor-importe.md](ajouter-un-decor-importe.md)**

Guide opérationnel, tiré des chantiers E2 / E3 et de la prépublication v0.1.13 (21-24/11/2026).
Premier décor importé en service : `$64`, M. Bison de SFA2.
Références détaillées :
- `<workspace>/work/decors_e2/ETAT.md` ;
- `<workspace>/work/decors_e2/RELECTURE_E3.md` ;
- `<workspace>/work/prepub_decors/ETAT.md`.

## 1. La chaîne

1. **ISO -> entrées.**
   - Extracteurs : `tools/decors/sfa1-iso/extrait_sfa1.py`, `tools/decors/sfa2-iso/extrait_sfa2.py` (`--iso`).
   - Ils sont lancés par l'étape `decors` de `hsfa_build.py` (versement P1, atelier `<workspace>/work/prepub_constructeur`).
2. **Entrées -> lots : convertisseur v4.**
   - Fichier : `tools/decors/integration/convertit_decors.py`, version v4 (versement P1).
   - Format des pas d'animation : [drapeaux, durée], alignés sur 4.
   - Le long des cadres 0 / 2 est réaligné sur 4 (alignement d'adresse).
   - Octet +6 des enregistrements = couche d'Upper (0 sous 8, 2 sinon).
   - Avec les lots v3, les objets meurent à leur première image.
3. **Contrôle statique d'un lot.**
   - `verifie_lot_upper.py` (copie d'atelier `<workspace>/work/decors_e2/convertisseur_v4/` ; convertisseur v4) relit le lot comme le moteur d'Upper.
   - Exigence : 0 défaut pour SFA1 et pour SFA2.
4. **Objets « à gestionnaire »** (classes sans équivalent générique d'Upper).
   - `tools/decors/sfa2-iso/releve_classes.py` (outil d'atelier, relevé chrono MAME de l'arcade) produit
     `tools/decors/integration/classes_mesurees.tsv`.
   - Le convertisseur LIT cette table ; il ne lance pas l'outil.
   - C'est une exception accordée : la table est versée, avec sa provenance.
5. **Recette** : `vars_ro9a50_decors64.txt`. Interrupteurs, chacun à 0 par défaut :
   - `DECORS_LOTS`, `DECORS_FAM` (tables par `$100` unifiées à 93 entrées en T3), `DECORS_BASES=ordre`, `DECORS_68K`,
     `DECORS_LOTS_F351=0` ;
   - `DECORS_OBJ` puis `DECORS_OBJETS` (objets : OBJU du lot, ANIO unifiée, emplacement 5) ;
   - `DECORS_LISTE=<décors activés>`, `DECORS_D4` (la règle D4 atteint les décors activés) ;
   - `PLANS_DECOR_U=6400,4440,44a0` (alias, voir §3) ;
   - `DECORS_RAYONS` (fond de la fin par super) ;
   - `DECORS_RESULT=0`, car `RESULT_COUCHES=1` est dans la base ;
   - `DECORS_VICT_MARQUE` (victoire, voir §3), `DECORS_CONT_MARQUE` (CONTINUE / GAME OVER d'Upper, voir §5).
   - Les assertions de `greffe3.py` imposent les dépendances.
6. **Cœur et zip** :
   - emplacement 5 : patch 0036, clé `commun_hsfa=4000`, table `f4000` ; [emplacement-5](emplacement-5.fr.md) ;
   - `bases_import` : patch 0037, écrit dans le zip depuis `greffe.json` `decors_fam.bases_import` ;
   - marque `$8000` des bases : patch 0017, `marque_upper=8000`.
   - Un cœur sans ces patchs montre le décor sans ses objets, avec 1 à 3 images en vrac à chaque transition
     (`<workspace>/work/prepub_decors/planches/p2_*.png`).

## 2. Un décor de plus

- **Entrées** : le décor est dans les lots (les 18 décors SFA2 et les 13 SFA1 sont convertis) : l'activer, c'est l'ajouter
  à `DECORS_LISTE` (valeurs seulement), et RIEN d'autre.
- **Ne JAMAIS toucher `decors/d4/regle_d4_l1.tsv`.** La règle porte déjà tous les décors SFA1 / SFA2 (`$50-$72`, `$A0-$B8`)
  pour tous les ids de version. Elle est partagée par les recettes en service, ro9a50 et MAX (`D4_REGLE`) : la modifier change
  leur table D4 et casse les témoins à 0.
- **Un seul décor activé aujourd'hui.** Avec un 2e, la construction s'arrête sur ces assertions :
  - `vs_decor` : il n'existe qu'UNE case morte pour le test du décor activé ;
  - `d4_vs` : l'équilibrage des cycles ne vaut que pour un test.
  - Il faut alors une **table par décor** : lecture indexée qui donne le drapeau et la famille, à cycles égaux sur les
    chemins natifs, à prouver par `tools/decors/preuves/cycles_talons.py`.
- **Codes et places** :
  - codes d'objets en emplacement 5 (`f4000` : SFA2 `$8000-$9F6F`, SFA1 `$A000-$A32F`) ;
  - réserver dans `re/allocations.tsv` ;
  - ANIO : imports de 21 Ko sur 32 Ko avant la tête : une famille de plus ne tient pas (une tête par famille, ou des imports des deux côtés) ;
  - palettes d'objets : rangs `$0F-$14` (PLOB[0..5]) ; au-delà, l'objet est refusé.
- **Objets à gestionnaire** : relevé chrono du décor puis `releve_classes.py`. Les objets non résolus sont listés et omis.
- **Objets ancrés à la caméra** (ex. reflets B03 de `$64`, octet 9 <= 4 : X + `$144(A6)`) : NON résolus.
  Il faut écrire leur gestionnaire en 68K, ou établir une loi par un relevé à caméra mobile.

## 3. Pièges connus (symptôme -> preuve)

- **Un cycle à l'entrée des matchs déphase une fin.**
  - Un `BRA.B` (+10 cycles) sur le chemin d'un décor d'Upper a désynchronisé la fin `08_Z2` de l'image 17 512.
  - Preuves : bissection et empreintes RAM (`<workspace>/work/decors_e2/ETAT.md` 23/11 17:30).
- **Tests de repli : à cycles égaux.**
  - `CMPI` + `BEQ` = +24 cycles par entrée de match en repli (relecture P4).
  - vs_decor : la case morte du repli prend ce test. d4_vs : `CMPI.W #v,D0`, `BNE` pris et une queue copiée.
  - Preuve : `tools/decors/preuves/cycles_talons.py CAND REF`.
- **Bases des plans hors combat.**
  - RESULT du VERSUS : réglé par `RESULT_COUCHES`.
  - Victoire après un combat sur un décor importé : plans_vict posait s1 = `$400` et le scroll1 du décor s'affichait en tuiles parasites.
  - `DECORS_VICT_MARQUE` pose s1 = famille | `$8000` (marque 0017) ; `DECORS_CONT_MARQUE` fait de même pour le CONTINUE /
    GAME OVER d'Upper (§5).
  - Le banc MAME ne connaît pas la marque : vérifier sur FBNeo (`<workspace>/work/prepub_decors/planches/fb_victoire_64_avant_apres.png`).
- **Faux positifs de la règle 0037 hors combat.**
  - Le bit 7 de `$FE10` reste posé après le match.
  - Toute base égale à un alias de `PLANS_DECOR_U` est alors substituée.
  - Les alias `$6400/$4440/$44A0` ne sont écrits que par les groupes « combat » ; ne pas les réutiliser ailleurs.
- **Codes du scroll3 sur 14 bits** : SFA2 n'atteint pas les tuiles d'Upper depuis sa base s3. `DECORS_RAYONS` copie les tuiles des rayons (`rayons_sfa2.bin`).
- **Format ANIO** :
  - pas [drapeaux, durée] ; réalignement du long des cadres sur 4 ; couche à l'octet +6 ;
  - clôture des suites d'Upper par `suites_pas` (fin `$50ADFC` = 1er cadre cité : `<workspace>/work/prepub_decors/preuves/fin_anio_p4a.txt`) ;
  - les sauts absolus continuent dans l'original (inchangé).
- **En Arcade, un décor importé n'arrive que par le DÉFI.**
  - Le tirage prend le décor du perso de base ; `T_D4A` n'est lue par aucun talon (garde `garde_t_d4a`, §5) ; le boss final
    (rang `$14C`) n'est jamais tiré.
  - Revanche après un CONTINUE contre un CPU tiré en ZERO 2 / ALPHA : mesuré le 28/11 (Bison ALPHA `$6A`, fin `17_Z3` ; Cammy
    ALPHA `$7E`, fin `0f_A` ; J1 perd puis continue). La revanche repasse par le site 1 du tirage (copie de `0x24EA30`) APRÈS
    la réécriture de `$103` par Upper (id de base `$0A` / `$16`) : la version est tirée de nouveau et le décor est celui d'Upper
    (`$2A` / `$2C`). Jamais `$64`. Runs `pd2_b1a_17Z3`, `pd2_b1a_0fA` (`<workspace>/work/prepub_decors2/ETAT.md`).
  - Ne pas croire les 85 fins sur ce point : elles ne passent jamais par le décor importé.
- **Banc** :
  - `--decor XX` impose le drapeau 1 (décor d'Upper), pas `$80` ;
  - deux `--sonde` dans une même partie entrent en récursion (`SONDE_SUITE` partagé) ;
  - un abonnement Lua `emu.add_machine_stop_notifier` doit être gardé dans une globale.

## 4. Preuves obligatoires avant de verser

1. Témoins à 0 :
   - recette en service = sa copie figée (`md5sum -c`, PROVENANCE / env.sh seuls) ;
   - MAX = pM (`compare_arbres`).
Outils : `tools/decors/preuves/` (`cycles_talons.py`, `13_formes.py`, `traduit_sent.py`, `cycles_plans_scene.py`) et
`tools/bancs/banc_ref_lua/{decor_journal,sonde_b1}.lua` (ligne « décor joué par match » du banc unique, installée le 28/11).

2. `tools/decors/preuves/cycles_talons.py` sur vs_decor / d4_vs : chemins natifs mot pour mot ou à cycles égaux.
3. `tools/decors/preuves/13_formes.py` : seules les formes voulues changent.
4. Banc complet AVEC les 85 fins et la jumelle (banc unique, ligne « décor joué par match »).
   - Attendus qualifiés : bd.txt `$1C` d'écart constant ; sentinelles : `tools/decors/preuves/traduit_sent.py --admis --attendus`.
   - Sentinelles du décor `$64` contre la version publiée (ro9a50b) : 70 fins sur 85 sont identiques après traduction des adresses.
   - Les 15 autres (01_Z, 03_A, 03_Z, 05_Z3, 06_A, 07_Z2, 08_A, 08_Z, 08_Z2, 0c_A, 0c_Z, 0c_Z2, 0d_Z2, 0e_Z2, 19_Z3) ont 1 ou 2
     lignes de plus ou de moins : 1 ou 2 événements en plus ou en moins à l'entrée du combat final (appelant `$000C3E`).
     Captures et durées sont identiques. C'est un écart d'EXÉCUTION contre la version publiée, pas une adresse traduite : leurs
     30 lignes d'attendus sont mesurées à part (pas par `--attendus`).
   - Couverture : en Arcade, le repli de vs_decor est presque absent du banc (1 entrée, repli SFA1). Ajouter la partie
     `--parties j2 --defi-perso 01.Z2` (Ken ZERO 2 : demande `$52`, repli SFA2).
5. Le décor joué par la règle D4 naturelle :
   - VERSUS (`--liste-vs`, J2 Bison / Cammy ZERO 2 / ALPHA) ;
   - défi gagné et perdu (`--defi-perso 0a.Z2 [--defi-perd continue|gameover]`) ;
   - défi sans vainqueur (`--defi-perso 0a.Z2 --sonde tools/bancs/banc_ref_lua/sonde_b1.lua --sonde-env B1_NUL=1,NF=20600` :
     vies égales, manches nulles au temps, puis CONTINUE / GAME OVER d'Upper sur le décor importé).
6. FBNeo, cœur à jour (ce que le banc ne voit pas : marque 0017, emplacement 5) : `<workspace>/work/prepub_decors/outils/{fb_vict,fb_defi,fb}.sh`.
7. Oracle PS2 sur les écrans touchés. Tuiles par image (max 858 sur `$64`, marge 165).

## 5. Écrans d'après-combat sur un décor importé : un cas corrigé, un cas bordé (gardé à la construction)

1. **CONTINUE / GAME OVER d'Upper après un combat sur un décor importé : CORRIGÉ (`DECORS_CONT_MARQUE`, 28/11).**
   - Cause mesurée (sonde des bases, run `pp_b_cont64`, décor `$64` imposé) : plans_s6 / plans_s8 (`stub_plans_scene`,
     `plans_scene_u`) posent s1 = `$400` et les alias s2 / s3 (`$4440/$44A0`), substitués par 0037 ; ce s1 `$400` est partagé
     avec les décors d'Upper. Le scroll1 du décor SFA2 s'affiche en tuiles parasites (`<workspace>/work/prepub_decors/planches/borde1_continue_gameover_64.png`).
   - Routine : talons plans_s6 / plans_s8 (image `$0BF16A` dans ro9a51_candidat_fige).
   - Jamais par le CPU : il n'est jamais sur un décor importé, revanche après un CONTINUE comprise (§3, mesuré le 28/11).
   - ATTEIGNABLE par deux humains (mesuré le 28/11, run `pd2_b1b_nul2` / `pd2_b1b_nul3`) : défi d'un challenger Bison / Cammy
     ZERO 2 / ALPHA (décor `$64`) qui finit sans vainqueur (mesuré : 4 manches nulles au temps ; le double K.O. n'a pas été joué).
     La scène 6 d'Upper (CONTINUE de J1) s'affiche sur `$64` avec le défaut ci-dessus
     (`<workspace>/work/prepub_decors2/planches/b1b_nul_scene6_64.png`), puis la sélection (J1 reprend, « CONTINUE? » de
     J2) ; sans Start, compte à rebours puis GAME OVER (scène 8, même talon). Aucun blocage.
   - Correction (décision de l'utilisateur du 28/11) : `DECORS_CONT_MARQUE=1`, même voie que `DECORS_VICT_MARQUE`.
     `_bases_flag(..., fam)` ajoute à plans_s6 / plans_s8 un `BMI` sur le bit 7 de `$FE10` vers un bloc hors ligne (après le
     `RTS`) : s1 = base s1 de la famille | `$8000` (marque 0017 : tuiles de la famille et banque commune d'Upper pour les objets
     du CONTINUE), s2 / s3 = bases de la famille.
   - Coût accordé : +8 cycles par image des scènes 6 / 8 sur un décor d'Upper (`BMI` non pris), hors combat et hors entrée
     de match ; décor d'Hyper : mot pour mot. Preuve : `tools/decors/preuves/cycles_plans_scene.py`
     (`<workspace>/work/prepub_decors2/preuves/cycles_plans_scene_p52.txt`) ; `13_formes` : seuls plans_s6 / plans_s8 changent.
   - Mesures (banc et FBNeo, cœur de release) : `<workspace>/work/prepub_decors2/ETAT.md`.
2. **Fin après un combat final sur un décor importé.**
   - Cause : la fin (scène A, plans_sA = `stub_plans_scene` sans drapeau) pose `PLANS_UPPER` (`$400/$440/$4A0`), alors que la
     mémoire de plans garde le décor SFA2 du combat. D'où le fond du dialogue d'après-combat en tuiles parasites.
   - Ensuite, la scène 8 (plans_s8) pose les alias s2 / s3 ; avec `$FE10` = `$80` encore posé, la règle 0037 les substitue.
   - Mesure : `<workspace>/work/prepub_decors/ETAT.md` 24/11, sonde des bases, run `pp_f_final64_p4b`. `DECORS_VICT_MARQUE` n'y change rien
     (83 / 83 captures identiques). Planche : `<workspace>/work/prepub_decors/planches/p3_final64_fin.png`.
   - Routines : scène A, talon plans_sA (image `$0BF250`) ; scène 8, plans_s8 (`$0BF1E8`).
   - Correction : un test du drapeau dans plans_sA, soit `TST.B $FE10(A5)` + `BMI` non pris ≈ 20 cycles par image de CHAQUE
     fin native (accord nécessaire), ou effacer `$FE10` / les plans à l'entrée de la fin sur ce seul chemin.
   - Non atteignable : le boss final n'est pas tiré.
3. **Drapeau `$80` resté posé hors combat** (après un VERSUS sur un décor importé, d4_vs hors VERSUS ne réécrit pas `$FE10`) :
   essais TRAINING (MAME) et démonstration (FBNeo) avec `$80` posé : identiques (`<workspace>/work/prepub_decors/ETAT.md`).
4. **Garde** (`greffe3.py`) : la construction S'ARRÊTE si :
   - un id ZERO 3 (< `$30` : CPU, boss, rival) mène à un décor activé ;
   - un talon émis lit `T_D4A` (`garde_t_d4a`, après l'assemblage des talons ; seules les bases biaisées des lectures des
     tables de mode, `_adr_tm(k) - $80` après `D0 = TIR_V`, y sont admises) ;
   - `DECORS_D4` + `DECORS_LISTE` sont posés sans `DECORS_VICT_MARQUE` ou sans `DECORS_CONT_MARQUE`.
   - Contre-essais : `<workspace>/work/prepub_decors/preuves/garde{1,2}_greffe_ha.log`, `<workspace>/work/prepub_decors2/preuves/garde{3,4}_greffe_ha.log`.

## 6. Ouvert

- 2e décor : table par décor (§2).
- Reflets B03 (ancre caméra) ; classes SFA2 non résolues (`<workspace>/work/decors_e2/e3/releves/releve_classes_sfa2_tous.txt`) ; relevé chrono SFA1 (format `anim2.lua`).
- Cas bordé du §5 (fin après un combat final sur un décor importé).
- Recette MAX + décors jamais construite ; Eagle et le pilote avec MAX non joués sur un décor importé.
