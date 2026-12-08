# Point d'étape du 2026-12-03 : ce qui a été fait du 01/12 au 03/12, et où l'on en est

Dépôt privé `main` au commit du présent document. Les ateliers cités sont dans `<workspace>/work/` (hors dépôt) ; chacun
a son `ETAT.md`, avec ses preuves. Les décisions du porteur sont dans `docs/ATTENTES-ET-DECISIONS.md` ; les problèmes
restants sont dans `work/CARTE/PROBLEMES_CONNUS.md` ; les points ouverts sont dans `work/CONSOLIDATION/A_APPROFONDIR.md`
(n° 38 à 41).

## 1. En une phrase

La base commune (ro9b1) porte désormais Hyper + Arcade ET la variante MAX ; le socle des décors (catalogue unique,
table par décor) est fait ; Upper et Upper MAX tournent à 140 % ; un défaut visible de la v0.1.13 (glitch avant l'écran
de score du VERSUS) est compris et corrigé ; une découverte sur le traducteur (table de hachage des adresses de code,
pleine à 90 %) fait de **la passe sur le traducteur le point de départ** de la suite.

## 2. Ce qui est versé au dépôt privé (et prouvé)

| Chantier | Ce qui change | Preuves principales | Atelier |
|---|---|---|---|
| Catalogue unique des décors (étape K) | une ligne par décor (40 d'Upper engendrées, 31 importés) ; T3, tables de sauts, familles composées depuis le catalogue ; registre des ressources | 0 octet changé : 7 recettes = copies figées ; 6 zips depuis l'ISO = contrôle | `decors_catalogue` |
| Variante MAX sur ro9b1 | `sfa3hamhsfa` construit sur la base de Hyper + Arcade (`vars_ro9b1_max.txt`) ; fiche unique des 4 MAX (`greffe/max/max_fiche.tsv`) ; cris propres d'Eagle (`MAX_CRIS_VERSION`) ; table du lot E en T4 (adresses communes de X2 identiques, contrôle permanent `x2_communes.py`) ; décor importé `$64` gardé | banc : tout le jeu hors MAX IDENTIQUE à ro9b1 ; Eagle J1 à 140 % : 926 images perdues = l'ancienne variante (pas d'aggravation) ; écarts contre l'ancienne variante expliqués ; cris `$05D9` | `max_ro9b1` (étude `max_chemin_0112`) |
| Upper et Upper MAX à 140 % | clé `cpu_68k=140` (`CPU_68K` de `hsfa_build.py`) ; banc : `--horloge` agit aussi sur upper / upper_max | aucun patch du cœur ; 4 autres zips identiques ; banc Upper MAX 103 parties OK ; images de combat sans liste : 28,7 % -> 0,4 % (Upper : 31 % -> 0,07 %) | `upper_140` |
| Étape T, table par décor | deux aiguillages 68K lisent une table de 128 mots à l'entrée du match (plusieurs décors importés actifs) ; source unique de la règle D4 ; interrupteur `DECORS_T` (**0 par défaut : rien en service**) | cycles égaux sur 176 chemins ; registres morts MESURÉS (sonde « valeur folle ») ; bancs IDENTIQUES (tout le jeu, défis `$64`, MAX) ; 3 décors activés ensemble ; relecture indépendante | `decors_T` |
| Outil de lecture du 68000 | `tools/lecture68k/lis68k.py` : désassemblage nommé par `re/`, pseudo-C Ghidra 68000, références, sur 11 cibles | 3 contrôles indépendants des noms ; capstone = unidasm sur 165 905 débuts | `lecture68k` |
| Contrôles automatiques | interrupteur versé mais hors recette (`verifie_versement` n° 7) ; « toute pose a sa ligne d'accroche » ; registre `re/drapeaux_ram.tsv` (« remis à zéro par ») ; `qui_vise.py` | contre-essais (cris d'Eagle, GENERIQUE_BUDGET) attrapés | `controles_0112` |
| Règles | ATTENTES §1 règle 10 (aucune décompilation publiée : restauration) et règle 11 (une valeur = une source ; adresse de la table à côté de chaque valeur) ; `AGENTS.md` §2 | — | — |
| Index `re/` | ≈ 40 entrées et ≈ 90 compléments (lots du 01 au 03/12) ; corrections : `0x5F9E70` = 40 lignes, défense de Yun `$70`, drapeau Arcade `$FF7E00` | `verifie.py` 0 erreur à chaque versement | divers |

## 3. Études et diagnostics rendus

- **Images perdues dans Upper MAX** (`cadence_upper_max`) : Upper MAX est un module PS2 TRADUIT (ro5) ; à 100 %, tout le
  combat est au régime « 2 listes pour 3 images » ; Eagle coûte ≈ +4,5 points de charge mais tient à 140 % dans Upper MAX.
- **a3mx à jour** (`a3mx_0112`) : défense des MAX = un mot par perso (`0x63ACB4`) : Eagle, Maki, Ingrid `$90`, Yun `$70` ;
  `$50` / `$70` n'étaient pas contradictoires (deux tables) ; réaction du CPU : 40 lignes, une rangée commune sur PSP.
- **Préparation des 31 décors importés** (`decors_integration_prep`) : données régénérables depuis l'ISO (1 manque : redessin
  du plan s3 de Rolento) ; 10 simples / 11 moyens / 9 difficiles ; paliers ≈ 19, 23, 31 décors ; décisions du porteur
  (ATTENTES, 01/12).
