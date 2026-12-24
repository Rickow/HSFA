# HSFA — Street Fighter Alpha Anthology (PS2) retraduit en 68000 CPS2

**English: [README.md](README.md)** (page principale : l'anglais est la langue par défaut du dépôt ; traductions françaises des documents clés en `<nom>.fr.md`)

> **HSFA est gratuit, et le restera.** C'est un projet de fan, sans but commercial : vous n'avez jamais à payer qui que
> ce soit pour l'avoir, et il n'existe aucune version payante, « premium » ou en avant-première. La seule source
> officielle est ce dépôt et ses [releases](../../releases). Si quelqu'un vous demande de payer pour HSFA (abonnement,
> page de soutien, téléchargement payant…), cela ne vient pas de ce projet.

## Jouer sous Windows en 3 étapes

> **Aucune donnée de jeu n'est fournie.** Il faut votre propre image disque de *Street Fighter Alpha Anthology* (PS2,
> USA, `SLUS-21317`), en `.iso` ou en `.chd`. Facultatif : votre image PSP de *Street Fighter Alpha 3 MAX* (USA ou
> Europe), pour les quatre persos MAX. Ni Python ni ligne de commande : le constructeur ne s'installe pas et fait tout depuis votre disque.

1. **Télécharger**, sur la [dernière release](../../releases/latest) :
   - le constructeur, **`hsfa-constructeur-windows-x86_64.zip`** ;
   - les cœurs RetroArch pour Windows, **`hsfa-<version>-cores-windows-x64.zip`** (ou les cœurs de l'appareil sur
     lequel vous jouerez : voir [Autres systèmes](#autres-systèmes) plus bas).
2. **Construire les jeux.** Décompresser le constructeur où vous voulez et double-cliquer sur
   **`hsfa-constructeur.exe`**. Windows peut afficher « Windows a protégé votre ordinateur » (le programme n'est pas
   signé) : cliquer sur « Informations complémentaires », puis « Exécuter quand même ». Dans la fenêtre, choisir
   votre image PS2 (et votre image PSP si vous l'avez), cocher les jeux voulus, cliquer sur « Construire ». Chaque case
   affiche sa durée approximative (2 à 5 minutes par jeu sur un PC récent ; environ 20 minutes pour les cinq
   jeux). Les zips des jeux arrivent dans le dossier **`HSFA-sortie`**, à côté du constructeur.
3. **Jouer dans RetroArch.** Copier les deux fichiers `.dll` de l'archive des cœurs dans le dossier `cores` de
   RetroArch et les deux `.info` dans son dossier `info` ; copier les zips des jeux **sans les renommer** dans un
   dossier de votre choix ; charger un zip avec **« FinalBurn Neo HSFA »** (4:3) ou **« FinalBurn Neo HSFA
   Widescreen »** (16:9). RetroArch est une interface gratuite pour émulateurs
   ([retroarch.com](https://www.retroarch.com/), version Windows 64 bits) : l'installer d'abord si vous ne l'avez pas.
   Sans RetroArch : FinalBurn Neo HSFA autonome pour Windows, version d'essai
   ([guide](docs/guide/installation-fbneo-autonome-windows.fr.md)).

Les jeux que vous pouvez construire (la version stable est la **v0.1.14** ; les versions précédentes sont sur la même
page des releases) :

| zip | jeu | état |
|---|---|---|
| `sfa3hsfa.zip` | *Street Fighter Alpha 3* | complet : Arcade jusqu'au générique, tous les modes |
| `sfa3uhsfa.zip` | *SFA3 Upper* (roster élargi de la version console) | complet : 40 / 40 fins |
| `sfa3hhsfa.zip` | *Hyper Street Fighter Alpha* (versions ZERO / ZERO 2 / ALPHA / ZERO 3 de chaque perso) | VERSUS et TRAINING, comme dans le jeu PS2 |
| `sfa3umhsfa.zip` | **Upper MAX** : Upper avec Eagle, Maki, Yun et Ingrid de *SFA3 MAX* (il faut l'image PSP) | expérimental |
| `sfa3hahsfa.zip` | **Hyper + Arcade** : le mode Arcade d'Upper greffé sur Hyper | expérimental |

Prévu : d'autres décors SFA1 / SFA2 dans Hyper + Arcade, puis les persos MAX.

**Retours** : bugs et questions dans les [Issues](../../issues), en français ou en anglais. Si une construction échoue,
joindre le fichier `HSFA-sortie/hsfa-travail/journal.txt`.

### Autres systèmes

- **Jouer sur Android, ROCKNIX (RGB10X, R36S…), Recalbox 10 (Raspberry Pi), Batocera 43 ou Linux** : construire les
  zips sur un ordinateur comme ci-dessus, puis prendre l'archive des cœurs de l'appareil
  (`hsfa-<version>-cores-<plateforme>.zip` ; Batocera : `hsfa-<version>-cores-batocera.zip`) et suivre son guide :
  [Android](docs/guide/installation-android.fr.md), [ROCKNIX / RGB10X](docs/guide/installation-rocknix.fr.md),
  [Recalbox](docs/guide/installation-recalbox.md) (essayé sur un Pi 3B ; le lancement depuis la liste de jeux de
  Recalbox ne marche pas encore : charger le cœur depuis le menu de RetroArch),
  [Batocera](docs/guide/installation-batocera.fr.md) ; sous Linux, copier les `.so` dans `~/.config/retroarch/cores/`.
  Chaque archive contient le cœur 4:3 (`fbneo_hsfa`) et le cœur 16:9 (`fbneo_hsfaws`), avec leur licence.
- **Construire sous Linux ou macOS** : le même constructeur existe pour Linux (`hsfa-constructeur-linux-x86_64.zip`,
  `linux-aarch64`) et macOS (`hsfa-constructeur-macos-arm64.zip` pour Apple M1 et suivants, `macos-x86_64` pour Intel ;
  sous macOS, le constructeur n'est vérifié que par la CI, sans disque). Son `LISEZMOI.txt` explique les avertissements
  du système.
- **Réglages** : laisser l'option du cœur **CPU clock** sur **Auto** (défaut depuis la v0.1.13 : Hyper + Arcade tourne
  à 140 %, les autres jeux à 100 %) ; un appareil lent peut choisir 100 %.

### Avancé : construire avec Python

Pour les développeurs, ou pour un système sans constructeur. Cloner ce dépôt (ou prendre l'archive « Source code » de
GitHub), puis lancer **`construire.sh`** (Linux, macOS, WSL) et lui donner votre ISO : il prépare Python, construit
l'encodeur Ogg si `gcc` est là et construit les trois jeux dans `sortie/` (fichiers de travail dans
`sortie/hsfa-travail/`). À la main (Python 3.8+) :
```bash
pip install -r requirements.txt
python3 scripts/construction/hsfa_build.py --anthology "Street Fighter Alpha Anthology (USA).iso" --sortie hsfa_out
```
On obtient `hsfa_out/sfa3hsfa.zip` (SFA3), `sfa3uhsfa.zip` (Upper) et `sfa3hhsfa.zip` (Hyper) ; `--jeux` choisit les
jeux (`sfa3,upper,hyper,uppermax,hyperarcade` ; Upper MAX demande `--psp-iso`, votre image PSP).
- L'ISO doit être l'américaine (`SLUS-21317`), en image `.iso` (secteurs de 2 048 octets) ; la variante « All
  Unlocked » est acceptée aussi. Avec les scripts Python, convertir d'abord un `.chd` (`chdman extractdvd` ; le
  constructeur lit le `.chd` directement).
- Les musiques sont rangées en Ogg Vorbis : il faut `gcc` et `g++`. L'encodeur (`tools/flux/oggenc`) se compile une
  fois depuis les sources officielles de libvorbis : `python3 tools/flux/oggenc/construit_oggenc.py --sources DOSSIER
  --telecharge`, puis `HSFA_OGGENC_SOURCES=DOSSIER`. Il donne les mêmes octets sur tous les systèmes. Sans `gcc` /
  `g++`, ajouter `--flux-format adx` (zip d'Hyper plus gros).
- `--arcade sfa3.zip` (facultatif) prend la ROM graphique de SFA3 dans votre propre jeu d'arcade au lieu de la
  reconstruire depuis l'ISO ; les zips sont alors identiques à la construction de référence du projet. Détails :
  [docs/guide/construction-iso.fr.md](docs/guide/construction-iso.fr.md).

Vous préférez le jeu PS2 lui-même ? Deux patcheurs d'ISO (tout débloqué, 16:9 natif) sont décrits
[plus bas](#jouer-lanthology-sur-ps2--pcsx2).

**Remerciements** : tous ceux sur le travail desquels HSFA s'appuie, dans [CREDITS.md](CREDITS.md).

## Ce qu'est HSFA

*Street Fighter Alpha Anthology* (PS2, `SLUS-21317`, CRC `72CE7A78`) n'émule pas les cartes arcade. Ses jeux sont une
**recompilation statique du 68000 d'origine en MIPS R5900** : les registres 68K vivent dans le scratchpad de la PS2.
HSFA fait le chemin inverse. Il **reconnaît les idiomes du recompilateur et réémet le 68000 d'origine**, assemble une
ROM programme CPS2 et la fait tourner sur une CPS2 émulée. Trois jeux sont traités :

| Module PS2 | Jeu | Pilote |
|---|---|---|
| `ro3` | Street Fighter Alpha 3 | `sfa3hsfa` |
| `ro5` | SFA3 **Upper** (roster élargi de la version console) | `sfa3uhsfa` |
| `ro9` | **Hyper** Street Fighter Alpha (versions ZERO / ZERO 2 / ALPHA / ZERO 3 de chaque perso) | `sfa3hhsfa` |

Ils tournent dans deux environnements :
- un **fork de MAME** : banc de développement, jeu `sfa3hx` ;
- un **cœur libretro FBNeo « HSFA »** pour RetroArch : Android (arm64), Linux (x86_64), Windows (x64), ROCKNIX (RGB10X,
  aarch64) et Recalbox 10 (Raspberry Pi : armhf et aarch64), en 4:3 et en 16:9 (12 cœurs par release) ; Batocera 43
  par un installeur ([guide](docs/guide/installation-batocera.fr.md)). Les cœurs contiennent aussi deux pilotes
  expérimentaux : `sfa3umhsfa` (Upper MAX, constructible depuis vos deux disques depuis la v0.1.7), `sfa3hahsfa`
  (Hyper + Arcade, constructible depuis votre ISO depuis la pré-version v0.1.8).

> **Aucune donnée de jeu ici.** Le dépôt ne contient que des outils, des patchs et de la documentation. Tout ce qui
> vient du jeu (programmes, graphismes, sons) est reconstruit **depuis votre propre ISO** de l'Anthology.


> **Reprendre le projet** (personne ou agent) : lire [AGENTS.md](AGENTS.md), qui condense règles, méthode, acquis et chantiers, tenu à jour à chaque découverte.

## Comment ce projet est fait

HSFA est développé avec un assistant de programmation IA, Claude (Anthropic), dirigé, joué et testé par Rickow ; les
commits le disent (`Co-Authored-By: Claude`). Rien n'est pris sur parole : chaque changement est vérifié contre
l'original d'arcade par des bancs automatiques (fins jouées jusqu'au générique, combats comparés image par image, témoins
à l'octet avec chaque nouvel interrupteur coupé), les grosses étapes passent une revue critique avant d'être versées, et
la méthode et les trouvailles sont écrites dans [`docs/journal`](docs/journal) et [`re/`](re). Aucune donnée de jeu
n'est dans ce dépôt : tout est reconstruit depuis votre propre disque.

## État (2026-12-24 ; release stable v0.1.14)

« Depuis la v0.1.x » ci-dessous = la release qui l'a apporté ; le détail de chaque release est dans le
[CHANGELOG](CHANGELOG.md).

**Ce qui marche**

| | État | Détails |
|---|---|---|
| SFA3 (`ro3`) | complet : attraction ; mode Arcade jusqu'au générique, **32/32 fins** conformes à l'arcade (v0.1.6 : les poupées de Shadaloo redessinées par le portage PS2 dans quatre fins sont revenues, avec les cœurs v0.1.6) ; VERSUS, SURVIVAL, DRAMATIC, TRAINING ; commandes **42/42** identiques à l'arcade ; cadence turbo de l'arcade (133,3 %) ; son validé | [journal §110-§113](docs/journal/HANDOFF.md), [non-régression](docs/methodes/oracle-et-non-regression.fr.md) |
| Upper (`ro5`) | jouable de bout en bout, **40/40 fins** ; ROM son hybride (musiques de SFA3 + voix d'Upper) ; les musiques qui n'existent qu'en flux sur le disque sont rangées dans le zip en Ogg Vorbis ; depuis la v0.1.10, deux sons propres au portage PS2, muets jusque-là (provocation de Dee Jay, un son de Birdie), sont ajoutés depuis votre ISO (aussi dans Upper MAX) | [§122-§128](docs/journal/HANDOFF.md), [FLUX](docs/rapports/FLUX.md) |
| Hyper (`ro9`) | VERSUS sans exception (tournée de 151 combats) ; les supers des versions ZERO / ZERO 2 / ALPHA ne plantent plus ; jauge de super et TRAINING corrigés ; musiques ZERO / ZERO 2 / ALPHA dans le zip (Ogg Vorbis) ; voix SFA1 / SFA2 par version, rejouées sur un 2ᵉ QSound avec la table du rejeu (recréée depuis votre ISO par la construction depuis la v0.1.12, voir plus bas). Depuis la v0.1.9 : 21 sons propres au portage PS2, muets jusque-là (parade en Mazi S-ISM, ticket #1 ; custom combo de ZERO 2 / ALPHA, Birdie, Sagat en Saikyo S-ISM, Cammy ALPHA, provocation de Dee Jay…), ajoutés à la ROM son depuis votre ISO (aussi dans Hyper + Arcade) ; ombre au sol des persos ZERO / ZERO 2 transparente aussi avec l'ISO seule | [§145-§173](docs/journal/HANDOFF.md), [§216, §218](docs/journal/HANDOFF.md), [FBNEO-HYPER](docs/rapports/FBNEO-HYPER.md), [REJEU-FBNEO](docs/rapports/REJEU-FBNEO.md), [SONS-PS2-HYPER](docs/rapports/SONS-PS2-HYPER.md) |
| Menus | OPTION et EXIT ramènent au menu des modes ; les réglages de l'écran d'options PS2 (difficulté, dégâts, chrono, vitesse, manches) sont des options du cœur | [§147-§148](docs/journal/HANDOFF.md), [OPTIONS](docs/rapports/OPTIONS.md) |
| Traducteur | **v161** pour SFA3, Upper, Hyper, Hyper + Arcade et Upper MAX (depuis la v0.1.9 ; v0.1.7 / v0.1.8 : v160) : pertes silencieuses trouvées par la revue critique du traducteur, corrigées et prouvées contre l'arcade : bonus de dégâts ×1,5 du mode Mazi jamais appliqué, bonus de score des enchaînements jamais ajouté, tremblement du perso touché absent (SFA3), 2ᵉ lettre des initiales écrite sur la 4ᵉ (SFA3, Upper), et neuf autres comparaisons ou accès d'octet (gel du custom combo, texte défilant, couleur du 2ᵉ joueur en match miroir d'Upper et d'Hyper…) ; la construction compte ces pertes et s'arrête sur une comparaison ou une aide du recompilateur non traduite. **Hyper + Arcade** a sa propre copie figée du traducteur v161 (depuis l'état ro9a37) | [journal §219-§220](docs/journal/HANDOFF.md), [pièges](docs/methodes/pieges-du-traducteur.fr.md) |
| Cœur FBNeo HSFA | patchs 0001-0027, 0029-0033 et 0036-0038 depuis la v0.1.13 (v0.1.14 : mêmes cœurs ; cœurs neufs de la v0.1.13 : 0033, pilote d'un jeu de test ; emplacement 5 pour les objets ajoutés par la construction, 0036 ; bases des plans d'un décor importé, 0037 ; option **CPU clock** renommée et sur **Auto** : l'horloge du 68000 écrite dans le zip par la construction, 140 % pour Hyper + Arcade, 100 % pour les autres ; l'ancien réglage CPU clock est ignoré, 0038) ; v0.1.9 à v0.1.12 : 0001-0027 et 0029-0032 (v0.1.7 : 0001-0026, v0.1.8 : 0001-0027) : sauvegardes d'état complètes et déterministes (run-ahead, rembobinage, jeu en ligne), un état abîmé se charge sans dégât ; dossier système de l'autonome sous Windows ; 16:9 : « Widescreen edges » = Raw par défaut ; cœur Linux x86_64 qui ne demande que glibc 2.27 ; Android, Linux, ROCKNIX, Windows, Recalbox 10 (Raspberry Pi, essayé sur un Pi 3B), Batocera 43 (essayé sur PC) ; option « Blood » (sang rouge, non censuré, par défaut) ; option « Skip idle loops » (activée par défaut : 33 à 41 % de calcul en moins par image, même résultat) ; vrai 16:9 (v0.1.5 : 512 × 224, rapport exact ; vue calée sur le décor aux bouts de l'arène avec HUD centré, par défaut jusqu'à la v0.1.8, en option depuis 0031) ; 4:3 et 16:9 (avec « Screen format (fill height) » pour les écrans de 4:3 à 16:10) ; ombres transparentes comme sur PSP ; provocation sur Select en combat ; persos cachés d'Upper (v0.1.2 : Start tenu + un bouton sur Akuma / Balrog pour Shin Akuma / EX Balrog, Pièce pour la roulette) ; essayé par l'utilisateur sur RG477M et RGB10X | [patchs](patches/fbneo/README.fr.md), [Android](docs/guide/installation-android.fr.md), [ROCKNIX](docs/guide/installation-rocknix.fr.md) |
| Construction depuis l'ISO | `hsfa_build.py` (ou le constructeur tout-en-un) construit les trois jeux depuis votre ISO seule ; programmes de la v0.1.14 : SFA3 `9e57debb`, Upper `48bc2996`, Hyper `31e28d9a` ; avant (v0.1.9 à v0.1.13) : SFA3 `a569c361`, Upper `ac053140`, Hyper `dbfd237d` avec la table du rejeu (`ffc5eac1` sans ; depuis la v0.1.12, la table est recréée depuis votre ISO, donc `dbfd237d` par défaut) ; v160 (v0.1.7, v0.1.8) : SFA3 `9b06c7cf`, Upper `3a9b7fd9`, Hyper `0baed6af` (`e3806660`) ; même contenu d'une construction et d'un système à l'autre (sous Windows, les zips sont compressés autrement : leur md5 diffère) ; depuis la v0.1.9 : Upper MAX se construit sous Windows sans droit de lien symbolique (ticket #2) ; v0.1.11 : l'exécutable du constructeur construit Upper MAX (avec la v0.1.10 il s'y arrêtait ; sous Windows il attendait aussi Entrée), zips à la racine du dossier de sortie (fichiers de travail dans `hsfa-travail/`), durée annoncée et barre d'avancement, son et message à la fin ; `construire.bat` et `hsfa-<version>-construction.zip` retirés (Windows : le constructeur) ; v0.1.12 : la fenêtre du constructeur propose une case par jeu, Hyper + Arcade compris, avec la durée approximative de chacun et le total, un compteur du temps écoulé et un journal qui grandit avec la fenêtre ; l'étape de greffe d'Hyper + Arcade marche sous Windows ; v0.1.13 : les lots des décors importés d'Hyper + Arcade sont faits depuis votre ISO (étape `decors`, quelques secondes), `hsfa_info.txt` ne cite plus le nom du fichier de votre ISO (même contenu d'un PC à l'autre), Upper MAX ne s'arrête plus sur l'erreur 22 sous Windows quand les liens symboliques sont permis (mode développeur, administrateur) | [guide](docs/guide/construction-iso.fr.md), [BUILD](docs/rapports/BUILD.md) |
| Formats de sortie | depuis la v0.1.9 : `--cible` (constructeur : menu *Format de sortie*) : `fbneo-hsfa` (défaut, zips inchangés) ; `fbneo-autonome` (FinalBurn Neo HSFA autonome pour Windows, version d'essai : mêmes zips, annonce des concessions puis confirmation) ; `mister` et `cps2-banques` : bilan seulement (concessions et budgets mesurés, rien n'est construit) | [`cibles.py`](scripts/construction/cibles.py), [étude](docs/rapports/recherche/P-SYNTHESE-PLACE-CPS2.md) |
| FinalBurn Neo HSFA autonome (Windows x64) | **version d'essai**, sans RetroArch : FBNeo officiel `84faab7` + chaîne de patchs du dépôt + 7 patchs de l'interface Windows (W01-W07 ; nouvelle construction en v0.1.13 : *Misc → CPU clock* sur Auto, W07 ; v0.1.9 à v0.1.12 : W01-W06) ; deux programmes (4:3, 16:9) ; options HSFA dans les DIP, 16:9 dans le menu Vidéo ; essayé sous Wine : images, états du jeu et son identiques au cœur RetroArch (±1 sur quelques échantillons des flux Ogg) ; pas encore essayé sur un vrai Windows | [guide](docs/guide/installation-fbneo-autonome-windows.fr.md), [patchs](patches/fbneo-autonome/README.md) |
| Batocera 43 | depuis la v0.1.9 : installeur `tools/batocera/installer-hsfa-batocera.sh` (service `hsfa` qui remet les cœurs en place à chaque démarrage : survit aux redémarrages et aux mises à jour ; désinstallation `retirer`) et système `hsfa` ; essayé sur l'image officielle 43.1 PC en machine virtuelle : les cinq jeux depuis la liste de jeux jusqu'au combat, en 4:3 et 16:9, avec le son | [guide](docs/guide/installation-batocera.fr.md) |
| Upper MAX (`sfa3umhsfa`) | **expérimental** : Eagle, Maki, Yun et Ingrid (SFA3 MAX, PSP) dans Upper, construit depuis vos deux disques (Anthology PS2 + ISO PSP de *SFA3 MAX*, américaine ULUS-10062 ou européenne ULES-00235) : `hsfa_build.py --jeux uppermax --psp-iso <ISO PSP>` ; sans l'ISO PSP, Upper normal. Depuis la v0.1.9 : traducteur v161 (plus aucune adresse d'image écrite en dur dans l'intégration ; l'appel `$1B6B6` des acteurs de fin, fins de Maki et de Yun, vise la bonne routine) ; comportement de manche des MAX aligné sur la PSP. v0.1.10 (état max58) : le disque PSP américain est accepté comme l'européen (même zip, à l'octet) ; les 7 pièces de fin qui manquaient sont revenues ; le générique final de Yun et la scène de Maki avec Bison ne sont plus noirs ; Guy dessiné correctement dans la fin de Maki ; couleurs des scènes de fin comme sur PSP ; positions des effets liés et chemin du combat secret en Arcade comme sur PSP. v0.1.12 (état max61) : fins MAX converties par les règles mesurées du moteur des fins d'Upper (fenêtre de texte, titres orange du générique, décors éclairés, couleurs de Guile, Charlie, Eagle et Bison) ; brûlures et flammes sur les persos MAX aux positions de la PSP ; scènes avant les combats secrets d'Eagle et de Yun avec leurs dialogues PSP. v0.1.13 (état max62) : intros spéciales des combats des persos MAX lues sur la PSP (au combat final de l'Arcade de Yun et d'Ingrid, Bison ne projette plus un Ken mis K.O.). v0.1.14 (état max63) : tatsumaki aérien vers l'arrière et Yoso Kyaku de Chun-Li comme en arcade | [guide §5](docs/guide/construction-iso.fr.md), [CONV-MAX](docs/rapports/CONV-MAX.md), [INTEGRATION-MAX-UPPER](docs/rapports/INTEGRATION-MAX-UPPER.md) |
| Hyper + Arcade (`sfa3hahsfa`) | **expérimental** (depuis la pré-version v0.1.8) : mode Arcade d'Upper greffé sur Hyper (« voie B ») ; v0.1.14 : état ro9a52 (ro9a51 + les corrections de coups et de garde du ticket #3 : tatsumaki aérien, dégâts sur garde, coups qui contrent) ; v0.1.13 : état ro9a51 (portraits des versions ZERO / ZERO 2 / ALPHA à la couleur de la version et du bouton, sur tous les écrans ; le petit sprite de la sélection reste sur l'écran des versions, aux couleurs de la version survolée ; sur l'écran des modes, gauche / droite passent aux modes cachés SHADALOO STALKER, SF III, SF II', MVSC avec leurs plaques ; écran RESULT du VERSUS comme sur la PS2 ; décor de Bison d'*Alpha 2* avec ses objets et les rayons d'une fin par super, fait depuis votre ISO, atteint en VERSUS quand le joueur 2 prend Bison ou Cammy en ZERO 2 / ALPHA, et en Arcade seulement par un défi ; 68000 à 140 % par défaut, CPU clock sur Auto ; demande les cœurs v0.1.13) ; v0.1.12 : état ro9a45 (dialogue d'après combat d'Upper après les 5ᵉ et 9ᵉ combats, primes de fin de manche, fins du mode Arcade corrigées : acteurs, décors et scripts des fins, titres du générique ; menu des modes ouvert sur ARCADE ; le portrait ZERO 3 suit le bouton choisi ; données copiées d'Upper gardées telles quelles : explosions de la base dans quatre fins, couleurs du décor de Zangief) ; v0.1.10 : état ro9a41 (couleurs de version du CPU et du joueur gardées du face-à-face à la fin, portraits des versions colorés comme dans Hyper, plus de bande verte à la transition « logo » avant un écran de dialogue ; sélection après un VERSUS, nouveau challenger, acteurs de fin ; 10 paires de mots des données de la greffe qui ne sont plus relogées comme des pointeurs de code, sans effet vu dans les parties jouées ; préparation des persos MAX, invisible) ; v0.1.9 : état ro9a37 (CONTINUE, décors de Ryu, Sodom et Cammy, fin de Ken ; traducteur v161 : bonus ×1,5 du mode Mazi, bonus de score des enchaînements, couleur du 2ᵉ joueur en match miroir) ; case « Hyper + Arcade » du constructeur ou `hsfa_build.py --jeux hyperarcade` | [guide §6](docs/guide/construction-iso.fr.md), [architecture](docs/architecture/voie-b-greffe.fr.md) |

**Limites connues de la v0.1.x**

- **Voix d'Hyper par version** : il faut la table du rejeu QSound de SFA1 / SFA2. Jusqu'à la v0.1.11, il fallait la
  donner (`--rejeu-table`) ; sans elle, la construction gardait les voix de SFA3 pour toutes les versions d'Hyper
  (programme `ffc5eac1` au lieu de `dbfd237d`) et le zip n'avait pas de rejeu. **Depuis la v0.1.12**, la
  construction recrée la table depuis votre ISO (étape `rejeu_iso` : les pilotes son de SFA1 / SFA2 du
  disque tournent hors ligne, 30 à 60 s environ) : Hyper est `dbfd237d` et a ses voix par version par défaut ;
  `--rejeu-table` reste prioritaire. La table recréée a les mêmes sons et les mêmes écritures de registres que la table
  d'atelier, à quelques microsecondes près (même son à l'oreille ; formes d'onde pas identiques échantillon par
  échantillon), voir le [guide de construction](docs/guide/construction-iso.fr.md).
- Upper MAX : le décor derrière la scène d'avant le combat secret de Yun est teinté de magenta (cause à l'étude) ;
  petits écarts restants dans les fins MAX (image un instant plus sombre après certains flashs blancs dans les fins de
  Yun et d'Ingrid, flash blanc du décor de Maki, quelques objets égarés dans le générique de Maki et de Yun) ; avant
  le combat final de Yun, la scène PSP de Fei-Long mis K.O. n'est pas faite (Bison fait son entrée normale).
- Hyper + Arcade : pendant le dialogue d'après combat, les persos gardent les poses d'Hyper (celles d'Upper ne sont pas
  encore reproductibles proprement).
- Hyper + Arcade : les objets de 4 décors d'Upper ne se comportent pas exactement comme dans Upper (moteur de combat
  d'Hyper : caméra, tirages, compteur d'images).
- Hyper + Arcade, décor de Bison d'*Alpha 2* (nouveau en v0.1.13) : en Arcade, il n'arrive que par un défi (un 2ᵉ joueur
  qui entre avec Bison ou Cammy en ZERO 2 / ALPHA) : les adversaires du CPU gardent les décors d'Upper pour le moment ;
  trois petits objets du décor qui suivent la caméra ne sont pas encore dessinés ; la fin après un combat final sur ce
  décor a des tuiles parasites derrière son premier dialogue (impossible en jeu : le boss final n'a jamais ce décor).
- Hyper et Hyper + Arcade : les voix de SFA1 / SFA2 sont trop fortes par rapport à celles de SFA3 (correction prévue avec
  les prochains cœurs).
- Hyper + Arcade construit par la v0.1.13 ou la v0.1.14 demande les **cœurs v0.1.13** : avec des cœurs plus anciens, le décor de Bison
  d'*Alpha 2* s'affiche sans ses objets et avec 1 à 3 images de tuiles en vrac plein écran à chaque entrée de manche,
  transition et fin de match.
- Hyper + Arcade fait tourner son 68000 à 140 % (CPU clock sur Auto) : si un appareil faible ralentit, régler l'option
  du cœur CPU clock sur 100 % (le jeu saute alors des mises à jour des sprites en combat, comme avant la v0.1.13).
- Hyper seul : un perso en version ZERO / ZERO 2 / ALPHA garde le portrait de la couleur 2 quelle que soit la couleur
  choisie (Hyper + Arcade a les couleurs par version depuis la v0.1.13).
- La construction complète n'a été essayée que sous Windows et Linux ; sous macOS, le constructeur n'est vérifié que
  par la CI, sans ISO.
- 16:9 en *Raw* (défaut depuis le patch `0031`) : l'image telle que le jeu la dessine, donc, aux bouts de l'arène, les
  bandes des côtés peuvent montrer des colonnes noires ou périmées ; la vue calée (*Stage-locked view*, en option)
  garde le décor d'arcade jusqu'à son bord.
- FinalBurn Neo autonome pour Windows : version d'essai, essayée sous Wine seulement ; les sauvegardes d'état de
  RetroArch ne s'y chargent pas (ni l'inverse).
- Batocera : ARM 64 bits pas essayé sur une vraie machine (seule la compatibilité des fichiers est vérifiée) ; ARM
  32 bits non pris en charge.
- Un flux musique d'Hyper (Y27) reste en ADX dans le zip (sa version Ogg ne passe pas notre contrôle de qualité ; inaudible).
- Le patcheur PS2 16:9 n'est validé que sur Upper et Hyper ; quelques écrans hors combat sont décalés.
- Les cœurs ROCKNIX et Android ont été vérifiés sur PC (émulation ARM) et par l'utilisateur sur deux consoles, pas
  sur tous les appareils.

**En cours (pas terminé)**

- **Hyper + Arcade** : suite de la greffe (Upper comme oracle) : d'autres décors SFA1 / SFA2 extraits de l'ISO (le
  premier, celui de Bison d'*Alpha 2*, est dans la v0.1.13), les adversaires du CPU sur ces décors, puis les quatre
  persos MAX ([architecture](docs/architecture/voie-b-greffe.fr.md)).
- **Upper MAX** : mises au point par lots ([CHANGELOG](CHANGELOG.md)).
- **Réorganisation des données** : phases 1-2 faites et étiquetées, non activées (gain faible sur l'hôte ; en pause
  jusqu'à l'arrivée des MAX dans la greffe) ([architecture](docs/architecture/ARCHI-Reorganisation-Donnees.fr.md)).
- **Décors widescreen redessinés** (export PSD exact, réimportation, injection au fork et au cœur) : en attente ; le
  cœur 16:9 montre l'image dessinée par le jeu (*Raw*) ou, en option, se cale sur le décor d'arcade à la place
  ([DECORS-WS](docs/rapports/DECORS-WS.md), [INJECTION-FORK](docs/rapports/INJECTION-FORK.md)).

## Démarrer

**Joueurs** : voir [Jouer sous Windows en 3 étapes](#jouer-sous-windows-en-3-étapes) en haut de
cette page (et [Autres systèmes](#autres-systèmes) pour Linux, macOS, Android et les consoles) : pas besoin de
Python.

**Développeurs** (travail sur le dépôt, banc MAME, cœurs) :
1. **Prérequis** : Python 3.8 ou plus récent, puis `pip install -r requirements.txt` (numpy, capstone, pillow) ;
   votre ISO de *Street Fighter Alpha Anthology* (USA). Pour le banc (facultatif) : MAME 0.285 et le fork.
2. **Chemins** (facultatif : seulement pour d'autres outils ou le banc MAME) : `cp config.example.env config.env`,
   adapter, puis `source config.env`.
3. **Construire les jeux depuis l'ISO** (`construire.sh` fait de même sous Linux, macOS, WSL) :
   ```bash
   python3 scripts/construction/hsfa_build.py --anthology "Street Fighter Alpha Anthology (USA).iso" \
       --sortie hsfa_sortie --jeux sfa3,upper,hyper
   ```
   Options et empreintes attendues : [docs/guide/construction-iso.fr.md](docs/guide/construction-iso.fr.md) ; le
   constructeur lui-même : [tools/constructeur/](tools/constructeur/README.md).
4. **Cœurs** : les télécharger depuis les releases ou les compiler depuis [`patches/fbneo/`](patches/fbneo/README.fr.md).

Le parcours complet (banc MAME, diagnostic, non-régression) : [docs/guide/demarrage.fr.md](docs/guide/demarrage.fr.md).

## Organisation du dépôt

```
README.md, README.fr.md, CHANGELOG.md, CREDITS.md, NOTICE.md, LICENSE
AGENTS.md, CLAUDE.md    reprendre le projet (règles, méthode, acquis)
construire.sh/.bat      construction en un clic depuis l'ISO
config.example.env      chemins locaux (HSFA_WORKSPACE, HSFA_EXTRACT...) ; requirements.txt
docs/
  guide/                démarrage, construction depuis l'ISO, installation Android / ROCKNIX / Recalbox / Batocera, livraisons
  architecture/         traducteur, mémoire CPS2, banc MAME, cœur FBNeo, réorganisation des données, voie B
  reference/            symboles, formats, carte des modules, adresses
  methodes/             oracle et non-régression, pièges du traducteur
  journal/              HANDOFF.md (journal §1-§221) et son index
  rapports/             rapports d'études détaillés
src/hsfa/               traducteur MIPS -> 68000 et chaîne de construction (mame/ : scripts Lua du banc)
scripts/                construction/ (depuis l'ISO), validation/ (non-régression), qualite/, localiser.py
tools/                  outils par thème (bancs, décors, son d'Hyper, greffe, cœurs, Batocera, flux...)
patches/                mame-fork/ (jeu sfa3hx), fbneo/ (cœur HSFA), traducteur/ (diff du traducteur de la greffe)
re/                     index des connaissances : adresses, champs, zones mémoire (outils dans re/outils/)
max/, tools/max/        travaux de la session SFA3 MAX (PSP)
legacy/                 époque PNACH (PCSX2) : patchs, anciens outils, anciens documents
```

Index de la documentation : [docs/README.fr.md](docs/README.fr.md). Les « §N » cités partout renvoient au
[journal](docs/journal/HANDOFF.md) ; index thématique : [INDEX-HANDOFF](docs/journal/INDEX-HANDOFF.md).

## Jouer l'Anthology sur PS2 / PCSX2

Deux patchs pour l'ISO elle-même ([`tools/ps2-patchs/`](tools/ps2-patchs/README.md)), sans aucune donnée de jeu :
ils écrivent une copie patchée de **votre** ISO USA, la source n'est jamais modifiée.

- **Tout débloqué** : `python3 tools/ps2-patchs/unlock_patcher.py SOURCE.iso [DEST.iso]` ; Upper et Hyper
  disponibles sans carte mémoire (Select sur l'écran de choix de version).
- **Widescreen 16:9 natif** (plus de décor, pas d'image étirée ; comprend le tout-débloqué) :
  `python3 tools/ps2-patchs/sfa_anthology_ws_patcher.py SOURCE.iso [DEST.iso]`, puis régler PCSX2 ou l'écran en 16:9.
- Limites : le 16:9 est validé sur Upper et Hyper, pas décor par décor sur les autres jeux du disque ; quelques écrans
  hors combat décalés. Il change le CRC PCSX2 (`72CE7A78` → `72CE7A38`) : les `.pnach` écrits pour `72CE7A78` ne
  s'appliquent plus à l'ISO 16:9. Détails : [tools/ps2-patchs](tools/ps2-patchs/README.md).

## Époque PNACH

Le projet a commencé par des patchs PCSX2 pour la version PS2 : mode Arcade pour Hyper, widescreen natif, tout
débloqué, essais de décors croisés. Ces travaux sont conservés dans [`legacy/`](legacy/README.md), sans suite.

## Mentions légales

Projet indépendant d'étude et de préservation, à des fins d'interopérabilité. *Street Fighter*, *Street Fighter
Alpha* et les marques associées appartiennent à Capcom. Ce projet n'est ni affilié à Capcom, ni approuvé par Capcom.
**Aucun contenu protégé n'est inclus ni distribué** : ni ROM, ni ISO, ni BIOS, ni graphisme, ni son. Les outils lisent
les données dans la copie du jeu que vous possédez légalement, et les fichiers produits restent chez vous.

## Licence

Chaque composant garde sa licence. Textes complets et notices : [NOTICE.md](NOTICE.md).

| Composant | Licence |
|---|---|
| Code et documentation propres à HSFA (traducteur, construction, outils, docs) | [MIT](LICENSE) |
| Cœurs FBNeo HSFA (`patches/fbneo/`, binaires des releases) | [licence de FinalBurn Neo](patches/fbneo/LICENSE-FBNeo.txt), mot pour mot : **ni vente, ni dons** ; les sources de chaque modification sont dans `patches/fbneo/` |
| stb_vorbis 1.22 (patch `0004`) | domaine public ou MIT (Sean Barrett) |
| 2ᵉ QSound HLE `hsfa_qsound.h` (d'après `qs_c`, DL-1425, patch `0001`) | BSD-3-Clause (superctr, Valley Bell) |
| Fork MAME du banc (`patches/mame-fork/`) | licence de MAME : GPL-2.0 ou ultérieure pour l'ensemble |
