# Intégration des décors SFA1 / SFA2 dans la greffe

Convertisseur commun des extractions `../sfa1-iso` et `../sfa2-iso`. Il produit des lots « HSFADC01 » que la greffe
`ro9a` pose dans la zone des décors (`DECORS_LOTS`, `DECORS_DONNEES`). Un lot est une donnée de jeu : il est produit
depuis l'ISO du joueur, dans le dossier de travail, et n'est jamais publié.

Le constructeur (`scripts/construction/hsfa_build.py`, étape `decors`) enchaîne tout quand la recette de la greffe pose
`DECORS_LOTS=1` : `extrait_sfa1.py` / `extrait_sfa2.py --xdata`, puis `convertit_decors.py <jeu> --greffe` (base et premier
code OBJ lus dans `decors/decors_lots.py` de la greffe ; `--ro2` pour SFA2), puis `verifie_lot_upper.py`. Sortie : `hsfa-travail/travail/decors/lots/` (`<jeu>_lot.bin`, `<jeu>_obj.bin`,
`<jeu>_plans.bin`), passée à la greffe par `DECORS_DONNEES`.

| fichier | rôle |
|---|---|
| `format_zone.py` | briques du format HSFADC01 (conventions de la zone des décors) |
| `convertit_decors.py` | JSON d'extraction -> lot + banque OBJ. `--greffe` : lot lu par la greffe (tables biaisées, codes OBJ locaux, CEL1 sur 64 o), objets au format du moteur d'Upper |
| `upper_fmt.py` | animations des objets au format que lit le moteur d'objets d'Upper traduit (pas, cadres de types 0 / 2) |
| `verifie_lot_upper.py <jeu> <lot> <base> <p100>` | contrôle statique d'un lot `--greffe` contre ce format ; s'arrête au premier défaut (code 1) |
| `test_lots.py` | essai SANS donnée de jeu (CI, 3 systèmes) : entrées fabriquées, deux conversions identiques, empreintes de référence, contrôle et un contre-essai par contrôle |
| `classes_mesurees.tsv` | objets de classes sans équivalent générique dont la boucle de combat est relevée (`../sfa2-iso/releve_classes.py`) |
| `effets_sfa2.tsv`, `parallaxe_sfa2.tsv`, `inits_sfa2.tsv` | rowscroll (EFFT), parallaxes X (PARA), départ des plans s1 / s3 (INI1 / INI3) des 18 décors SFA2 |
| `relit_blocs.py` | relecture d'un lot v1 (sans `--v2`) -> JSON comparés à l'entrée (égalité profonde) |
| `reconstruit.py`, `controle_tuiles_anim.py`, `compare_planches.py` | dossier « donnees » rebâti depuis un lot v1 ; tuiles des blocs d'animation ; planches au pixel |
| `mesure_rom68k.py <construction figée>` | occupation de la ROM programme 68K, à croiser avec `re/allocations.tsv` |

Les quatre tables `.tsv` sont des numéros mesurés une fois sur l'arcade (`sfa2u`), versés par exception accordée par
l'utilisateur (`docs/ATTENTES-ET-DECISIONS.md`, 23-24/11/2026) ; leur provenance est en tête de chaque fichier. Le
convertisseur les lit telles quelles : aucun octet d'arcade n'entre dans le jeu.

Sans `--v2`, le convertisseur écrit toujours le lot v1 à l'octet ; c'est celui que relisent `relit_blocs.py` et
`reconstruit.py` (`relit_blocs.py` compare EFFT / PARA à `effets.json` / `parallaxe.json` du dossier des entrées, côté
oracle). Ces outils de relecture ne lisent pas les lots `--v2` / `--greffe`.

Toute zone occupée se réserve d'abord dans `re/allocations.tsv` (`re/outils/zones.py --verifie`).
