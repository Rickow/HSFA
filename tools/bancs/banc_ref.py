#!/usr/bin/env python3
"""banc_ref.py — BANC UNIQUE de non-régression (banc_unique, 16/11) : une construction contre une référence, toutes
les parties jouées par UN SEUL lanceur (environnement vide, nvram / cfg neufs, -noreadconfig, contexte md5 par partie).

  banc_ref.sh CONSTRUCTION --contre REFERENCE [--jeu greffe|greffe_max|upper_max|upper] [--parties a,b] [--cles k1,k2]
              [--echantillon] [--jumelle C2 --jumelle-ref R2] [--attendus F] [--upper [SERIE]] [--nom N]
              [--places P] [--heure-max HHMM] [--rejoue] [--rejoue-ref] [--sec]
              [--parties final [--boss XX] [--final-pas N] [--final-n N] [--prises pc,pc]] [--decor XX]   (banc_unique2)
  banc_ref.sh CONSTRUCTION --diag-sauve IMAGE --parties P --cles K     (DIAGNOSTIC : état sauvegardé par le Lua)
  banc_ref.sh CONSTRUCTION --diag-charge NOM [--parties P --cles K]    (DIAGNOSTIC : partie rejouée depuis l'état)

CONSTRUCTION / REFERENCE : chemin, ou nom (ro9a44_fige, ro9a44 -> greffe_arcade/constructions/ro9a44_fige ; max58 ->
banc_coups/max58). Jeu deviné : b9/ + greffe.json -> greffe (greffe_max si hsfa_gfx_max.bin) ; roms_fork/ +
env_max_cache.txt -> upper_max.
Parties (défaut : toutes celles du jeu) :
  greffe     versus (VERSUS témoin, 60 000 images, 90 captures ; = work/vs_fiable/harnais/vs_fiable.sh + Lua menu),
             training (MODEJEU=4, 1 500 images), fins (85 fins du banc des fins : sonde, captures, graine imposée ;
             = fins_greffe fin_banc), arcade (Arcade lancée par Start, Start au menu, Ken ZERO 3, sonde d'après combat ;
             = ro9a44 a44_01q), continue (J1 perd un combat puis CONTINUE, jusqu'à la fin), gameover (J1 perd sans
             continuer : GAME OVER puis retour au titre), j2 (un 2e joueur défie J1 pendant la carte d'Arcade), decors
             (40 décors ; EXIGE la jumelle TIRAGE_CPU=0 : --jumelle / --jumelle-ref), japonais (NON DISPONIBLE, motif écrit).
  upper_max  arcade (4 persos MAX), croises (64 VERSUS MAX contre natifs, entrées aléatoires), fins (35 natifs)
             (= banc_coups/banc_max.py et banc_jour : mêmes paramètres).
Menu : l'interrupteur MENU_CURSEUR_ARCADE est lu dans greffe.json (patch « MENU_CURSEUR_ARCADE ») ; la navigation
s'adapte (Lua menu : curseur attendu 0 ou 1 ; Arcade par Start : MENU_DIR=Up sans l'interrupteur) et le curseur à
l'arrivée est vérifié dans le verdict.
Cache : chaque partie de RÉFÉRENCE est rangée dans cache/<construction>_<empreinte>/<partie>/<clé>/ avec son contexte ;
elle est rejouée si son contexte change (cps2f, Lua, tuiles partagées, recette…) ou avec --rejoue-ref. Le CANDIDAT est
toujours rejoué (runs/<nom>/cand/…, reprise si même contexte et partie finie ; --rejoue pour tout refaire), puis versé
au cache s'il y manque. Comparaison : journal, fichiers de sonde (.sf, graine, sentinelles, menu, défi…) et captures
(md5), durée de la fin ; deux parties ne se comparent que si leurs lignes de BANC du contexte sont égales (sinon « NON
COMPARABLE »). Verdict de chaque partie indépendant de la comparaison (exception, blocage, scène non atteinte = KO).
Attendus (--attendus F) : lignes « partie<TAB>clé (motif fnmatch)<TAB>quoi (journal.txt|captures|<fichier>|*)<TAB>valeurs
(noms de captures, images de .sent, *, ou ~motif : expression rationnelle sur le détail, « _ » = espace) » ; une différence couverte est « attendue », sinon « à qualifier ».
Sortie : runs/<nom>/RESUME.md (+ resultats.tsv). Règles : nice 19, lance_emu --agent banc_unique, DISPLAY de l'atelier
écrit en dur (BANC_REF_DISPLAY, défaut :97), MAME jamais avec -state (états de DIAGNOSTIC seulement, par le Lua).

(prepub_decors, 24/11 : COPIE de work/banc_unique/banc_ref.py (bf2d00d0), relecture E3 ; English):
- "Stage played per match" (on by default for the graft ; --sans-journal-decor : off): lua/decor_journal.lua wraps every
  graft part (outermost) : write tap on $FF7E10 (end of the match-entry stubs vs_decor / d4_vs), one line per match entry
  (requested stage before the fallback, played stage, flag $FE10, family $FE12, VERSUS flag, J2) in decors_joues.txt.
  OBSERVATION only (no write) : it is OUT of the context (chaine_lua / contexte skip it ; cache and comparison are those of
  the bench without it : --sec finds the same cached references) and the file is not compared. RESUME.md : section
  "Décors joués par match" (counts per part : Upper, Hyper, fallback SFA2 / SFA1, imported $XX, outside a game) ;
  runs/<name>/decors_joues.tsv : one line per entry (candidate and reference when replayed).
- bd.txt (part "decors") : when the candidate's object dumps differ from the reference ONLY by the step pointer $1C, by the
  SAME value everywhere, the detail is "seul $1C, écart constant +XXXXXX (n lignes)" (an attendu names the value).
- --defi-perso PP.V (part j2) : the challenger picks PP.V with P2's inputs (lua/defi_j2_perso.lua) : the challenger's stage
  follows the D4 rule (e.g. 0a.Z2 : M. Bison ZERO 2 -> $64) ; key 01_Z3_carte_defiPPV. --defi-perd continue|gameover : J1
  loses the challenge (passive, life 1 ; P2 walks and hits), then CONTINUE accepted or GAME OVER.

(oracle_ps2, 23/11; English):
- Part "oracle_ps2" (on request: --parties oracle_ps2[,...]): the screens of oracle_ps2/ecrans.tsv (title, menu, select,
  versions, VS, entry of a fight, RESULT...) of the candidate (and of the reference, if --contre) are played in MAME
  (oracle_ps2/outils/oracle.py, mame_oracle.sh, lua/oracle_capture.lua) and compared by IMAGE RESEMBLANCE (cells of
  16x16: colour, structure, edges; best pair of the two bursts, no timing) to the same screens of Hyper PS2 (captures of
  PCSX2 in oracle_ps2/cache_ps2/<scenario>/, replayed with PCSX2 only on --rejoue-ps2). --oracle-scenario CLE[,CLE]
  (default vs_00Z3_01Z,vs_00Z3_01Z3: Ryu ZERO 3 against Ken ZERO with the super; against Ken ZERO 3 = RESULT witness). Section "Oracle PS2" of RESUME.md: verdict per screen (CONFORME / À REGARDER / DIFFÉRENT) for the
  candidate and the reference (NON COMPARABLE: other selection, or stage not imposed); a screen worse than the
  reference's is "à qualifier" unless an expected line "oracle_ps2<TAB>screen (fnmatch)<TAB>verdict<TAB>reason" covers
  it. Contact sheets: runs/<name>/oracle_ps2/<scenario>/<side>/planches/.
  BANC_REF_ORACLE = path of oracle.py. MAME of the oracle runs WITHOUT DISPLAY (keys sent to PCSX2 leak into a MAME
  that shares its X display).
- Game "hyper" (Hyper alone: roms_fork/sfa3hx + ext_940000.bin, e.g. references/<v>/ro9): part oracle_ps2 only.

(banc_unique2, 21/11; English):
- Games of one family compare: greffe and greffe_max (a build WITH the MAX characters against a reference without
  MAX); the reference (and twins) keep THEIR game (no longer forced to the candidate's: their cache is not replayed).
- Tiles owned by a build (decors_gfx/ of plan.tsv, hsfa_gfx_max.bin, MAX tiles of the sfa3max cache): out of the
  comparison key of the "env HSFA_GFX" line (their md5 stay in the "constr md5 tuiles" lines). Comparison and cache
  read the CANONICAL context (canon()); contexte.txt is unchanged; bench Lua paths are reduced to their name (the
  bench can run from tools/bancs of the repository or from a copy).
- Finished part = fini.txt AND an exit code that is not an external kill (129, 130, 137, 143, -1, -2, -9, -15) AND,
  for code 0, "Average speed" in mame.log (MAME exited normally). Any other code (124 = part time limit, 139 = crash,
  86 = fingerprint refused...) is finished, with a KO verdict. Killed emulator: NO fini.txt (tuee.txt), part NOT DONE,
  replayed on resume; an old trace whose fini.txt says "code 137" is refused too (resume, cache, copy to the cache).
- Reference cache found by FINGERPRINT: cache/<fingerprint>/ (new name), then cache/<name>_<fingerprint>/ (old names,
  any copy); part by part, the first complete trace with an equal context is used.
- Part "final" (final battle, NOT in the default parts: --parties final): Arcade up to the battle against the boss
  (Bison, --boss), snapshots aligned on the scene ENTRY (A5+8 = 6: EN6 + k x --final-pas, --final-n snapshots), MAME
  stopped after the last one; optional PC taps (--prises pc,pc: prises.txt, not compared); contact sheet cand / ref
  (final_<key>.png). Keys: greffe pp_V (default 00_Z3), upper_max Eagle / Maki / Yun / Ingrid, upper (Upper oracle,
  e.g. greffe_arcade/fige/ro5_v161) hex id (default 00).
- --decor XX (greffe): IMPOSED stage (stages E2, plan B0): on each write of the game to $FF7E10 (end of vs_decor /
  d4_vs), $100(A5) = XX and $FF7E10 = 1 (lua/decor_impose.lua); keys suffixed "_decorXX" (separate cache entry);
  KO verdict if nothing was imposed. Without --decor nothing changes (context, cache).
- Stopping a bench: kill $(cat runs/<name>/banc.pid) (PID of the PYTHON, written at start; "$!" may be a bash
  wrapper): the script stops its lance_emu and emulators, interrupted parts are not finished. Do not start with
  "lance_emu --arrete AGENT" (the living script would launch the next parts).

(banc_unique3, 22/11; English):
- Observation always recorded (outside the comparison key, canon()): BANC_LISTE_LOG -> listes.txt (fingerprint and
  number of tiles of the CONVERTED object list, frame by frame, banc_sprites.lua) and SEL_OUT -> selection.txt (each
  validated selection: $102 $103 $117 $129, button). --listes: listes.txt of candidate and reference compared frame by
  frame (first different frame and the 3 next ones, ranges); expected lines "partie<TAB>cle<TAB>listes<TAB>a-b c-d" (frame
  ranges) or "*" / "~regex". A reference without listes.txt is replayed once (next to it, <cle>.L, if its place is taken).
- Complete trace: code 0 now also requires the END marker of the recipe (journal "FIN", bd.txt "FIN" / "HORS_COMBAT",
  final.txt "FIN_CF"), observation files ending with a newline, and no ENOSPC in mame.log; otherwise "tronquee.txt"
  (no fini.txt), the part is replayed once at once if there is room, else NOT DONE (replayed at resume).
- Disk guard: before each launch, free space on / >= BANC_REF_PLACE_MIN_GO (10 GB); below, or exit code 76 of
  lance_emu (launch refused, disk low): no fini.txt, no new part, "ARRÊT : disque" in RESUME.md.
- --sonde LUA [--sonde-env K=V,...] (repeatable): LUA wraps every part (SONDE_SUITE = the part's Lua, SONDE_OUT =
  @T@/sonde_<name>.txt; --sonde-env maps other names, @SUITE@ = the part's Lua, @T@ = its directory); suffixed keys
  (separate cache entries); the sonde's files are listed, not compared.
- --perso PP.V, --bouton B[,B...] (LP MP HP LK MK HK or 1-6, one per selection, cycled: "--bouton MP" = the same button at
  every selection), --couleur XX ($129 imposed in RAM, lua/couleur_impose.lua), --joueur 2 (Arcade started and played
  by player 2): parts that use the menu drivers (versus, training: --bouton / --couleur; arcade, continue, gameover:
  all; j2: --perso / --bouton / --couleur); suffixed keys "_o<md5>".
- --rejoue-parties PARTIE[/CLE],... / --rejoue-ref-parties ...: replay only these parts (fnmatch) in an existing --nom
  (no manual deletion); --rejoue / --rejoue-ref: all, as before.
- --pile: lowest stack address of each of the 16 tasks (lua/pile_taches.lua, pile.txt); a margin lower than the
  reference's is a difference "pile" (to qualify, or expected); key suffixed "_pile".
- --porte (= --parties porte): quick gate before a heavy bench: VERSUS 12 000 frames, Arcade 6 000, one ending (01_Z),
  each with lua/cadence.lua (states, flags, plane bases frame by frame) + listes; compared frame by frame (≈ 2 min).
- --cache-seul: plays the parts of CONSTRUCTION as REFERENCE (into the cache) only, one pass (refresh of the
  references after an installation); no comparison.
- vs_eagle (greffe_max, on request): VERSUS with Eagle ($26) in both seats (list of carte_occupation releve_carte.py).
- Build inputs: HSFA_BASES_IMPORT from greffe.json (decors_fam.bases_import, fork patch 0037), GRILLE_PILOTE=max for a
  greffe_max build (MAX driver grid in the menu drivers); both "envc" and absent when not relevant.
- (prepub_coeurs, 24/11) Game's 68000 clock (core patch 0038): a graft build whose greffe.json has "cpu_68k" (percent,
  recipe switch CPU_68K) is played with HSFA_CLOCK = 0.7375 x round(p x 256 / 100) / 256 (the core's rounding; 0.7375
  = MAME's CPS2 = core 100 %; 140 % -> 1.03134765625: same timed round as the core to the frame, 1242-5713). It is an
  "env" line: two builds at different clocks are NOT COMPARABLE. --horloge P forces P % on every graft job (candidate,
  reference, twins; keys suffixed "_hP", separate cache entries; 100 = no HSFA_CLOCK). Without the key and without
  --horloge nothing changes (Upper MAX, Upper, builds without the key: same context, caches valid).
- (banc_v0113, 28/11) Merge of the three changes (clock, stage played per match, PS2 oracle) : the key gets "_hP" only
  when P differs from the build's own clock (--horloge 100 on a build without key = same cache entry) ; the part
  oracle_ps2 plays its MAME at the side's clock too (oracle_horloge.py wraps oracle.py: mame_oracle.sh runs env -i).
- Overridable paths (test of an installation in a copy): BANC_REF_FORK (cps2f), BANC_REF_MAME_LUA (banc_mem / plans /
  sprites; the drivers that load them with a written path are wrapped by lua/redirige.lua, witness redirige.txt),
  BANC_REF_LANCE (lance_emu). The executed command is written to commande.txt in each part (not compared).
"""
import argparse, datetime, fnmatch, glob, hashlib, json, os, re, shutil, subprocess, sys, threading, time, bisect
from concurrent.futures import ThreadPoolExecutor

ICI = os.path.dirname(os.path.abspath(__file__))
H = os.environ.get('HSFA_WORKSPACE') or os.path.expanduser('~/hsfa')
W = H + '/work'
FORK = os.environ.get('BANC_REF_FORK') or H + '/mame-fork/mame/cps2f'      # (banc_unique3) overridable
MAME_LUA_DEF = W + '/mame'                   # banc_mem / banc_plans / banc_sprites (dofile en dur dans les tournées)
MAME_LUA = os.path.realpath(os.environ.get('BANC_REF_MAME_LUA') or MAME_LUA_DEF)   # (banc_unique3) other layers: redirige.lua
G = W + '/greffe_arcade'
MH = W + '/mesures_homologues'
AC = W + '/apres_combat'
BC = W + '/banc_coups'
LANCE = os.environ.get('BANC_REF_LANCE') or W + '/outils/lance_emu'     # (banc_unique3) overridable (proofs)
PLACE_MIN = float(os.environ.get('BANC_REF_PLACE_MIN_GO', '10')) * 1024 ** 3     # (banc_unique3) disk guard (free bytes on /)
CODE_DISQUE = 76                             # (banc_unique3) lance_emu: launch refused, disk low (registre_emu/disque_min.conf)
SONDE_PREP = W + '/fins_greffe/outils/sonde_prep.py'
CMP_UPPER = next((f for f in (os.path.join(ICI, '..', 'greffe-arcade', 'etape4', 'cmp_fins_upper.py'),
                               H + '/github/tools/greffe-arcade/etape4/cmp_fins_upper.py') if os.path.isfile(f)), None)
