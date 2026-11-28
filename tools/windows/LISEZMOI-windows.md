# Cœurs HSFA pour RetroArch sous Windows (64 bits)

Mêmes cœurs que pour Android, Linux, ROCKNIX, Batocera et Recalbox : mêmes jeux, mêmes zips, mêmes réglages. Seul le
fichier du cœur change (`.dll` au lieu de `.so`). Chaîne de patchs : `patches/fbneo/README.md` (v0.1.13 : 0001-0027,
0029-0033, 0036-0038 et 0007b, sur libretro/FBNeo af5d3f3) ; licence : `LICENSE-FBNeo.txt`, jointe.

| Fichier | À quoi il sert |
|---|---|
| `fbneo_hsfa_libretro.dll` | cœur **« FinalBurn Neo HSFA »** (384×224, 4:3) |
| `fbneo_hsfaws_libretro.dll` | cœur **« FinalBurn Neo HSFA Widescreen »** (512×224, 16:9) |
| `fbneo_hsfa_libretro.info`, `fbneo_hsfaws_libretro.info` | fiches des deux cœurs pour RetroArch (nom affiché, extensions) |

## Installation

1. Ouvrir le dossier de RetroArch (par exemple `C:\RetroArch-Win64\`).
2. Copier les deux `.dll` dans son sous-dossier **`cores\`**, et les deux `.info` dans **`info\`**.
   Les cœurs n'écrasent pas le FBNeo habituel : ils coexistent, avec des options et des sauvegardes séparées.
3. Copier les jeux construits depuis l'ISO dans un dossier de jeux : `sfa3hsfa.zip` (SFA3), `sfa3uhsfa.zip` (Upper),
   `sfa3umhsfa.zip` (Upper MAX), `sfa3hhsfa.zip` (Hyper), `sfa3hahsfa.zip` (Hyper + Arcade). **Ne pas renommer les
   zips** : le nom du fichier désigne le jeu. Ni `sfa3.zip` ni BIOS ne sont nécessaires. Ce sont les mêmes zips que sur
   les autres systèmes. Hyper + Arcade veut ces cœurs (patchs 0036 à 0038) : avec un cœur plus ancien, le décor de Bison
   SFA2 est incomplet (sans objets, quelques images en vrac aux transitions) et le jeu tourne à 100 %.
4. **Charger un contenu** → choisir le zip → choisir le cœur **FinalBurn Neo HSFA** (ou **Widescreen**).

En 16:9, si l'image reste en 4:3 ou paraît étirée : **Réglages → Vidéo → Échelle → Rapport d'aspect = « Fourni par le
cœur »**.

## Musiques et sons venus du disque PS2

Les zips construits depuis l'ISO contiennent déjà les musiques et les voix venues du disque (en Ogg Vorbis) : rien à
ajouter. Pour un zip plus ancien qui ne les contient pas, le cœur les cherche ensuite dans le dossier **`system\`** de
RetroArch, sous `fbneo\hsfa\` : `hsfa_flux_table.txt` plus `Y_DATA.BIN`, l'ISO renommée `anthology.iso`, ou un
`ydata.txt` contenant le chemin complet (voir `tools/fbneo-hsfa/LISEZMOI-hyper.md`). Sans ces données, le jeu marche
quand même, sans ces musiques.

## Réglages

- **CPU clock : laisser sur Auto** (défaut, patch 0038). Auto = l'horloge choisie pour le jeu par la construction :
  140 % pour Hyper + Arcade (en combat, le jeu dessine ses sprites à chaque image), 100 % pour les autres jeux. Toute
  autre valeur choisie la remplace ; l'ancien réglage CPU clock (avant la v0.1.13) n'est plus lu.
- Cœur 16:9 : **Options du cœur → Vidéo → Widescreen edges** = Raw par défaut (l'image telle que le jeu la dessine) ;
  Stage-locked view, Mirror, Repeat et Black restent proposés. RetroArch garde une valeur déjà enregistrée.
- Commandes et autres réglages : identiques aux autres systèmes (`tools/fbneo-hsfa/LISEZMOI-coeur.md`).

## Limites connues et points non vérifiés

- Le zip d'un jeu doit faire **moins de 2 Go** : la lecture des membres du zip (`cps_hsfa.cpp`) utilise encore des
  positions 32 bits sous Windows. Les zips HSFA en sont loin (musiques en Ogg : 210 Mo au plus, Hyper + Arcade).
- **Non vérifié sur un vrai Windows** : ces `.dll` ont été essayées sous Wine (chargement des deux cœurs, image et son
  sur le SFA3 d'arcade, banc du lecteur de flux) ; les tests des patchs 0029 à 0038 (sauvegardes d'état, 16:9, horloge
  Auto) ont été faits sur les cœurs Linux, construits depuis la même chaîne. Un retour d'essai sous Windows (RetroArch
  64 bits, les 5 zips, CPU clock en Auto) est bienvenu.

## Construire

Depuis Linux, avec MinGW-w64 :

```bash
apt-get install g++-mingw-w64-x86-64-posix gcc-mingw-w64-x86-64-posix
# FBNeo au commit af5d3f3, patché selon patches/fbneo/README.md, puis :
tools/windows/build_win.sh <dossier FBNeo>          # les deux cœurs ; ou ... hsfa / ... hsfaws
```

`LIBS=-static` (dans le script) est indispensable : sans lui, la DLL dépend de `libwinpthread-1.dll`, absente de
RetroArch, et le cœur ne se charge pas. Dépendances attendues : `KERNEL32.dll` et `msvcrt.dll` seulement.

Test sans Windows : `charge.c` (charge le cœur et appelle `retro_init`) et `joue.c` (charge un jeu, fait tourner N images,
compte le son, écrit la dernière image en BMP), compilés avec `x86_64-w64-mingw32-gcc` et lancés avec `wine64`.
```bash
x86_64-w64-mingw32-gcc -O2 -o joue.exe tools/windows/joue.c -lm
wine64 joue.exe fbneo_hsfa_libretro.dll jeu.zip dossier_system 2400 image.bmp
```
