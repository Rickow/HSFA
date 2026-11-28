# Bancs : lanceur commun, empreinte, banc de jour

Outils communs à toutes les mesures du projet. Dans l'espace de travail, ils vivent dans `<workspace>/work/outils/` :
les autres bancs (`tools/banc-coups`, `tools/frame-data-max`, `tools/greffe-arcade/outils`…) les appellent par ce chemin.
Copier ce dossier là, ou y faire un lien.

| fichier | rôle |
|---|---|
| `lance_emu` | **lanceur commun** des émulateurs (MAME / fork, FBNeo, PPSSPP, PCSX2). Il applique `nice -n 19` et limite les places de la machine (verrous `flock`). Il tient un registre (`registre_emu/`, ou `LANCE_EMU_REGISTRE`) et refuse `-state` pour MAME. Les arrêts se font par PID enregistré, jamais par `pkill -f`. Depuis le 17/11 : un lanceur EN ATTENTE d'une place est inscrit (`registre_emu/attente/`) et `--arrete AGENT` le tue (il ne lance jamais) ; un SIGTERM reçu par `lance_emu` est transmis au groupe de l'émulateur, puis `kill -9` du groupe après `LANCE_EMU_DELAI` s (défaut 8) : `kill <PID de lance_emu>` suffit, sans orphelin. |
| `empreinte.py`, `empreinte.sh`, `empreinte.lua` | **empreinte** de ce que l'émulateur charge vraiment, calculée sur la ligne de commande effective. `ATTENDU_MD5` / `ATTENDU_REF` : en cas d'écart, rien n'est lancé (code 86). `empreinte.lua` donne une preuve interne : CRC de la ROM vue par le 68000. |
| `references.example.tsv` | références nommées pour `ATTENDU_REF` (versions figées). Copier en `references.tsv` et adapter. |
| `banc_jour.sh`, `banc_jour.py`, `banc_jour_lance.sh` | **banc de jour** : non-régression des 4 jeux sur les dernières versions FIGÉES, en 8 étapes et en 8 h au plus. Les étapes sont : commandes et fins SFA3, fins d'Upper, VERSUS d'Hyper, fins de la greffe, Upper MAX. Les étapes `banc_ref_*` passent par le banc unique ; à la fin, `banc_jour.py --bilan` lit leurs `runs/jour_<date>_<greffe\|max>/RESUME.md` sur place et les intègre au `RESUME.md` du jour (titre, code de sortie ; plus de copie). |
| `banc_ref.sh`, `banc_ref.py`, `banc_ref_lua/` | **banc unique de non-régression** : une construction contre une référence (`--contre`), toutes les parties par un seul lanceur (environnement vide, nvram / cfg neufs, `-noreadconfig`, contexte md5 par partie), résultats de la référence en cache (rejoués si leur contexte change), résumé `RESUME.md`. Greffe : VERSUS, TRAINING, Arcade par le menu, CONTINUE, GAME OVER, 2e joueur (défi), 85 fins, 40 décors (jumelle `TIRAGE_CPU=0`), japonais (non disponible, motif écrit) ; Upper MAX : Arcade, croisés, fins. États de DIAGNOSTIC par construction (sauvegarde / chargement par le Lua, jamais `-state`), jamais comptés comme preuve. |
| `preuve_traces.py` | compare les sorties du banc unique à des traces établies par d'autres harnais (autres noms de fichiers). |
| `banc_jour.conf.example` | réglages du banc de jour : versions figées, places, budget, étapes. Copier en `banc_jour.conf`. |
| `compare_zips.py` | compare des zips membre à membre (deux zips, deux dossiers de zips ou deux sorties de construction) et nomme la **cause** probable de chaque différence (programme, graphismes reconstruits depuis l'ISO, sons PS2, table du rejeu, flux, provenance) ; `hsfa_info.txt` admis par défaut (comparé par md5 / taille des sources), `--strict` sinon ; code 0 = identiques. |
| `compare_arbres.py` | compare deux dossiers (deux constructions, une construction et sa copie figée) : liens suivis, textes aussi comparés hors CRLF ; `--ignore env.sh`. |

```sh
source config.env                         # HSFA_WORKSPACE (voir config.example.env)
tools/bancs/lance_emu --liste             # ce qui tourne, pour qui (et les émulateurs « hors registre »)
tools/bancs/lance_emu --agent essai -- mame sfa3u ...   # attend une place libre
tools/bancs/banc_jour.sh --sec            # essai à blanc : versions, empreintes attendues, commandes, durée
tools/bancs/banc_jour.sh                  # le banc complet -> <workspace>/work/banc_jour/AAAA-MM-JJ/RESUME.md
tools/bancs/banc_ref.sh ro9a45_fige --contre ro9a44_fige [--parties versus,fins] [--attendus F] [--upper]
                                          # banc unique -> <workspace>/work/banc_unique/runs/<nom>/RESUME.md
```

Banc unique (`banc_ref.sh --help`) : tout vient de la construction essayée (ROM, blocs, banques, tuiles `decors_gfx`,
`hsfa_gfx_max.bin`) ; les tuiles communes viennent des références figées (`work/references/<VERSION>` de
`banc_jour.conf`). La navigation du menu s'adapte seule à l'interrupteur `MENU_CURSEUR_ARCADE` lu dans `greffe.json`.
Deux parties ne se comparent que si leurs lignes « banc » de contexte sont égales (cps2f, Lua, tuiles communes,
recette) ; sinon « NON COMPARABLE ». Le verdict de chaque partie (exception, blocage, scène non atteinte) ne dépend pas
de la comparaison. Les différences déclarées dans un fichier `--attendus` sont « attendues », les autres « à qualifier ».
Fichiers d'attendus : `banc_ref_attendus/` (une ligne par différence voulue, avec sa justification ; « ~motif » = expression
rationnelle sur le détail). Arrêt d'un banc : `kill $(cat <atelier>/runs/<nom>/banc.pid)` (PID du python, écrit au début ;
il arrête ses `lance_emu` et ses émulateurs par PID ; ne pas commencer par `lance_emu --arrete AGENT` : le script vivant
lancerait la suite ; depuis le 17/11, `lance_emu --arrete AGENT` tue aussi les `lance_emu` qui attendent une place). Une partie dont l'émulateur a été tué (code 137, 143, 129, 130 ; un plantage 139 / 134 reste « finie », KO) n'est jamais « finie » : `tuee.txt` au
lieu de `fini.txt`, rejouée à la reprise ; une ancienne trace « code 137 » est refusée de même (reprise et cache).
Comparaison et cache lisent le contexte canonisé : `greffe_max` se compare à `greffe` (persos MAX contre une référence
sans MAX ; la référence garde son propre jeu), les tuiles propres à la construction (`decors_gfx/`, `hsfa_gfx_max.bin`)
sortent de la clé `HSFA_GFX` (leurs md5 restent dans les lignes « constr »), les Lua du banc comptent par leur nom.
Cache des références par empreinte : `cache/<empreinte>/`, et les anciens `cache/<nom>_<empreinte>/` de toute copie.
Partie `final` (sur demande : `--parties final`) : Arcade jusqu'au combat final, captures alignées sur l'entrée de la
scène (`A5+8 = 6`), `--final-pas` / `--final-n`, `--boss`, prises de PC `--prises pc,pc` (`prises.txt`, hors comparaison),
planche `final_<clé>.png` ; greffe, Upper MAX (Eagle, Maki, Yun, Ingrid) et oracle Upper (`fige/ro5_v161`, jeu `upper`).
Décor imposé (greffe) : `--decor XX` (à chaque écriture de `$FF7E10`, `$100(A5) = XX` et drapeau 1 ; clés `_decorXX`). États de diagnostic : `--diag-sauve IMAGE` /
`--diag-charge NOM` (une partie, sauvegarde / chargement par le Lua, nom = empreinte de la construction, refus sinon ;
le résumé l'écrit « DIAGNOSTIC », jamais une preuve). Preuve à une lecture : `preuve_traces.py FAMILLE BANC ETABLI [PREFIXE]`.
Atelier (cache, parties, états de diagnostic) : `BANC_REF_ATELIER`, défaut `<workspace>/work/banc_unique` ; écran :
`BANC_REF_DISPLAY` (Xvfb lancé s'il manque ; jamais `:0`).

Banc unique 3 (22/11) : chaque partie enregistre aussi `listes.txt` (empreinte et nombre de tuiles de la liste d'objets
CONVERTIE, image par image) et `selection.txt` (chaque sélection validée : `$102 $103 $117 $129`, bouton), hors de la
clé de comparaison ; `--listes` compare les listes image par image (1re image différente, plages ; attendus par plages
d'images `a-b`). Une trace code 0 sans sa ligne de FIN (journal « FIN », `bd.txt`, `final.txt` « FIN_CF ») ou avec un
fichier d'observation coupé n'est pas finie (`tronquee.txt`, rejouée une fois tout de suite s'il y a de la place) ;
garde disque : aucune partie lancée sous `BANC_REF_PLACE_MIN_GO` (10) Go libres, code 76 de `lance_emu` = lancement
refusé (`refusee.txt`), arrêt propre. `--sonde LUA [--sonde-env K=V,…]` ajoute une Lua aux parties (fichiers listés, non
comparés) ; `--pile` (plus basse pile des 16 tâches, marge en baisse signalée) ; `--perso PP.V`, `--bouton LP|MP|…[,…]`
(un par sélection), `--couleur XX` (`$129` imposé en RAM), `--joueur 2` (Arcade côté 2P) ; `--rejoue-parties PARTIE[/CLÉ],…`
(une partie seulement, même `--nom`) ; `--porte` (VERSUS et Arcade courts + une fin, cadence image par image, ≈ 2 min) ;
`--cache-seul` (rejoue la construction comme référence, une passe) ; partie `vs_eagle` (pilote MAX). Entrées tirées de
la construction : `HSFA_BASES_IMPORT` (`greffe.json`, fork patch 0037), grille du pilote MAX dans les Lua de menu.
Chemins surchargeables (essai d'une installation dans une copie) : `BANC_REF_FORK`, `BANC_REF_MAME_LUA` (redirection
des Lua du banc chargées par un chemin écrit, témoin `redirige.txt`), `BANC_REF_LANCE`. Outils de relecture :
[`../relecture/`](../relecture/LISEZMOI.md).

Banc de la v0.1.13 (28/11) : (1) **horloge du 68000 du jeu** (patch du cœur 0038) : une construction de la greffe dont
`greffe.json` porte `cpu_68k` (pour cent, interrupteur `CPU_68K`) est jouée avec `HSFA_CLOCK = 0.7375 × round(p × 256 / 100) / 256`
(140 % -> `1.03134765625` ; banc = cœur à l'image près dès 136 %) ; ligne « env » du contexte : deux horloges différentes ne
se comparent pas ; `--horloge P` impose P % des deux côtés (clé suffixée `_hP` seulement si P n'est pas l'horloge propre de
la construction : `--horloge 100` sur une construction sans clé garde son cache ; l'appariement candidat / référence et la
ligne « recette » du contexte ignorent ce suffixe) ; sans clé ni option, rien ne change.
(2) **Décor joué par match** (`banc_ref_lua/decor_journal.lua`, observation hors contexte, `decors_joues.txt` non comparé,
section du `RESUME.md` et `decors_joues.tsv` ; `--sans-journal-decor`) ; `--defi-perso PP.V` (challenger choisi, règle D4),
`--defi-perd continue|gameover`, `--liste-vs F` ; `bd.txt` qui ne diffère que par le pointeur `$1C`, d'un écart constant :
détail « seul $1C, écart constant +X ». (3) **Partie `oracle_ps2`** à la demande (écrans comparés à Hyper PS2 par
ressemblance d'image, `work/oracle_ps2/`, `--oracle-scenario`, `--rejoue-ps2`) et jeu `hyper` (Hyper seul) ; la partie
MAME de l'oracle est jouée à l'horloge du côté (`oracle_horloge.py`).

Le banc de jour lit les constructions figées de l'espace de travail : `work/references/<version>`,
`work/greffe_arcade/constructions/ro9a<N>_fige` et les copies MAX de `work/banc_coups/`. Les scripts Lua viennent de
`work/mame` (copie localisée de `src/hsfa/mame`, voir `scripts/localiser.py --lua`) et de `tools/hyper-etats`,
`tools/greffe-arcade/lua`, `tools/banc-coups/lua`. Aucune donnée de jeu n'est dans ce dossier.