DISPLAY = os.environ.get('BANC_REF_DISPLAY', ':97')
AGENT = os.environ.get('BANC_REF_AGENT', 'banc_unique')
RECETTE = 'r1'
ATELIER = os.environ.get('BANC_REF_ATELIER') or W + '/banc_unique'   # cache/, runs/, etats/ (jamais dans le dépôt)
CACHE = os.path.join(ATELIER, 'cache')
RUNS = os.path.join(ATELIER, 'runs')
ETATS = os.path.join(ATELIER, 'etats')
LUAD = os.path.join(ICI, 'lua') if os.path.isdir(os.path.join(ICI, 'lua')) else os.path.join(ICI, 'banc_ref_lua')   # dépôt : banc_ref_lua/
LUA_MENU_VS = os.path.join(LUAD, 'tournee_hyper_guy_menu.lua')
LUA_MENU_ARC = os.path.join(LUAD, 'tournee_arcade_menu.lua')
LUA_DEFI = os.path.join(LUAD, 'defi_j2.lua')
LUA_DIAG = os.path.join(LUAD, 'etat_diag.lua')
LUA_FINAL = os.path.join(LUAD, 'combat_final.lua')
LUA_DECOR = os.path.join(LUAD, 'decor_impose.lua')
LUA_DEFI_PERSO = os.path.join(LUAD, 'defi_j2_perso.lua')   # (prepub_decors 24/11) --defi-perso : challenger choisi
LUA_DJ = os.path.join(LUAD, 'decor_journal.lua')   # (prepub_decors 24/11) « décor joué par match » : observation, hors contexte
DJ_FICHIER = 'decors_joues.txt'
LUA_COULEUR = os.path.join(LUAD, 'couleur_impose.lua')     # (banc_unique3)
LUA_PILE = os.path.join(LUAD, 'pile_taches.lua')
LUA_CADENCE = os.path.join(LUAD, 'cadence.lua')
LUA_REDIRIGE = os.path.join(LUAD, 'redirige.lua')
OBS = ('BANC_LISTE_LOG', 'SEL_OUT')          # (banc_unique3) observation outputs: recorded always, out of canon()
BOUTONS = {'LP': '1', 'MP': '2', 'HP': '3', 'LK': '4', 'MK': '5', 'HK': '6'}
LISTE_EAGLE = '26.Z3/01.Z3,00.Z3/26.Z,26.A/0b.Z3,02.Z/26.Z2,26.Z3/26.Z'   # (carte_occupation releve_carte.py --liste-vs)
PARTIES = {'greffe': ['versus', 'training', 'arcade', 'continue', 'gameover', 'j2', 'fins', 'decors', 'japonais'],
           'upper_max': ['arcade', 'croises', 'fins'], 'upper': [], 'hyper': ['oracle_ps2']}
PARTIES['greffe_max'] = PARTIES['greffe']
DEFAUT = {k: list(v) for k, v in PARTIES.items()}          # parts played without --parties
for _k in PARTIES:
    PARTIES[_k] = PARTIES[_k] + ['final']                     # "final" (final battle): on request only
for _k in ('greffe', 'greffe_max'):
    PARTIES[_k] = PARTIES[_k] + ['porte', 'vs_eagle', 'oracle_ps2']   # (banc_unique3, oracle_ps2) on request only
FAMILLE = {'greffe': 'greffe', 'greffe_max': 'greffe', 'upper_max': 'upper_max', 'upper': 'upper', 'hyper': 'hyper'}
ORACLE = os.environ.get('BANC_REF_ORACLE') or W + '/oracle_ps2/outils/oracle.py'     # (oracle_ps2)
ORACLE_PY = os.environ.get('BANC_REF_ORACLE_PY') or H + '/venv/bin/python3'          # numpy
ORACLE_HORLOGE = os.path.join(ICI, 'oracle_horloge.py')    # (banc_v0113) wrapper: HSFA_CLOCK to the oracle's MAME
FINAL_CLES = {'greffe': ['00_Z3'], 'upper_max': ['Eagle', 'Maki', 'Yun', 'Ingrid'], 'upper': ['00']}
ECH = {'fins': ['00_Z3', '0b_Z3', '1c_Z3', '04_Z3', '15_A'], 'decors': ['00', '0E', '1C', '2A'],
       'croises': ['Eagle_Ryu_max-j1', 'Maki_Zangief_max-j2', 'Yun_ChunLi_max-j1', 'Ingrid_Akuma_max-j2'],
       'max_fins': ['02', '07', '1a', '1d', '20', '21', '24'], 'arcade': None}
MAX_IDS = {'Eagle': 0x26, 'Maki': 0x27, 'Yun': 0x2D, 'Ingrid': 0x2E}
ECHANT = {'Ryu': 0x00, 'Zangief': 0x10, 'Chun-Li': 0x04, 'Dhalsim': 0x0F, 'Blanka': 0x19, 'Akuma': 0x02, 'Juli': 0x1E,
          'Juni': 0x1F}
DECORS = '00 02 04 06 08 0A 0C 0E 10 12 14 16 18 1A 1C 1E 20 22 24 26 28 2A 2C 2E 30 32 34 36 38 3A 3C 3E 40 42 44 46 48 4A 4C 4E'.split()
JAPONAIS = ("NON DISPONIBLE : le pilote sfa3hx du fork n'a pas de réglage de région (sur CPS-2 la région est dans le "
            "programme) ; dans nos constructions la région est une CONSTANTE du code 68K recompilé depuis le module US "
            "(work/anthology_jp/RAPPORT.md : 0 = Japon, 2 = US ; textes japonais absents du module US ; construction depuis "
            "le disque japonais SLPM-66409 refusée, à faire PLUS TARD, ATTENTES-ET-DECISIONS 12/11). Forcer la constante "
            "donnerait un jeu US mal réglé, pas la version japonaise.")


def lit_conf_version():
    f = W + '/outils/banc_jour.conf'
    v = 'v161_banc'
    if os.path.exists(f):
        for l in open(f, encoding='utf-8'):
            m = re.match(r'^\s*VERSION=(\S+)', l)
            if m:
                v = m.group(1)
    return v


REFS = os.path.join(W, 'references', os.environ.get('BANC_REF_VERSION') or lit_conf_version())
R9, R5 = REFS + '/ro9', REFS + '/ro5'

_md5 = {}


def md5f(f):
    f = os.path.realpath(f)
    if f not in _md5:
        h = hashlib.md5()
        with open(f, 'rb') as x:
            for b in iter(lambda: x.read(1 << 20), b''):
                h.update(b)
        _md5[f] = h.hexdigest()[:12]
    return _md5[f]


# ------------------------------------------------------------------ constructions
def resout(n):
    if not n:
        return None
    for p in (n, os.path.join(G, 'constructions', n), os.path.join(G, 'constructions', n + '_fige'), os.path.join(BC, n)):
        if os.path.isdir(p):
            return os.path.realpath(p)
    sys.exit('banc_ref : construction introuvable : %s' % n)


def jeu_de(C):
    if os.path.isdir(C + '/b9/roms_ro9/sfa3ud') and os.path.isfile(C + '/greffe.json'):
        return 'greffe_max' if os.path.isfile(C + '/hsfa_gfx_max.bin') else 'greffe'
    if os.path.isdir(C + '/roms_fork/sfa3hx') and os.path.isfile(C + '/env_max_cache.txt'):
        return 'upper_max'
    if os.path.isdir(C + '/roms_fork/sfa3hx') and os.path.isfile(C + '/ext_940000.bin'):
        return 'hyper'           # (oracle_ps2) Hyper alone (DATA_EXT $940000): part oracle_ps2 only
    if os.path.isdir(C + '/roms_fork/sfa3hx') and os.path.isfile(C + '/carte_image.txt'):
        return 'upper'           # (banc_unique2) Upper oracle (greffe_arcade/fige/ro5_v161): part "final" only
    sys.exit('banc_ref : jeu inconnu pour %s (ni b9/ + greffe.json, ni roms_fork/ + env_max_cache.txt, ni roms_fork/ + carte_image.txt)' % C)


def fichiers_constr(C, jeu):
    """entrées de la construction (ce qui la distingue) : liste (étiquette, chemin)"""
    L = []
    if jeu.startswith('greffe'):
        R = C + '/b9/roms_ro9/sfa3ud'
        L += [('rom ' + f, os.path.join(R, f)) for f in sorted(os.listdir(R))]
        L += [('blocs ' + os.path.basename(f), f) for f in sorted(glob.glob(C + '/b9/ext_*.bin'))]
        L += [('banque ' + f, os.path.join(C, 'banques_hx', f)) for f in sorted(os.listdir(C + '/banques_hx'))]
        L += [('decors_gfx ' + os.path.basename(f), f) for f in sorted(glob.glob(C + '/decors_gfx/*'))]
        L += [('greffe.json', C + '/greffe.json')]
        if os.path.isfile(C + '/hsfa_gfx_max.bin'):
            L += [('hsfa_gfx_max', C + '/hsfa_gfx_max.bin')]
    elif jeu == 'upper':
        R = C + '/roms_fork/sfa3hx'
        L += [('rom ' + f, os.path.join(R, f)) for f in sorted(os.listdir(R))]
        L += [('blocs ' + os.path.basename(f), f) for f in sorted(glob.glob(C + '/ext_*.bin'))]
    else:
        R = C + '/roms_fork/sfa3hx'
        L += [('rom ' + f, os.path.join(R, f)) for f in sorted(os.listdir(R))]
        L += [('blocs ' + os.path.basename(f), f) for f in sorted(glob.glob(C + '/ext_*.bin'))]
        L += [('banque ' + f, os.path.join(C, 'banques_hx', f)) for f in sorted(os.listdir(C + '/banques_hx'))]
        for f in ('max_plus_gfx.bin', 'env_max_cache.txt', 'carte_image.txt'):
            if os.path.isfile(os.path.join(C, f)):
                L.append((f, os.path.join(C, f)))
    return L


def empreinte_constr(C, jeu):
    h = hashlib.md5()
    for e, f in fichiers_constr(C, jeu):
        h.update(('%s %s\n' % (e, md5f(f))).encode())
    return h.hexdigest()[:10]


class Constr:
    def __init__(self, chemin, jeu=None):
        self.C = chemin
        self.jeu = jeu or jeu_de(chemin)
        self.nom = os.path.basename(chemin.rstrip('/'))
        m = re.search(r'/c/([^/]+)/outils/greffe/constructions/', chemin)   # sortie de c.sh d'un atelier : nom = c/<NOM>
        if m:
            self.nom = '%s_%s' % (os.path.basename(os.path.dirname(chemin.split('/c/')[0] + '/x')), m.group(1))
        self.emp = empreinte_constr(chemin, self.jeu)
        self.id = '%s_%s' % (self.nom, self.emp)
        # (banc_unique2) cache by FINGERPRINT: new name cache/<fingerprint>; old names <name>_<fingerprint> read too
        # (this name first, then any other copy with the same fingerprint)
        self.cache_neuf = os.path.join(CACHE, self.emp)
        autres = sorted(d for d in glob.glob(os.path.join(CACHE, '*_' + self.emp)) if os.path.isdir(d))
        self.caches = []
        for d in [os.path.join(CACHE, self.id), self.cache_neuf] + autres:
            if d not in self.caches:
                self.caches.append(d)
        self.cdir = next((d for d in self.caches if os.path.isfile(d + '/sonde_vue/sonde/copie.txt')), self.cache_neuf)
        self.menu_ca = False
        if self.jeu.startswith('greffe'):
            J = json.load(open(chemin + '/greffe.json'))
            self.menu_ca = any(str(p.get('quoi', '')).startswith('MENU_CURSEUR_ARCADE') for p in J.get('patchs', []))
            self._J = J

    def graine_pc(self):
        """adresse image de la copie de 0x24F9D0 (= banc_jour.graine_pc, commun.sh pc68k/copie_de)"""
        n = [int(nn, 16) + 0x24f9d0 - int(a, 16) for a, b, nn in self._J['blocs'] if int(a, 16) <= 0x24f9d0 < int(b, 16)][0]
        L = []
        for l in open(os.path.join(self.C, 'b9', 'carte_image.txt')):
            p = l.split(None, 2)
            if len(p) > 1 and all(c in '0123456789abcdefABCDEF$' for c in p[0] + p[1]):
                L.append((int(p[1], 16), p[0]))
        L.sort()
        K = [a for a, _ in L]
        k = bisect.bisect_left(K, n)
        if k < len(L) and L[k][0] - n < 0x200:
            return L[k][1].lstrip('$')
        raise SystemExit('graine PC introuvable pour %s' % self.C)

    def sonde(self):
        """sonde des sentinelles (fins_greffe/outils/sonde_prep.py) calculée dans une VUE du cache (rien n'est écrit
        dans la construction) -> (cibles68k, copie)"""
        V = os.path.join(self.cdir, 'sonde_vue')
        if not os.path.isfile(V + '/sonde/copie.txt'):
            os.makedirs(V, exist_ok=True)
            for n in ('b9', 'greffe.json'):
                if not os.path.lexists(os.path.join(V, n)):
                    os.symlink(os.path.join(self.C, n), os.path.join(V, n))
            subprocess.run(['python3', '-I', SONDE_PREP, V], check=True, stdout=subprocess.DEVNULL)
        return V + '/sonde/cibles68k.txt', open(V + '/sonde/copie.txt').read().strip()


# ------------------------------------------------------------------ recettes
def gfx_greffe(c, ro5plans, decors=True):
    L = [R9 + '/hsfa_gfx.bin', R9 + '/hsfa_plans.bin@3000000'] + ([R5 + '/hsfa_plans.bin@4000000'] if ro5plans else [])
    if decors and os.path.isfile(c.C + '/decors_gfx/plan.tsv'):
        for l in open(c.C + '/decors_gfx/plan.tsv'):
            x = l.rstrip('\n').split('\t')
            if x[0] and not x[0].startswith('#'):
                L.append('%s/decors_gfx/%s@%x' % (c.C, x[0], int(x[1], 16)))
    if os.path.isfile(c.C + '/hsfa_gfx_max.bin'):
        L.append(c.C + '/hsfa_gfx_max.bin@5400000')
    return ','.join(L)


def banc_greffe(c, ro5plans=True):
    return [('BANC_COMMUN', '545')] + ([('BANC_COMMUN_UPPER', '351')] if ro5plans else []) + [
        ('HSFA_PLANS', '300,340,3a0'), ('HSFA_GFX', gfx_greffe(c, ro5plans)), ('BANC_BANQUES', c.C + '/banques_hx/'),
        ('BANC_PTR_ANIM', 'FF40BC'), ('BANC_DIR', c.C + '/b9/')]


class Job:
    def __init__(self, c, partie, cle, lua, env, tmax, envc=(), rom=None, verdict=None):
        env = list(dict(env).items())  # une variable donnée deux fois : la dernière valeur l'emporte (comme env)
        self.c, self.partie, self.cle, self.lua, self.env, self.tmax = c, partie, cle, lua, env, tmax
        self.envc = set(envc)          # variables qui dépendent de la construction (légitimement différentes)
        self.rom = rom or (c.C + '/b9/roms_ro9/sfa3ud' if c.jeu.startswith('greffe') else c.C + '/roms_fork/sfa3hx')
        self.verdict = verdict or partie
        self.diag = None
        self.decor = None      # (banc_unique2) --decor XX
        self.recette = None    # (banc_unique3) recipe of a part played under another name (porte, vs_eagle)


def VERS_ID(spec):
    """(prepub_decors) PP.V -> extended id (hex) of the version, from the VERS table of the menu Lua"""
    t = open(os.path.join(LUAD, 'tournee_arcade_menu.lua'), encoding='utf-8').read()
    m = re.search(r'local VERS = \{([^}]*)\}', t)
    vs = [int(x, 16) for x in re.findall(r'0x([0-9a-f]+)', m.group(1))]
    b, f = spec.split('.')[:2]
    fam = lambda i: 'Z3' if i < 0x30 else 'Z' if i < 0x40 else 'Z2' if i < 0x60 else 'A'
    for k in range(4):
        i = vs[int(b, 16) * 4 + k]
        if i != 0xff and fam(i) == f:
            return '%02x' % i
    sys.exit('banc_ref : version %s inconnue' % spec)


