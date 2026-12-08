# Point d'étape du 2026-12-06 : ce qui a été fait du 04/12 au 06/12, et où l'on en est

Dépôt privé `main` au commit du présent document. Les ateliers cités sont dans `<workspace>/work/` (hors dépôt) ; chacun
a son `ETAT.md`, avec ses preuves. Les décisions du porteur sont dans `docs/ATTENTES-ET-DECISIONS.md`. Point précédent :
`POINT-ETAPE-2026-12-03.md`.

## 1. En une phrase

Le plan est passé en 6 étapes (SFA3, Upper, persos MAX par la PSP, Hyper, préparation de tous les ajouts, réalisation) ;
les deux premières sont faites et versées (SFA3 et Upper sur la nouvelle base, prouvés « même résultat », plus la
correction d'un défaut de synchronisation hérité du portage) ; la conception des persos MAX par la version PSP avance ;
la nouvelle base Hyper est en cours.

## 2. Le plan en 6 étapes (décision du porteur, 05/12)

1. SFA3 : nouvelle base (fait) ; 2. Upper : nouvelle base (fait ; Upper MAX construit comme avant d'ici l'étape 3) ;
3. persos MAX par la version PSP, adaptés dans le nouvel Upper (traducteur unique), Eagle consolidé dès cette étape ;
4. nouvelle base Hyper ; 5. préparation de TOUS les ajouts à la fois sur la base Hyper (greffe Hyper + Arcade REPENSÉE,
MAX, Maki / Yun / Ingrid, 31 décors importés) : un plan avec des endroits définis ; 6. réalisation (greffe, puis MAX,
puis décors par lots). L'implantation actuelle de la greffe et des MAX peut être consultée, mais chaque choix y est
challengé (place, optimisation).

## 3. Ce qui est versé au dépôt privé (et prouvé)

| Chantier | Ce qui change | Preuves principales | Atelier |
|---|---|---|---|
| Nouvelle base SFA3 | réorganisation des données par format (étapes A, B, E, F, C), motif BCD, retraits de talons prouvés | passes à 200 / 400 / 800 % « même résultat » ; contre-essais par format ; essai du porteur | `base_inter` |
| Nouvelle base Upper | même recette + réparation de l'animation 47 de Sodom (correction du jeu séparée, `CORRIGE_JEU`) ; types d'objets `$22`-`$2E` lus et prouvés | 200 % même résultat ; lecture forcée de l'animation réparée ; Upper MAX inchangé (garde de recette) ; essai du porteur | `base_inter` |
| Correction de la course de synchronisation (`ATTENTE_SURE`) | le « test puis attente » du jeu perdait un tour si l'image tombait entre les deux ; la correction rattrape ce tour dans le même ordre de service des tâches que le jeu d'origine | 0 image sans tour à 100 % ; SFA3 42/42 ; fins Upper 40/40 à 120 et 140 % ; 200 % : deux fins d'Upper ont une image d'avance, tracées (course rattrapée) ; coût ≈ 0,1 % ; contre-essai d'octets | `base_inter` |
| Gardes et contrôles | garde d'Upper MAX : clés de recette dérivées des recettes du constructeur ; `tools/bancs/controle_gfx.py` (ROM graphiques d'une référence de banc cohérentes avec ses tuiles) | contre-essais (clé injectée, mélange injecté : arrêt) | `base_inter` |
| Outils de lecture | `flot.py` (sauts courts, bornes des tables), Ghidra 68000 fiabilisé (A5, graines, contrôle automatique), `lispsp` (lecture du programme PSP de SFA3 MAX, dont « qui écrit ») | contre-épreuves contre Ghidra (≈ 91 000 écritures) ; correction de 257 adresses de relocation | `outils_lecture_0512`, `max_psp_etape3` |
| Index `re/` | décors SFA1 / SFA2 (reconnaissance par le code), Upper, lecture PSP des persos MAX (5 lots) | `verifie.py` 0 erreur à chaque versement | divers |

## 4. Études et décisions en cours

- **Persos MAX (étape 3)** (`max_psp_etape3`) : lecture complète de la version PSP. Décisions du porteur : tables par
  perso à 48 entrées émises par le traducteur, entrées dans les tables d'aiguillage, palettes d'effets en blocs entiers,
  manques portés (réaction 36, contre type 10, intros croisées), bloc `$C00000` supprimé, débordements PSP remplacés par
  une valeur proche déclarée (après preuve de l'erreur), flammes d'Eagle par la forme 1, boucle des bâtons d'Eagle
  portée sur une voie séparée, fondu de Maki et gris de Yun portés, rythme d'Upper pour les intros. Place du code MAX :
  retrait de la table triée du traducteur (lue morte, preuve au banc exigée) et sortie de la table de hachage, sous MAX
  seulement. Trouvé : la conversion des acteurs de fin perd le dernier acteur de chaque groupe (22 acteurs ; décor
  parasite derrière l'image finale de Maki, vu par le porteur sur le jeu réel).
- **Nouvelle base Hyper (étape 4)** (`base_hyper`) : même recette, course corrigée aussi dans Hyper, animation 47
  réparée ; les 5 données d'animation défectueuses d'origine sont RÉPARÉES (décision du porteur), chacune après lecture
  de l'intention (dont une variante inachevée de Bison ZERO, `$3E`, jamais posée par le jeu) ; Hyper + Arcade et sa
  variante MAX inchangés à l'octet (gardes).
- **Décors** (`decors_reconnaissance`) : classes des objets et tables de nombres de SFA1 / SFA2 établies par le code ;
  décisions du porteur (salut des soldats de `$64`, réservoir B, rayons 0-15, régions).

## 5. Leçons retenues (détail : `work/CARTE/RETOURS_EXPERIENCE.md`)

- Une correction qui rattrape un réveil doit rendre le même ordre de service des tâches que le réveil normal : mesurer
  l'ordre avant de conclure.
- Un écart n'est accepté qu'après trace : « même suite au décalage près » était faux tant que le diff complet n'était pas
  fait.
- Une liste recopiée à la main finit par oublier une clé : la dériver de sa source.
- Les références du banc : ROM graphiques et tuiles de la même source (ro5 / ro9), ROM d'arcade pour ro3 ; l'empreinte du
  banc ne les couvre pas : contrôle dédié.
- Après une coupure (réseau, limite d'usage) : lire l'état réel par PID et les sorties avant de relancer.