- **Passe « effets de bord »** (`effets_de_bord`) : 55 sites de nos modifications, 40 OK, 15 doutes, 0 problème établi ;
  registre des accroches remis à jour.
- **Bancs des doutes** (`bancs_doutes`) : staff roll après un VERSUS sans effet visible ; la greffe coûte ≈ +770 cycles /
  image en combat contre Hyper seul (dont ≈ 765 non attribués) ; talon E de la variante MAX ≈ 130 cycles / match à l'écran VS.
- **Plantage avec un décor SFA1 activé** (`diag_sfa1`) : erreur d'adresse dans l'aiguillage du type de scroll1 (`TYP1 = $FF`
  écrit par le convertisseur pour tout décor SFA1), pas l'étape T ; correction prototypée (`=00` + garde) ; le scroll1 des
  décors SFA1 est à masquer (par les données).
- **Glitch avant l'écran de score du VERSUS** (`glitch_result`, défaut de la v0.1.13 publiée) : le talon `result`
  (RESULT_COUCHES) posait les bases de plans d'Hyper AVANT l'assombrissement (≈ 16 images dessinées avec les tuiles
  d'Hyper) ; correction `RESULT_COUCHES_FONDU=1` (le talon joue lui-même la sous-scène d'origine) ; 48 captures changent,
  rien d'autre ; décor d'Hyper à cycles égaux. En cours : sauvegarde de D7 et recette combinée avec T.
- **Lot 0 des décors, conception** (`decors_lot0`) : lois de défilement des 12 décors SFA2 lues dans le code d'arcade (30 / 35
  plans exacts) ; scroll1 SFA1 par les données ; **découverte** : ajouter du code traduit réarrange la table de hachage du
  traducteur (pleine à 90 %, 38 sondes en moyenne) et change le coût de ≈ 1 800 routines d'Upper. Réalisation SUSPENDUE.

## 4. Ce qui n'est PAS en service

- L'étape T (`DECORS_T=0`), le correctif du glitch (`RESULT_COUCHES_FONDU=0`) : versés ou prêts, désactivés ; la recette
  combinée et son zip d'essai attendent la décision sur la base.
- La consolidation d'Eagle, les lots de décors : attendent la base.

## 5. Le point de départ de la suite : la passe sur le traducteur

Décision du porteur (03/12) : repartir d'une base saine et bien quadrillée plutôt que d'empiler des contournements.
L'étude en cours (`work/etude_traducteur`) mesure la table de hachage et le surcoût de la traduction routine par
routine, décompile ce qui est douteux ou utile (en interne), et propose une « base saine » (scénarios minimal et large,
avec replis). Ensuite seulement : nouvelle base prouvée d'un bloc, puis lots de décors et consolidation d'Eagle dessus.

## 6. Leçons retenues (détail : `work/CARTE/RETOURS_EXPERIENCE.md`)

- Briefs : liste NOMINATIVE des documents et tour global des OUTILS (dont Ghidra, oublié des documents puis retrouvé) ;
  le rapport dit les lectures faites ou non.
- Les leçons « sans adresse » des agents sont traitées à chaque fusion de l'index.
- Le banc ne voit pas quelques cycles à l'entrée des matchs : la règle « 0 cycle » repose sur la preuve par les octets ;
  et un défaut de quelques images échappe aux captures périodiques : captures à chaque image dans les fenêtres sensibles.
- Deux horloges différentes ne se comparent pas au banc (le hasard du jeu change).

## 7. Complément de l'après-midi (03/12) : étude du traducteur rendue, décision

- **Étude** (`work/etude_traducteur/ETUDE.md`, mesure vérifiée par une relecture indépendante : `MESURE_HACHAGE.md`,
  `verification/VERIFICATION.md`) : la table de hachage des adresses de code est pleine à 90 % mais **jamais lue en combat**
  (18 parties) ; aucune étape récente n'a changé le coût des 8 clés cherchées ; le surcoût de la traduction en combat
  ≈ 22 % ; les +669 cycles / image de la greffe sont attribués (arbre de conversion plus profond + 3 talons) ; gain mesuré
  du motif BCD : −9 132 cycles / image (−6 %).
- **Décision du porteur** : scénario **intermédiaire** maintenant (outils du banc d'abord, motif BCD, retrait des appels de
  talons inutiles prouvés, contrôles de la table ; une bascule « même résultat » ; objectif 120 %), le **large** plus tard.
  Décors : reprise samedi 05/12.
- **Outils** : `tools/lecturemips/lismips.py` (lecture du MIPS PS2 : Ghidra R5900 via l'extension
  *ghidra-emotionengine-reloaded* déjà installée, sauts indirects, pont MIPS <-> 68K), à côté de `tools/lecture68k/`.
- **Banc du candidat `ro9b2`** (T + correctif du glitch) : IDENTIQUE partout, transitions = différences attendues ;
  mise en service après l'essai du porteur et l'intégration à la nouvelle base.