def plan_greffe(c, parties, cles, ech, jum=None):
    if 'porte' in parties or 'vs_eagle' in parties:      # (banc_unique3) parts built from the recipes below
        base = [p for p in parties if p not in ('porte', 'vs_eagle')]
        J = plan_greffe(c, base, cles, ech, jum) if base else []
        if 'porte' in parties:
            J += plan_porte(c, cles)
        if 'vs_eagle' in parties:
            J += plan_vs_eagle(c)
        return J
    J = []
    T = '@T@'   # dossier de la partie (remplacé au lancement)
    menu = '1' if c.menu_ca else '0'
    liste = open(G + '/e22/liste_vsd.txt').read().rstrip('\n')   # comme « $(cat …) » de vs_fiable.sh : un « \n » final fausse la 8e paire
    head = []
    for p in parties:
        if p in ('versus', 'training'):
            nf, mj = ('60000', '1') if p == 'versus' else ('1500', '4')
            env = [('LISTE', liste), ('MODEJEU', mj), ('NF', nf), ('SNAPM', '1'), ('OUT', T + '/journal.txt'), ('BANC_COMMUN', '545'),
                   ('HSFA_PLANS', '300,340,3a0'), ('CONTOURNE_E', '1'), ('HSFA_GFX', gfx_greffe(c, False)),
                   ('BANC_BANQUES', c.C + '/banques_hx/'), ('BANC_PTR_ANIM', 'FF40BC'), ('BANC_DIR', c.C + '/b9/'),
                   ('HSFA_BANC_LUA', MAME_LUA), ('MENU_CURSEUR_ARCADE', menu), ('MENU_LOG', T + '/menu.txt')]
            cle = p
            if OPTS.get('liste_vs'):     # (prepub_decors 24/11) --liste-vs F : other VERSUS pairs (e.g. D4 rule to an imported stage)
                lv = open(OPTS['liste_vs'], encoding='utf-8').read().rstrip('\n')
                env = [(a, lv if a == 'LISTE' else v) for a, v in env]
                cle = '%s_l%s' % (p, md6(lv))
            J.append(Job(c, p, cle, LUA_MENU_VS, env, 3000, envc=['MENU_CURSEUR_ARCADE']))
            continue
        if p == 'japonais':
            j = Job(c, p, 'region_jp', None, [], 0)
            J.append(j)
            continue
        pc = c.graine_pc()
        commun = [('SNAPETAT', '0'), ('GRAINE_PC', pc), ('GRAINE_OUT', T + '/graine.txt'), ('FORCE_ADR', 'ff8120=32,ff8123=82'),
                  ('SCENEA_PASSIF', '1'), ('BLOCAGE', '20000')]
        nav = [('MENU_START', '1')] + ([] if c.menu_ca else [('MENU_DIR', 'Up')])
        if p == 'final':      # (banc_unique2) recipe of the endings (tournee_arcade, imposed seed) + combat_final.lua
            for k in cles_final('greffe', cles):
                pp, v = k.split('_', 1)
                env = [('PERSO', '%s.%s' % (pp, v))] + commun + [('CF_SUITE', G + '/lua/graine_pc.lua'),
                       ('LUA_BASE', G + '/lua/tournee_arcade.lua')] + env_final(T) + [('NF', '30000'), ('OUT', T + '/journal.txt')] + banc_greffe(c)
                J.append(Job(c, p, k + suffixe_final(), LUA_FINAL, env, 3000, envc=['GRAINE_PC'], verdict='final'))
            continue
        if p == 'arcade':
            env = [('PERSO', '01.Z3')] + commun + [('ARRET_FIN', '1'), ('SAC_SUITE', G + '/lua/graine_pc.lua'), ('SAC_OUT', T + '/sonde.txt'),
                   ('SAC_PASSIF', '1'), ('SAC_PASSIF_A', '1'), ('SAC_D2N', '3'), ('SAC_PAS', '60'), ('LUA_BASE', LUA_MENU_ARC)] + nav + \
                  [('NF', '21000'), ('OUT', T + '/journal.txt')] + banc_greffe(c)
            J.append(Job(c, p, '01_Z3', AC + '/lua/sonde_ac.lua', env, 3000, envc=['GRAINE_PC', 'MENU_DIR']))
        elif p == 'continue':
            env = [('PERSO', '01.Z3')] + commun + [('SNAPETAT', '1'), ('ARRET_FIN', '1'), ('LUA_BASE', LUA_MENU_ARC)] + nav + \
                  [('PERDRE_ETAPE', '2'), ('PERDRE_N', '2'), ('SNAPSC', '60'), ('NF', '60000'), ('OUT', T + '/journal.txt')] + banc_greffe(c)
            J.append(Job(c, p, '01_Z3_etape2', G + '/lua/graine_pc.lua', env, 4500, envc=['GRAINE_PC', 'MENU_DIR']))
        elif p == 'gameover':
            env = [('PERSO', '01.Z3')] + commun + [('SNAPETAT', '1'), ('LUA_BASE', LUA_MENU_ARC)] + nav + \
                  [('PERDRE', '1'), ('NOCONT', '1'), ('SNAPSC', '60'), ('NF', '12000'), ('OUT', T + '/journal.txt')] + banc_greffe(c)
            J.append(Job(c, p, '01_Z3', G + '/lua/graine_pc.lua', env, 2500, envc=['GRAINE_PC', 'MENU_DIR']))
        elif p == 'j2':
            env = [('PERSO', '01.Z3')] + commun + [('SNAPETAT', '1'), ('LUA_BASE_D', G + '/lua/graine_pc.lua'), ('LUA_BASE', LUA_MENU_ARC)] + nav + \
                  [('DEFI_COIN', '400'), ('DEFI_IMG', '500'), ('DEFI_ETAT', '2 4 2'), ('DEFI_OUT', T + '/defi.txt'),
                   ('NF', '15000'), ('OUT', T + '/journal.txt')] + banc_greffe(c)
            if OPTS.get('defi_perso'):    # (prepub_decors 24/11, P3) challenger PP.V chosen by P2's inputs (D4 rule of the challenger)
                dp = OPTS['defi_perso']
                env = [(a, v) for a, v in env if a != 'NF'] + [('DEFI_PERSO', dp), ('NF', '30000' if OPTS.get('defi_perd') else '15000')]
                cle = '01_Z3_carte_defi%s' % dp.replace('.', '')
                if OPTS.get('defi_perd'):   # J1 loses the challenge (passive, life 1 ; P2 walks and hits) : CONTINUE / GAME OVER
                    # gameover : PERDRE=1 (J1 passive from the start ; no Start after the 1st combat, the menu Lua's rule) + NOCONT
                    # (the CONTINUE countdown runs out) ; continue : PERDRE_ETAPE / PERDRE_J2 (J1 loses only the challenge,
                    # then the menu Lua's Start presses bring him back : rematch "HERE COMES A NEW CHALLENGER")
                    env += [('DEFI_FRAPPE', '1'), ('SNAPSC', '60')] + \
                           ([('PERDRE', '1'), ('NOCONT', '1')] if OPTS['defi_perd'] == 'gameover' else
                            [('PERDRE_ETAPE', '0'), ('PERDRE_N', '2'), ('PERDRE_J2', VERS_ID(dp))])
                    cle += '_perd_' + OPTS['defi_perd']
                J.append(Job(c, p, cle, LUA_DEFI_PERSO, env, 3500, envc=['GRAINE_PC', 'MENU_DIR']))
                continue
            J.append(Job(c, p, '01_Z3_carte', LUA_DEFI, env, 2500, envc=['GRAINE_PC', 'MENU_DIR']))
        elif p == 'fins':
            cib, cop = c.sonde()
            L = [l.split() for l in (open(G + '/e23/liste_sans07.txt').read() + open(G + '/e23/liste_07.txt').read()).splitlines() if l.strip()]
            for pp, v in L:
                k = '%s_%s' % (pp, v)
                if (cles and k not in cles) or (ech and k not in ECH['fins']):
                    continue
                guy = pp == '07'
                env = [('PERSO', '%s.%s' % (pp, v))] + commun + [('ARRET_FIN', '1'), ('SENT_CIBLES', cib),
                       ('SENT_DECORS', MH + '/vide.txt'), ('SENT_COPIE', cop), ('SENT_BASE', MH + '/lua/snaps_fin.lua'),
                       ('SENT_OUT', T + '/sent.txt'), ('SF_BASE', G + '/lua/graine_pc.lua'), ('LUA_BASE', G + '/lua/tournee_arcade.lua'),
                       ('SF_PAS', '60'), ('SF_LOG', T + '/sf.txt'), ('NF', '120000' if guy else '45000'), ('OUT', T + '/journal.txt')] + banc_greffe(c)
                J.append(Job(c, p, k, MH + '/lua/sentinelles.lua', env, 14000 if guy else 6000, envc=['GRAINE_PC', 'SENT_COPIE', 'SENT_CIBLES']))
            continue
        elif p == 'decors':
            if not jum:
                j = Job(c, p, 'sans_jumelle', None, [], 0)
                j.verdict = 'refus_decors'
                J.append(j)
                continue
            for x in DECORS:
                if (cles and x not in cles) or (ech and x not in ECH['decors']):
                    continue
                env = [('BD_BASE', G + '/lua/tournee_arcade.lua'), ('PERSO', '00.Z3'), ('BD_DECOR', x), ('BD_OUT', T + '/bd.txt'),
                       ('BD_SNAPS', '150,300,450,700'), ('BLOCAGE', '20000'), ('NF', '9000'), ('OUT', T + '/journal.txt')] + banc_greffe(jum)
                J.append(Job(jum, p, x, G + '/lua/banc_decor_cam.lua', env, 900))
            continue
        if cles:
            J = [j for j in J if j.partie != p or j.cle in cles]
    return J


PORTE = (('versus', 'versus', '12000', 'vs', 600), ('arcade', '01_Z3', '6000', 'arcade', 600), ('fins', '01_Z', None, 'fin_01_Z', 1500))


def plan_porte(c, cles):
    """(banc_unique3) quick gate: short VERSUS, short Arcade, one ending (01_Z, the shortest: ≈ 70 s), each wrapped by
    lua/cadence.lua (frame by frame states); verdict of the recipe"""
    J = []
    for p, k, nf, cle, tmax in PORTE:
        if cles and cle not in cles:
            continue
        j = [x for x in plan_greffe(c, [p], {k}, False) if x.cle == k][0]
        j.env = [(a, nf if (a == 'NF' and nf) else v) for a, v in j.env] + [('CA_SUITE', j.lua), ('CA_OUT', '@T@/cadence.txt')]
        j.lua, j.partie, j.cle, j.recette, j.tmax = LUA_CADENCE, 'porte', cle, p, tmax if nf else j.tmax
        J.append(j)
    return J


def plan_vs_eagle(c):
    """(banc_unique3) VERSUS with Eagle ($26, MAX driver) in both seats (list of carte_occupation/outils/releve_carte.py,
    20 000 frames); greffe_max only"""
    j = [x for x in plan_greffe(c, ['versus'], None, False) if x.partie == 'versus'][0]
    j.env = [(a, v) for a, v in j.env if a not in ('LISTE', 'NF')] + [('LISTE', LISTE_EAGLE), ('NF', '20000')]
    j.partie, j.cle, j.recette, j.tmax = 'vs_eagle', 'vs_eagle', 'versus', 2000
    if c.jeu != 'greffe_max':
        j.lua, j.verdict = None, 'sans_max'
    return [j]


def plan_max(c, parties, cles, ech):
    J = []
    T = '@T@'
    M = c.C
    cfg = dict(MAXG='26D5580', PORTG='2E03600', PLUSG='2E45000', PLANSG='3000000', PLANS='300,340,3a0',
               MAXFORK=os.path.expanduser('~/.cache/sfa3max/fork/'))
    for m in re.finditer(r'(\w+)=(\S+)', open(M + '/env_max_cache.txt').read()):
        cfg[m.group(1)] = m.group(2)
    Gf = cfg['MAXFORK'].rstrip('/')
    gp = ',%s/max_plus_gfx.bin@%s' % (M, cfg['PLUSG']) if os.path.isfile(M + '/max_plus_gfx.bin') else ''
    base = [('OUT', T + '/journal.txt'), ('MODULE', 'max'),
            ('HSFA_GFX', '%s/hsfa_gfx.bin,%s/max_gfx.bin@%s,%s/max_portraits_gfx.bin@%s%s,%s/hsfa_plans.bin@%s' % (
                R5, Gf, cfg['MAXG'], Gf, cfg['PORTG'], gp, R5, cfg['PLANSG'])),
            ('BANC_COMMUN', '351'), ('HSFA_PLANS', cfg['PLANS']), ('BANC_BANQUES', M + '/banques_hx/'), ('BANC_PTR_ANIM', 'FF40BC'),
            ('BANC_GFX_INTRO', '456'), ('BANC_DIR', M + '/'), ('HSFA_EXT', M), ('UPPER', '1'), ('MAXDIR', M)]
    envc = ['HSFA_GFX', 'HSFA_PLANS']
    for p in parties:
        if p == 'arcade':
            for n, i in MAX_IDS.items():
                if cles and n not in cles:
                    continue
                J.append(Job(c, p, n, BC + '/lua/tournee_max_copie.lua', base + [('PERSO', '%02x' % i), ('NF', '120000')], 4000, envc, verdict='max_fin'))
        elif p == 'croises':
            for m_, im in MAX_IDS.items():
                for n, i_n in ECHANT.items():
                    for sens in ('max-j1', 'max-j2'):
                        k = '%s_%s_%s' % (m_, n.replace('-', ''), sens)
                        if (cles and k not in cles) or (ech and k not in ECH['croises']):
                            continue
                        j1, j2 = (im, i_n) if sens == 'max-j1' else (i_n, im)
                        J.append(Job(c, p, k, BC + '/lua/tournee_max_copie.lua', base + [
                            ('VS', '1'), ('PERSO', '%02x' % j1), ('PERSO2', '%02x' % j2), ('ALEA', '1'), ('GRAINE', '%d' % (j1 * 64 + j2)),
                            ('KO', '900'), ('NF', '24000')], 1500, envc, verdict='max_croise'))
        elif p == 'fins':
            for i in [x for x in range(0x26) if x not in (0x12, 0x13, 0x14)]:
                k = '%02x' % i
                if (cles and k not in cles) or (ech and k not in ECH['max_fins']):
                    continue
                J.append(Job(c, p, k, MAME_LUA_DEF + '/tournee.lua',   # (banc_unique3) driver, not a bench layer
                              base + [('PERSO', k), ('NF', '180000' if i == 7 else '90000')],
                             3500, envc, verdict='max_fin'))
        elif p == 'final':    # (banc_unique2) "arcade" recipe (= yun_bison/harnais/yb.py max) + combat_final.lua
            for n in cles_final('upper_max', cles):
                J.append(Job(c, p, n + suffixe_final(), LUA_FINAL, base + [('PERSO', '%02x' % MAX_IDS[n]), ('NF', '60000'),
                             ('CF_SUITE', BC + '/lua/tournee_max_copie.lua')] + env_final(T), 4000, envc, verdict='final'))
    return J


def plan_upper(c, parties, cles):
    """(banc_unique2) Upper oracle (greffe_arcade/fige/ro5_v161): part "final" only (= yb.py upper, recipe fin_upper of
    fins_greffe: tournee_greffe.lua, tiles of work/mame_ro5)"""
    J = []
    T = '@T@'
    W5 = W + '/mame_ro5'
    pc = None
    for l in open(c.C + '/carte_image.txt', encoding='utf-8', errors='replace'):
        p_ = l.split(None, 2)
        if len(p_) > 1:
            try:
                v = int(p_[1], 16)
            except ValueError:
                continue
            if 0x24f9d0 <= v < 0x24fbd0:
                pc = p_[0]
                break
    for p in parties:
        if p != 'final':
            continue
        for k in cles_final('upper', cles):
            env = [('PERSO', k), ('GRAINE_PC', pc), ('GRAINE_OUT', T + '/graine.txt'), ('FORCE_ADR', 'ff8120=32,ff8123=82'),
                   ('CF_SUITE', G + '/lua/graine_pc.lua'), ('LUA_BASE', G + '/lua/tournee_greffe.lua'), ('BANC_COMMUN', '351'),
                   ('NF', '45000'), ('HSFA_PLANS', '300,340,3a0'), ('HSFA_GFX', W5 + '/hsfa_gfx.bin,' + W5 + '/hsfa_plans.bin@3000000'),
                   ('BANC_BANQUES', W5 + '/banques_hx/'), ('BANC_PTR_ANIM', 'FF40BC'), ('BANC_GFX_INTRO', '456'),
                   ('BANC_DIR', c.C + '/'), ('OUT', T + '/journal.txt')] + env_final(T)
            J.append(Job(c, p, k + suffixe_final(), LUA_FINAL, env, 3000, envc=['GRAINE_PC'], rom=c.C + '/roms_fork/sfa3hx', verdict='final'))
    return J


# (banc_unique2) options of the part "final" and of the imposed stage (set by principal())
OPTS = {'final_pas': 4, 'final_n': 75, 'boss': '0a', 'prises': '', 'decor': None, 'journal_decor': True}
OPTS_DEFAUT = dict(OPTS)


def cles_final(jeu, cles):
    """keys of the part final: --cles (those with the form of the game), else FINAL_CLES"""
    if not cles:
        return FINAL_CLES[jeu]
    if jeu == 'upper_max':
        return [k for k in sorted(cles) if k in MAX_IDS]
    if jeu == 'upper':
        return [k for k in sorted(cles) if re.match(r'^[0-9a-f]{2}$', k)]
    return [k for k in sorted(cles) if re.match(r'^[0-9a-f]{2}_[A-Z][A-Z0-9]*$', k)]


def suffixe_final():
    """non-default options of "final": suffixed key (the cache keeps one entry per option set)"""
    o = ' '.join('%s=%s' % (k, OPTS[k]) for k in ('final_pas', 'final_n', 'boss', 'prises'))
    d = ' '.join('%s=%s' % (k, OPTS_DEFAUT[k]) for k in ('final_pas', 'final_n', 'boss', 'prises'))
    return '' if o == d else '_o' + hashlib.md5(o.encode()).hexdigest()[:6]


def env_final(T):
    return [('CF_OUT', T + '/final.txt'), ('CF_PAS', str(OPTS['final_pas'])), ('CF_N', str(OPTS['final_n'])),
            ('CF_BOSS', OPTS['boss'])] + ([('CF_PCS', OPTS['prises']), ('CF_PRISES', T + '/prises.txt')] if OPTS['prises'] else [])


def impose_decor(J, x):
    """(banc_unique2) --decor XX: wraps lua/decor_impose.lua around the game parts of the graft (not "decors", which
    imposes its own stage, nor "japonais"); suffixed key (separate cache entry)"""
    for j in J:
        if j.lua is None or j.partie in ('decors', 'japonais'):
            continue
        j.env = j.env + [('DI_BASE', j.lua), ('DI_DECOR', x), ('DI_OUT', '@T@/decor.txt')]
        j.lua = LUA_DECOR
        j.cle = '%s_decor%s' % (j.cle, x)
        j.decor = x
    return J


def plan(c, parties, cles, ech, jum=None):
    parties = [p for p in parties if p != 'oracle_ps2']          # (oracle_ps2) played apart (oracle_ps2())
    if c.jeu == 'hyper' or not parties:
        return []
    if c.jeu == 'upper':
        return habille(plan_upper(c, parties, cles))
    if c.jeu == 'upper_max':
        return habille(plan_max(c, parties, cles, ech))
    J = plan_greffe(c, parties, cles, ech, jum)
    return habille(impose_decor(J, OPTS['decor']) if OPTS['decor'] else J)


# ------------------------------------------------------------------ (banc_unique3) dressing of the jobs
MENU_PARTIES = {'versus': 'vs', 'training': 'vs', 'vs_eagle': 'vs', 'arcade': 'arc', 'continue': 'arc', 'gameover': 'arc', 'j2': 'j2'}
OPTS.update(perso=None, bouton=None, joueur=None, couleur=None, sondes=[], pile=False, listes=False, horloge=None)
SONDE_FICHIERS = set()


def bases_import(C):
    """HSFA_BASES_IMPORT (fork patch 0037) = greffe.json decors_fam.bases_import of the build, or None"""
    J = getattr(C, '_J', None)
    d = J.get('decors_fam') if isinstance(J, dict) else None
    return d.get('bases_import') if isinstance(d, dict) and d.get('bases_import') else None


def horloge_pct(C):
    """(core patch 0038) game's 68000 clock of a graft build: greffe.json "cpu_68k" (percent, 25-400), or None"""
    J = getattr(C, '_J', None)
    v = J.get('cpu_68k') if isinstance(J, dict) else None
    return v if isinstance(v, int) and 25 <= v <= 400 else None


RE_HCLE = re.compile(r'_h\d+$')


def cp(j):
    """(banc_v0113) pairing key of a job: its key without the clock suffix "_hP" (the suffix only separates the cache
    entries; --horloge 100 on a 140 % build against a 100 % reference: candidate "versus_h100", reference "versus")"""
    return RE_HCLE.sub('', j.cle)


def hsfa_clock(p):
    """HSFA_CLOCK of the fork (scale of the 16 MHz 68000; 0.7375 = MAME's CPS2 = core 100 %) for the core's p %, with
    the core's rounding (nBurnCPUSpeedAdjust = round(p x 256 / 100)); calibrated 24/11 (prepub_coeurs/bancs/banc)"""
    return '%.12g' % (0.7375 * int(p * 256.0 / 100.0 + 0.5) / 256)


def md6(t):
    return hashlib.md5(t.encode()).hexdigest()[:6]


def enrobe(j, lua, env):
    """wraps the Lua of job j: lua runs first, env gives it the path of the previous one"""
    j.env = j.env + env
    j.lua = lua


def habille(J):
    """observation (listes, selection), build inputs (HSFA_BASES_IMPORT, GRILLE_PILOTE), imposed options, sondes, stack,
    redirection of the bench layers: applied to every job that has a Lua"""
    oc = ' '.join('%s=%s' % (k, OPTS[k]) for k in ('perso', 'bouton', 'joueur', 'couleur') if OPTS.get(k))
    for j in J:
        if j.lua is None:
            continue
        j.fin_exigee = True      # bench job: complete trace required (lance); harness jobs built by hand keep bench 2's rule
        r = j.recette or j.partie
        j.env = j.env + [('BANC_LISTE_LOG', '@T@/listes.txt')] + ([('SEL_OUT', '@T@/selection.txt')] if r in MENU_PARTIES else [])
        if j.c.jeu.startswith('greffe'):
            hp = OPTS.get('horloge') or horloge_pct(j.c)     # (core patch 0038) game's clock, or forced by --horloge
            if hp and hp != 100:
                j.env.append(('HSFA_CLOCK', hsfa_clock(hp)))
            if OPTS.get('horloge') and OPTS['horloge'] != (horloge_pct(j.c) or 100):
                j.cle += '_h%d' % OPTS['horloge']     # (banc_v0113) suffix only when the clock differs from the build's own:
                # --horloge 100 on a build without key (or 140 on a 140 % build) = the same context, the same cache entry
            bi = bases_import(j.c)
            if bi:
                j.env.append(('HSFA_BASES_IMPORT', bi))
                j.envc.add('HSFA_BASES_IMPORT')
            if j.c.jeu == 'greffe_max' and r in MENU_PARTIES:
                j.env.append(('GRILLE_PILOTE', 'max'))
                j.envc.add('GRILLE_PILOTE')
        if oc and r in MENU_PARTIES:
            kind, ch = MENU_PARTIES[r], False
            if OPTS['perso'] and kind in ('arc', 'j2'):
                j.env = [(a, OPTS['perso'] if a == 'PERSO' else v) for a, v in j.env]
                ch = True
            if OPTS['bouton']:
                j.env.append(('BOUTON_SEL', OPTS['bouton']))
                ch = True
            if OPTS['joueur'] == '2' and kind == 'arc':
                j.env.append(('JOUEUR', '2'))
                ch = True
            if OPTS['couleur']:
                enrobe(j, LUA_COULEUR, [('CI_SUITE', j.lua), ('CI_COULEUR', OPTS['couleur']), ('CI_OUT', '@T@/couleur.txt'),
                                        ('CI_JOUEUR', OPTS['joueur'] if (OPTS['joueur'] and kind == 'arc') else '1')])
                ch = True
            if ch:
                j.cle += '_o' + md6(oc)
        for lua, extra in OPTS['sondes']:
            nom = os.path.basename(lua).rsplit('.', 1)[0]
            env = [('SONDE_SUITE', j.lua), ('SONDE_OUT', '@T@/sonde_%s.txt' % nom)] + [(k, v.replace('@SUITE@', j.lua)) for k, v in extra]
            for k, v in env:
                if v.startswith('@T@/'):
                    SONDE_FICHIERS.add(v[4:])
            enrobe(j, lua, env)
        if OPTS['sondes']:
            j.cle += '_s' + md6(' '.join('%s %s %s' % (md5f(l), l, e) for l, e in OPTS['sondes']))
        if OPTS['pile']:
            enrobe(j, LUA_PILE, [('PT_SUITE', j.lua), ('PT_OUT', '@T@/pile.txt')])
            j.cle += '_pile'
        if MAME_LUA != os.path.realpath(MAME_LUA_DEF):     # layers of another place: written paths redirected
            enrobe(j, LUA_REDIRIGE, [('RD_SUITE', j.lua), ('RD_DE', MAME_LUA_DEF), ('RD_VERS', MAME_LUA), ('RD_OUT', '@T@/redirige.txt')])
            j.env = [(a, MAME_LUA if a == 'HSFA_BANC_LUA' else v) for a, v in j.env]
        if OPTS['journal_decor'] and j.c.jeu.startswith('greffe') and os.path.isfile(LUA_DJ):
            # (prepub_decors 24/11) « décor joué par match » (lua/decor_journal.lua, decors_joues.txt) : OBSERVATION (prise
            # d'écriture sans effet, aucune écriture) ; outermost, OUT of the context (chaine_lua / contexte skip it) : the
            # cache and the comparison are those of the bench without it ; file not compared (IGNORE)
            enrobe(j, LUA_DJ, [('DJ_SUITE', j.lua), ('DJ_OUT', '@T@/' + DJ_FICHIER)])
    return J


# ------------------------------------------------------------------ contexte et lancement
def chaine_lua(job):
    L = [job.lua] + [v for k, v in job.env if v.endswith('.lua')]
    if job.lua == LUA_DJ:      # (prepub_decors) observation wrapper out of the context : chain of the bench without it
        L = [v for k, v in job.env if k == 'DJ_SUITE'] + [v for k, v in job.env if v.endswith('.lua') and k != 'DJ_SUITE']
    if job.diag:
        L.append(LUA_DIAG)
    L += [MAME_LUA + '/banc_mem.lua', MAME_LUA + '/banc_plans.lua', MAME_LUA + '/banc_sprites.lua']
    vu, R = set(), []
    for l in L:
        if l not in vu and os.path.isfile(l):
            vu.add(l)
            R.append(l)
    return R


def norm(v, job, D):
    v = v.replace(D, 'TRACE').replace(job.c.C, 'CONSTR').replace(getattr(job.c, 'cdir', None) or '\0', 'CACHE').replace(CACHE + '/' + job.c.id, 'CACHE')
    return v


def contexte(job, D):
    """lignes : 'banc …' (doivent être égales pour comparer), 'constr …' (la construction), 'envc …' (adaptées à elle)"""
    L = ['recette %s %s %s %s' % (RECETTE, job.c.jeu, job.partie, job.cle), 'banc md5 cps2f %s' % md5f(FORK)]
    for l in chaine_lua(job):
        L.append('banc md5 lua %s %s' % (os.path.basename(l), md5f(l)))
    for e, f in fichiers_constr(job.c.C, job.c.jeu):
        L.append('constr md5 %s %s' % (e, md5f(f)))
    for k, v in job.env:
        if k == 'HSFA_GFX':
            for g in v.split(','):
                f, a = (g.split('@') + ['2000000'])[:2]
                dc = f.startswith(job.c.C) or '/.cache/sfa3max' in f   # tuiles MAX du cache de max_cache.py : de la construction
                L.append('%s md5 tuiles $%s %s %s' % ('constr' if dc else 'banc', a, md5f(f), os.path.basename(f) if dc else os.path.relpath(f, H)))
        if k in ('SENT_CIBLES', 'SENT_DECORS') and os.path.isfile(v):
            L.append('%s md5 %s %s' % ('constr' if k == 'SENT_CIBLES' else 'banc', k, md5f(v)))
    for k, v in job.env:
        if k in ('DJ_SUITE', 'DJ_OUT'):     # (prepub_decors) observation wrapper : out of the context
            continue
        if k == 'LISTE':
            L.append('banc md5 LISTE %s' % hashlib.md5(v.encode()).hexdigest()[:12])
            continue
        L.append('%s %s=%s' % ('envc' if k in job.envc else 'env', k, norm(v, job, D)))
    if job.diag:
        L.append('DIAGNOSTIC %s' % ' '.join('%s=%s' % kv for kv in sorted(job.diag.items()) if kv[0] != 'chemin'))
    return L


LUA_NOMS = set(f for f in os.listdir(LUAD) if f.endswith('.lua')) if os.path.isdir(LUAD) else set()
RE_LUA = re.compile(r'[^\s,=]*/(?:lua|banc_ref_lua)/([\w.-]+\.lua)')


def canon(ctx):
    """(banc_unique2) CANONICAL context, read by the comparison (cle_banc) and by the cache (resume, references);
    contexte.txt keeps the raw lines (existing caches stay valid):
    - "recette r1 greffe_max ..." = "recette r1 greffe ..." (games of one family: same plan of parts);
    - "env HSFA_GFX=" without the tiles of the build (CONSTR/..., sfa3max cache: already in "constr md5 tuiles");
    - paths of the bench Lua (lua/ of the workshop, banc_ref_lua/ of the repository) reduced to their name
      ("banc md5 lua" holds them)."""
    if ctx is None:
        return None
    R = []
    for l in ctx:
        if l.startswith(tuple('env %s=' % o for o in OBS + ('RD_SUITE', 'RD_DE', 'RD_VERS', 'RD_OUT'))) or \
                l.startswith('banc md5 lua redirige.lua '):
            continue          # (banc_unique3) observation outputs and redirection plumbing: out of the comparison and cache keys
        if l.startswith('env HSFA_BANC_LUA='):
            l = 'env HSFA_BANC_LUA=MAME_LUA'          # (banc_unique3) the md5 of the layers are in "banc md5 lua"
        if l.startswith('recette '):
            t = l.split(' ')
            if len(t) > 2:
                t[2] = FAMILLE.get(t[2], t[2])
            if len(t) > 4:
                t[4] = RE_HCLE.sub('', t[4])      # (banc_v0113) key without "_hP" (HSFA_CLOCK is its own "env" line)
            l = ' '.join(t)
        elif l.startswith(('env ', 'envc ')):
            l = RE_LUA.sub(lambda m: 'LUA_BANC/' + m.group(1) if m.group(1) in LUA_NOMS else m.group(0), l)
            if l.startswith('env HSFA_GFX='):
                l = 'env HSFA_GFX=' + ','.join(g for g in l.split('=', 1)[1].split(',')
                                               if not (g.startswith('CONSTR/') or '/.cache/sfa3max' in g))
        R.append(l)
    return R


def cle_banc(ctx):
    return [l for l in canon(ctx) if l.startswith(('recette', 'banc', 'env '))]


def code_fini(D):
    try:
        m = re.match(r'code (-?\d+)', open(D + '/fini.txt', encoding='utf-8', errors='replace').read())
    except OSError:
        return None
    return int(m.group(1)) if m else None


TUEE = {129, 130, 137, 143, -1, -2, -9, -15}


def tuee(code):
    """(banc_unique2) emulator stopped from outside (lance_emu --arrete, kill): SIGHUP / INT / KILL / TERM, as 128 +
    signal or negative; a crash (139 SEGV, 134 ABRT) is NOT a kill: the part is finished, with a KO verdict"""
    return code in TUEE


def fini(D):
    """(banc_unique3) FINISHED AND COMPLETE: rule of the bench 2 (fini_v2) and, for code 0, complete traces (complet)"""
    if not fini_v2(D):
        return False
    if code_fini(D) == 0:
        try:
            ft = open(D + '/fini.txt', encoding='utf-8', errors='replace').read()
        except OSError:
            return False
        if 'complet' in ft.split() or not trace_de_banc(D):
            return True      # checked when written (bench 3), or a harness trace outside the bench stores (rule of bench 2)
        try:
            k = (D, os.path.getmtime(D + '/fini.txt'))
        except OSError:
            return False
        if k not in _COMPLET:
            _COMPLET[k] = complet(D)
        return not _COMPLET[k]
    return True


_COMPLET = {}


def trace_de_banc(D):
    """(banc_unique3) trace stored by a bench (cache/<id>/<part>/<key> or runs/<name>/cand/...): its completeness is
    checked; a harness trace (its own traces/ directory, its own Lua) keeps the rule of bench 2"""
    p = os.path.realpath(D)
    return '/cache/' in p or '/runs/' in p
FIN_MARQUES = (('journal.txt', re.compile(r'^FIN\b', re.M)), ('bd.txt', re.compile(r'^(FIN|HORS_COMBAT)\b', re.M)),
               ('final.txt', re.compile(r'^FIN_CF\b', re.M)))


def complet(D):
    """(banc_unique3) internal coherence of a trace whose emulator exited with code 0 -> list of problems ([] = complete).
    When the disk is full the Lua writes fail WITHOUT error and MAME exits with code 0 (22/11, 11 h): the end marker of
    the recipe must be there (journal "FIN" of the drivers, bd.txt "FIN" / "HORS_COMBAT" of the stages, final.txt
    "FIN_CF"), the observation files (listes.txt when BANC_LISTE_LOG was set) non empty, ended by a newline, well formed,
    and mame.log without ENOSPC."""
    pb = []
    vu = False
    for nom, rx in FIN_MARQUES:
        p = os.path.join(D, nom)
        if os.path.isfile(p):
            with open(p, 'rb') as x:
                if rx.search(x.read().decode('utf-8', 'replace')):
                    vu = True
                    break
    if not vu:
        pb.append('pas de ligne de FIN (journal.txt « FIN », bd.txt, final.txt « FIN_CF »)')
    ctx = ctx_de(D) or []
    ll = [l.split('=', 1)[1] for l in ctx if l.startswith('env BANC_LISTE_LOG=')]
    if ll:
        p = ll[0].replace('@T@', D).replace('TRACE', D)   # file named by the context (bench: @T@/listes.txt)
        b = open(p, 'rb').read() if os.path.isfile(p) else b''
        if not b:
            pb.append('listes.txt absent ou vide')
        elif not b.endswith(b'\n'):
            pb.append('listes.txt coupé (pas de fin de ligne)')
        elif any(len(l.split()) != 3 for l in b.split(b'\n')[:-1]):
            pb.append('listes.txt : lignes mal formées')
    p = os.path.join(D, 'mame.log')
    if os.path.isfile(p) and re.search(r'No space left|Errno 28|generic:28', open(p, encoding='utf-8', errors='replace').read()):
        pb.append('ENOSPC dans mame.log')
    return pb


def fini_v2(D):
    """(banc_unique2) part FINISHED AND COMPLETE: fini.txt, exit code that is not a kill (tuee) and, for code 0, normal
    exit of MAME ("Average speed" in mame.log). The trace of a killed emulator is never finished."""
    if not D or not os.path.isfile(D + '/fini.txt'):
        return False
    c = code_fini(D)
    if c is None or tuee(c):
        return False
    if c == 0:
        try:
            with open(D + '/mame.log', encoding='utf-8', errors='replace') as f:
                return 'Average speed' in f.read()
        except OSError:
            return False
    return True


def emus_de(D):
    """PID (registre de lance_emu) des émulateurs qui tournent sur le dossier D (rompath D/roms)"""
    R = []
    for f in glob.glob(os.path.join(os.path.dirname(LANCE), 'registre_emu', 'actifs', '*.tsv')):
        try:
            t = open(f).read()
        except OSError:
            continue
        if (D + '/roms ') in t and os.path.exists('/proc/' + t.split('\t')[0]):   # entrée vivante seulement
            R.append(t.split('\t')[0])
    return R


EN_COURS = set()


def lance(job, D):
    # (16/11) jamais deux émulateurs sur le même dossier : un émulateur d'une partie arrêtée qui tournerait encore
    # écrirait ses captures dans la nouvelle (MAME numérote à la suite : 0093… au lieu de 0000…)
    while emus_de(D) and not ARRET.is_set():
        time.sleep(15)
    if os.path.isdir(D):
        shutil.rmtree(D)
    for s in ('roms', 'nv', 'cfg', 'snap'):
        os.makedirs(os.path.join(D, s))
    os.symlink(job.rom, D + '/roms/sfa3hx')
    ctx = contexte(job, D)
    with open(D + '/contexte.txt', 'w') as f:
        f.write('# contexte banc_ref : %s %s %s ; %s ; charge %s\n' % (job.c.nom, job.partie, job.cle, time.strftime('%F %T'),
                                                                   ' '.join(open('/proc/loadavg').read().split()[:3])))
        f.write('construction %s\n' % job.c.C)
        f.write('\n'.join(ctx) + '\n')
    env = {'HOME': os.path.expanduser('~'), 'PATH': '/usr/local/bin:/usr/bin:/bin', 'DISPLAY': DISPLAY, 'LANG': 'C.UTF-8',
           'HSFA_AGENT': AGENT}
    for k, v in job.env:
        env[k] = v.replace('@T@', D)
    lua = job.lua
    extra = []
    if job.diag:
        env.update({'DIAG_BASE': job.lua, 'DIAG_NOM': job.diag['nom'], 'DIAG_OUT': D + '/diag.txt'})
        if 'sauve' in job.diag:
            env['DIAG_SAUVE'] = str(job.diag['sauve'])
        else:
            env['DIAG_CHARGE'] = '1'
        lua = LUA_DIAG
        extra = ['-state_directory', job.diag['chemin']]
    cmd = [LANCE, '--agent', AGENT, '--empreinte', D + '/empreinte.txt', '--', 'timeout', str(job.tmax), 'nice', '-n', '19',
           FORK, 'sfa3hx', '-noreadconfig', '-rompath', D + '/roms', '-nvram_directory', D + '/nv', '-cfg_directory', D + '/cfg',
           '-snapshot_directory', D + '/snap'] + extra + ['-video', 'none', '-sound', 'none', '-nothrottle', '-skip_gameinfo',
                                                          '-autoboot_script', lua]
    with open(D + '/commande.txt', 'w', encoding='utf-8') as f:      # (banc_unique3) executed command (witness of the binary)
        f.write(' '.join(cmd) + '\n')
    t0 = time.time()
    if ARRET.is_set():
        return -15
    with open(D + '/mame.log', 'w') as lo:
        pr = subprocess.Popen(cmd, cwd=MAME_LUA, env=env, stdout=lo, stderr=subprocess.STDOUT)
        ENFANTS.add(pr)
        EN_COURS.add(D)
        rc = pr.wait()
        ENFANTS.discard(pr)
        if ARRET.is_set():          # arrêt : l'émulateur enregistré est arrêté par son PID (TERM puis KILL)
            for pid in emus_de(D):
                subprocess.run([LANCE, '--arrete', pid, '--delai', '3'], capture_output=True)
        EN_COURS.discard(D)
    if ARRET.is_set():
        return -15      # partie interrompue : pas de fini.txt (elle sera rejouée à la reprise)
    if rc == CODE_DISQUE:   # (banc_unique3) lance_emu refused to launch (disk low): nothing ran, not finished
        with open(D + '/refusee.txt', 'w', encoding='utf-8') as f:
            f.write('code %d fin %s : lancement REFUSÉ par lance_emu (disque bas), partie NON FAITE\n' % (rc, time.strftime('%F %T')))
        return rc
    if rc == 0:             # (banc_unique3) complete trace? (disk full: Lua writes fail silently, MAME exits with 0)
        with open(D + '/fini.txt', 'w', encoding='utf-8') as f:      # provisional, for complet() (ctx_de / files); removed if incomplete
            f.write('code %d duree %.0f s fin %s\n' % (rc, time.time() - t0, time.strftime('%F %T')))
        pb = complet(D) if getattr(job, 'fin_exigee', False) else []
        if pb:
            os.remove(D + '/fini.txt')
            with open(D + '/tronquee.txt', 'w', encoding='utf-8') as f:
                f.write('code 0 duree %.0f s fin %s : trace INCOMPLÈTE (%s), partie NON FINIE\n' % (time.time() - t0, time.strftime('%F %T'), ' ; '.join(pb)))
        elif getattr(job, 'fin_exigee', False):
            with open(D + '/fini.txt', 'a', encoding='utf-8') as f:
                f.write('complet\n')               # fini() trusts it (checked here)
        return rc
    if tuee(rc):        # (banc_unique2) emulator killed from outside (lance_emu --arrete: 137): truncated trace, not finished
        with open(D + '/tuee.txt', 'w', encoding='utf-8') as f:
            f.write('code %d duree %.0f s fin %s : émulateur TUÉ, trace tronquée, partie NON FINIE (rejouée à la reprise)\n' % (
                rc, time.time() - t0, time.strftime('%F %T')))
        return rc
    with open(D + '/fini.txt', 'w') as f:
        f.write('code %d duree %.0f s fin %s\n' % (rc, time.time() - t0, time.strftime('%F %T')))
    return rc


# arrêt propre (kill PID du script) : plus aucun lancement, et chaque lance_emu en cours (y compris celui qui ATTEND une
# place) reçoit TERM, qu'il transmet au groupe de l'émulateur. Sans cela, un lance_emu en attente survivait au script et
# écrivait plus tard dans le dossier d'une partie relancée (16/11 : captures en double dans fins/07_A).
ARRET = threading.Event()
ENFANTS = set()


def arrete(sig, frm):
    """TERM à chaque lance_emu (il le transmet au groupe de l'émulateur), puis KILL 8 s après à ceux qui vivent encore
    (un lance_emu qui attend une place ignore TERM et lancerait plus tard)"""
    ARRET.set()
    for pr in list(ENFANTS):
        try:
            pr.terminate()
        except OSError:
            pass

    def tue():
        for D in list(EN_COURS):
            for pid in emus_de(D):
                subprocess.run([LANCE, '--arrete', pid, '--delai', '3'], capture_output=True)
        time.sleep(8)
        for pr in list(ENFANTS):
            if pr.poll() is None:
                try:
                    pr.kill()
                except OSError:
                    pass
    threading.Thread(target=tue, daemon=True).start()


PLEIN = threading.Event()     # (banc_unique3) disk guard tripped: no new part


def vise(motifs, j):
    """(banc_unique3) --rejoue / --rejoue-ref: None = no, '*' = all, else PARTIE or PARTIE/CLE patterns (fnmatch)"""
    return bool(motifs) and any(fnmatch.fnmatch(j.partie, m) or fnmatch.fnmatch('%s/%s' % (j.partie, j.cle), m) for m in motifs.split(','))


def ctx_de(D):
    f = D + '/contexte.txt'
    return [l.rstrip('\n') for l in open(f) if not l.startswith(('#', 'construction '))] if os.path.isfile(f) else None


# ------------------------------------------------------------------ verdicts (indépendants de la comparaison)
ETAT_RE = re.compile(r'^\s*(\d+) : ([0-9a-f]{4}) ([0-9a-f]{4}) ([0-9a-f]{4})')


def etats(t):
    return [(int(m.group(1)), int(m.group(2), 16), int(m.group(3), 16), int(m.group(4), 16)) for m in map(ETAT_RE.match, t.splitlines()) if m]


def resume_tournee(log):
    """= banc_jour.resume_tournee (journaux de tournee.lua / tournee_max_copie.lua)"""
    m = {'manches': 0, 'fin': 'avant', 'sortie_fin': None, 'exc': None, 'FIN': False}
    for l in open(log, errors='replace') if os.path.exists(log) else []:
        t = l.split()
        if not t:
            continue
        if t[0] == 'COMBAT':
            m['manches'] += 1
        elif t[0] == 'EXCEPTION':
            m['exc'] = ' '.join(t[1:])[:80]
        elif t[0] == 'FIN':
            m['FIN'] = True
        elif len(t) > 5 and t[1] == ':':
            try:
                k = int(t[0])
            except ValueError:
                continue
            if t[4] == '000a' and m['fin'] == 'avant':
                m['fin'] = 'dans'
            elif t[4] != '000a' and m['fin'] == 'dans':
                m['fin'], m['sortie_fin'] = 'finie', k
    return m


def verdict(job, D):
    """-> (OK|KO|VIDE|NON DISPONIBLE|REFUS, mesure, détail); (banc_unique2) --decor: KO if the stage was not imposed"""
    v = verdict_base(job, D)
    if not job.decor or v[0] not in ('OK', 'KO'):
        return v
    dt = open(D + '/decor.txt', encoding='utf-8', errors='replace').read() if os.path.isfile(D + '/decor.txt') else ''
    n = len(re.findall(r'^IMPOSE ', dt, re.M))
    if not n:
        return 'KO', v[1], 'décor %s NON IMPOSÉ (aucune écriture du jeu sur $FF7E10 en partie)%s' % (job.decor, ' ; ' + v[2] if v[2] else '')
    return v[0], '%s decor=%s x%d' % (v[1], job.decor, n), v[2]


def verdict_final(job, D, t):
    """(banc_unique2) final battle: EN6 reached (J2 = boss, J2 active, A5+4 = 4, A5+8 = 6) and CF_N snapshots"""
    exc = re.search(r'^EXC\S*\s+(.*)$', t, re.M)
    if exc:
        return 'KO', 'exception', exc.group(1)[:80]
    ft = open(D + '/final.txt', encoding='utf-8', errors='replace').read() if os.path.isfile(D + '/final.txt') else ''
    m = re.search(r'^EN6 (\d+)', ft, re.M)
    if not m:
        return 'KO', '', 'combat final non atteint (pas d EN6 : boss %s jamais en scène)' % dict(job.env).get('CF_BOSS', '?')
    n = int(dict(job.env).get('CF_N', '0'))
    ns = len(re.findall(r'^SNAPCF ', ft, re.M))
    pr = len(open(D + '/prises.txt', encoding='utf-8', errors='replace').read().splitlines()) if os.path.isfile(D + '/prises.txt') else None
    mes = 'en6=%s captures=%d/%d%s' % (m.group(1), ns, n, '' if pr is None else ' prises=%d' % pr)
    return ('OK', mes, '') if ns == n else ('KO', mes, 'captures de la scène incomplètes')


def verdict_base(job, D):
    if job.verdict == 'refus_decors':
        return 'REFUS', '', "décors : jumelle TIRAGE_CPU=0 exigée (--jumelle / --jumelle-ref) ; le banc des décors impose le décor et ne vaut que sans tirage de la version du CPU"
    if job.partie == 'japonais':
        return 'NON DISPONIBLE', '', JAPONAIS
    if job.verdict == 'sans_max':         # (banc_unique3)
        return 'NON DISPONIBLE', '', 'vs_eagle : pilote sans MAX (Eagle $26 absent)'
    cf = code_fini(D)
    if cf not in (None, 0, 124):     # (banc_unique2) crash (139, 134...), refused fingerprint (86)...: finished, KO
        return 'KO', 'code %d' % cf, 'émulateur sorti en erreur (code %d : plantage, empreinte refusée…)' % cf
    sn = sorted(glob.glob(D + '/snap/*/*.png'))
    t0 = os.path.getmtime(D + '/empreinte.txt') if os.path.isfile(D + '/empreinte.txt') else 0
    vieux = [f for f in sn if os.path.getmtime(f) < t0 - 1]
    if os.path.isfile(D + '/sf.txt') and len(sn) != len([l for l in open(D + '/sf.txt') if l.strip()]):
        vieux = vieux or sn          # fins : une capture par ligne de sf.txt (snaps_fin.lua)
    if vieux or (sn and [os.path.basename(f) for f in sn] != ['%04d.png' % i for i in range(len(sn))]):
        return 'KO', 'captures', 'captures d un AUTRE émulateur dans le dossier (%d antérieures au lancement, %d en tout) : partie à rejouer' % (len(vieux), len(sn))
    j = D + '/journal.txt'
    t = open(j, errors='replace').read() if os.path.isfile(j) else ''
    if not t.strip():
        return 'VIDE', '', 'journal vide ou absent (Lua introuvable ? délai ?) : %s' % (open(D + '/fini.txt').read().strip() if fini(D) else 'pas fini')
    if job.verdict == 'final':
        return verdict_final(job, D, t)
    if job.verdict in ('max_fin', 'max_croise'):
        r = resume_tournee(j)
        if r['exc']:
            return 'KO', 'exception', r['exc']
        if job.verdict == 'max_fin':
            return ('OK' if r['fin'] == 'finie' else 'KO'), 'manches=%d fin=%s sortie=%s' % (r['manches'], r['fin'], r['sortie_fin']), ''
        if not r['FIN']:
            return 'KO', 'interrompu', 'journal interrompu (blocage ou délai)'
        return ('OK' if r['manches'] >= 2 else 'KO'), 'manches=%d' % r['manches'], ''
    exc = re.search(r'^EXC\S*\s+(.*)$', t, re.M)
    if exc:
        return 'KO', 'exception', exc.group(1)[:80]
    bl = re.search(r'^BLOQUE (\d+)', t, re.M)
    if bl and (job.recette or job.partie) != 'decors':
        return 'KO', 'bloqué', 'BLOQUE image %s' % bl.group(1)
    man = len(re.findall(r'^MANCHE', t, re.M))
    ss = etats(t)
    p = job.recette or job.partie        # (banc_unique3) porte / vs_eagle: verdict of their recipe
    if p in ('versus', 'training'):
        f = re.search(r'^FIN (\d+) selections (\d+) manches (\d+)', t, re.M)
        mt = open(D + '/menu.txt').read() if os.path.isfile(D + '/menu.txt') else ''
        m = re.search(r'curseur a l.arrivee (\d+) \(attendu (\d+)\)', mt)
        att = 0 if job.c.menu_ca else 1
        if not f:
            return 'KO', '', 'pas de FIN'
        if not m or int(m.group(1)) != att:
            return 'KO', '', 'menu : curseur à l arrivée %s, attendu %d' % (m.group(1) if m else '?', att)
        q = re.search(r'quitte image (\d+) : curseur (\d+)', mt)
        return 'OK', 'selections=%s manches=%s menu %s->%s' % (f.group(2), f.group(3), m.group(1), q.group(2) if q else '?'), ''
    if p == 'decors':
        b = open(D + '/bd.txt', errors='replace').read() if os.path.isfile(D + '/bd.txt') else ''
        n = len(re.findall(r'^I ', b, re.M))
        return ('OK' if n else 'KO'), 'releves=%d' % n, '' if n else 'aucun relevé (décor non atteint)'
    if p == 'fins':
        f = re.search(r'FIN_A (\d+) duree (\d+)', t)
        return ('OK', 'duree=%s' % f.group(2), '') if f else ('KO', 'non aboutie', 'fin non atteinte')
    menu = re.findall(r'^MENU (\d+) image (\d+) : curseur \$FF4201=(\d+)', t, re.M)
    att = 0 if job.c.menu_ca else 1
    if not menu or int(menu[0][2]) != att:
        return 'KO', '', 'menu : curseur à l arrivée %s, attendu %d' % (menu[0][2] if menu else '?', att)
    drap = re.search(r'^MENU 1 quitte image (\d+) : curseur \$FF4201=(\d+) drapeau \$FF7E00=(\w+)', t, re.M)
    if not drap or drap.group(3) != '01':
        return 'KO', '', 'sortie du menu sans le drapeau ARCADE ($FF7E00=01)'
    if p == 'arcade':
        return ('OK' if man else 'KO'), 'manches=%d menu %s sortie %s' % (man, menu[0][1], drap.group(1)), '' if man else 'aucune manche'
    if p == 'continue':
        i6 = next((k for k, a0, a4, a8 in ss if a0 == 2 and a4 == 6), None)
        if i6 is None:
            return 'KO', '', 'écran CONTINUE (2/6) non atteint'
        apres = [int(x) for x in re.findall(r'^MANCHE \d+ image (\d+)', t, re.M) if int(x) > i6]
        if not apres:
            return 'KO', '', 'CONTINUE à %d mais aucune manche après' % i6
        fa = re.search(r'FIN_A (\d+) duree (\d+)', t)
        return 'OK', 'continue=%d manches_apres=%d fin=%s' % (i6, len(apres), ('duree %s' % fa.group(2)) if fa else 'non'), ''
    if p == 'gameover':
        i8 = next((k for k, a0, a4, a8 in ss if a0 == 2 and a4 == 8), None)
        if i8 is None:
            return 'KO', '', 'GAME OVER (2/8) non atteint'
        ret = next((k for k, a0, a4, a8 in ss if k > i8 and a0 != 2), None)
        m2 = re.search(r'^MENU 2 image (\d+) : curseur \$FF4201=(\d+)', t, re.M)
        if ret is None:
            return 'KO', '', 'GAME OVER à %d sans retour au titre' % i8
        return 'OK', 'gameover=%d titre=%d menu2=%s' % (i8, ret, ('%s curseur %s' % m2.groups()) if m2 else 'non'), ''
    if p == 'j2':
        d = open(D + '/defi.txt').read() if os.path.isfile(D + '/defi.txt') else ''
        m = re.search(r'^DEFI (\d+)', d, re.M)
        if not m:
            return 'KO', '', 'défi non déclenché (état visé non atteint)'
        i = int(m.group(1))
        sel = next((k for k, a0, a4, a8 in ss if k > i and a0 == 2 and a4 == 2), None)
        if sel is None:
            return 'KO', 'defi=%d' % i, 'J2 n entre pas (pas de retour à la sélection après le défi)'
        apres = [x for x in re.findall(r'^MANCHE \d+ image (\d+) J1 (\w+)/\w+/\w+ J2 (\w+)', t, re.M) if int(x[0]) > sel]
        return ('OK' if apres else 'KO'), 'defi=%d selection=%d manches_apres=%d J2=%s' % (i, sel, len(apres), apres[0][2] if apres else '?'), \
            '' if apres else 'sélection de J2 sans combat'
    return 'KO', '', 'partie inconnue'


# ------------------------------------------------------------------ comparaison
IGNORE = {'contexte.txt', 'mame.log', 'empreinte.txt', 'fini.txt', 'diag.txt', 'tuee.txt', 'prises.txt', DJ_FICHIER}   # PC taps: not compared
# (banc_unique3) witnesses, special comparisons (listes, pile) and imposition logs: not compared as files
IGNORE |= {'commande.txt', 'redirige.txt', 'tronquee.txt', 'refusee.txt', 'listes.txt', 'pile.txt', 'couleur.txt'}
OBS_FICHIERS = {'selection.txt'}       # compared only when both sides have it (old traces have not)


def fichiers_trace(D):
    R = {}
    for f in sorted(os.listdir(D)) if os.path.isdir(D) else []:
        if f not in IGNORE and f not in SONDE_FICHIERS and not (f.startswith('sonde_') and f.endswith('.txt')) and os.path.isfile(os.path.join(D, f)):
            R[f] = os.path.join(D, f)
    return R


def captures(D):
    S = os.path.join(D, 'snap')
    R = {}
    for f in glob.glob(S + '/**/*.png', recursive=True):
        R[os.path.relpath(f, S)] = md5f(f)
    return R


def compare(DR, DC):
    """-> liste de différences [(quoi, valeurs)] ; [] = identique"""
    diffs = []
    FR, FC = fichiers_trace(DR), fichiers_trace(DC)
    for f in sorted(set(FR) | set(FC)):
        if f in OBS_FICHIERS and (f not in FR or f not in FC):
            continue
        if f not in FR or f not in FC:
            diffs.append((f, ['absent ' + ('réf' if f not in FR else 'cand')]))
            continue
        a, b = open(FR[f], 'rb').read(), open(FC[f], 'rb').read()
        if f.endswith('.totaux'):      # totaux des sentinelles : ordre d'un parcours de table Lua, comparés triés
            a, b = b'\n'.join(sorted(a.split(b'\n'))), b'\n'.join(sorted(b.split(b'\n')))
        if a == b:
            continue
        if f.startswith('sent'):
            la, lb = set(a.decode(errors='replace').splitlines()), set(b.decode(errors='replace').splitlines())
            def img(l):      # « E 337 … » / « X 374 … » : 2e champ = image (comme cmp_fins.sh de ro9a44)
                t = l.split()
                return (t[1] if len(t) > 1 and t[0].isalpha() else t[0]) if t else ''
            im = sorted({img(l) for l in la ^ lb} - {''}, key=lambda x: (len(x), x))
            diffs.append((f, im or ['ordre']))
        else:
            A, B = a.decode(errors='replace').splitlines(), b.decode(errors='replace').splitlines()
            q = qualifie_bd(B, A) if f == 'bd.txt' else None
            if q:
                diffs.append((f, [q]))
                continue
            n = next((i for i in range(min(len(A), len(B))) if A[i] != B[i]), min(len(A), len(B)))
            diffs.append((f, ['1re ligne différente %d : %s' % (n + 1, (B[n] if n < len(B) else '(fin)')[:70])]))
    CR, CC = captures(DR), captures(DC)
    dc = sorted([k for k in set(CR) | set(CC) if CR.get(k) != CC.get(k)], key=lambda x: (len(x), x))
    if dc:
        diffs.append(('captures', [os.path.basename(x).replace('.png', '') for x in dc]))
    if OPTS.get('listes'):          # (banc_unique3)
        dl = compare_listes(DR, DC)
        if dl:
            diffs.append(('listes', dl))
    dp = compare_pile(DR, DC)
    if dp:
        diffs.append(('pile', dp))
    return diffs, len(CC), len(CC) - len([k for k in dc if k in CC])


def qualifie_bd(C, R):
    """(prepub_decors, 24/11, F3 de la relecture E3 ; règle de decors_e2/e3/outils/qualifie_bd.py) bd.txt de la partie
    « decors » (vidage des objets du décor : lignes « O fente hexa ») candidat C contre référence R : si les lignes ne
    diffèrent QUE par le pointeur de pas $1C (long PS2, mot bas puis mot haut, octets $1C-$1F de la fente) et de la MÊME
    valeur partout -> « seul $1C, écart constant +XXXXXX (n lignes) » (à couvrir par un attendu qui nomme l'écart) ;
    sinon None (détail ordinaire)"""
    if len(C) != len(R):
        return None
    def lg(h, o):
        w = h[2 * o:2 * o + 8]
        return int(w[4:8] + w[0:4], 16)
    ecarts, n = set(), 0
    for x, y in zip(C, R):
        if x == y:
            continue
        px, py = x.split(), y.split()
        if px[:2] != py[:2] or px[0] != 'O' or len(px) != len(py):
            return None
        hx, hy = px[-1], py[-1]
        if len(hx) != len(hy) or len(hx) < 0x40 or hx[:0x38] != hy[:0x38] or hx[0x40:] != hy[0x40:]:
            return None
        ecarts.add(lg(hx, 0x1C) - lg(hy, 0x1C))
        n += 1
    if len(ecarts) != 1:
        return None
    e = ecarts.pop()
    return 'seul $1C, écart constant %s%X (%d lignes)' % ('+' if e >= 0 else '-', abs(e), n)


def lit_listes(D):
    """listes.txt (banc_sprites.lua BANC_LISTE_LOG): {frame: (fingerprint, tiles)}"""
    R = {}
    with open(os.path.join(D, 'listes.txt'), encoding='utf-8', errors='replace') as f:
        for l in f:
            t = l.split()
            if len(t) == 3 and t[0].isdigit():
                R[int(t[0])] = (t[1], t[2])
    return R


def compare_listes(DR, DC):
    """(banc_unique3) converted object lists frame by frame -> differing frames (strings), ['absent réf|cand'] or []"""
    a, b = os.path.isfile(os.path.join(DR, 'listes.txt')), os.path.isfile(os.path.join(DC, 'listes.txt'))
    if not (a and b):
        return [] if not (a or b) else ['absent ' + ('réf' if not a else 'cand')]
    A, B = lit_listes(DR), lit_listes(DC)
    return [str(k) for k in sorted(set(A) | set(B)) if A.get(k) != B.get(k)]


def plages(vals):
    """frames -> 'a-b' ranges"""
    n = sorted(int(x) for x in vals if x.isdigit())
    R = []
    for x in n:
        if R and x == R[-1][1] + 1:
            R[-1][1] = x
        else:
            R.append([x, x])
    return ['%d-%d' % (a, b) if a != b else '%d' % a for a, b in R]


def detail_listes(DR, DC, vals):
    """text of a listes difference: first frame (tiles cand / ref), the 3 next ones, count, ranges"""
    if not vals or not vals[0].isdigit():
        return ' '.join(vals)
    A, B = lit_listes(DR), lit_listes(DC)
    k = int(vals[0])
    pl = plages(vals)
    return '1re image %d (cand %s tuiles, réf %s), puis %s ; %d images ; plages %s%s' % (
        k, (B.get(k) or ('-', '-'))[1], (A.get(k) or ('-', '-'))[1], ' '.join(vals[1:4]) or '—', len(vals), ' '.join(pl[:8]),
        ' …(%d)' % len(pl) if len(pl) > 8 else '')


def lit_pile(D):
    p = os.path.join(D, 'pile.txt')
    R = {}
    if os.path.isfile(p):
        for l in open(p, encoding='utf-8', errors='replace'):
            m = re.match(r'tache\s+(\d+) .* marge (-?\d+)', l)
            if m:
                R[int(m.group(1))] = int(m.group(2))
    return R


def compare_pile(DR, DC):
    """(banc_unique3) --pile: tasks whose stack margin is LOWER in the candidate than in the reference"""
    A, B = lit_pile(DR), lit_pile(DC)
    return ['tache%d:%d->%d' % (n, A[n], B[n]) for n in sorted(set(A) & set(B)) if B[n] < A[n]]


def lit_attendus(f):
    A = []
    if f:
        for l in open(f, encoding='utf-8'):
            if l.strip() and not l.startswith('#'):
                x = l.rstrip('\n').split('\t')
                A.append((x[0], x[1], x[2], set(x[3].split()) if len(x) > 3 else {'*'}))
    return A


def couvert(A, partie, cle, quoi, vals):
    for p, c, q, v in A:
        if fnmatch.fnmatch(partie, p) and fnmatch.fnmatch(cle, c) and fnmatch.fnmatch(quoi, q):
            if '*' in v or set(vals) <= v:
                return True
            if quoi == 'listes':      # (banc_unique3) frame ranges "a-b"
                R = [tuple(int(y) for y in x.split('-', 1)) for x in v if re.match(r'^\d+-\d+$', x)] + \
                    [(int(x), int(x)) for x in v if x.isdigit()]
                if R and all(x.isdigit() and any(a_ <= int(x) <= b_ for a_, b_ in R) for x in vals):
                    return True
            if any(x.startswith('~') and re.search(x[1:].replace('_', ' '), ' '.join(vals)) for x in v):
                return True          # « ~motif » : expression rationnelle sur le détail (« _ » = espace), ex. 1re ligne différente dans la fin
    return False


def cherche_ref(j):
    """(banc_unique2) REFERENCE trace in the cache, by FINGERPRINT (cache/<fingerprint>, then the old names
    cache/<name>_<fingerprint>): first complete trace with an equal (canonical) context -> (dir, True); else (dir of
    the new name, False): the part will be played there"""
    for d in j.c.caches:
        for cle in (j.cle, j.cle + '.L'):       # (banc_unique3) <cle>.L: same trace with listes.txt, played next to an old one
            D = os.path.join(d, j.partie, cle)
            if fini(D) and canon(ctx_de(D)) == canon(contexte(j, D)) and (not OPTS.get('listes') or a_listes(D)):
                return D, True
    D0 = os.path.join(j.c.cache_neuf, j.partie, j.cle)
    if OPTS.get('listes') and fini(D0) and canon(ctx_de(D0)) == canon(contexte(j, D0)):
        return D0 + '.L', False             # valid trace without listes.txt: never overwritten (other benches may read it)
    return D0, False


def a_listes(D):
    return os.path.isfile(os.path.join(D, 'listes.txt')) and os.path.getsize(os.path.join(D, 'listes.txt')) > 0


def planche_final(S, j, Dc, Dr):
    """(banc_unique2) contact sheet of the final battle: candidate row / reference row, one snapshot in 5 (aligned
    on EN6), red frame when the two snapshots differ -> S/final_<key>.png (None without PIL)"""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    def caps(D):
        return sorted(glob.glob(D + '/snap/*/*.png'))
    C, R_ = caps(Dc), caps(Dr)
    n = min(len(C), len(R_))
    if not n:
        return None
    pas = int(dict(j.env).get('CF_PAS', '4'))
    ks = list(range(0, n, 5))
    w0, h0 = Image.open(C[0]).size
    w, h, lab = w0 // 2, h0 // 2, 14
    P = Image.new('RGB', (len(ks) * w, 2 * (h + lab)), (0, 0, 0))
    for r, (titre, L) in enumerate((('candidat', C), ('reference', R_))):
        y = r * (h + lab)
        ImageDraw.Draw(P).text((4, y + 2), '%s %s : EN6 + k x %d' % (titre, j.cle, pas), fill=(255, 255, 255))
        for i, k in enumerate(ks):
            im = Image.open(L[k]).convert('RGB').resize((w, h))
            d = ImageDraw.Draw(im)
            d.text((2, 2), '+%d' % (k * pas), fill=(255, 255, 0))
            if md5f(C[k]) != md5f(R_[k]):
                d.rectangle([0, 0, w - 1, h - 1], outline=(255, 0, 0), width=2)
            P.paste(im, (i * w, y + lab))
    out = os.path.join(S, 'final_%s.png' % j.cle)
    P.save(out)
    return out


# ------------------------------------------------------------------ principal
def principal():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('construction')
    ap.add_argument('--contre')
    ap.add_argument('--jeu')
    ap.add_argument('--parties')
    ap.add_argument('--cles')
    ap.add_argument('--echantillon', action='store_true')
    ap.add_argument('--jumelle')
    ap.add_argument('--jumelle-ref')
    ap.add_argument('--attendus')
    ap.add_argument('--upper', nargs='?', const=W + '/oracle_upper/traces')
    ap.add_argument('--nom')
    ap.add_argument('--places', type=int, default=int(os.environ.get('BANC_REF_PLACES', '4')))
    ap.add_argument('--heure-max', default='2100')
    ap.add_argument('--rejoue', action='store_true', help='rejoue toutes les parties du candidat')
    ap.add_argument('--rejoue-ref', action='store_true', help='rejoue toutes les parties de la référence')
    ap.add_argument('--rejoue-parties', help='(banc_unique3) rejoue ces parties du candidat seulement : PARTIE[/CLE],... (fnmatch)')
    ap.add_argument('--rejoue-ref-parties', help='(banc_unique3) idem pour la référence')
    ap.add_argument('--sec', action='store_true')
    ap.add_argument('--diag-sauve', type=int)
    ap.add_argument('--diag-charge')
    ap.add_argument('--boss', default=OPTS['boss'], help='final : id hexa du boss (défaut 0a = Bison)')
    ap.add_argument('--final-pas', type=int, default=OPTS['final_pas'], help='final : une capture toutes les N images depuis EN6')
    ap.add_argument('--final-n', type=int, default=OPTS['final_n'], help='final : nombre de captures depuis EN6')
    ap.add_argument('--prises', default='', help='final : prises de PC « pc,pc » (hexa, espace opcodes) -> prises.txt')
    ap.add_argument('--defi-perso', help='(prepub_decors) partie j2 : le challenger choisit PP.V par ses entrées (ex. 0a.Z2)')
    ap.add_argument('--defi-perd', choices=['continue', 'gameover'], help='(prepub_decors, avec --defi-perso) J1 perd le défi : CONTINUE accepté ou GAME OVER')
    ap.add_argument('--liste-vs', help='(prepub_decors) parties versus / training : paires LISTE lues dans ce fichier (clé suffixée)')
    ap.add_argument('--sans-journal-decor', action='store_true', help='(prepub_decors) sans la ligne « décor joué par match » (lua/decor_journal.lua)')
    ap.add_argument('--decor', help='greffe : décor imposé XX (hexa, mot $100(A5)) à chaque écriture de $FF7E10')
    # (banc_unique3)
    ap.add_argument('--listes', action='store_true', help='compare la liste d objets convertie image par image (listes.txt)')
    ap.add_argument('--sonde', action='append', default=[], help='Lua ajoutée aux parties (SONDE_SUITE / SONDE_OUT) ; répétable')
    ap.add_argument('--sonde-env', action='append', default=[], help='K=V,... pour la --sonde de même rang (@SUITE@, @T@)')
    ap.add_argument('--pile', action='store_true', help='plus basse pile des 16 tâches (pile.txt), marge en baisse signalée')
    ap.add_argument('--porte', action='store_true', help='porte rapide (= --parties porte)')
    ap.add_argument('--perso', help='perso imposé PP.V (Arcade, continue, gameover, j2)')
    ap.add_argument('--bouton', help='bouton de validation LP|MP|HP|LK|MK|HK|1-6, liste = un par sélection')
    ap.add_argument('--couleur', help='couleur imposée $129 (hexa, en RAM : lua/couleur_impose.lua)')
    ap.add_argument('--joueur', choices=['1', '2'], help='2 : Arcade lancée et jouée côté 2P')
    ap.add_argument('--horloge', type=int, help='(cœur 0038) horloge du 68000 imposée, en %% du cœur (25-400), à toutes les parties de la greffe')
    ap.add_argument('--cache-seul', action='store_true', help='joue la construction comme RÉFÉRENCE (cache) seulement, une passe')
    ap.add_argument('--oracle-scenario', default='vs_00Z3_01Z,vs_00Z3_01Z3', help='(oracle_ps2) scénario(s) de oracle_ps2/scenarios.tsv')
    ap.add_argument('--rejoue-ps2', action='store_true', help='(oracle_ps2) refait les captures PCSX2 du scénario')
    a = ap.parse_args()
    a.rejoue = '*' if a.rejoue else a.rejoue_parties          # (banc_unique3) flags kept as before (no swallowed argument)
    a.rejoue_ref = '*' if a.rejoue_ref else a.rejoue_ref_parties
    if a.porte:
        a.parties = ','.join([x for x in (a.parties or '').split(',') if x] + ['porte'])
    if a.perso and not re.match(r'^[0-9a-fA-F]{2}\.(Z3|Z2|Z|A)(\.\w+)*$', a.perso):
        sys.exit('banc_ref : --perso PP.V (ex. 0b.Z2)')
    if a.bouton:
        b = [BOUTONS.get(x.upper(), x) for x in a.bouton.split(',')]
        if not all(x in '123456' and len(x) == 1 for x in b):
            sys.exit('banc_ref : --bouton LP|MP|HP|LK|MK|HK|1-6[,...]')
        a.bouton = ','.join(b)
    if a.couleur and not re.match(r'^[0-9a-fA-F]{1,2}$', a.couleur):
        sys.exit('banc_ref : --couleur XX (hexa)')
    if len(a.sonde_env) > len(a.sonde):
        sys.exit('banc_ref : --sonde-env sans --sonde')
    sondes = []
    for i, l in enumerate(a.sonde):
        l = os.path.abspath(l)
        if not os.path.isfile(l):
            sys.exit('banc_ref : sonde introuvable : %s' % l)
        ex = a.sonde_env[i] if i < len(a.sonde_env) else ''
        sondes.append((l, [tuple(kv.split('=', 1)) for kv in ex.split(',') if '=' in kv]))
    OPTS.update(perso=a.perso, bouton=a.bouton, joueur=a.joueur if a.joueur == '2' else None, couleur=a.couleur and a.couleur.lower(),
                sondes=sondes, pile=a.pile, listes=a.listes)
    OPTS.update(final_pas=a.final_pas, final_n=a.final_n, boss=a.boss.lower(), prises=a.prises.lower())
    OPTS['journal_decor'] = not a.sans_journal_decor
    OPTS['defi_perso'], OPTS['defi_perd'] = a.defi_perso, a.defi_perd
    OPTS['liste_vs'] = a.liste_vs
    if a.horloge is not None:                          # (core patch 0038)
        if not 25 <= a.horloge <= 400:
            sys.exit('banc_ref : --horloge 25-400 (%% du cœur)')
        OPTS['horloge'] = a.horloge
    if a.decor:
        if not re.match(r'^[0-9a-fA-F]{1,4}$', a.decor):
            sys.exit('banc_ref : --decor XX (hexa)')
        OPTS['decor'] = a.decor.upper()
    import signal
    signal.signal(signal.SIGTERM, arrete)
    signal.signal(signal.SIGINT, arrete)
    c = Constr(resout(a.construction), a.jeu)
    jeu = c.jeu
    if a.decor and FAMILLE[jeu] != 'greffe':
        sys.exit('banc_ref : --decor : greffe seulement')
    parties = [p for p in (a.parties.split(',') if a.parties else DEFAUT[jeu])]
    if not parties:
        sys.exit('banc_ref : aucune partie par défaut pour %s : --parties %s' % (jeu, ','.join(PARTIES[jeu])))
    for p in parties:
        if p not in PARTIES[jeu]:
            sys.exit('banc_ref : partie %s inconnue pour %s (%s)' % (p, jeu, ','.join(PARTIES[jeu])))
    cles = set(a.cles.split(',')) if a.cles else None
    diag = a.diag_sauve is not None or a.diag_charge
    # (banc_unique2) reference and twins keep THEIR game (greffe / greffe_max: one family); forced to the candidate's
    # game, their "recette" line changed and their cache was replayed (and replayed again by the next bench)
    def autre(n):
        x = Constr(resout(n))
        if FAMILLE[x.jeu] != FAMILLE[jeu]:
            sys.exit('banc_ref : %s (%s) et %s (%s) ne sont pas de la même famille de jeu' % (x.nom, x.jeu, c.nom, jeu))
        return x
    if a.cache_seul and (a.contre or diag):
        sys.exit('banc_ref : --cache-seul joue la construction elle-même (sans --contre ni diagnostic)')
    r = autre(a.contre) if a.contre and not diag else (c if a.cache_seul else None)
    jc = autre(a.jumelle) if a.jumelle else None
    jr = autre(a.jumelle_ref) if a.jumelle_ref else (jc if r and r.C == c.C else None)
    nom = a.nom or '%s_contre_%s_%s' % (c.nom, ('cache' if a.cache_seul else r.nom) if r else 'diag', time.strftime('%m%d_%H%M'))
    S = os.path.join(RUNS, nom)
    JC = plan(c, parties, cles, a.echantillon, jc)
    JR = plan(r, parties, cles, a.echantillon, jr) if r else []
    if diag:
        etd = os.path.join(ETATS, c.id)
        os.makedirs(etd, exist_ok=True)
        if len(JC) != 1:
            sys.exit('banc_ref : diagnostic = UNE partie (--parties P --cles K) ; ici %d' % len(JC))
        j = JC[0]
        if a.diag_sauve is not None:
            nm = '%s_%s_%s_i%d' % (c.id, j.partie, j.cle, a.diag_sauve)
            j.diag = {'nom': nm, 'sauve': a.diag_sauve, 'chemin': etd}
        else:
            nm = a.diag_charge
            e = os.path.join(etd, nm + '.empreinte')
            if not os.path.isfile(e) or open(e).read().split()[0] != c.id:
                sys.exit('banc_ref : REFUS : état %s absent ou d une autre construction (empreinte %s attendue)' % (nm, c.id))
            j.diag = {'nom': nm, 'charge': 1, 'chemin': etd}
    print('banc_ref : %s (%s, %s, menu ARCADE %s) contre %s ; %d + %d parties ; sortie %s' % (
        c.nom, jeu, c.id, 'oui' if c.menu_ca else 'non', (r.nom + ' (' + r.id + ', menu ARCADE ' + ('oui' if r.menu_ca else 'non') + ')') if r else '—',
        len(JC), len(JR), S))
    if a.sec:
        for j in (JC + JR)[:6]:
            print('  %s %s %s lua=%s tmax=%s\n    %s' % (j.c.nom, j.partie, j.cle, j.lua, j.tmax, ' '.join('%s=%s' % kv for kv in j.env if kv[0] != 'LISTE')[:600]))
        if JR:      # (banc_unique2) references found in the cache (by fingerprint), nothing is launched
            trouve = [cherche_ref(j) for j in JR if j.lua is not None]
            print('  références en cache : %d / %d (dossiers : %s)' % (sum(1 for x in trouve if x[1]), len(trouve), ', '.join(
                sorted({os.path.relpath(os.path.dirname(os.path.dirname(x[0])), ATELIER) for x in trouve if x[1]})) or '—'))
        return 0
    if DISPLAY in (':0', ':0.0'):
        sys.exit('banc_ref : DISPLAY :0 interdit')
    if not os.path.exists('/tmp/.X11-unix/X' + DISPLAY.lstrip(':')):   # Xvfb de l'atelier, lancé ici (PID dans xvfb.pid)
        x = subprocess.Popen(['Xvfb', DISPLAY, '-screen', '0', '1024x768x24', '-nolisten', 'tcp'], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
        open(os.path.join(ATELIER, 'xvfb.pid'), 'w').write('%d\n' % x.pid)
        time.sleep(2)
    os.makedirs(S, exist_ok=True)
    with open(S + '/banc.pid', 'w', encoding='utf-8') as f:     # (banc_unique2) PID of the PYTHON: stop = kill $(cat banc.pid)
        f.write('%d\n' % os.getpid())
    jl = open(S + '/journal.txt', 'a', encoding='utf-8')
    vr = threading.Lock()

    def log(s):
        with vr:
            jl.write('%s %s\n' % (time.strftime('%H:%M:%S'), s))
            jl.flush()
    log('début : %s contre %s, %d + %d parties, %d places ; pid %d (arrêt : kill $(cat %s/banc.pid))' % (
        c.nom, r.nom if r else '—', len(JC), len(JR), a.places, os.getpid(), S))
    hm = int(a.heure_max)
    res = {}
    rejouees = []

    def dossier(j, cote):
        if j.lua is None:
            return None
        if cote == 'ref':
            return cherche_ref(j)[0]
        return os.path.join(S, 'diag' if j.diag else 'cand', j.partie, j.cle)

    def un(arg):
        j, cote = arg
        D = dossier(j, cote)
        if D is None:
            res[(cote, j.partie, cp(j))] = (D, 'pas de partie')
            return
        ctx = contexte(j, D)
        ok_cache = fini(D) and canon(ctx_de(D)) == canon(ctx) and (not a.listes or a_listes(D))
        if ok_cache and not ((cote == 'ref' and vise(a.rejoue_ref, j)) or (cote == 'cand' and vise(a.rejoue, j))):
            res[(cote, j.partie, cp(j))] = (D, 'cache' if cote == 'ref' else 'reprise')
            return
        if PLEIN.is_set():           # (banc_unique3) disk guard: no new part
            res[(cote, j.partie, cp(j))] = (D, 'NON FAIT (disque)')
            return
        libre = shutil.disk_usage('/').free
        if libre < PLACE_MIN:
            if not PLEIN.is_set():
                log('ARRÊT : %.1f Go libres sur / (< %.0f) : plus aucune partie lancée' % (libre / 1024 ** 3, PLACE_MIN / 1024 ** 3))
            PLEIN.set()
            res[(cote, j.partie, cp(j))] = (D, 'NON FAIT (disque)')
            return
        if os.path.isfile(D + '/fini.txt') and not fini(D):     # (banc_unique2) truncated trace (killed emulator): refused
            log('trace INCOMPLÈTE refusée (%s) %s %s %s : %s%s' % ('rejouée' if int(time.strftime('%H%M')) < hm and not ARRET.is_set()
                                                                 else 'NON FAITE', cote, j.partie, j.cle, open(D + '/fini.txt', encoding='utf-8', errors='replace').read().strip(),
                                                                 (' ; ' + ' ; '.join(complet(D))) if fini_v2(D) else ''))
        if ARRET.is_set():
            res[(cote, j.partie, cp(j))] = (D, 'NON FAIT (arrêt)')
            return
        if int(time.strftime('%H%M')) >= hm:
            res[(cote, j.partie, cp(j))] = (D, 'NON FAIT (heure)')
            log('NON FAIT (heure) %s %s %s' % (cote, j.partie, j.cle))
            return
        if cote == 'ref' and ctx_de(D) is not None and canon(ctx_de(D)) != canon(ctx):
            d = sorted(set(canon(ctx_de(D))) ^ set(canon(ctx)))
            rejouees.append('%s %s : %s' % (j.partie, j.cle, ' | '.join(d[:4])))
        elif cote == 'ref' and os.path.isfile(D + '/fini.txt') and not fini(D):
            rejouees.append('%s %s : trace du cache INCOMPLÈTE (%s)' % (j.partie, j.cle, open(D + '/fini.txt', encoding='utf-8', errors='replace').read().strip()))
        rc = lance(j, D)
        for essai in (1, 2):         # (banc_unique3) incomplete trace (code 0): replayed once at once if there is room
            tr = os.path.isfile(D + '/tronquee.txt')
            log('%s %s %s %s code %d%s' % (cote, j.c.nom, j.partie, j.cle, rc,
                                           ' : ÉMULATEUR TUÉ, partie NON FINIE (rejouée à la reprise)' if tuee(rc) and not ARRET.is_set() else
                                           ' : LANCEMENT REFUSÉ (disque bas), plus aucune partie lancée' if rc == CODE_DISQUE else
                                           ' : TRACE TRONQUÉE (%s)' % open(D + '/tronquee.txt', encoding='utf-8').read().strip() if tr else ''))
            if not tr or essai == 2 or ARRET.is_set() or shutil.disk_usage('/').free < PLACE_MIN or int(time.strftime('%H%M')) >= hm:
                break
            rc = lance(j, D)
        if rc == CODE_DISQUE:
            PLEIN.set()
            res[(cote, j.partie, cp(j))] = (D, 'NON FAIT (lancement refusé : disque bas, code 76)')
            return
        if os.path.isfile(D + '/tronquee.txt'):
            res[(cote, j.partie, cp(j))] = (D, 'NON FAIT (trace tronquée)')
            return
        if tuee(rc) and not ARRET.is_set():
            res[(cote, j.partie, cp(j))] = (D, 'NON FAIT (émulateur tué, code %d)' % rc)
            return
        if cote == 'cand' and not j.diag and fini(D) and not cherche_ref(j)[1]:
            dc = os.path.join(j.c.cache_neuf, j.partie, j.cle)
            if not os.path.lexists(dc):     # jamais écraser une entrée du cache (une référence peut y tourner)
                os.makedirs(os.path.dirname(dc), exist_ok=True)
                subprocess.run(['cp', '-al', D, dc])
                # le contexte normalise les chemins (TRACE) : il reste valable à cet endroit
        if j.diag and 'sauve' in j.diag:
            with open(os.path.join(j.diag['chemin'], j.diag['nom'] + '.empreinte'), 'w', encoding='utf-8') as f:
                f.write('%s %s %s image %s (DIAGNOSTIC, jamais une preuve)\n' % (c.id, j.partie, j.cle, j.diag['sauve']))
        res[(cote, j.partie, cp(j))] = (D, 'joué')
    # référence d'abord pour chaque clé, en alternance (les paires finissent ensemble)
    R = {(j.partie, cp(j)): j for j in JR}
    ordre = []
    for j in JC:
        if (j.partie, cp(j)) in R:
            ordre.append((R[(j.partie, cp(j))], 'ref'))
        if not a.cache_seul:       # (banc_unique3) --cache-seul: the build is played once, as reference
            ordre.append((j, 'cand'))
    ordre.sort(key=lambda x: -x[0].tmax)
    with ThreadPoolExecutor(a.places) as tp:
        list(tp.map(un, ordre))
    # ------------------------------------------------------------------ résultats
    A = lit_attendus(a.attendus)
    lignes = []
    par = {}
    DIRS = {}
    for j in JC:
        Dc = res.get(('cand', j.partie, cp(j)), (None, ''))[0]
        if a.cache_seul:          # (banc_unique3) the reference trace is the one judged
            Dc, st = res.get(('ref', j.partie, cp(j)), (None, ''))
            vc = verdict(j, Dc) if (Dc is None or fini(Dc)) else ('NON FAIT', '', st)
            cl = 'NON FAIT' if vc[0] == 'NON FAIT' else {'joué': 'RÉFÉRENCE REJOUÉE', 'cache': 'RÉFÉRENCE DÉJÀ EN CACHE'}.get(st, st)
            lignes.append((j.partie, j.cle, vc, ('—', '', ''), cl, [], '', False))
            par.setdefault(j.partie, []).append(lignes[-1])
            continue
        vc = ('DIAG', 'non évalué', 'état chargé : les repères d images du Lua repartent du chargement') if j.diag else \
            verdict(j, Dc) if (Dc is None or fini(Dc)) else ('NON FAIT', '', res.get(('cand', j.partie, cp(j)), ('', ''))[1])
        jr_ = R.get((j.partie, cp(j)))
        DIRS[(j.partie, j.cle)] = (res.get(('ref', j.partie, cp(j)), (None,))[0], Dc)
        if jr_ is None or Dc is None:
            vr_, cl, det, ncap = ('—', '', ''), 'sans référence' if r else ('diagnostic (état chargé)' if j.diag else 'seul'), [], ''
        else:
            Dr = res.get(('ref', j.partie, cp(j)), (None, ''))[0]
            vr_ = verdict(jr_, Dr) if fini(Dr) else ('NON FAIT', '', '')
            if not (fini(Dr) and fini(Dc)):
                cl, det, ncap = 'NON FAIT', [], ''
            elif cle_banc(ctx_de(Dr)) != cle_banc(ctx_de(Dc)):
                d = sorted(set(cle_banc(ctx_de(Dr))) ^ set(cle_banc(ctx_de(Dc))))
                cl, det, ncap = 'NON COMPARABLE', [('contexte', d[:4])], ''
            else:
                det, n, k = compare(Dr, Dc)
                ncap = '%d/%d' % (k, n)
                if not det:
                    cl = 'IDENTIQUE'
                elif all(couvert(A, j.partie, j.cle, q, v) for q, v in det):
                    cl = 'ATTENDU'
                else:
                    cl = 'À QUALIFIER'
        if j.diag:
            cl = 'diagnostic (état chargé)' if 'charge' in j.diag else 'diagnostic (état sauvegardé)'
        reg = vc[0] in ('KO', 'VIDE') and vr_[0] == 'OK'
        lignes.append((j.partie, j.cle, vc, vr_, cl, det, ncap, reg))
        par.setdefault(j.partie, []).append(lignes[-1])
    with open(S + '/resultats.tsv', 'w', encoding='utf-8') as f:
        f.write('partie\tcle\tverdict_cand\tmesure_cand\tdetail_cand\tverdict_ref\tmesure_ref\tcomparaison\tcaptures_identiques\tdifferences\n')
        for p, k, vc, vr_, cl, det, ncap, reg in lignes:
            f.write('\t'.join([p, k, vc[0], vc[1], vc[2], vr_[0], vr_[1], cl, ncap, ' ; '.join('%s: %s' % (q, ' '.join(v)) for q, v in det)]) + '\n')
    nreg = sum(1 for x in lignes if x[7])
    nko = sum(1 for x in lignes if x[2][0] in ('KO', 'VIDE'))
    nq = sum(1 for x in lignes if x[4] in ('À QUALIFIER', 'NON COMPARABLE'))
    nat = sum(1 for x in lignes if x[4] == 'ATTENDU')
    nnf = sum(1 for x in lignes if x[4] == 'NON FAIT' or x[2][0] == 'NON FAIT')
    if diag:
        etat = 'DIAGNOSTIC (état chargé ou sauvegardé) — NE COMPTE PAS COMME PREUVE'
    elif nreg:
        etat = 'RÉGRESSION (%d partie(s) OK à la référence, KO au candidat)' % nreg
    elif nko:
        etat = 'KO (%d partie(s) en échec, aussi à la référence)' % nko
    elif nq:
        etat = 'DIFFÉRENCES À QUALIFIER (%d)' % nq
    elif nat:
        etat = 'DIFFÉRENCES ATTENDUES SEULEMENT (%d)' % nat
    else:
        etat = 'IDENTIQUE'
    if a.cache_seul:              # (banc_unique3)
        nj = sum(1 for x in lignes if x[4] == 'RÉFÉRENCE REJOUÉE')
        nc = sum(1 for x in lignes if x[4] == 'RÉFÉRENCE DÉJÀ EN CACHE')
        etat = ('KO (%d partie(s) en échec)' % nko) if nko else \
            ('RÉFÉRENCES INCOMPLÈTES (%d rejouées, %d déjà en cache)' if nnf else 'RÉFÉRENCES À JOUR (%d rejouées, %d déjà en cache)') % (nj, nc)
    if nnf and nnf == len(lignes) and not diag and not a.cache_seul:
        etat = 'ÉCHEC : RIEN DE COMPARÉ'      # (banc_unique3) every part NOT DONE (banc_jour.py reads « ÉCHEC »)
    if nnf and not diag:
        etat += ' ; %d NON FAIT(S)' % nnf
    if PLEIN.is_set():
        etat += ' ; ARRÊT : DISQUE (moins de %.0f Go libres, ou lancement refusé code 76)' % (PLACE_MIN / 1024 ** 3)
    with open(S + '/RESUME.md', 'w', encoding='utf-8') as f:
        f.write('# Banc unique : %s contre %s — %s\n\n' % (c.nom, '(cache seul)' if a.cache_seul else (r.nom if r else '—'), etat))
        oc = ['%s %s' % (k, OPTS[k]) for k in ('perso', 'bouton', 'joueur', 'couleur') if OPTS.get(k)] + \
             (['listes comparées'] if a.listes else []) + (['pile'] if a.pile else []) + \
             ['sonde %s (fichiers non comparés : %s)' % (os.path.basename(l), ', '.join(sorted(SONDE_FICHIERS)) or 'sonde_*.txt') for l, _ in OPTS['sondes']]
        if oc:
            f.write('Options (banc_unique3) : %s.\n\n' % ' ; '.join(oc))
        if jeu.startswith('greffe'):                   # (core patch 0038) game's 68000 clock of each side
            hc, hr = horloge_pct(c), (horloge_pct(r) if r else None)
            if OPTS.get('horloge') or hc or hr:
                f.write('Horloge du 68000 (cœur 0038) : %s.\n\n' % ('imposée à %d %% (--horloge) des deux côtés' % OPTS['horloge']
                        if OPTS.get('horloge') else 'construction %s, référence %s%s' % ('%d %%' % hc if hc else '100 %',
                        '%d %%' % hr if hr else '100 %', ' : DIFFÉRENTES, parties non comparables (--horloge P pour comparer)' if (hc or 100) != (hr or 100) and r else '')))
        f.write('%s ; jeu %s ; construction `%s` (empreinte %s, menu sur ARCADE : %s) ; référence `%s`%s ; places %d ; '
                'références figées des tuiles : %s ; attendus : %s.\n\n' % (
                    time.strftime('%F %H:%M'), jeu, c.C, c.emp, 'oui' if c.menu_ca else 'non', r.C if r else '—',
                    (' (empreinte %s, menu sur ARCADE : %s)' % (r.emp, 'oui' if r.menu_ca else 'non')) if r else '', a.places,
                    os.path.relpath(REFS, W), a.attendus or 'aucun'))
        if diag:
            f.write('**DIAGNOSTIC (état chargé / sauvegardé par le Lua)** : partie de mise au point, JAMAIS une preuve.\n\n')
        f.write('| partie | parties | cand OK | cand KO | identiques | attendues | à qualifier | non comparables | non faites | captures identiques |\n|---|---|---|---|---|---|---|---|---|---|\n')
        for p, L in par.items():
            nc = [x[6] for x in L if x[6]]
            tc = (sum(int(x.split('/')[0]) for x in nc), sum(int(x.split('/')[1]) for x in nc)) if nc else None
            f.write('| %s | %d | %d | %d | %d | %d | %d | %d | %d | %s |\n' % (
                p, len(L), sum(1 for x in L if x[2][0] == 'OK'), sum(1 for x in L if x[2][0] in ('KO', 'VIDE')),
                sum(1 for x in L if x[4] == 'IDENTIQUE'), sum(1 for x in L if x[4] == 'ATTENDU'),
                sum(1 for x in L if x[4] == 'À QUALIFIER'), sum(1 for x in L if x[4] == 'NON COMPARABLE'),
                sum(1 for x in L if x[4] == 'NON FAIT' or x[2][0] == 'NON FAIT'), ('%d/%d' % tc) if tc else '—'))
        f.write('\n## Parties (verdict du candidat ; comparaison)\n\n')
        for p, k, vc, vr_, cl, det, ncap, reg in lignes:
            if cl in ('IDENTIQUE', 'ATTENDU') and vc[0] == 'OK' and len(par[p]) > 6:
                continue     # grandes parties : seules les lignes à lire sont détaillées (tout est dans resultats.tsv)
            f.write('- %s %s : %s %s%s ; réf %s %s ; **%s**%s%s\n' % (
                p, k, vc[0], vc[1], (' (' + vc[2] + ')') if vc[2] else '', vr_[0], vr_[1], cl, (' ; captures identiques ' + ncap) if ncap else '',
                ''.join('\n  - %s : %s' % (q, detail_listes(DIRS[(p, k)][0], DIRS[(p, k)][1], v) if q == 'listes' else
                                          '%s%s' % (' '.join(v[:16])[:220], ' …(%d)' % len(v) if len(v) > 16 else '')) for q, v in det)))
        n_id = ['%s (%d identiques, %d attendues)' % (p, sum(1 for x in L if x[4] == 'IDENTIQUE'), sum(1 for x in L if x[4] == 'ATTENDU'))
                for p, L in par.items() if len(L) > 6]
        if n_id:
            f.write('- (grandes parties : lignes identiques ou attendues et OK non détaillées : %s)\n' % ', '.join(n_id))
        if rejouees:
            f.write('\n## Références REJOUÉES (leur contexte avait changé depuis le cache : à lire, c\'est une dérive du banc)\n\n' +
                    '\n'.join('- ' + x for x in rejouees[:20]) + '\n')
        if a.upper and 'fins' in par and not diag:
            f.write('\n## Fins contre Upper v161 (série %s)\n\n' % a.upper)
            f.write(compare_upper(S, JC, R, res, a.upper) + '\n')
        pl = []
        for j in JC:      # (banc_unique2) contact sheets of the final battle (candidate / reference)
            Dc = res.get(('cand', j.partie, cp(j)), (None,))[0]
            Dr = res.get(('ref', j.partie, cp(j)), (None,))[0]
            if j.verdict == 'final' and Dc and Dr and fini(Dc) and fini(Dr):
                x = planche_final(S, j, Dc, Dr)
                if x:
                    pl.append('`%s`' % os.path.basename(x))
        if pl:
            f.write('\nCombat final : planches candidat / référence (cadre rouge = capture différente) : %s.\n' % ', '.join(pl))
        if OPTS['journal_decor']:
            f.write(decors_joues(S, JC, res))
        caches = sorted({os.path.relpath(os.path.dirname(os.path.dirname(v[0])), ATELIER) for k, v in res.items()
                         if k[0] == 'ref' and v[0]})
        f.write('\nDétail : `resultats.tsv`, traces du candidat `cand/`, de la référence %s (cache), journal `journal.txt`.\n' %
                ', '.join('`%s`' % x for x in caches) if r else '\n')
    if 'oracle_ps2' in parties and not diag and not a.cache_seul:      # (oracle_ps2)
        oq = oracle_ps2(S, c, r, a, log)
        if oq:
            etat = (etat + ' ; ' if JC else '') + 'ORACLE PS2 : %d écran(s) À QUALIFIER (%s)' % (oq, a.oracle_bilan)
        else:
            etat = (etat + ' ; ' if JC else '') + 'ORACLE PS2 : rien à qualifier (%s)' % a.oracle_bilan
        t = open(S + '/RESUME.md', encoding='utf-8').read().split('\n', 1)
        open(S + '/RESUME.md', 'w', encoding='utf-8').write(re.sub(r' — .*$', ' — ' + etat, t[0]) + '\n' + t[1])
    log('fin : %s' % etat)
    print(open(S + '/RESUME.md', encoding='utf-8').read())
    if 'oracle_ps2' in parties and not JC:
        return 0 if etat.startswith('ORACLE PS2 : rien à qualifier') else 1
    return 0 if etat.startswith(('IDENTIQUE', 'DIFFÉRENCES ATTENDUES', 'DIAGNOSTIC', 'RÉFÉRENCES À JOUR')) and 'NON FAIT' not in etat and not PLEIN.is_set() else 1


RE_DJ = re.compile(r'^DECOR (\d+) pc=(\w+) demande100=(\w+) demande174=(\w+) joue=(\w+) drapeau=(\w+) famille=(\w+) vs=(\w+) j2=(\w+) ecrit=(\S*)(?: etat=(\w+))?')


def classe_decor(d100, d174, joue, drap, vs):
    """(prepub_decors) one match entry -> (class, requested stage, played stage) ; requested = $174 in the VERSUS
    (d4_vs writes it before the flag), $100 in the Arcade (vs_decor) ; flag $FE10 : 1 Upper, $80 imported, 0 Hyper"""
    dem = d174 if vs == 1 else d100
    if drap & 0x80:
        return 'importé', dem, joue
    if drap == 1:
        return 'Upper', dem, joue
    if dem >= 0x50:
        return 'repli SFA2' if dem < 0xA0 else 'repli SFA1', dem, joue
    return 'Hyper', dem, joue


def decors_joues(S, JC, res):
    """(prepub_decors, 24/11, relecture E3) « décor joué par match » : lit decors_joues.txt (lua/decor_journal.lua) des
    traces du candidat et de la référence ; decors_joues.tsv (une ligne par entrée de match) + paragraphe du RESUME"""
    L, par = [], {}
    for j in JC:
        for cote in ('cand', 'ref'):
            D = res.get((cote, j.partie, cp(j)), (None,))[0]
            fj = os.path.join(D, DJ_FICHIER) if D else None
            if not fj or not os.path.isfile(fj):
                continue
            for l in open(fj, encoding='utf-8', errors='replace'):
                m = RE_DJ.match(l)
                if not m:
                    continue
                g = m.groups()
                cl, dem, jo = classe_decor(int(g[2], 16), int(g[3], 16), int(g[4], 16), int(g[5], 16), int(g[7], 16))
                if g[10] is not None and int(g[10], 16) != 2:
                    cl = 'hors partie'
                L.append((j.partie, j.cle, cote, g[0], g[1], '%02X' % dem, '%02X' % jo, g[5], g[6], g[8], cl))
                k = par.setdefault((cote, j.partie), {})
                nom = cl + ((' $%02X' % dem) if cl in ('importé',) else '')
                k[nom] = k.get(nom, 0) + 1
    with open(os.path.join(S, 'decors_joues.tsv'), 'w', encoding='utf-8') as f:
        f.write('partie\tcle\tcote\timage\tpc\tdemande\tjoue\tdrapeau_fe10\tfamille_fe12\tj2\tclasse\n')
        for x in L:
            f.write('\t'.join(x) + '\n')
    if not par:
        return '\nDécors joués par match : aucun fichier %s (aucune entrée de match vue, ou traces anciennes en cache).\n' % DJ_FICHIER
    o = ['\n## Décors joués par match (lua/decor_journal.lua ; une ligne par entrée de match : `decors_joues.tsv`)\n']
    for (cote, p), k in sorted(par.items(), key=lambda x: (x[0][1], x[0][0])):
        o.append('- %s, %s : %d entrées : %s' % (p, 'candidat' if cote == 'cand' else 'référence', sum(k.values()),
                                                ', '.join('%s %d' % kv for kv in sorted(k.items()))))
    return '\n'.join(o) + '\n'


RANG = {'CONFORME': 0, 'À REGARDER': 1, 'DIFFÉRENT': 2, 'NON COMPARABLE': 3, 'NON CAPTURÉ': 3}


def oracle_ps2(S, c, r, a, log):
    """(oracle_ps2) screens of the candidate (and reference) against Hyper PS2 (oracle.py), for each scenario of
    --oracle-scenario (comma separated); appends the section "Oracle PS2" to RESUME.md; returns the number of screens to
    qualify (worse than the reference's, not expected)"""
    A = [(k, q, ' '.join(sorted(v)).replace('_', ' ')) for p, k, q, v in (lit_attendus(a.attendus) if a.attendus else []) if p == 'oracle_ps2']
    nq = 0
    bilan = {'CONFORME': 0, 'autres': 0, 'NON COMPARABLE': 0}
    for scen in a.oracle_scenario.split(','):
        O = os.path.join(S, 'oracle_ps2', scen)
        os.makedirs(O, exist_ok=True)
        V = {}
        for cote, x in (('cand', c), ('ref', r)):
            if x is None:
                continue
            D = os.path.join(O, cote)
            cmd = [ORACLE_PY, ORACLE, x.C, '--jeu', 'hyper' if x.jeu == 'hyper' else 'greffe', '--scenario', scen,
                   '--sortie', D] + (['--rejoue-ps2'] if a.rejoue_ps2 and cote == 'cand' else [])
            hp = (OPTS.get('horloge') or horloge_pct(x)) if x.jeu.startswith('greffe') else None
            if hp and hp != 100:     # (banc_v0113) the oracle's MAME (mame_oracle.sh, env -i) at the game's clock
                cmd = [ORACLE_PY, ORACLE_HORLOGE, hsfa_clock(hp)] + cmd[1:]
            rej = a.rejoue if cote == 'cand' else a.rejoue_ref
            fin_oc = os.path.exists(D + '/mame/oracle.txt') and 'FIN_OC' in open(D + '/mame/oracle.txt', encoding='utf-8', errors='replace').read()
            if fin_oc and not a.rejoue_ps2 and not vise(rej, type('J', (), {'partie': 'oracle_ps2', 'cle': scen + '/' + cote})):
                cmd += ['--mame-existant', D + '/mame']          # resume (same --nom): a complete MAME part is not replayed
            log('oracle_ps2 %s %s : %s' % (scen, cote, ' '.join(cmd)))
            rc = subprocess.run(cmd, stdout=open(os.path.join(O, cote + '.log'), 'w', encoding='utf-8'), stderr=subprocess.STDOUT).returncode
            V[cote] = {}
            if os.path.exists(D + '/oracle.tsv'):
                for l in open(D + '/oracle.tsv', encoding='utf-8').read().splitlines()[1:]:
                    x_ = l.split('\t')
                    V[cote][x_[0]] = x_
            log('oracle_ps2 %s %s : code %d, %d écrans' % (scen, cote, rc, len(V[cote])))
        with open(S + '/RESUME.md', 'a', encoding='utf-8') as f:
            f.write('\n## Oracle PS2 : scénario %s (ressemblance d\'image avec Hyper PS2)\n\n' % scen)
            for cote in ('cand', 'ref'):
                md = os.path.join(O, cote, 'oracle.md')
                if os.path.exists(md):
                    f.write(''.join(('- %s : ' % ('candidat' if cote == 'cand' else 'référence')) + l[2:] for l in open(md, encoding='utf-8') if l.startswith('- décor')))
            f.write('\n| écran | candidat | score | référence | score | lecture |\n|---|---|---|---|---|---|\n')
            for e, x in V.get('cand', {}).items():
                y = V.get('ref', {}).get(e)
                pire = (y is None and RANG.get(x[1], 3) > 0) or (y is not None and RANG.get(x[1], 3) > RANG.get(y[1], 3))
                couv = next((v or 'attendu' for k, q, v in A if fnmatch.fnmatch(e, k) and q.replace('_', ' ') in (x[1], '*')), None)
                lec = ('attendu (%s)' % couv) if (pire and couv) else ('**À QUALIFIER**' if pire else ('comme la référence' if y else '—'))
                nq += 1 if (pire and not couv) else 0
                bilan['CONFORME' if x[1] == 'CONFORME' else 'NON COMPARABLE' if x[1] == 'NON COMPARABLE' else 'autres'] += 1
                note = (' ; ' + x[7]) if x[1] == 'NON COMPARABLE' and len(x) > 7 else ''
                f.write('| %s | %s%s | %s | %s | %s | %s |\n' % (e, x[1], note, x[2], y[1] if y else '—', y[2] if y else '—', lec))
            f.write('\nPlanches : `oracle_ps2/%s/cand/planches/`%s ; détail `oracle_ps2/%s/*/oracle.md`.\n' % (
                scen, (', `oracle_ps2/%s/ref/planches/`' % scen) if r else '', scen))
    a.oracle_bilan = 'candidat : %d écran(s) conforme(s) à la PS2, %d non conforme(s), %d non comparé(s)' % (
        bilan['CONFORME'], bilan['autres'], bilan['NON COMPARABLE'])
    return nq


def compare_upper(S, JC, R, res, serie):
    """cmp_fins_upper.py sur une vue (liens) : c_<p>_<v> = candidat, r_<p>_<v> = référence (témoin), u_<p> = Upper"""
    V = os.path.join(S, 'vue_upper')
    if os.path.isdir(V):
        shutil.rmtree(V)
    os.makedirs(V)
    for j in JC:
        if j.partie != 'fins':
            continue
        p = j.cle.split('_')[0]
        for pref, cote in (('c', 'cand'), ('r', 'ref')):
            D = res.get((cote, 'fins', cp(j)), (None,))[0]
            if D and fini(D):
                os.symlink(D, os.path.join(V, '%s_%s' % (pref, j.cle)))
                if os.path.isfile(D + '/sf.txt'):
                    os.symlink(D + '/sf.txt', os.path.join(V, '%s_%s.sf' % (pref, j.cle)))
        for x in ('u_%s' % p, 'u_%s.sf' % p):
            if os.path.exists(os.path.join(serie, x)) and not os.path.lexists(os.path.join(V, x)):
                os.symlink(os.path.join(serie, x), os.path.join(V, x))
    out = os.path.join(S, 'fins_contre_upper.md')
    rr = subprocess.run(['python3', '-I', CMP_UPPER, V, 'c', 'r', '--sortie', out, '--upper', 'u'], capture_output=True, text=True)
    if rr.returncode != 0 or not os.path.isfile(out):
        return 'cmp_fins_upper.py a échoué : %s' % (rr.stderr.strip()[-300:])
    t = open(out, encoding='utf-8').read().splitlines()
    return '\n'.join(t[:4]) + '\n\n(tableau complet : `fins_contre_upper.md` ; série d Upper : contexte de l oracle, greffe_arcade/fige/ro5_v161)'


if __name__ == '__main__':
    sys.exit(principal())
