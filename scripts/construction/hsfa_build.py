#!/usr/bin/env python3
"""hsfa_build.py (+ jeu uppermax : Upper + persos MAX de SFA3 MAX PSP) -- reconstruit les jeux HSFA (SFA3, Upper, Hyper ; a terme MAX) a partir de l'ISO de l'utilisateur.

Le depot ne contient que des outils et des modifications : toutes les donnees de jeu sont lues dans l'ISO PS2 de
*Street Fighter Alpha Anthology* (USA, SLUS-21317) fournie par l'utilisateur. La ROM graphique CPS2 de SFA3 est
reconstruite depuis l'ISO (rom_iso.py) ; --arcade (facultatif) donne a la place celle de l'arcade. Les etapes appellent les scripts existants du projet PAR SOUS-PROCESSUS (aucune
copie) ; les chemins codes en dur dans ces scripts sont remplaces a l'execution (voir PARAMETRAGES et BUILD.md).

Usage :
  python3 hsfa_build.py --anthology ISO --sortie DIR [--jeux sfa3,upper,hyper] [--arcade DIR|ZIP ...] (facultatif)
                        [--cible fbneo-hsfa|fbneo-autonome|mister|cps2-banques] [--oui]
                        [--max ISO_PSP] [--etape NOM] [--jusqua NOM] [--force] [--liste] [--comparer DIR]
                        [--date-source SECONDES] [--plans-fenetre auto|oui|non] [--flux-format ogg|adx]
                        [--sans-flux] [--rejeu-table FICHIER] [--sans-redirection]
  --date-source : date fixe des membres des zips (defaut $SOURCE_DATE_EPOCH, sinon 1980-01-01) : zips identiques a l'octet.
  --plans-fenetre : tables plan1/plan2 limitees aux codes que le banc honore (auto : oui sans --arcade).
  --cible : format de sortie (cibles.py). Defaut fbneo-hsfa = la sortie actuelle, inchangee. fbneo-autonome (Windows,
            version d'essai) : concession annoncee, confirmation, puis les MEMES archives que fbneo-hsfa, a l'octet.
            mister et cps2-banques ne sont pas encore disponibles : mode BILAN (concessions par jeu et budgets mesures
            annonces, confirmation demandee, rien n'est construit ni ecrit ; --anthology et --sortie y sont
            facultatifs). --oui (--yes) confirme sans question. Langue des annonces : HSFA_LANGUE=fr|en, sinon le systeme.
Sortie (v0.1.11) : les archives des jeux (sfa3hsfa.zip...) a la RACINE de DIR ; tout le reste (cache, travail,
journaux, etat.json, journal.txt, EMPREINTES.txt, <jeu>_sources.txt) dans DIR/hsfa-travail/. Une sortie de l'ancienne
forme (archives/ et etat.json a la racine) est rangee ainsi au premier passage (le rangement ne force aucune etape).
Etapes : voir --liste.  Chaque etape est idempotente : elle est sautee si ses entrees, ses outils et ses
parametres n'ont pas change depuis la derniere execution reussie (etat.json) et que ses sorties sont intactes.
Dependances : Python 3.8+ ; numpy pour les etapes graphiques (gfx_*), cherche dans --python-numpy, sinon
l'interpreteur courant, sinon <HSFA>/venv/bin/python. Rien d'autre (ni MAME, ni vasm, ni unidasm).
"""
import argparse, hashlib, importlib, importlib.util, json, os, shutil, struct, subprocess, sys, time, zipfile

ICI = os.path.dirname(os.path.abspath(__file__))

# --------------------------------------------------------------------------------------------------------------------
# Outils du projet (chemins de CE poste ; surchargeables par variable d'environnement ou option --outils-*)
# --------------------------------------------------------------------------------------------------------------------
DEPOT = os.environ.get("HSFA_DEPOT") or os.path.normpath(os.path.join(ICI, "..", ".."))   # racine du depot
CONSTR = os.path.join(DEPOT, "scripts", "construction")   # (hyperarcade) rom_iso.py du depot, meme hors du depot
_d = lambda *p: os.path.join(DEPOT, *p)
OUTILS_DEFAUT = {
    # traducteur MIPS -> 68000 et scripts graphiques
    "untranspile": os.environ.get("HSFA_OUTILS_UNTRANSPILE", _d("src", "hsfa")),
    # extract_anthology.py (carte AFS de X_DATA + extraction des entrees)
    "extraction": os.environ.get("HSFA_OUTILS_EXTRACTION", _d("src", "hsfa")),
    # mwo3_codec.py (decompresseur LZSS MWo3)
    "mwo3": os.environ.get("HSFA_OUTILS_MWO3", _d("src", "hsfa")),
    # gen_hybride.py + z80son.py (ROM son hybride d'Upper)
    "son_hybride": os.environ.get("HSFA_OUTILS_SON", _d("src", "hsfa")),
    # paquet_fbneo.py (archives du coeur FBNeo HSFA)
    "paquet": os.environ.get("HSFA_OUTILS_PAQUET", _d("tools", "fbneo-hsfa")),
    # gen_table_flux.py (table code son -> flux ADX de Y_DATA, lecteur de flux)
    "flux": os.environ.get("HSFA_OUTILS_FLUX", _d("tools", "flux")),
    # table_son.py (lecture de la table native des commandes son du module)
    "son_table": os.environ.get("HSFA_OUTILS_SON_TABLE", _d("src", "hsfa")),
    # gen_redirection.py + ids_102.tsv + correspondance.tsv (redirection des voix d'Hyper, SON-HYPER-ROM.md §13)
    "son_hyper": os.environ.get("HSFA_OUTILS_SON_HYPER", _d("tools", "son-hyper")),
    # (hyperarcade) greffe_ha.py + fige35.py + <HA_ETAT>/ (CODE fige de la greffe Arcade) + releves_<HA_ETAT>/ (releves
    # MAME / analyses de la greffe en tableaux TSV ; --greffe-releves en donne d'autres)
    "greffe": os.environ.get("HSFA_OUTILS_GREFFE", _d("tools", "greffe-arcade", "construction")),
}
# (hyperarcade) etat fige de la greffe Arcade dans tools/greffe-arcade/construction : code <HA_ETAT>/, releves
# releves_<HA_ETAT>/, recette <HA_ETAT>/greffe/<HA_RECETTE> (interrupteurs de greffe_ha.py). Une livraison qui ne change
# que la recette (meme code, memes releves) ne change que HA_RECETTE ; HA_NOM (dossier de la construction, lu par
# paquet_fbneo.py et ecrit dans hsfa_info.txt) en derive : vars_ro9a51.txt -> ro9a51_fige (copie figee de l'atelier :
# ro9a51_candidat_fige, construite sans CPU_68K : seul greffe.json change avec la cle, 28/11)
HA_ETAT = "ro9a41"
# (maintenance v0.1.14, 22/12) ro9a52 = ro9a51 + cles de correction du traducteur (CLES plus bas)
HA_RECETTE = "vars_ro9a52.txt"     # (28/11) ro9a51 = vars_ro9a50_decors64.txt (decor $64 de Bison SFA2 : plans, objets, rayons,
                                   # RESULT, VICT_MARQUE, D4 ; lots faits depuis l'ISO, etape decors) rendue explicite + CPU_68K=140
                                   # (68000 a 140 % par defaut, patch 0038 du coeur) ; avant : vars_ro9a50.txt (23/11, RESULT
                                   # du VERSUS comme sur PS2), vars_ro9a49.txt (22/11), vars_ro9a45.txt (16/11)
HA_NOM = os.environ.get("HA_NOM") or HA_RECETTE[len("vars_"):-len(".txt")] + "_fige"
# (L2) greffe AVEC les persos MAX (hyperarcademax) : base = recette + MAX_ZONES=1, puis recette avec MAX ; (L3, 21/11)
# base ro9a45 (vars_ro9a45_max.txt = vars_ro9a45.txt + interrupteurs MAX : zone jointe, lot G, prises des 4 MAX, listes a 48) ;
# (28/11) vars_ro9a45_max_140.txt = vars_ro9a45_max.txt + CPU_68K=140 (cle cpu_68k du zip : greffe.json de la greffe AVEC
# les MAX, celui que lit paquet_fbneo.py ro9a_max ; la base n'est pas empaquetee et reste vars_ro9a45.txt)
HA_RECETTE_MAX_BASE = "vars_ro9a45.txt"
HA_RECETTE_MAX = "vars_ro9a45_max_140.txt"

# (maintenance v0.1.14, 22/12) corrections du traducteur, chacune sous sa cle, eteintes par defaut dans les trois traducteurs
# (src/hsfa ; greffe e47 ; integration MAX 2b31). CLES_JEU = ce que chaque jeu allume ; Hyper + Arcade : dans sa liste HA_RECETTE.
# HSFA_CLES (essai) = noms gardes, separes par des virgules ; vide = toutes eteintes = programmes de la v0.1.13 a l'octet.
CLES = ("SIGNE_ECH", "JALR_TABLE", "BIT_LONG", "AIG_D1_SEUL", )
CLES_JEU = {
    "sfa3": {"SIGNE_ECH": "1", "AIG_D1_SEUL": "181d20,2ef020,1392c0"},
    "upper": {"SIGNE_ECH": "1"},
    "hyper": {"SIGNE_ECH": "1", "JALR_TABLE": "1", "BIT_LONG": "1"},
    "uppermax": {"SIGNE_ECH": "1"}}

def cles_gardees():
    v = os.environ.get("HSFA_CLES")
    if v is None: return set(CLES)
    g = {x.strip() for x in v.split(",") if x.strip()}
    if g - set(CLES): raise SystemExit("HSFA_CLES : cle inconnue : %s (connues : %s)" % (", ".join(sorted(g - set(CLES))), ", ".join(CLES)))
    return g

def cles_jeu(jeu):
    g = cles_gardees(); return {k: v for k, v in CLES_JEU[jeu].items() if k in g}

def decors_demandes(vars_):
    """(decors) la recette de la greffe pose-t-elle DECORS_LOTS=1 (lots des decors SFA1 / SFA2 importes) ? derniere
    occurrence de la cle (une recette repete des cles : la derniere gagne, comme dans greffe_ha.py)"""
    v = "0"
    for kv in vars_.split():
        k, _, x = kv.partition("=")
        if k == "DECORS_LOTS": v = x
    return v == "1"

# (uppermax) etat d'Upper MAX construit : max60 = max59 + MAX_ZONES_PSP=1 (points d'effets / brulures et flammes des MAX
# aux positions de la PSP, impacts_max) ; MAX_ZONES_PSP=0 dans l'environnement redonne max59 a l'octet
# max61 = scene du combat secret de Yun (max/) ; max62 = intros speciales des MAX lues sur la PSP (integre_max :
# MAX_INTROS_PSP, defaut 1 ; 0 = max61 a l'octet, temoin rejoue hors de hsfa_build qui filtre l'environnement)
# max63 = max62 + cles de correction du traducteur (CLES_JEU["uppermax"], maintenance v0.1.14)
UM_ETAT = "max63"
UM_ZONES_PSP = "1"
TRAVAIL = "hsfa-travail"          # sous-dossier des fichiers de travail ; les archives des jeux sont a la racine de --sortie
PYTHON_NUMPY_DEFAUT = os.environ.get("HSFA_PYTHON_NUMPY", _d("venv", "bin", "python"))

# --------------------------------------------------------------------------------------------------------------------
# Empreintes de reference (relevees le 2026-10-10 sur l'ISO USA de l'utilisateur et la chaine du projet).
# Ce ne sont que des sommes de controle : aucune donnee de jeu.
# --------------------------------------------------------------------------------------------------------------------
REF_ISO = {   # fichiers cles de l'ISO (ISO 9660) : taille, md5 (None = taille seulement)
    "SYSTEM.CNF": (57, "b28f4071bad98c50b51cf02db9c451a2"),
    "SLUS_213.17": (572352, "11e411ffa03dded28a26fd4241523c35"),
    "X_DATA.BIN": (200214528, None),           # verifie par groupes de jeu (REF_GROUPES) : des variantes existent
    "Y_DATA.BIN": (1823404032, None),          # flux ADX (lecteur de flux) : taille seulement (1,8 Go)
}
REF_XDATA = {   # X_DATA.BIN complet : variantes connues
    "97a0b8de2b7437898602415077bac31f": "USA d'origine (SLUS-21317)",
    "53821dc5ccee55d7068609f4736c90b8": "variante « All Unlocked » (b_usa e203 et gfx ro6 e527 modifies : sans effet ici)",
}
# Anthology japonaise (Street Fighter Zero Fighter's Generation, SLPM-66409 v1.02 ; etude work/anthology_jp/RAPPORT.md
# du 12/11) : reconnue pour un message clair, pas encore prise en charge (modules ro*_jpn : textes d'arcade japonais,
# constantes de region, adresses decalees)
REF_ISO_JP = {"SLPM_664.09": (572352, "f4de77534cd2ab19c05fa65fc91655ec"),
              "X_DATA.BIN": (200310784, "0a9ddb9d3828ae940b5bf0206b1ed31f")}
# Groupes de jeu de X_DATA (AFS) : entrees [debut, fin) delimitees par les modules MWo3, md5 de leur concatenation
REF_GROUPES = {
    "b":   (203, 206, "e535bb5cb3bc86032052596d8da07db5"), "ro1": (206, 224, "b93119d8cf293ecf72310a5b5e73e765"),
    "ro2": (224, 253, "dfdbe6bcd605475de4d3b8bb58139fd8"), "ro3": (253, 348, "be7e3bab59326a91132eed56e576d4d1"),
    "ro4": (348, 350, "44b7dd98aacc75512f939647ce21e646"), "ro5": (350, 526, "e3741dd9ce3a3cd8cdea66d30cdfb8ed"),
    "ro6": (526, 536, "0b0e4d1a0626e0e7e800a5131da781b8"), "ro7": (536, 543, "0cd8e0a95a77ae17c402236492cbde9c"),
    "ro8": (543, 544, "68f5a143d03bdd28db23cda949c835d9"), "ro9": (544, 553, "7fc8e6e0b44d23d8b3fea41a3c9a633f"),
}
# (SFA3 lit aussi des entrees du groupe ro5 : banques 391-412 et 456-457 de sa carte, anims communes)
GROUPES_REQUIS = {"sfa3": ["ro3", "ro5"], "upper": ["ro5", "ro3"], "hyper": ["ro9", "ro5", "ro3", "ro2", "ro1"],
                  "hyperarcade": ["ro9", "ro5", "ro3", "ro2", "ro1"]}
REF_MANIFESTE = "673d96d827900d31ea9397838f82e677"   # manifest.csv (fins de ligne LF ; 76a76db5... avec CRLF sous Windows)
REF_MODULES = {   # modules MIPS decompresses (anthology_extract/decompressed)
    "ro3": "e4826fe46eae0631e2e42cdcefd95459",
    "ro5": "17e475920b467d9d0131eba67619de17",
    "ro9": "b4662de92db7ba9a3db2036084f974a0",
    "ro2": "6e80544cb1f5f7c342ee9f6260fc92b2",   # (decors) SFA2 : lu par le convertisseur des decors (etape decors)
}
REF_ARCADE_GFX = {   # ROM graphique CPS2 de SFA3 (commune a tous les jeux sfa3*), fournie par l'utilisateur
    "sz3.13m": "47cd1261e9affa4340752f333cd9d1bd", "sz3.14m": "5a50dd038a8c6d442be3d969eedce032",
    "sz3.15m": "d1a50389059d4d2e3b977808401f7766", "sz3.16m": "7612958e66c88b17e30d376f876b77c7",
    "sz3.17m": "4087aabf55ef7e7fe5e24d141c744962", "sz3.18m": "ee582226a3430d844c54924f3f4a652b",
    "sz3.19m": "5a0b9c825183d6efe62698e772fa0022", "sz3.20m": "50bd0e58150ea9e65ffa54353ba007a3",
}
REF_ISO_GFX = {   # la meme ROM reconstruite depuis l'ISO seule (rom_iso.py) : quarts 2-3 (14m/16m/18m/20m) = arcade ;
    # quarts 0-1 (13m/15m/17m/19m) : tuiles de sprites des banques rangees dans un autre ordre (BUILD.md, « Voie ISO seule »)
    "sz3.13m": "03209d40778fe8bdb9efdd31e0042319", "sz3.14m": "5a50dd038a8c6d442be3d969eedce032",
    "sz3.15m": "e941f0517d7ec3e7cc0d833e7a3c69d6", "sz3.16m": "7612958e66c88b17e30d376f876b77c7",
    "sz3.17m": "aa08a44c45b7f48b58b2de1e8a5cbb28", "sz3.18m": "ee582226a3430d844c54924f3f4a652b",
    "sz3.19m": "73fb9e595fd853cd0ff6216f8d915195", "sz3.20m": "50bd0e58150ea9e65ffa54353ba007a3",
}
REF_SON_SFA3 = {   # = ROM son d'arcade de sfa3ud, retrouvee octet pour octet dans X_DATA (e287/e288)
    "sz3.01": "e85da4cc9e1c6562f6be603bfaf8ab11", "sz3.02": "d115146a1e467e038a7acad06193b16d",
    "sz3.11m": "30223d24607f151e2f122c1b2e816817", "sz3.12m": "5356922e2303c320e8d2b0a94c7ed8f7",
}
REF_SON_UPPER = {   # ROM son hybride d'Upper (gen_hybride.py, 2026-10-04)
    "hx3.01": "3ddd95abe2ff1d17db44d24e1bf19ec3", "hx3.02": "c7e3d5a6a1ff43c395c2c52688e6808a",
    "hx3.11m": "8da6a5e4272125bc0a7accada5e249e8", "hx3.12m": "19fb75dc70f4c0029a1ff64a9aba2702",
    "hx3.13m": "30223d24607f151e2f122c1b2e816817", "hx3.14m": "5356922e2303c320e8d2b0a94c7ed8f7",
}
REF_SON_HYPER = {   # redirection des voix d'Hyper (gen_redirection.py, sans voix d'arcade) : = livraison v151
    "ro9_usa_prog68k.bin": "dcda2bbac9751efa89122cb2f1cd0457",   # module ro9 corrige (70 mots)
    "son_donnees_ro9.bin": "ebefd8b2eed7447e6cb78f2f439dea7a",   # bloc de donnees $E70000 (19 712 o)
}
PRG = ["sz3ud.03c", "sz3ud.04c", "sz3.05c", "sz3.06c", "sz3.07c", "sz3.08c", "sz3.09c", "sz3.10b"]
PHOENIX_KEY = b"\xff" * 20     # cle du jeu Phoenix sfa3ud (programme non chiffre) : 20 x $FF (HANDOFF §59)

# Jeux : module de l'Anthology, dossier de travail (meme disposition que <workspace>/work pour paquet_fbneo.py)
JEUX = {
    "sfa3": dict(module="ro3", travail="mame", roms="roms_tr", b32=312, zip="sfa3hsfa", paquet="sfa3"),
    "upper": dict(module="ro5", travail="mame_ro5", roms="roms_ro5", b32=525, zip="sfa3uhsfa", paquet="upper"),
    "hyper": dict(module="ro9", travail="mame_ro9", roms="roms_ro9", b32=548, zip="sfa3hhsfa", paquet="hyper"),
    # (experimental) Hyper + mode Arcade d'Upper greffe : construit depuis les sorties d'Upper et d'Hyper ; meme
    # disposition que l'atelier pour paquet_fbneo.py ro9a (greffe_arcade/constructions/<HA_NOM>/b9)
    "hyperarcade": dict(module="ro9", travail=os.path.join("greffe_arcade", "constructions",
                        HA_NOM, "b9"), roms="roms_ro9", b32=None, zip="sfa3hahsfa",
                        paquet="ro9a"),
}

# (script_uppermax) Upper + persos MAX (Eagle, Maki, Yun, Ingrid) de SFA3 MAX PSP : construction MAX=1 de l'integration
# (etat 2b31), pilote sfa3umhsfa. Travail dans mame_ro5um/ ; le banc de reference est Upper sans MAX (prog_upper).
JEUX["uppermax"] = dict(module="ro5", travail="mame_ro5um", roms=os.path.join("banc", "roms_ro5"), b32=525,
                        zip="sfa3umhsfa", paquet="upper_max")
GROUPES_REQUIS["uppermax"] = ["ro5", "ro3"]
# (L2 of the MAX integration) Hyper + Arcade WITH the MAX characters (Eagle in VERSUS), driver sfa3hamhsfa (core patch 0033) :
# the graft built twice (MAX base, then with MAX after prep_max_ro9.py), needs the PSP ISO (--psp-iso) ; zip sfa3hamhsfa
JEUX["hyperarcademax"] = dict(module="ro9", travail=os.path.join("greffe_arcade", "constructions", HA_ETAT + "_max_fige", "b9"),
                              roms="roms_ro9", b32=None, zip="sfa3hamhsfa", paquet="ro9a_max")
GROUPES_REQUIS["hyperarcademax"] = GROUPES_REQUIS["hyperarcade"]
OUTILS_UM = os.environ.get("HSFA_OUTILS_UPPERMAX", os.path.join(DEPOT, "tools", "integration-max", "upper_max"))
# ISO PSP de SFA3 MAX : editions acceptees (europeenne ULES-00235 v1.01 = reference des outils MAX, americaine
# ULUS-10062 v1.00 remise en disposition europeenne), fichiers lus et empreintes : upper_max/psp_region.py (aucune
# donnee de jeu). Cache : BOOT.BIN (disposition europeenne) et pac/pl26-29_e.pac.
REF_SON_MAX = {   # ROM son MAX regeneree (son/chaine_son.py) : empreintes du lot 2b31 (controle)
    "hx3.01": "32ea9c5758b6847d57fd96d232a38798", "hx3.02": "869e036d20d1e15da5f2168c4c57d68f",
    "hx3.11m": "8da6a5e4272125bc0a7accada5e249e8", "hx3.12m": "2920bde5bea33dbca952d49edeb06329",
    "hx3.13m": "65c573eb71d7963c7fbe7f22f86b114c", "hx3.14m": "1dacb518b9ce363233a499650f9b1276",
}

# Estimated duration of each step (s): medians of 97 builds (journal.txt of <workspace>/work, 5-14/11/2026: Linux x86_64,
# Python 3 + NumPy, nice -n 19, often next to other builds), Ogg encoding included (paquet_upper, paquet_hyper). Only
# the steps that will run count; a step already measured in this output folder (etat.json, « duree ») counts for its own
# time, the others are scaled by the speed of this machine measured there; during the build, the time left follows the
# speed observed so far. test_plan.py checks that every step has a duration here.
# Recalibrated on a user's machine (17/11/2026): the 5 games of the builder (SFA3, Upper, Hyper, Upper MAX, Hyper +
# Arcade) from an empty output in 12 min on an i5-13500H (Windows), against 923 s (15 min 23 s) with the medians below:
# every median is scaled by ECHELLE_REF (same distribution between steps, total 12 min).
ECHELLE_REF = 720 / 923
DUREES_MEDIANES = {
    "iso": 1, "afs": 1, "module_ro3": 1, "module_ro5": 1, "module_ro9": 1, "arcade": 9, "flux": 1, "max": 0,
    "module_ro2": 1, "decors": 10,       # (decors, 24/11) only when the graft recipe asks for the lots (DECORS_LOTS=1): measured ~7 s
    "empreintes": 3,
    "son_sfa3": 1, "prog_sfa3": 43, "gfx_sfa3": 102, "paquet_sfa3": 4,
    "son_upper": 1, "sons_ps2_upper": 2, "prog_upper": 50, "gfx_upper": 88, "paquet_upper": 13,
    "sons_ps2": 2, "rejeu_iso": 45, "son_hyper": 1, "prog_hyper": 75, "gfx_hyper": 90, "paquet_hyper": 54,
    "greffe_hyperarcade": 155, "paquet_hyperarcade": 8,
    "psp": 1, "max_donnees": 89, "son_uppermax": 8, "sons_ps2_uppermax": 2, "prog_uppermax": 66, "paquet_uppermax": 5,
    "sons_ps2_hypermax": 3, "greffe_hyperarcademax": 396, "paquet_hyperarcademax": 8,
}
DUREES_REF = {nom: s * ECHELLE_REF for nom, s in DUREES_MEDIANES.items()}
JEUX_AFFICHES = ["sfa3", "upper", "hyper", "uppermax", "hyperarcade", "hyperarcademax"]     # order of the announcement
JEUX_LIBELLES = {"sfa3": "SFA3", "upper": "Upper", "hyper": "Hyper", "uppermax": "Upper MAX",
                 "hyperarcade": "Hyper + Arcade", "hyperarcademax": "Hyper + Arcade MAX"}


def duree_texte(s):
    """« 0 min », « < 1 min », « ~3 min », « ~1 h 05 »"""
    if s <= 0: return "0 min"
    if s < 60: return "< 1 min"
    m = int(s / 60 + 0.5)
    return "~%d min" % m if m < 60 else "~%d h %02d" % (m // 60, m % 60)


# Progress callback (the builder's window): AVANCEMENT(evenement, **infos), called from the thread of the build ;
#   "plan"  : jeux=[(label, s)], total=s, N=steps to run
#   "etape" : n (1..N), N, nom, reste=s left, fait=False when step n starts, True when it is done (or found up to date)
# None: the terminal lines only. An error in the callback never stops the build.
AVANCEMENT = None


def signale(evenement, **infos):
    if AVANCEMENT is not None:
        try:
            AVANCEMENT(evenement, **infos)
        except Exception:
            pass


# Chemins codes en dur dans les scripts existants, remplaces a l'execution (module, attribut) -> role.
# A rendre parametrables dans les scripts eux-memes (variable d'environnement), voir BUILD.md.
PARAMETRAGES = [
    ("extract_anthology", "PATH", "X_DATA.BIN (chemin Windows E:/ROMS/...)"),
    ("extract_anthology", "OUTDIR", "dossier d'extraction (E:/CLAUDE CODE/anthology_extract)"),
    ("profils", "EXTRACT", "modules decompresses (<workspace>/anthology_extract/decompressed)"),
    ("profils", "PROFILS[*].travail", "dossiers de travail work/mame* (contourne par TRAVAIL)"),
    ("assets_natifs", "EXTRACT", "manifest.csv (<workspace>/anthology_extract)"),
    ("assets_natifs", "CACHE", "cache des anims LU EN PREMIER (<workspace>/work/cps2/anims)"),
    ("census", "RO3", "module (<workspace>/anthology_extract/decompressed/%s_usa_prog68k.bin)"),
    ("banques", "MANIF", "manifest.csv"), ("banques", "ROMDIR", "ROM arcade sfa3ud (work/mame/roms/sfa3ud)"),
    ("banques", "OUT / MOD['out']", "tables de banques (work/mame*/banques, PAS de TRAVAIL)"),
    ("gen_son", "XDATA / EXTRACT / ARCADE", "X_DATA, extraction, ROM arcade"),
    ("gen_hybride", "ARCADE", "ROM arcade (recoupement facultatif)"),
    ("mame_test", "main() : src des liens", "liens vers <workspace>/work/mame/roms/sfa3ud (os.listdir neutralise)"),
    ("hsfa_plans / banques.plans256", "sys.path", "mwo3_codec dans <workspace>/anthology_extract"),
]

# --------------------------------------------------------------------------------------------------------------------
# Journal
# --------------------------------------------------------------------------------------------------------------------
class Journal:
    def __init__(self, chemin):
        self.f = open(chemin, "a", encoding="utf-8")
    def __call__(self, msg, niveau="  "):
        ligne = "%s %s%s" % (time.strftime("%Y-%m-%d %H:%M:%S"), niveau, msg)
        print(ligne, flush=True)
        self.f.write(ligne + "\n"); self.f.flush()

def arbre(d):
    """(hyperarcade) tous les fichiers d'un dossier, sous-dossiers compris (empreinte des outils de l'etape)"""
    return sorted(os.path.join(r, f) for r, _ds, fs in os.walk(d) for f in fs if "__pycache__" not in r)

def md5_fichier(p, bloc=1 << 22):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(bloc), b""):
            h.update(b)
    return h.hexdigest()

def md5_octets(d): return hashlib.md5(d).hexdigest()


def chemin_pour_coeur(p):
    """octets d'un chemin ecrit dans un fichier texte que le coeur FBNeo relit et ouvre par fopen() (ydata.txt) :
    encodage du systeme de fichiers ; Windows : page de code ANSI (fopen « etroit »), quel que soit le mode UTF-8 de
    Python (constructeur : « X utf8=1 ») ; un chemin hors de cette page de code -> nom court 8.3 s'il existe"""
    if os.name != "nt":
        return os.fsencode(p)
    try:
        return p.encode("mbcs", "strict")
    except UnicodeEncodeError:
        import ctypes
        b = ctypes.create_unicode_buffer(32768)
        n = ctypes.windll.kernel32.GetShortPathNameW(p, b, len(b))
        court = b.value if 0 < n < len(b) else ""
        try:
            return court.encode("mbcs", "strict") if court else p.encode("utf-8")
        except UnicodeEncodeError:
            return p.encode("utf-8")       # illisible par le coeur : musique QSound (comme sans ydata.txt)

def dossier_travail(sortie):
    """dossier des fichiers de travail d'une sortie (<sortie>/hsfa-travail) ; une sortie de l'ancienne forme (jusqu'a la
    v0.1.10 : cache/, travail/, archives/, etat.json... a la racine) y est d'abord rangee : les archives deja construites
    passent a la racine et etat.json suit (aucune etape refaite pour ce rangement)"""
    sortie = os.path.abspath(sortie)
    T = os.path.join(sortie, TRAVAIL)
    ancien = os.path.join(sortie, "etat.json")       # marque de l'ancienne forme, deplacee EN DERNIER : un rangement
    if not os.path.isfile(ancien):                   # interrompu (fichier verrouille...) reprend au passage suivant
        return T
    os.makedirs(T, exist_ok=True)
    for n in ("journaux", "cache", "travail", "specs", "systeme", "archives", "journal.txt", "EMPREINTES.txt"):
        if os.path.lexists(os.path.join(sortie, n)) and not os.path.lexists(os.path.join(T, n)):
            os.replace(os.path.join(sortie, n), os.path.join(T, n))
    e = json.load(open(ancien, encoding="utf-8"))
    for v in e.values():                 # sorties « archives/<jeu>.zip » -> « ../<jeu>.zip » (zip deplace a la racine)
        so = v.get("sorties") if isinstance(v, dict) else None
        if not so: continue
        for k in list(so):
            if k.replace("\\", "/").startswith("archives/") and k.endswith(".zip"):
                z, d = os.path.join(T, k), os.path.join(sortie, os.path.basename(k))
                if os.path.isfile(z):
                    os.replace(z, d)
                if os.path.isfile(d):
                    so[os.path.join(os.pardir, os.path.basename(k))] = so.pop(k)
    json.dump(e, open(ancien + ".tmp", "w", encoding="utf-8"), indent=1)
    os.replace(ancien + ".tmp", ancien)
    os.replace(ancien, os.path.join(T, "etat.json"))
    return T


class Echec(Exception):
    pass


class NonPrisEnCharge(Echec):
    """disque reconnu mais pas encore pris en charge : message francais / anglais, repris dans MESSAGE_FIN"""
    pass


MESSAGE_FIN = None   # message d'un NonPrisEnCharge de la derniere main() (boite de fin du constructeur)


def disque_japonais(quoi, detail, attendu):
    """message (francais puis anglais) d'un disque japonais reconnu, pas encore pris en charge"""
    return ("Disque japonais reconnu : %s (%s). Il n'est pas encore pris en charge : il faut %s.\n"
            "Japanese disc recognised: %s (%s). It is not supported yet: %s is needed."
            % (quoi, detail, attendu[0], quoi, detail, attendu[1]))


ATTENDU_ANTHOLOGY = ("l'ISO USA d'origine de Street Fighter Alpha Anthology (SLUS-21317)",
                     "the original USA ISO of Street Fighter Alpha Anthology (SLUS-21317)")


def anthology_japonaise(elf_md5=None, xdata_md5=None):
    """Echec NonPrisEnCharge pour l'Anthology japonaise (ELF SLPM_664.09 ou X_DATA.BIN japonais)"""
    t, m = REF_ISO_JP["SLPM_664.09"]
    if elf_md5 is not None:
        detail = "SLPM_664.09, md5 %s" % elf_md5 + (", v1.02" if elf_md5 == m else ", autre version / other version")
    else:
        detail = "X_DATA.BIN, md5 %s" % xdata_md5
    raise NonPrisEnCharge(disque_japonais("Street Fighter Zero Fighter's Generation (SLPM-66409)", detail,
                                          ATTENDU_ANTHOLOGY))

# --------------------------------------------------------------------------------------------------------------------
# ISO 9660 (lecture seule, sans dependance) : un DVD PS2 porte un systeme ISO 9660 classique (secteurs de 2 048 o)
# --------------------------------------------------------------------------------------------------------------------
SECTEUR = 2048

def iso_fichiers(iso):
    """{nom (sans ';1') -> (lba, taille)} du repertoire racine"""
    with open(iso, "rb") as f:
        f.seek(16 * SECTEUR); pvd = f.read(SECTEUR)
        if len(pvd) < SECTEUR or pvd[0] != 1 or pvd[1:6] != b"CD001":
            raise Echec("%s : pas de descripteur de volume ISO 9660 au secteur 16 (image .bin/.chd/.cso ? "
                        "il faut une image .iso a 2 048 o/secteur ; pour un .chd : chdman extractdvd -i X.chd -o X.iso)" % iso)
        racine = pvd[156:156 + 34]
        lba, taille = struct.unpack_from("<I", racine, 2)[0], struct.unpack_from("<I", racine, 10)[0]
        f.seek(lba * SECTEUR); rep = f.read(taille)
    res = {}; o = 0
    while o < len(rep):
        n = rep[o]
        if n == 0:                                   # fin du secteur : passer au suivant
            o = (o // SECTEUR + 1) * SECTEUR; continue
        lba_f, t_f = struct.unpack_from("<I", rep, o + 2)[0], struct.unpack_from("<I", rep, o + 10)[0]
        ln = rep[o + 32]; nom = rep[o + 33:o + 33 + ln].decode("ascii", "replace")
        if nom not in ("\x00", "\x01"):
            res[nom.split(";")[0]] = (lba_f, t_f)
        o += n
    return res

def iso_copie(iso, lba, taille, dest=None):
    """lit (et copie si dest) un fichier de l'ISO ; rend son md5"""
    h = hashlib.md5(); reste = taille
    out = open(dest + ".tmp", "wb") if dest else None
    with open(iso, "rb") as f:
        f.seek(lba * SECTEUR)
        while reste:
            b = f.read(min(reste, 1 << 22))
            if not b: raise Echec("ISO tronquee")
            h.update(b); reste -= len(b)
            if out: out.write(b)
    if out:
        out.close(); os.replace(dest + ".tmp", dest)
    return h.hexdigest()

# --------------------------------------------------------------------------------------------------------------------
# Lanceur interne : execute un script existant dans un sous-processus, apres avoir remplace ses chemins en dur
#   python3 hsfa_build.py _lancer spec.json
# --------------------------------------------------------------------------------------------------------------------
def _lancer(spec_chemin):
    spec = json.load(open(spec_chemin, encoding="utf-8"))
    for p in reversed(spec.get("sys_path", [])):
        sys.path.insert(0, p)
    os.chdir(spec["cwd"])
    if spec.get("neutraliser_listdir"):
        # mame_test.main() lie les fichiers de <workspace>/work/mame/roms/sfa3ud dans la sortie : on n'en veut pas
        # (chemin absolu de ce poste ou « <workspace>/work/mame/roms/sfa3ud » dans la copie publiee : on compare la fin)
        suffixe = os.path.normpath(spec["neutraliser_listdir"]); _ls = os.listdir
        def listdir(p="."):
            return [] if os.path.normpath(os.path.abspath(str(p))).endswith(suffixe) else _ls(p)
        os.listdir = listdir
    for mod, attr, val in spec.get("patchs", []):
        m = importlib.import_module(mod)
        if "." in attr:
            a, k = attr.split(".", 1); getattr(m, a)[k] = val
        else:
            setattr(m, attr, val)
        print("[hsfa_build] %s.%s = %r" % (mod, attr, val), flush=True)
    sys.argv = spec["argv"]
    if spec.get("code"):
        exec(compile(spec["code"], "<hsfa_build:%s>" % spec.get("nom", "code"), "exec"), {"__name__": "__hsfa__"})
    else:
        m = importlib.import_module(spec["module"])
        getattr(m, spec.get("fonction", "main"))()

# --------------------------------------------------------------------------------------------------------------------
# Construction
# --------------------------------------------------------------------------------------------------------------------
class Construction:
    def __init__(self, a):
        self.a = a
        self.A = os.path.abspath(a.sortie)                # archives des jeux (racine de la sortie)
        os.makedirs(self.A, exist_ok=True)
        self.S = dossier_travail(self.A)                 # tout le reste (hsfa-travail/)
        for d in ("journaux", "cache", "travail", "archives", "specs"):
            os.makedirs(os.path.join(self.S, d), exist_ok=True)
        self.log = Journal(os.path.join(self.S, "journal.txt"))
        self.etat_chemin = os.path.join(self.S, "etat.json")
        self.etat = json.load(open(self.etat_chemin)) if os.path.exists(self.etat_chemin) else {}
        self.O = dict(OUTILS_DEFAUT)
        for k in list(self.O):
            v = getattr(a, "outils_" + k, None)
            if v: self.O[k] = v
        self.jeux = [j.strip() for j in a.jeux.split(",") if j.strip()]
        for j in self.jeux:
            if j not in JEUX: raise Echec("jeu inconnu : %s (connus : %s)" % (j, ", ".join(JEUX)))
        # (L2) hyperarcademax = hyperarcade + the MAX characters ; without the PSP ISO : hyperarcade only
        self.hyperarcademax = "hyperarcademax" in self.jeux
        if self.hyperarcademax:
            self.jeux = [j for j in self.jeux if j != "hyperarcademax"]
            if "hyperarcade" not in self.jeux: self.jeux.append("hyperarcade")
        if "hyperarcade" in self.jeux:                 # (hyperarcade) la greffe part des sorties d'Upper et d'Hyper
            for j in ("upper", "hyper"):
                if j not in self.jeux: self.jeux.insert(self.jeux.index("hyperarcade"), j)
            self.jeux.remove("hyperarcade"); self.jeux.append("hyperarcade")
        # (script_uppermax) uppermax = upper + persos MAX ; sans ISO PSP : Upper seul, inchange
        self.uppermax = "uppermax" in self.jeux
        if self.uppermax:
            self.jeux = [j for j in self.jeux if j != "uppermax"]
            if "upper" not in self.jeux: self.jeux.insert(0 if self.jeux[:1] != ["sfa3"] else 1, "upper")
        # fixed order (sfa3, upper, hyper, hyperarcade), whatever the order of --jeux: a step always comes after the
        # steps it depends on (« --jeux hyper,upper » ran gfx_hyper before gfx_upper)
        self.jeux = sorted(set(self.jeux), key=list(JEUX).index)
        self.psp = os.path.join(self.S, "cache", "psp")
        self.cache = os.path.join(self.S, "cache")
        self.xdata = os.path.join(self.cache, "iso", "X_DATA.BIN")
        self.ext = os.path.join(self.cache, "anthology_extract")
        self.dec = os.path.join(self.ext, "decompressed")
        self.anims = os.path.join(self.cache, "anims")
        self.arcade = os.path.join(self.cache, "arcade", "sfa3ud")
        self.W = os.path.join(self.S, "travail")          # = <workspace>/work pour paquet_fbneo.py
        self.modules_son = os.path.join(self.cache, "modules_son")   # module ro9 corrige + bloc $E70000 (Hyper)

    # ---- etat -------------------------------------------------------------------------------------------------------
    def sauve_etat(self):
        tmp = self.etat_chemin + ".tmp"
        json.dump(self.etat, open(tmp, "w"), indent=1, sort_keys=True); os.replace(tmp, self.etat_chemin)

    def empreinte_outils(self, fichiers):
        h = hashlib.sha1()
        for p in sorted(fichiers):
            if os.path.isdir(p):
                for f in sorted(os.listdir(p)):
                    if f.endswith((".py", ".json")):
                        h.update(f.encode()); h.update(open(os.path.join(p, f), "rb").read())
            elif os.path.exists(p):
                h.update(os.path.basename(p).encode()); h.update(open(p, "rb").read())
        return h.hexdigest()

    def cle(self, nom, deps, outils, params):
        texte = json.dumps([nom, params], sort_keys=True)
        if getattr(sys, "frozen", False):    # constructeur gele : depot extrait dans un dossier temporaire DIFFERENT a
            texte = texte.replace(json.dumps(DEPOT)[1:-1], "<depot>")   # chaque lancement (_MEI...) -> cle stable
        h = hashlib.sha1(texte.encode())
        for d in deps:
            e = self.etat.get(d)
            if not e or not e.get("fait"): raise Echec("etape %s : depend de %s, pas encore faite" % (nom, d))
            h.update(json.dumps(e.get("sorties", {}), sort_keys=True).encode())
        h.update(self.empreinte_outils(outils).encode())
        return h.hexdigest()

    def sorties_intactes(self, e):
        for p, (taille, _md5) in e.get("sorties", {}).items():
            q = os.path.join(self.S, p)
            if not os.path.exists(q) or os.path.getsize(q) != taille: return False
        return True

    def note_sorties(self, chemins):
        r = {}
        for p in chemins:
            if os.path.isfile(p):
                r[os.path.relpath(p, self.S)] = (os.path.getsize(p), md5_fichier(p))
        return r

    # ---- sous-processus ---------------------------------------------------------------------------------------------
    def env(self, **kw):
        garde = ("PATH", "HOME", "LANG", "LC_ALL", "LC_CTYPE", "TMPDIR", "TEMP", "TMP", "SYSTEMROOT", "USERPROFILE",
                 "HSFA_ASM", "HSFA_VASM",             # HSFA_ASM=vasm|compare : contrôle de l'assembleur 68000 (MAX)
                 "HSFA_SANS_LIENS",                   # (essai) voie Windows sans lien symbolique (src/hsfa/liens.py)
                 "MAX_ZONES_PSP")                     # (impacts_max) MAX : points d'effets et flammes = PSP (prog_uppermax : zones_psp())
        e = {k: v for k, v in os.environ.items() if k in garde}   # environnement PROPRE : aucun reglage d'essai
        # outils de la musique Ogg (tools/flux/flux_ogg.py : hsfa_oggenc, fluxtool preconstruits ou compiles par CC)
        # et chargeur PyInstaller du constructeur tout-en-un (_PYI_* : sinon chaque etape re-extrait l'executable)
        e.update({k: v for k, v in os.environ.items()
                  if k in ("HSFA_OGGENC", "HSFA_OGGENC_SOURCES", "HSFA_FLUXTOOL", "CC") or k.startswith("_PYI_")})
        # replay table from the ISO (tools/son-hyper/rejeu_iso: hsfa_rejeu_iso prebuilt, or compiled by CXX)
        e.update({k: v for k, v in os.environ.items() if k in ("HSFA_REJEU_ISO", "CXX")})
        e["PYTHONPYCACHEPREFIX"] = os.path.join(self.cache, "pyc")  # rien n'est ecrit dans les dossiers d'outils
        e["PYTHONIOENCODING"] = "utf-8"
        e["PYTHONUTF8"] = "1"            # Windows : open() en UTF-8 comme sous Linux (sinon cp1252 : UnicodeEncodeError, MAX)
        e.update({k: str(v) for k, v in kw.items()})
        return e

    def lance(self, etape, spec, env, python=None, nice=True):
        spec.setdefault("nom", etape)
        sp = os.path.join(self.S, "specs", "%s_%d.json" % (etape, len(os.listdir(os.path.join(self.S, "specs")))))
        json.dump(spec, open(sp, "w", encoding="utf-8"), indent=1)
        cmd = [python or sys.executable, os.path.abspath(__file__), "_lancer", sp]
        if nice and os.name == "posix" and shutil.which("nice"): cmd = ["nice", "-n", "19"] + cmd
        logp = os.path.join(self.S, "journaux", etape + ".log")
        t0 = time.time()
        with open(logp, "a", encoding="utf-8") as lg:
            lg.write("\n=== %s  %s\n=== env : %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(cmd),
                     {k: v for k, v in env.items() if k not in ("PATH", "HOME")}))
            lg.flush()
            r = subprocess.run(cmd, env=env, stdout=lg, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)   # jamais d'attente
        if r.returncode:
            raise Echec("%s : le script a echoue (code %d), voir %s" % (etape, r.returncode, logp))
        self.log("%s : %.0f s (journal : %s)" % (spec.get("module") or spec["nom"], time.time() - t0,
                                                   os.path.relpath(logp, self.S)))

    def python_numpy(self):
        cands = [self.a.python_numpy, sys.executable, PYTHON_NUMPY_DEFAUT]
        for p in cands:
            if p and os.path.exists(p) and subprocess.run([p, "-c", "import numpy"], capture_output=True).returncode == 0:
                return p
        raise Echec("numpy introuvable (etapes graphiques) : installer numpy (pip install numpy) ou donner --python-numpy")

    def travail(self, jeu):
        return os.path.join(self.W, JEUX[jeu]["travail"])

    def roms(self, jeu):
        return os.path.join(self.travail(jeu), JEUX[jeu]["roms"], "sfa3ud")

    def patchs_communs(self, module):
        U = self.O["untranspile"]
        return [
            ["profils", "EXTRACT", self.dec],
            ["assets_natifs", "EXTRACT", self.ext],
            ["assets_natifs", "CACHE", self.anims],
            ["assets_natifs", "CACHE_ECRIT", self.anims],
            # census.RO3 : lu a l'import par natmiss (hooks_fork, mame_test.main) ; sans lui, chemin <workspace>
            ["census", "RO3", os.path.join(self.dec, module + "_usa_prog68k.bin")],
        ]

    # ---- etapes ------------------------------------------------------------------------------------------------------
    def e_iso(self):
        src = os.path.abspath(self.a.anthology)
        os.makedirs(os.path.dirname(self.xdata), exist_ok=True)
        ok = True
        if os.path.isdir(src):                       # dossier extrait de l'ISO (contenant X_DATA.BIN)
            self.log("dossier extrait : %s" % src)
            p = os.path.join(src, "X_DATA.BIN")
            if not os.path.exists(p): raise Echec("%s : pas de X_DATA.BIN" % src)
            elf = os.path.join(src, "SLPM_664.09")
            if os.path.isfile(elf): anthology_japonaise(elf_md5=md5_fichier(elf))
            shutil.copyfile(p, self.xdata + ".tmp"); os.replace(self.xdata + ".tmp", self.xdata)
            mx = md5_fichier(self.xdata)
            if mx == REF_ISO_JP["X_DATA.BIN"][1]: anthology_japonaise(xdata_md5=mx)
        elif os.path.isfile(src):
            self.log("ISO : %s (%.2f Go)" % (src, os.path.getsize(src) / 1e9))
            fs = iso_fichiers(src)
            if "SLPM_664.09" in fs: anthology_japonaise(elf_md5=iso_copie(src, *fs["SLPM_664.09"]))
            manque = [n for n in REF_ISO if n not in fs]
            if manque:
                raise Echec("l'ISO ne contient pas %s : ce n'est pas Street Fighter Alpha Anthology (USA, SLUS-21317)"
                            % ", ".join(manque))
            mx = None
            for nom, (taille, md5) in REF_ISO.items():
                lba, t = fs[nom]
                if t != taille:
                    self.log("%s : taille %d, attendu %d" % (nom, t, taille), "!! "); ok = False; continue
                if nom == "X_DATA.BIN":
                    mx = iso_copie(src, lba, t, self.xdata); continue
                if md5 is None:
                    self.log("%s : taille conforme (%d o), contenu non verifie" % (nom, t)); continue
                m = iso_copie(src, lba, t)
                # SLUS / SYSTEM.CNF ne servent pas a la chaine : une difference est signalee, pas bloquante
                self.log("%s : md5 %s %s" % (nom, m, "conforme" if m == md5 else "DIFFERENT (attendu %s ; autre "
                         "region ou ISO modifiee ?)" % md5), "   " if m == md5 else "!! ")
            if mx is None: raise Echec("X_DATA.BIN illisible")
        else:
            raise Echec("ISO introuvable : %s" % src)
        self.log("X_DATA.BIN : md5 %s (%s)" % (mx, REF_XDATA.get(mx, "variante inconnue : verification par groupes")))
        # verification par groupe de jeu (seuls les groupes utiles aux jeux demandes sont exiges)
        with open(self.xdata, "rb") as f:
            a = f.read()
        n = struct.unpack_from("<I", a, 4)[0]
        if a[:4] != b"AFS\0" or n != 553:
            raise Echec("X_DATA.BIN : archive AFS inattendue (%r, %d entrees au lieu de 553)" % (a[:4], n))
        toc = [struct.unpack_from("<II", a, 8 + 8 * i) for i in range(n)]
        requis = sorted({g for j in self.jeux for g in GROUPES_REQUIS[j]})
        for g, (d, fn, md5) in REF_GROUPES.items():
            h = hashlib.md5()
            for i in range(d, fn):
                o, s = toc[i]; h.update(a[o:o + s])
            m = h.hexdigest()
            if m == md5: self.log("groupe %-4s (e%d-e%d) : conforme" % (g, d, fn - 1))
            elif g in requis:
                self.log("groupe %-4s (e%d-e%d) : DIFFERENT (%s), requis pour %s" % (g, d, fn - 1, m, ",".join(self.jeux)), "!! ")
                ok = False
            else:
                self.log("groupe %-4s (e%d-e%d) : different, inutilise pour ces jeux" % (g, d, fn - 1))
        if not ok:
            if not self.a.iso_differente:
                raise Echec("ISO differente de la reference (autre version, ISO modifiee ou corrompue). Il faut "
                            "l'ISO USA d'origine de Street Fighter Alpha Anthology (SLUS-21317). --iso-differente "
                            "force la suite (resultats non garantis).")
            self.log("ISO differente de la reference : suite forcee (--iso-differente)", "!! ")
        return [self.xdata]

    def e_afs(self):
        os.makedirs(self.ext, exist_ok=True)
        spec = dict(cwd=self.ext, sys_path=[self.O["extraction"]], argv=["extract_anthology.py"],
                    patchs=[["extract_anthology", "PATH", self.xdata], ["extract_anthology", "OUTDIR", self.ext]],
                    module="extract_anthology")
        self.lance("afs", spec, self.env())
        m = md5_octets(open(os.path.join(self.ext, "manifest.csv"), "rb").read().replace(b"\r\n", b"\n"))
        # (la variante « All Unlocked » change la taille de e203 : manifeste different, groupes utiles identiques)
        self.log("manifest.csv : %s %s" % (m, "conforme" if m == REF_MANIFESTE else
                 "different de celui de l'ISO d'origine (%s) : les groupes ont ete verifies a l'etape iso" % REF_MANIFESTE),
                 "   " if m == REF_MANIFESTE else "!! ")
        return [os.path.join(self.ext, f) for f in os.listdir(self.ext) if os.path.isfile(os.path.join(self.ext, f))]

    def modules_voulus(self):
        mods = {JEUX[j]["module"] for j in self.jeux}
        if "upper" in self.jeux or "hyper" in self.jeux: mods.add("ro3")   # MAX_DEMO Upper relit ro3 ; banques communes
        if "hyper" in self.jeux: mods.add("ro5")      # gfx_upper (Upper's extended ROM, start of Hyper's), Hyper alone too
        if not self.a.sans_flux: mods.add("ro9")                            # table du lecteur de flux (= ro3 = ro5)
        if self.decors(): mods.add("ro2")         # (decors) convertisseur des decors SFA2 (tables qui se chevauchent)
        return sorted(mods)

    def jeux_gfx(self):
        """games whose gfx_ step runs: the games built, plus Upper before Hyper when Hyper is built without it
        (gfx_hyper starts from Upper's extended ROM, hsfa_gfx.bin of gfx_upper ; no Upper archive is made then)"""
        g = [j for j in self.jeux if j != "hyperarcade"]
        if "hyper" in g and "upper" not in g: g.insert(g.index("hyper"), "upper")
        return g

    def e_module(self, m):
        os.makedirs(self.dec, exist_ok=True)
        code = ("import os\nfrom mwo3_codec import decompress\n"
                "d = decompress(open(os.path.join(%r, %r + '_usa_prog68k.mwo3'), 'rb').read())\n"
                "open(os.path.join(%r, %r + '_usa_prog68k.bin'), 'wb').write(d)\n"
                "print(%r, len(d))\n") % (self.ext, m, self.dec, m, m)
        self.lance("module_" + m, dict(cwd=self.dec, sys_path=[self.O["mwo3"]], argv=["mwo3"], code=code), self.env())
        p = os.path.join(self.dec, m + "_usa_prog68k.bin"); h = md5_fichier(p)
        self.log("module %s : md5 %s %s" % (m, h, "conforme" if h == REF_MODULES[m] else "DIFFERENT"),
                 "   " if h == REF_MODULES[m] else "!! ")
        if h != REF_MODULES[m] and not self.a.iso_differente: raise Echec("module %s different" % m)
        return [p]

    def e_arcade(self):
        """ROM graphique CPS2 de SFA3 (banques.py : codes des tuiles = indices dans cette ROM ; archives FBNeo).
        Sans --arcade : reconstruite depuis l'ISO (rom_iso.py, HANDOFF §45). Avec --arcade : celle de l'utilisateur."""
        os.makedirs(self.arcade, exist_ok=True)
        if not self.a.arcade:
            return self.e_arcade_iso()
        trouve = {}
        # noms acceptes : sz3.13m (MAME ancien, FBNeo) ou sz3.13 (sets MAME recents) ; le md5 est controle ensuite
        alias = lambda n: (n, n[:-1]) if n.endswith("m") else (n,)
        for src in (self.a.arcade or []):
            if os.path.isdir(src):
                for n in REF_ARCADE_GFX:
                    for a in alias(n):
                        p = os.path.join(src, a)
                        if n not in trouve and os.path.exists(p): trouve[n] = open(p, "rb").read()
            elif zipfile.is_zipfile(src):
                with zipfile.ZipFile(src) as z:
                    noms = {os.path.basename(i.filename).lower(): i for i in z.infolist()}
                    for n in REF_ARCADE_GFX:
                        for a in alias(n):
                            if n not in trouve and a in noms: trouve[n] = z.read(noms[a])
        manque = [n for n in REF_ARCADE_GFX if n not in trouve and not os.path.exists(os.path.join(self.arcade, n))]
        if manque:
            raise Echec("ROM graphique d'arcade de SFA3 manquante (%s). Donner --arcade <sfa3.zip ou dossier> "
                        "(fichiers sz3.13m a sz3.20m de sa propre copie de Street Fighter Alpha 3)." % ", ".join(manque))
        out = []
        for n, md5 in REF_ARCADE_GFX.items():
            p = os.path.join(self.arcade, n)
            if n in trouve:
                if md5_octets(trouve[n]) != md5: raise Echec("%s : md5 %s, attendu %s" % (n, md5_octets(trouve[n]), md5))
                open(p, "wb").write(trouve[n])
            out.append(p)
        open(os.path.join(self.arcade, "phoenix.key"), "wb").write(PHOENIX_KEY)
        self.log("ROM graphique d'arcade : 8 fichiers conformes ; phoenix.key generee (20 x $FF)")
        return out + [os.path.join(self.arcade, "phoenix.key")]

    def e_arcade_iso(self):
        U = self.O["untranspile"]
        code = ("import sys, rom_iso\nT, st = rom_iso.reconstruit(%r, %r)\nmd5 = rom_iso.ecrit(T, %r)\n"
                "for n in rom_iso.FICHIERS: print(md5[n], n)\n") % (
                    self.xdata, os.path.join(self.ext, "manifest.csv"), self.arcade)
        spec = dict(cwd=self.arcade, sys_path=[CONSTR, U, os.path.dirname(U.rstrip("/"))], argv=["rom_iso.py"], code=code)
        self.lance("arcade", spec, self.env(), python=self.python_numpy())
        out = []
        for n, md5 in REF_ISO_GFX.items():
            p = os.path.join(self.arcade, n); h = md5_fichier(p); out.append(p)
            ref = REF_ARCADE_GFX[n]
            self.log("%s : %s %s" % (n, h, "= arcade" if h == ref else ("reconstruction conforme (quarts 0-1 : autre ordre "
                     "que l'arcade)" if h == md5 else "DIFFERENT de la reconstruction de reference")),
                     "!! " if h not in (md5, ref) else "   ")
        open(os.path.join(self.arcade, "phoenix.key"), "wb").write(PHOENIX_KEY)
        self.log("ROM graphique reconstruite depuis l'ISO (rom_iso.py) ; phoenix.key generee (20 x $FF)")
        return out + [os.path.join(self.arcade, "phoenix.key")]

    def e_son_sfa3(self):
        out = self.roms("sfa3"); os.makedirs(out, exist_ok=True)
        U = self.O["untranspile"]
        code = ("import os, gen_son\nz, q = gen_son.lire('ro3')\n"
                "for n, d in gen_son.decoupe(z, q).items():\n"
                "    open(os.path.join(%r, n), 'wb').write(d); print(n, len(d))\n") % out
        spec = dict(cwd=out, sys_path=[U], argv=["gen_son.py", "ro3", out], code=code,
                    patchs=[["gen_son", "XDATA", self.xdata], ["gen_son", "EXTRACT", self.ext + os.sep],
                            ["gen_son", "ARCADE", self.arcade + os.sep]])
        self.lance("son_sfa3", spec, self.env())
        res = []
        for n, md5 in REF_SON_SFA3.items():
            p = os.path.join(out, n); h = md5_fichier(p); res.append(p)
            self.log("%s : %s %s" % (n, h, "= arcade" if h == md5 else "DIFFERENT de l'arcade"), "   " if h == md5 else "!! ")
        return res

    def e_son_upper(self):
        out = os.path.join(self.W, "agent_son_ro5", "hybride", "roms_hybride"); os.makedirs(out, exist_ok=True)
        U = self.O["untranspile"]
        spec = dict(cwd=out, sys_path=[U, self.O["son_hybride"]], argv=["gen_hybride.py", out], module="gen_hybride",
                    patchs=[["gen_son", "XDATA", self.xdata], ["gen_son", "EXTRACT", self.ext + os.sep],
                            ["gen_son", "ARCADE", self.arcade + os.sep],
                            ["gen_hybride", "ARCADE", self.arcade + os.sep],
                            ["z80son", "X", self.ext + os.sep]])
        self.lance("son_upper", spec, self.env())
        res = []
        for n, md5 in REF_SON_UPPER.items():
            p = os.path.join(out, n); h = md5_fichier(p); res.append(p)
            self.log("%s : %s %s" % (n, h, "conforme" if h == md5 else "DIFFERENT de la reference du 2026-10-04"),
                     "   " if h == md5 else "!! ")
        return res

    # ---- (hyper_parade, ticket n° 1) sons propres au portage PS2 (parade, custom combo, Cammy ALPHA…) : ROM son d'Hyper ----
    def son_hyper_dossier(self):
        return os.path.join(self.W, "agent_son_ro5", "hybride", "roms_hyper")

    def e_sons_ps2(self):
        """ROM son d'Hyper : copie de la ROM hybride d'Upper + sons propres au portage PS2, tirés du X_DATA de l'utilisateur
        (sons_ps2.py : parade 027C / 077C, custom combo 027D / 077D, 0245, Sagat, Birdie, Cammy ALPHA).
        HSFA_SONS_PS2=0 : copie identique de l'hybride."""
        base = os.path.join(self.W, "agent_son_ro5", "hybride", "roms_hybride"); out = self.son_hyper_dossier()
        os.makedirs(out, exist_ok=True)
        argv = ["sons_ps2.py", "--base", base, "--sortie", out, "--xdata", self.xdata,
                "--manifeste", os.path.join(self.ext, "manifest.csv"), "--journal", os.path.join(out, "sons_ps2.log")]
        self.lance("sons_ps2", dict(cwd=out, sys_path=[self.O["son_hyper"], self.O["son_hybride"]], argv=argv,
                                    code="import sys\nsys.argv = %r\nimport sons_ps2\nsons_ps2.main()\n" % argv),
                   self.env(HSFA_DEPOT=DEPOT, HSFA_SONS_PS2=os.environ.get("HSFA_SONS_PS2", "1")), python=self.python_numpy())
        res = []
        for n in REF_SON_UPPER:
            p = os.path.join(out, n); res.append(p)
            self.log("%s (Hyper) : %s %s" % (n, md5_fichier(p), "= hybride" if md5_fichier(p) == REF_SON_UPPER[n]
                                                     else "hybride + sons PS2 seuls"))
        return res

    # ---- (sons_ps2_upper) les mêmes sons PS2 seuls pour Upper et Upper MAX : provocation de Dee Jay 057D, Birdie 040F ----
    def son_upper_dossier(self):
        """ROM son d'Upper : hybride + sons PS2 seuls (docs/rapports/SONS-PS2-UPPER.md)"""
        return os.path.join(self.W, "agent_son_ro5", "hybride", "roms_upper")

    def son_uppermax_dossier(self):
        """ROM son d'Upper MAX : ROM son MAX + les mêmes sons"""
        return os.path.join(self.W, "agent_son_max", "roms_son_max_ps2")

    def sons_ps2_jeu(self, etape, jeu, base, out, ref, nom):
        """sons_ps2.py --jeu JEU : copie de la ROM son BASE + sons propres au portage PS2 tirés du X_DATA de
        l'utilisateur, écrite dans OUT ; HSFA_SONS_PS2=0 : copie identique de BASE"""
        os.makedirs(out, exist_ok=True)
        argv = ["sons_ps2.py", "--base", base, "--sortie", out, "--xdata", self.xdata, "--jeu", jeu,
                "--manifeste", os.path.join(self.ext, "manifest.csv"), "--journal", os.path.join(out, "sons_ps2.log")]
        self.lance(etape, dict(cwd=out, sys_path=[self.O["son_hyper"], self.O["son_hybride"]], argv=argv,
                               code="import sys\nsys.argv = %r\nimport sons_ps2\nsons_ps2.main()\n" % argv),
                   self.env(HSFA_DEPOT=DEPOT, HSFA_SONS_PS2=os.environ.get("HSFA_SONS_PS2", "1")), python=self.python_numpy())
        res = []
        for n in ref:
            p = os.path.join(out, n); res.append(p)
            self.log("%s (%s) : %s %s" % (n, nom, md5_fichier(p), "= base" if md5_fichier(p) == ref[n] else "base + sons PS2 seuls"))
        return res

    def e_sons_ps2_upper(self):
        """ROM son d'Upper : hybride + Birdie 040F / 090F et provocation de Dee Jay 057D / 0A7D (sons_ps2.py --jeu upper).
        HSFA_SONS_PS2=0 : copie identique de l'hybride."""
        return self.sons_ps2_jeu("sons_ps2_upper", "upper", os.path.join(self.W, "agent_son_ro5", "hybride", "roms_hybride"),
                                 self.son_upper_dossier(), REF_SON_UPPER, "Upper")

    def e_sons_ps2_uppermax(self):
        """ROM son d'Upper MAX : ROM son MAX (son_uppermax) + les mêmes sons (sons_ps2.py --jeu uppermax).
        HSFA_SONS_PS2=0 : copie identique de la ROM son MAX."""
        return self.sons_ps2_jeu("sons_ps2_uppermax", "uppermax", os.path.join(self.W, "agent_son_max", "roms_son_max_pas"),
                                 self.son_uppermax_dossier(), REF_SON_MAX, "Upper MAX")

    def e_sons_ps2_hypermax(self):
        """(L1 of the MAX integration, decision D2) sound ROM of the future Hyper + Arcade driver WITH the MAX characters:
        MAX sound ROM (son_uppermax, before sons_ps2 --jeu uppermax) + Hyper's 21 PS2 sounds with their pieces at 0x2A000
        (sons_ps2.py --jeu hypermax). Wired to no package in L1: runs only when asked for by name
        (HSFA_ETAPES_PLUS=sons_ps2_hypermax). --jeu hyper (Hyper, graft without MAX) is unchanged."""
        return self.sons_ps2_jeu("sons_ps2_hypermax", "hypermax", os.path.join(self.W, "agent_son_max", "roms_son_max_pas"),
                                 os.path.join(self.W, "agent_son_max", "roms_son_max_hyper_ps2"), REF_SON_MAX, "Hyper + Arcade MAX")

    def e_prog(self, jeu):
        J = JEUX[jeu]; W = self.travail(jeu); os.makedirs(W, exist_ok=True)
        U = self.O["untranspile"]
        patchs = self.patchs_communs(J["module"]); env = cles_jeu(jeu)
        if jeu == "hyper" and self.redirection():
            # redirection des voix (SON-HYPER-ROM.md §13) : le traducteur lit le module ro9 CORRIGE (profils.EXTRACT ;
            # census garde le module d'origine, comme la livraison v151) et sert le bloc $E70000 (HSFA_SON_DONNEES)
            patchs.append(["profils", "EXTRACT", self.modules_son])
            env["HSFA_SON_DONNEES"] = os.path.join(self.modules_son, "son_donnees_ro9.bin")
        spec = dict(cwd=W, sys_path=[U, self.O["mwo3"]], argv=["mame_test.py"], module="mame_test",
                    patchs=patchs, neutraliser_listdir=os.path.join("work", "mame", "roms", "sfa3ud"))
        # MEMMODE=cps2 avant tout import de translate (census, remplace ci-dessus, l'importe avant mame_test)
        self.lance("prog_" + jeu, spec, self.env(MODULE=J["module"], TRAVAIL=W, XDATA=self.xdata, ANIM_CACHE=self.anims,
                                                 MEMMODE="cps2", **env))
        roms = self.roms(jeu)
        out = [os.path.join(roms, n) for n in PRG]
        out += [os.path.join(W, f) for f in sorted(os.listdir(W)) if f.startswith("ext_")]
        out += [os.path.join(W, f) for f in ("carte_image.txt", "chutes.json", "audit_exacts.txt") if os.path.exists(os.path.join(W, f))]
        self.log("%s : sz3ud.03c md5 %s" % (jeu, md5_fichier(out[0])))
        return out

    # ---- son d'Hyper : redirection des voix par version + table du rejeu (SON-HYPER-ROM.md §12-13) ----------------
    def table_rejeu_externe(self):
        """table du rejeu donnee (traces QSound de SFA1 / SFA2, hors depot) : --rejeu-table, sinon
        tools/son-hyper/rejeu/hsfa_rejeu_table.txt si elle est la ; None sinon"""
        if self.a.rejeu_table: return os.path.abspath(self.a.rejeu_table)
        p = os.path.join(self.O["son_hyper"], "rejeu", "hsfa_rejeu_table.txt")
        return p if os.path.exists(p) else None

    def table_rejeu_iso(self):
        """table du rejeu recreee depuis l'ISO (etape rejeu_iso) : Hyper construit, sans table donnee ni
        --sans-redirection"""
        if "hyper" not in self.jeux or self.table_rejeu_externe() or self.a.sans_redirection: return None
        return os.path.join(self.cache, "rejeu_iso", "hsfa_rejeu_table.txt")

    def table_rejeu_source(self):
        """table du rejeu : la table donnee (prioritaire), sinon celle de l'ISO (faite par l'etape rejeu_iso, avant
        son_hyper : connue des le plan) ; None sinon"""
        return self.table_rejeu_externe() or self.table_rejeu_iso()

    def e_rejeu_iso(self):
        """table du rejeu recreee depuis l'ISO : les pilotes son de SFA1 / SFA2 (X_DATA e221 / e250) tournent hors
        ligne (tools/son-hyper/rejeu_iso : hsfa_rejeu_iso, Z80 de z80.h), leurs ecritures QSound font la table"""
        table = self.table_rejeu_iso(); d = os.path.dirname(table); os.makedirs(d, exist_ok=True)
        argv = ["gen_rejeu_iso.py", "--xdata", self.xdata, "--sortie", table, "--travail", d]
        self.lance("rejeu_iso", dict(cwd=d, sys_path=[os.path.join(self.O["son_hyper"], "rejeu_iso")], argv=argv,
                                     code="import gen_rejeu_iso\ngen_rejeu_iso.main(%r)\n" % argv[1:]), self.env())
        self.log("table du rejeu recreee depuis l'ISO : %s (%d o)" % (os.path.relpath(table, self.S), os.path.getsize(table)))
        return [table]

    def redirection(self):
        """redirection des voix d'Hyper : seulement avec la table du rejeu (sans elle, les codes $2000+ / $4000+
        n'auraient pas de son : Hyper garde alors les voix SFA3) ; --sans-redirection la coupe"""
        return not self.a.sans_redirection and self.table_rejeu_source() is not None

    def e_son_hyper(self):
        """module ro9 corrige + bloc de donnees $E70000 (gen_redirection.py, depuis le module extrait de l'ISO) ;
        table du rejeu completee de la section des cris par version"""
        red = os.path.join(self.cache, "son_hyper"); os.makedirs(red, exist_ok=True)
        os.makedirs(self.modules_son, exist_ok=True)
        src = self.table_rejeu_source()
        argv = ["gen_redirection.py", "--module", os.path.join(self.dec, "ro9_usa_prog68k.bin"), "--sortie", red,
                "--voix-arcade", "non",          # = livraison v151 : le paquet applique ensuite voix_arcade.tsv
                "--ids", os.path.join(self.O["son_hyper"], "ids_102.tsv"),
                "--correspondance", os.path.join(self.O["son_hyper"], "correspondance.tsv")]
        table = os.path.join(red, "hsfa_rejeu_table.txt")
        if os.path.exists(table): os.remove(table)
        if src: argv += ["--table-rejeu", src, "--table-sortie", table]
        self.lance("son_hyper", dict(cwd=red, sys_path=[self.O["son_hyper"]], argv=argv,
                                     code="import gen_redirection\ngen_redirection.main(%r)\n" % argv[1:]), self.env())
        out = []
        for n, f in (("ro9_usa_prog68k.bin", "ro9_usa_prog68k_son.bin"), ("son_donnees_ro9.bin", "donnees.bin")):
            p = os.path.join(self.modules_son, n)
            shutil.copyfile(os.path.join(red, f), p); h = md5_fichier(p); out.append(p)
            self.log("%s : %s %s" % (n, h, "conforme (v151)" if h == REF_SON_HYPER[n] else "DIFFERENT de la v151"),
                     "   " if h == REF_SON_HYPER[n] else "!! ")
        if src:
            self.log("table du rejeu : %s + cris par version -> %s (%d o)" % (src, os.path.relpath(table, self.S),
                                                                          os.path.getsize(table)))
            out.append(table)
        if self.redirection():
            self.log("redirection des voix d'Hyper : active (module corrige + bloc $E70000 + table du rejeu)")
        else:
            self.log("redirection des voix d'Hyper : INACTIVE (%s) : Hyper garde les voix SFA3"
                     % ("--sans-redirection" if self.a.sans_redirection else "pas de table du rejeu"), "!! ")
        return out

    def patchs_banques(self, jeu):
        W = self.travail(jeu); B = os.path.join(W, "banques")
        return self.patchs_communs(JEUX[jeu]["module"]) + [
            ["census", "RO3", os.path.join(self.dec, JEUX[jeu]["module"] + "_usa_prog68k.bin")],
            ["banques", "MANIF", os.path.join(self.ext, "manifest.csv")],
            ["banques", "XDATA", self.xdata],
            ["banques", "ROMDIR", self.arcade],
            ["banques", "OUT", B], ["banques", "MOD.out", B]]

    def plans_fenetre(self):
        """tables plan1/plan2 : preferer les codes de la fenetre que le banc / FBNeo honorent (banques.py,
        HSFA_PLANS_FENETRE). auto = oui pour la ROM reconstruite depuis l'ISO, non avec --arcade (tables = banc)."""
        v = self.a.plans_fenetre
        return (not self.a.arcade) if v == "auto" else v == "oui"

    def ombre_codes(self):
        """(ombre_iso) HSFA_OMBRE_CODES (defaut 1) : hsfa_gfx.py place les tuiles d'ombre des persos ZERO d'Hyper aux codes
        que le patch FBNeo 0011 rend transparents (50888-5088A) ; sans effet avec --arcade (elles y sont deja)."""
        return "0" if os.environ.get("HSFA_OMBRE_CODES", "1") == "0" else "1"

    def e_gfx(self, jeu):
        J = JEUX[jeu]; W = self.travail(jeu); U = self.O["untranspile"]
        os.makedirs(W, exist_ok=True)             # (Hyper without Upper) gfx_upper without prog_upper, which creates W
        py = self.python_numpy()
        env = self.env(MODULE=J["module"], TRAVAIL=W, XDATA=self.xdata, ANIM_CACHE=self.anims)
        if self.plans_fenetre():                  # banques.py plans : codes dans la fenetre du plan d'abord (BUILD.md)
            env["HSFA_PLANS_FENETRE"] = "1"
        sp = [U, self.O["mwo3"]]
        for d in ("banques", "banques_hx"):        # dossiers propres (aucune table d'une version precedente) ; hsfa_gfx.py
            if os.path.isdir(os.path.join(W, d)): shutil.rmtree(os.path.join(W, d))   # est idempotent depuis le 2026-10-10
        for args in (["tout"], [str(J["b32"])], ["plans"]):
            self.lance("gfx_" + jeu, dict(cwd=W, sys_path=sp, argv=["banques.py"] + args, module="banques",
                                          patchs=self.patchs_banques(jeu)), env, python=py)
        # (patch FBNeo 0025) SFA3 : tuiles d'objets du portage absentes de la ROM d'arcade (fins) ajoutees telles quelles
        # en ROM etendue (hsfa_gfx.py, codes $7F8C0+) ; SFA3_TUILES_PS2=0 : archive de v157 (sans hsfa_gfx.bin) a l'octet
        # (patch FBNeo 0026) + tuiles 32x32 de scroll3 du portage (hsfa_gfx_s3.bin) ; SFA3_TUILES_S3=0 : archive de v158
        if jeu == "sfa3" and os.environ.get("SFA3_TUILES_PS2", "1") != "0":
            self.lance("gfx_" + jeu, dict(cwd=W, sys_path=sp, argv=["hsfa_gfx.py"], module="hsfa_gfx",
                                          patchs=self.patchs_banques(jeu)),
                       dict(env, SFA3_TUILES_S3=os.environ.get("SFA3_TUILES_S3", "1")), python=py)
        if jeu in ("upper", "hyper"):
            env2 = dict(env)
            if jeu == "hyper":                      # ROM etendue d'Upper reprise en tete (HANDOFF §133)
                env2["HSFA_GFX_BASE"] = os.path.join(self.travail("upper"), "hsfa_gfx.bin")
                # (ombre_iso) ombres ZERO aux codes du coeur 0011 (hsfa_gfx.py) ; HSFA_OMBRE_CODES=0 : sortie d'avant
                env2["HSFA_OMBRE_CODES"] = self.ombre_codes()
            self.lance("gfx_" + jeu, dict(cwd=W, sys_path=sp, argv=["hsfa_gfx.py"], module="hsfa_gfx",
                                          patchs=self.patchs_banques(jeu)), env2, python=py)
            self.lance("gfx_" + jeu, dict(cwd=W, sys_path=sp, argv=["hsfa_plans.py"], module="hsfa_plans",
                                          patchs=self.patchs_banques(jeu)), env, python=py)
        out = []
        for d in ("banques", "banques_hx"):
            p = os.path.join(W, d)
            if os.path.isdir(p): out += [os.path.join(p, f) for f in sorted(os.listdir(p))]
        out += [os.path.join(W, f) for f in ("hsfa_gfx.bin", "hsfa_gfx_s3.bin", "hsfa_plans.bin") if os.path.exists(os.path.join(W, f))]
        return out

    def e_paquet(self, jeu):
        J = JEUX[jeu]
        roms = self.roms(jeu)
        for n in list(REF_ARCADE_GFX) + ["phoenix.key"]:      # ROM graphique + cle a cote du programme traduit
            d = os.path.join(roms, n)
            if os.path.lexists(d): os.remove(d)
            shutil.copyfile(os.path.join(self.arcade, n), d)
        dest = os.path.join(self.S, "archives"); os.makedirs(dest, exist_ok=True)
        spec = dict(cwd=dest, sys_path=[self.O["paquet"]], argv=["paquet_fbneo.py", J["paquet"]],
                    code="import paquet_fbneo\npaquet_fbneo.construit(%r)\n" % J["paquet"])
        # archives deterministes (SOURCE_DATE_EPOCH : dates fixes) et liste explicite des fichiers du jeu (HSFA_STRICT)
        self.lance("paquet_" + jeu, spec, self.env(HSFA_WORK=self.W, HSFA_SORTIE=dest, HSFA_STRICT="1",
                                                    SOURCE_DATE_EPOCH=self.a.date_source, **self.env_paquet()), nice=False)
        return [self.publie(os.path.join(dest, J["zip"] + ".zip"))]

    def publie(self, z):
        """archive construite dans hsfa-travail/archives -> racine de la sortie (son <jeu>_sources.txt reste au travail)"""
        d = os.path.join(self.A, os.path.basename(z))
        os.replace(z, d)
        return d

    def env_paquet(self):
        """membres lus sur place par le coeur (paquet_fbneo.py) : flux musique (Upper, Hyper ; Ogg Vorbis par defaut,
        decision D6), rejeu SFA1 / SFA2 (Hyper, table donnee ou recreee depuis l'ISO) ; sources = l'ISO de l'utilisateur"""
        e = dict(HSFA_XDATA=self.xdata, HSFA_OGG_CACHE=os.path.join(self.cache, "flux_ogg"),
                 HSFA_FLUX_FORMAT=self.a.flux_format)
        if self.a.sans_flux:
            e["HSFA_SANS_FLUX"] = "1"
        else:
            src = os.path.abspath(self.a.anthology)
            e["HSFA_YDATA"] = os.path.join(src, "Y_DATA.BIN") if os.path.isdir(src) else src
            e["HSFA_FLUX_TABLE"] = os.path.join(self.O["flux"], "hsfa_flux_table.txt")
            e["HSFA_CODES_HYPER"] = os.path.join(self.O["flux"], "codes_musique_hyper.txt")
        if os.path.isdir(self.son_hyper_dossier()):     # (hyper_parade) ROM son d'Hyper (e_sons_ps2)
            e["HSFA_SON_HYPER"] = self.son_hyper_dossier()
        if os.path.isdir(self.son_upper_dossier()):     # (sons_ps2_upper) ROM son d'Upper (e_sons_ps2_upper)
            e["HSFA_SON_UPPER"] = self.son_upper_dossier()
        table = os.path.join(self.cache, "son_hyper", "hsfa_rejeu_table.txt")
        if self.redirection() and os.path.exists(table):
            e["HSFA_REJEU_TABLE"] = table       # table du rejeu completee (e_son_hyper)
        else:
            e["HSFA_SANS_REJEU"] = "1"          # sans table : archive sans rejeu (sons SFA3)
        return e

    def e_flux(self):
        """table code son -> flux ADX de Y_DATA pour le lecteur de flux du coeur FBNeo HSFA (dossier systeme de
        RetroArch : fbneo/hsfa/) ; la musique elle-meme reste dans l'ISO de l'utilisateur (ydata.txt -> ISO)."""
        out = os.path.join(self.S, "systeme", "fbneo", "hsfa"); os.makedirs(out, exist_ok=True)
        table = os.path.join(out, "hsfa_flux_table.txt")
        spec = dict(cwd=out, sys_path=[self.O["flux"], self.O["son_table"]], module="gen_table_flux",
                    argv=["gen_table_flux.py", "--module", "ro9", "--toc", "", "-o", table],
                    patchs=[["table_son", "DEC", os.path.join(self.dec, "%s_usa_prog68k.bin")],
                            ["gen_table_flux", "SON", self.O["son_table"]]])
        self.lance("flux", spec, self.env())
        open(os.path.join(out, "ydata.txt"), "wb").write(chemin_pour_coeur(os.path.abspath(self.a.anthology)) + b"\n")
        ref = os.path.join(self.O["flux"], "hsfa_flux_table.txt")
        if os.path.exists(ref):        # comparaison hors commentaires (durees lues dans Y_DATA par l'outil d'origine)
            code = lambda p: [l.split("#")[0].strip() for l in open(p) if l.strip() and not l.startswith("#")]
            a, b = code(table), code(ref)
            self.log("table de flux : %d codes, %s" % (len(a), "identique a la reference (hors commentaires)" if a == b
                     else "DIFFERENTE de %s" % ref), "   " if a == b else "!! ")
        return [table]

    # ---- hyperarcade (experimental) ---------------------------------------------------------------------------------
    def voix_greffe(self):
        """module d'Hyper de la greffe : 'corrige' (redirection des voix : voix par version, comme les zips livres) si la table du rejeu est la,
        sinon 'origine' (comme prog_hyper : Hyper garde les voix SFA3) ; HA_VOIX=corrige|origine force"""
        return os.environ.get("HA_VOIX") or ("corrige" if self.redirection() else "origine")

    def recette(self, nom):
        """une recette figee de la greffe : <HA_ETAT>/greffe/<nom> (interrupteurs de greffe_ha.py, une ligne)"""
        return open(os.path.join(self.O["greffe"], HA_ETAT, "greffe", nom), encoding="utf-8").read().strip()

    def vars_greffe(self, recette=HA_RECETTE):
        """interrupteurs de la greffe : HA_VARS, sinon la recette figee (<HA_ETAT>/greffe/<HA_RECETTE>)"""
        if os.environ.get("HA_VARS") is not None: return os.environ["HA_VARS"]
        ote = set(CLES) - cles_gardees()          # (HSFA_CLES) cles eteintes pour un essai
        return " ".join(kv for kv in self.recette(recette).split() if kv.partition("=")[0] not in ote)

    def releves_greffe(self):
        """releves de la greffe (journaux MAME d'Upper et d'Hyper, analyses : adresses et numeros seulement) : tableaux TSV
        du depot (tools/greffe-arcade/construction/releves_<HA_ETAT>, releves_tsv.py), ou --greffe-releves /
        HSFA_GREFFE_RELEVES (tableaux TSV ou fichiers d'origine). Sans eux, la greffe ne se construit pas."""
        r = self.a.greffe_releves or os.environ.get("HSFA_GREFFE_RELEVES") or \
            os.path.join(self.O["greffe"], "releves_" + HA_ETAT)
        if not os.path.isdir(os.path.join(r, "greffe", "traces")):
            raise Echec("hyperarcade : dossier des releves de la greffe manquant ou incomplet (--greffe-releves DOSSIER : "
                        "greffe/traces, greffe/donnees, eu ; voir tools/greffe-arcade/construction/LISEZMOI.md)")
        return os.path.abspath(r)

    def decors(self):
        """(decors) la greffe Hyper + Arcade de cette construction demande les lots des decors importes (DECORS_LOTS=1 dans
        sa recette, HA_RECETTE ou HA_VARS) : etape « decors » au plan, sinon rien (plan et sorties d'avant, a l'octet).
        La variante MAX (hyperarcademax) n'a pas de decors importes dans cette version : e_greffe_max s'arrete si sa
        recette en demande (HA_VARS remplace aussi sa base)"""
        return "hyperarcade" in self.jeux and decors_demandes(self.vars_greffe())

    def decors_lots(self):
        """(decors) dossier des lots produits par l'etape decors (DECORS_DONNEES de la greffe)"""
        return os.path.join(self.W, "decors", "lots")

    def decors_plan(self):
        """(decors) {jeu: (base 68K, premier $100, premier code OBJ)} des lots : decors_lots.LOTS de la greffe (code fige
        HA_ETAT), seule source de ces valeurs"""
        spec = importlib.util.spec_from_file_location("decors_lots", os.path.join(self.O["greffe"], HA_ETAT, "greffe", "decors", "decors_lots.py"))
        DL = importlib.util.module_from_spec(spec); spec.loader.exec_module(DL)
        return {jeu: (base, p100, code0) for jeu, _fam, base, _budget, p100, code0 in DL.LOTS}

    def e_decors(self):
        """(decors, P1 de la relecture E3) lots HSFADC01 des decors SFA1 / SFA2 importes, faits depuis l'ISO : extraction
        (tools/decors/sfa1-iso/extrait_sfa1.py, sfa2-iso/extrait_sfa2.py, depuis X_DATA), conversion
        (tools/decors/integration/convertit_decors.py --greffe, tables de numeros versees a cote), controle du format lu par le
        moteur d'Upper (verifie_lot_upper.py). Sortie : travail/decors/lots = les 6 fichiers que lit la greffe
        (<jeu>_lot.bin, <jeu>_obj.bin, <jeu>_plans.bin), passes par DECORS_DONNEES (cle HA_DECORS de greffe_ha.py)"""
        T = os.path.join(DEPOT, "tools", "decors"); I = os.path.join(T, "integration")
        R = os.path.join(self.W, "decors"); L = self.decors_lots(); py = self.python_numpy()
        lots = self.decors_plan()
        if os.path.isdir(R): shutil.rmtree(R)
        os.makedirs(L)
        for jeu in ("sfa1", "sfa2"):
            X = os.path.join(T, jeu + "-iso"); E = os.path.join(R, "extraction", jeu)
            self.lance("decors", dict(cwd=R, sys_path=[X, self.O["mwo3"], self.O["untranspile"]], module="extrait_" + jeu,
                                      argv=["extrait_%s.py" % jeu, "--xdata", self.xdata, "--sortie", E]), self.env(), python=py)
            base, p100, code0 = lots[jeu]
            argv = ["convertit_decors.py", jeu, E, L, "--greffe", "--base", "0x%X" % base, "--obj-code", "0x%X" % code0]
            if jeu == "sfa2": argv += ["--ro2", os.path.join(self.dec, "ro2_usa_prog68k.bin")]
            self.lance("decors", dict(cwd=R, sys_path=[I], module="convertit_decors", argv=argv), self.env(), python=py)
            shutil.copyfile(os.path.join(E, jeu + "_plans.bin"), os.path.join(L, jeu + "_plans.bin"))
            self.lance("decors", dict(cwd=R, sys_path=[I], module="verifie_lot_upper",
                                      argv=["verifie_lot_upper.py", jeu, os.path.join(L, jeu + "_lot.bin"), "%X" % base, "%X" % p100]),
                       self.env(), python=py)
        out = [os.path.join(L, "%s_%s.bin" % (j, q)) for j in ("sfa1", "sfa2") for q in ("lot", "obj", "plans")]
        for f in out: self.log("decors : %s md5 %s" % (os.path.basename(f), md5_fichier(f)))
        return out

    def e_greffe(self):
        """greffe_ha.py : code fige (HA_ETAT) + releves materialises dans cache/greffe_ha, entrees = sorties de cette
        construction ; resultat copie dans travail/greffe_arcade/constructions/<HA_NOM>/ (disposition de paquet_fbneo)"""
        G = self.O["greffe"]; nom = HA_NOM
        D = os.path.join(self.cache, "greffe_ha")
        if os.path.isdir(D): shutil.rmtree(D)
        ms = self.modules_son
        if self.voix_greffe() == "origine":           # module d'origine + bloc $E70000 (inutilise par ce module)
            ms = os.path.join(self.cache, "modules_son_origine"); os.makedirs(ms, exist_ok=True)
            shutil.copyfile(os.path.join(self.dec, "ro9_usa_prog68k.bin"), os.path.join(ms, "ro9_usa_prog68k.bin"))
            shutil.copyfile(os.path.join(self.modules_son, "son_donnees_ro9.bin"), os.path.join(ms, "son_donnees_ro9.bin"))
        cmd = [sys.executable, os.path.join(G, "greffe_ha.py"), "--dest", D, "--nom", nom,
               "--vars", self.vars_greffe(), "--code", os.path.join(G, HA_ETAT), "--releves", self.releves_greffe(),
               "HA_UT=" + self.O["untranspile"],
               "HA_EXTRACT=" + self.ext, "HA_ANIMS=" + self.anims, "HA_XDATA=" + self.xdata, "HA_MODULES_SON=" + ms,
               "HA_MAME_RO9=" + self.travail("hyper"), "HA_MAME_RO5=" + self.travail("upper")]
        self.avec_decors(cmd)
        if os.environ.get("HA_AUDIT") == "1": cmd.insert(2, "--audit")
        logp = os.path.join(self.S, "journaux", "greffe_hyperarcade.log"); t0 = time.time()
        with open(logp, "a", encoding="utf-8") as lg:
            lg.write("\n=== %s  %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(cmd))); lg.flush()
            r = subprocess.run((["nice", "-n", "19"] if os.name == "posix" else []) + cmd, env=self.env(),
                               stdout=lg, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        if r.returncode: raise Echec("greffe : echec (code %d), voir %s" % (r.returncode, logp))
        src = os.path.join(D, "outils", "greffe", "constructions", nom)
        dst = os.path.dirname(self.travail("hyperarcade"))
        if os.path.isdir(dst): shutil.rmtree(dst)
        shutil.copytree(src, dst, symlinks=True)
        self.log("greffe : %.0f s, voix %s (journal : %s)" % (time.time() - t0, self.voix_greffe(), os.path.relpath(logp, self.S)))
        out = [os.path.join(self.roms("hyperarcade"), n) for n in PRG]
        W = self.travail("hyperarcade")
        out += [os.path.join(W, f) for f in sorted(os.listdir(W)) if f.startswith("ext_")]
        out += [os.path.join(dst, f) for f in ("greffe.json", "assets.json", "greffe_donnees.bin", "ro9a_module.bin")]
        self.log("hyperarcade : sz3ud.03c md5 %s" % md5_fichier(out[0]))
        return out

    def avec_decors(self, cmd):
        """(decors) recette avec DECORS_LOTS=1 : lots de l'etape decors en cle HA_DECORS et DECORS_DONNEES=@HA_DECORS@ dans
        --vars (la marque est remplacee apres le decoupage des interrupteurs : chemins a espaces permis)"""
        i = cmd.index("--vars") + 1
        if decors_demandes(cmd[i]):
            if not os.path.isfile(os.path.join(self.decors_lots(), "sfa2_lot.bin")):
                raise Echec("greffe : la recette demande les lots des decors (DECORS_LOTS=1), etape decors non faite")
            cmd[i] += " DECORS_DONNEES=@HA_DECORS@"; cmd.append("HA_DECORS=" + self.decors_lots())
        return cmd

    def e_paquet_ha(self):
        roms = self.roms("hyperarcade")
        for n in list(REF_ARCADE_GFX) + ["phoenix.key"]:
            d = os.path.join(roms, n)
            if os.path.lexists(d): os.remove(d)
            shutil.copyfile(os.path.join(self.arcade, n), d)
        dest = os.path.join(self.S, "archives"); os.makedirs(dest, exist_ok=True)
        P = os.path.join(self.O["greffe"], HA_ETAT, "paquet")
        spec = dict(cwd=dest, sys_path=[P], argv=["paquet_fbneo.py", "ro9a"],
                    code="import paquet_fbneo\npaquet_fbneo.construit('ro9a')\n")
        self.lance("paquet_hyperarcade", spec, self.env(HSFA_WORK=self.W, HSFA_SORTIE=dest, HSFA_STRICT="1",
                   HSFA_OUTILS=os.path.join(DEPOT, "tools"), SOURCE_DATE_EPOCH=self.a.date_source,
                   HSFA_CONSTR=HA_NOM, **self.env_paquet()),
                   nice=False)
        return [self.publie(os.path.join(dest, "sfa3hahsfa.zip"))]

    # ---- (L2 of the MAX integration) hyperarcademax : graft WITH the MAX characters ------------------------------
    def greffe_ha(self, etape, dest, nom, vars_):
        G = self.O["greffe"]
        if os.path.isdir(dest): shutil.rmtree(dest)
        cmd = [sys.executable, os.path.join(G, "greffe_ha.py"), "--dest", dest, "--nom", nom, "--vars", vars_,
               "--code", os.path.join(G, HA_ETAT), "--releves", self.releves_greffe(), "HA_UT=" + self.O["untranspile"],
               "HA_EXTRACT=" + self.ext, "HA_ANIMS=" + self.anims, "HA_XDATA=" + self.xdata, "HA_MODULES_SON=" + self.modules_son,
               "HA_MAME_RO9=" + self.travail("hyper"), "HA_MAME_RO5=" + self.travail("upper")]
        logp = os.path.join(self.S, "journaux", etape + ".log")
        with open(logp, "a", encoding="utf-8") as lg:
            lg.write("\n=== %s  %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(cmd))); lg.flush()
            r = subprocess.run((["nice", "-n", "19"] if os.name == "posix" else []) + cmd, env=self.env(), stdout=lg, stderr=subprocess.STDOUT,
                               stdin=subprocess.DEVNULL)
        if r.returncode: raise Echec("%s : echec (code %d), voir %s" % (etape, r.returncode, logp))
        return os.path.join(dest, "outils", "greffe", "constructions", nom)

    def e_greffe_max(self):
        """(L2) 1. MAX base = the graft recipe + MAX_ZONES=1 (zones T4 / T5 declared, nothing posed : its map is the
        reference of the conversion) ; 2. prep_max_ro9.py (MAX code and data converted for this base, regenerated from
        the PSP ISO : never in the repository) ; 3. the graft with recipe HA_RECETTE_MAX + MAX_PREP / MAX_CACHE ;
        result copied to travail/greffe_arcade/constructions/<HA_ETAT>_max_fige (layout of paquet_fbneo.py ro9a_max)"""
        G = self.O["greffe"]; t0 = time.time()
        if decors_demandes(self.vars_greffe(HA_RECETTE_MAX_BASE)) or decors_demandes(self.recette(HA_RECETTE_MAX)):
            raise Echec("hyperarcademax : la variante MAX n'a pas de decors importes dans cette version (recette avec DECORS_LOTS=1 : "
                        "HA_VARS remplace aussi la base de la greffe MAX) ; construire hyperarcade sans MAX / the MAX variant has "
                        "no imported stages in this version")
        for x in (self.cache, self.max_donnees()):
            if " " in x: raise Echec("hyperarcademax : chemin avec une espace (--vars de greffe_ha.py) : %s" % x)
        base = self.greffe_ha("greffe_hyperarcademax", os.path.join(self.cache, "greffe_ha_maxbase"), HA_ETAT + "_maxbase",
                              self.vars_greffe(HA_RECETTE_MAX_BASE) + " MAX_ZONES=1")
        prep = os.path.join(self.cache, "max_prep_ro9")
        argv = ["prep_max_ro9.py", "--dest", prep, "--base", base, "--depot", DEPOT,
                "--rosette", os.path.join(self.max_donnees(), "depot", "max", "outils", "rosette_code"),
                "--cache-max", self.max_donnees(), "--upper", self.travail("upper"), "--extract", self.ext,
                "--anims", self.anims, "--xdata", self.xdata, "--eboot", os.path.join(self.psp, "BOOT.BIN"),
                "--pac", os.path.join(self.psp, "pac"), "--python", self.python_numpy()] + (["--vasm", self.vasm()] if self.vasm() else [])
        M = os.path.join(G, HA_ETAT, "greffe", "max")
        self.lance("greffe_hyperarcademax", dict(cwd=self.cache, sys_path=[M], argv=argv,
                   code="import sys\nsys.argv = %r\nimport prep_max_ro9\nprep_max_ro9.main()\n" % argv), self.env(), python=self.python_numpy())
        vm = self.recette(HA_RECETTE_MAX)
        vm += " MAX_PREP=%s MAX_CACHE=%s" % (os.path.join(prep, "outils_max", "ag", "prep"), os.path.join(self.max_donnees(), "fork"))
        src = self.greffe_ha("greffe_hyperarcademax", os.path.join(self.cache, "greffe_ha_max"), HA_ETAT + "_max_fige", vm)
        dst = os.path.dirname(self.travail("hyperarcademax"))
        if os.path.isdir(dst): shutil.rmtree(dst)
        shutil.copytree(src, dst, symlinks=True)
        out = [os.path.join(self.roms("hyperarcademax"), n) for n in PRG] + [os.path.join(dst, "hsfa_gfx_max.bin")]
        self.log("hyperarcademax : %.0f s, sz3ud.03c md5 %s" % (time.time() - t0, md5_fichier(out[0])))
        return out

    def e_paquet_hamax(self):
        roms = self.roms("hyperarcademax")
        for n in list(REF_ARCADE_GFX) + ["phoenix.key"]:
            d = os.path.join(roms, n)
            if os.path.lexists(d): os.remove(d)
            shutil.copyfile(os.path.join(self.arcade, n), d)
        dest = os.path.join(self.S, "archives"); os.makedirs(dest, exist_ok=True)
        P = os.path.join(self.O["greffe"], HA_ETAT, "paquet")
        spec = dict(cwd=dest, sys_path=[P], argv=["paquet_fbneo.py", "ro9a_max"],
                    code="import paquet_fbneo\npaquet_fbneo.construit('ro9a_max')\n")
        self.lance("paquet_hyperarcademax", spec, self.env(HSFA_WORK=self.W, HSFA_SORTIE=dest, HSFA_STRICT="1",
                   HSFA_OUTILS=os.path.join(DEPOT, "tools"), SOURCE_DATE_EPOCH=self.a.date_source,
                   HSFA_CONSTR_MAX=HA_ETAT + "_max_fige",
                   HSFA_SON_MAX=os.path.relpath(os.path.join(self.W, "agent_son_max", "roms_son_max_hyper_ps2"), self.W),
                   **self.env_paquet()), nice=False)
        return [self.publie(os.path.join(dest, "sfa3hamhsfa.zip"))]

    def e_max(self):
        if not self.a.max:
            self.log("pas d'ISO PSP (--psp-iso) : %s" % ("uppermax -> Upper SANS les persos MAX (sfa3uhsfa.zip, identique "
                     "a --jeux upper)" if self.uppermax else "etape MAX ignoree")); return []
        if not self.uppermax:
            self.log("ISO PSP donnee sans le jeu uppermax (--jeux ...,uppermax) : rien a faire"); return []
        self.log("persos MAX : etapes psp, max_donnees, son_uppermax, prog_uppermax, paquet_uppermax"); return []

    # ---- (script_uppermax) Upper MAX ------------------------------------------------------------------------------
    def _psp_region(self):
        sys.path.insert(0, OUTILS_UM)
        import psp_region
        return psp_region

    def e_psp(self):
        """ISO PSP : edition (PARAM.SFO : europeenne ou americaine), empreintes des fichiers lus, BOOT.BIN en
        disposition europeenne (americaine : code remis aux adresses europeennes) et pac des 4 persos dans cache/psp/"""
        PR = self._psp_region(); src = os.path.abspath(self.a.max); os.makedirs(os.path.join(self.psp, "pac"), exist_ok=True)
        if not os.path.isfile(src): raise Echec("ISO PSP introuvable : %s" % src)
        try:
            ident, v = PR.version(src)
        except PR.Refus as x:
            if getattr(PR, "RefusJapon", None) and isinstance(x, PR.RefusJapon): raise NonPrisEnCharge(str(x))
            raise Echec(str(x))
        self.log("ISO PSP : %s (%.0f Mo), DISC_ID %s : disque %s" % (src, os.path.getsize(src) / 1e6, ident, v["nom"]))
        ok = True; out = []
        try:
            boot, msg = PR.boot_eu(src, v)
        except PR.Refus as x:
            self.log(str(x), "!! "); ok = False
            boot, msg = PR.boot_eu(src, v, controle=False)
        self.log(msg)
        eb = os.path.join(self.psp, "BOOT.BIN"); open(eb + ".tmp", "wb").write(boot); os.replace(eb + ".tmp", eb); out.append(eb)
        for k, perso in PR.PERSOS:
            chemin = "%s/PL%s%s.PAC" % (PR.dossier(v), k, v["suffixe"]); taille, md5 = PR.PL_MD5[k]
            try:
                d = PR.iso_psp.lit(src, chemin)
            except KeyError:
                self.log("%s : absent de l'ISO" % chemin, "!! "); ok = False; continue
            m = md5_octets(d)
            if m != md5 or len(d) != taille:
                self.log("%s (%s) : md5 %s (%d o), attendu %s (%d o)" % (chemin, perso, m, len(d), md5, taille), "!! "); ok = False
            p = os.path.join(self.psp, "pac", "pl%s_e.pac" % k); open(p + ".tmp", "wb").write(d); os.replace(p + ".tmp", p); out.append(p)
        if not ok and not self.a.iso_differente:
            raise Echec("ISO PSP differente de la reference (ISO modifiee, patchee 16:9, ou corrompue) : il faut le disque "
                        "d'origine de SFA3 MAX, %s. --iso-differente force la suite (resultats non garantis)."
                        % " ou ".join(x["nom"] for x in PR.VERSIONS.values()))
        if self.a.psp_eboot:                 # EBOOT fourni a part : seulement s'il vaut BOOT.BIN (dump PPSSPP accepte)
            d = open(self.a.psp_eboot, "rb").read()
            if d[:4] == b"~PSP":
                raise Echec("%s : EBOOT CHIFFRE (en-tete ~PSP). Inutile : le BOOT.BIN de l'ISO est deja en clair ; "
                            "retirer --psp-eboot." % self.a.psp_eboot)
            if d[:4] != b"\x7fELF" or md5_octets(d[:v["boot"][0]]) != v["boot"][1]:
                raise Echec("%s : EBOOT different du BOOT.BIN de l'ISO (%s)" % (self.a.psp_eboot, v["nom"]))
            self.log("EBOOT fourni (%d o) = BOOT.BIN de l'ISO (+ %d o de fin, ignores)" % (len(d), len(d) - v["boot"][0]))
        self.log("ISO PSP : %d fichiers conformes (BOOT.BIN = EBOOT en clair, aucun dechiffrement)" % len(out))
        return out

    def max_donnees(self):
        return os.path.join(self.cache, "max_regen")

    def e_max_donnees(self):
        """cache MAX v2 (converti/, fork/, s/ + sources .s de rosette_code) regenere depuis l'ISO PSP par les outils de
        max/ (regen_max.py) ; tables apprises sur le programme d'arcade versionnees dans max/ (aucun programme d'arcade)"""
        R = self.max_donnees(); os.makedirs(R, exist_ok=True)
        argv = ["regen_max.py", "--dest", R, "--sortie", self.S, "--psp-iso", os.path.abspath(self.a.max), "--depot", DEPOT,
                "--gfx", self.arcade, "--parcours", os.path.join(OUTILS_UM, "parcours_max.json"),
                "--traduire-acteurs", os.path.join(OUTILS_UM, "traduire_2b31.py"), "--g-max", "4DAAB",   # = max_cache.G_MAX
                "--python", self.python_numpy()]
        self.lance("max_donnees", dict(cwd=R, sys_path=[OUTILS_UM], argv=argv, code="import regen_max\nregen_max.main()\n"),
                   self.env(), python=self.python_numpy())
        rc = os.path.join(R, "depot", "max", "outils", "rosette_code")
        out = [os.path.join(rc, f) for f in sorted(os.listdir(rc)) if f.endswith(".s")]
        for d in ("converti", "fork", "s"):
            for racine, _, fs in os.walk(os.path.join(R, d)):
                out += [os.path.join(racine, f) for f in sorted(fs)]
        self.log("donnees MAX : %d fichiers (converti/, fork/, s/, sources .s)" % len(out))
        return out

    def e_son_uppermax(self):
        """ROM son MAX = ROM hybride d'Upper + voix / cris / voix d'Ingrid / sequence $2C (son/chaine_son.py) ; ecrit
        aussi commandes_voix_max.s et commandes_son_max.s a cote des sources MAX"""
        S = os.path.join(self.W, "agent_son_max"); R = self.max_donnees()
        os.makedirs(S, exist_ok=True)
        argv = ["chaine_son.py", "--cache", R, "--depot", DEPOT, "--hybride", os.path.join(self.W, "agent_son_ro5", "hybride", "roms_hybride"),
                "--extract", self.ext, "--sortie", S, "--equ", os.path.join(R, "depot", "max", "outils", "rosette_code"),
                "--python", self.python_numpy()]
        self.lance("son_uppermax", dict(cwd=S, sys_path=[os.path.join(OUTILS_UM, "son")], argv=argv,
                   code="import chaine_son\nchaine_son.main()\n"), self.env(), python=self.python_numpy())
        res = []
        for n, md5 in REF_SON_MAX.items():
            p = os.path.join(S, "roms_son_max_pas", n); h = md5_fichier(p); res.append(p)
            self.log("%s : %s %s" % (n, h, "= lot 2b31" if h == md5 else "DIFFERENT du lot 2b31"), "   " if h == md5 else "!! ")
        return res

    def vasm(self):
        """vasm n'est demandé que pour HSFA_ASM=vasm ou compare ; par défaut, l'assembleur hsfa_asm68k (tools/asm68k)
        est employé (même sortie à l'octet, Python seul, MIT)"""
        if os.environ.get("HSFA_ASM", "hsfa") not in ("vasm", "compare"):
            return None
        v = self.a.vasm or os.environ.get("HSFA_VASM") or shutil.which("vasmm68k_mot")
        if not v or not os.path.exists(v):
            raise Echec("vasm (vasmm68k_mot) introuvable : il assemble le code MAX (http://sun.hasenbraten.de/vasm/) ; --vasm CHEMIN")
        return v

    def zones_psp(self):
        """(max60) MAX_ZONES_PSP d'Upper MAX : celui de l'environnement s'il est pose (0 = max59), sinon UM_ZONES_PSP"""
        return os.environ.get("MAX_ZONES_PSP") or UM_ZONES_PSP

    def e_prog_uppermax(self):
        W = self.travail("uppermax"); os.makedirs(W, exist_ok=True)
        argv = ["um_prog.py", "--dest", W, "--upper", self.travail("upper"),
                "--extract", self.ext, "--anims", self.anims, "--xdata", self.xdata, "--cache-max", self.max_donnees(),
                "--rosette", os.path.join(self.max_donnees(), "depot", "max", "outils", "rosette_code"),
                "--eboot", os.path.join(self.psp, "BOOT.BIN"), "--pac", os.path.join(self.psp, "pac"), "--depot", DEPOT,
                "--python", self.python_numpy()] + (["--vasm", self.vasm()] if self.vasm() else [])
        for kv in sorted(cles_jeu("uppermax").items()): argv += ["--env", "%s=%s" % kv]
        self.log("uppermax : etat %s (MAX_ZONES_PSP=%s)" % (UM_ETAT if self.zones_psp() == UM_ZONES_PSP else "max59", self.zones_psp()))
        self.lance("prog_uppermax", dict(cwd=W, sys_path=[OUTILS_UM], argv=argv, code="import um_prog\num_prog.main()\n"),
                   self.env(MAX_ZONES_PSP=self.zones_psp()), python=self.python_numpy())
        B = os.path.join(W, "banc"); roms = self.roms("uppermax")
        out = [os.path.join(roms, n) for n in PRG] + [os.path.join(B, f) for f in sorted(os.listdir(B))
                                                       if f.startswith("ext_") or f == "max_plus_gfx.bin"]
        out += [os.path.join(B, "banques_hx", f) for f in sorted(os.listdir(os.path.join(B, "banques_hx")))]
        self.log("uppermax : sz3ud.03c md5 %s" % md5_fichier(out[0]))
        return out

    def e_paquet_uppermax(self):
        J = JEUX["uppermax"]; roms = self.roms("uppermax")
        for n in list(REF_ARCADE_GFX) + ["phoenix.key"]:
            d = os.path.join(roms, n)
            if os.path.lexists(d): os.remove(d)
            shutil.copyfile(os.path.join(self.arcade, n), d)
        dest = os.path.join(self.S, "archives"); os.makedirs(dest, exist_ok=True)
        spec = dict(cwd=dest, sys_path=[self.O["paquet"]], argv=["paquet_fbneo.py", J["paquet"]],
                    code="import paquet_fbneo\npaquet_fbneo.construit(%r)\n" % J["paquet"])
        W = self.travail("uppermax")
        self.lance("paquet_uppermax", spec, self.env(HSFA_WORK=self.W, HSFA_SORTIE=dest, HSFA_STRICT="1",
                   SOURCE_DATE_EPOCH=self.a.date_source, MAX_BANC=os.path.relpath(os.path.join(W, "banc"), self.W),
                   MAX_SON=os.path.relpath(self.son_uppermax_dossier(), self.W), SFA3MAX_CACHE=self.max_donnees(),
                   HSFA_MAX_CACHE_DIR=os.path.join(W, "outils_max", "ag", "untranspile"), **self.env_paquet()), nice=False)
        return [self.publie(os.path.join(dest, J["zip"] + ".zip"))]

    def e_empreintes(self):
        lignes = ["# Empreintes des ROM et archives produites par hsfa_build.py (%s)" % time.strftime("%Y-%m-%d %H:%M:%S"),
                  "# md5  taille  fichier"]
        cibles = []
        for j in self.jeux:
            r = self.roms(j)
            if os.path.isdir(r): cibles += [os.path.join(r, f) for f in sorted(os.listdir(r))]
            W = self.travail(j)
            if os.path.isdir(W):
                cibles += [os.path.join(W, f) for f in sorted(os.listdir(W)) if f.startswith("ext_") or f.startswith("hsfa_")]
        if self.uppermax and os.path.isdir(self.roms("uppermax")):
            r = self.roms("uppermax"); cibles += [os.path.join(r, f) for f in sorted(os.listdir(r)) if f in PRG]
        sh = os.path.join(self.W, "agent_son_ro5", "hybride", "roms_hybride")
        if "upper" in self.jeux and os.path.isdir(sh): cibles += [os.path.join(sh, f) for f in sorted(os.listdir(sh))]
        noms = sorted({J["zip"] for J in JEUX.values() if J.get("zip")} | {"sfa3hamhsfa"})   # nos archives seulement
        cibles += [os.path.join(self.A, n + ".zip") for n in noms]
        for p in cibles:
            if os.path.isfile(p):
                lignes.append("%s  %9d  %s" % (md5_fichier(p), os.path.getsize(p), os.path.relpath(p, self.S)))
        for p in cibles:                                  # contenu des archives (independant de la date du zip)
            if p.endswith(".zip") and os.path.isfile(p):
                with zipfile.ZipFile(p) as z:
                    for i in z.infolist():
                        if i.filename == "hsfa_info.txt": continue
                        lignes.append("%s  %9d  %s:%s" % (md5_octets(z.read(i)), i.file_size, os.path.relpath(p, self.S), i.filename))
        chem = os.path.join(self.S, "EMPREINTES.txt")
        open(chem, "w").write("\n".join(lignes) + "\n")
        self.log("empreintes : %d fichiers -> EMPREINTES.txt" % (len(lignes) - 2))
        if self.a.comparer:
            self.compare(self.a.comparer)
        return [chem]

    def compare(self, banc):
        """compare les ROM programme produites a celles d'un banc (<workspace>/work)"""
        for j in self.jeux:
            a = self.roms(j); b = os.path.join(banc, JEUX[j]["travail"], JEUX[j]["roms"], "sfa3ud")
            if not os.path.isdir(a) or not os.path.isdir(b): continue
            diff = [n for n in PRG if os.path.exists(os.path.join(a, n)) and
                    md5_fichier(os.path.join(a, n)) != md5_fichier(os.path.join(b, n))]
            self.log("comparaison %s avec %s : %s" % (j, b, "IDENTIQUES (8/8)" if not diff else "differences : " + ", ".join(diff)),
                     "   " if not diff else "!! ")

    # ---- table des etapes -------------------------------------------------------------------------------------------
    def etapes(self):
        U = self.O["untranspile"]; X = self.O["extraction"]; M = self.O["mwo3"]
        E = [("iso", [], [], self.e_iso, "verifier l'ISO (empreintes) et extraire X_DATA.BIN"),
             ("afs", ["iso"], [os.path.join(X, "extract_anthology.py")], self.e_afs,
              "carte AFS de X_DATA + extraction des entrees (extract_anthology.py)"),
             ] + [("module_" + m, ["afs"], [os.path.join(M, "mwo3_codec.py")], lambda m=m: self.e_module(m),
                   "decompresser le module %s (MWo3, mwo3_codec.py)" % m) for m in self.modules_voulus()]
        if "sfa3" in self.jeux:
            E.append(("son_sfa3", ["afs"], [os.path.join(U, "gen_son.py")], self.e_son_sfa3,
                      "ROM son de SFA3 depuis X_DATA (gen_son.py ro3)"))
        if "upper" in self.jeux or "hyper" in self.jeux:          # (Hyper reprend la ROM son hybride d'Upper)
            E.append(("son_upper", ["afs"], [os.path.join(U, "gen_son.py"), self.O["son_hybride"]], self.e_son_upper,
                      "ROM son hybride d'Upper (gen_hybride.py)"))
        if "hyper" in self.jeux or "hyperarcade" in self.jeux:   # (hyper_parade) sons PS2 seuls, ROM son d'Hyper (et d'Hyper + Arcade)
            E.append(("sons_ps2", ["son_upper", "afs"], [os.path.join(self.O["son_hyper"], "sons_ps2.py")],
                      self.e_sons_ps2, "sons propres au portage PS2 (parade, custom combo, Cammy ALPHA...) : ROM son "
                      "d'Hyper = hybride + sons tires du X_DATA (sons_ps2.py)"))
        if "upper" in self.jeux:          # (sons_ps2_upper) provocation de Dee Jay 057D, Birdie 040F (SONS-PS2-UPPER.md)
            E.append(("sons_ps2_upper", ["son_upper", "afs"], [os.path.join(self.O["son_hyper"], "sons_ps2.py")],
                      self.e_sons_ps2_upper, "sons propres au portage PS2 d'Upper (provocation de Dee Jay, Birdie) : ROM "
                      "son d'Upper = hybride + sons tires du X_DATA (sons_ps2.py --jeu upper)"))
        if "hyper" in self.jeux:
            sh = self.O["son_hyper"]
            if self.table_rejeu_iso():
                E.append(("rejeu_iso", ["iso"], [os.path.join(sh, f) for f in (
                          os.path.join("rejeu_iso", "gen_rejeu_iso.py"), os.path.join("rejeu_iso", "rejeu_iso.cpp"),
                          os.path.join("tests", "z80.h"), "gen_rejeu.py", "z80v105.py")], self.e_rejeu_iso,
                          "table du rejeu d'Hyper depuis l'ISO : pilotes son de SFA1 / SFA2 executes hors ligne "
                          "(gen_rejeu_iso.py, hsfa_rejeu_iso)"))
            E.append(("son_hyper", ["module_ro9"] + (["rejeu_iso"] if self.table_rejeu_iso() else []),
                      [os.path.join(sh, f) for f in ("gen_redirection.py", "gen_rejeu.py", "ids_102.tsv",
                      "correspondance.tsv")] + ([self.table_rejeu_externe()] if self.table_rejeu_externe() else []),
                      self.e_son_hyper, "redirection des voix d'Hyper : module ro9 corrige, bloc $E70000, table du rejeu "
                      "(gen_redirection.py)"))
        for j in [j for j in self.jeux if j != "hyperarcade"]:
            E.append(("prog_" + j, ["module_" + JEUX[j]["module"], "afs"] + (["son_hyper"] if j == "hyper" else []),
                      [U, M], lambda j=j: self.e_prog(j),
                      "programme 68K traduit de %s (mame_test.py, MODULE=%s)" % (j, JEUX[j]["module"])))
        # (place ici : son et programmes se construisent meme sans la ROM d'arcade)
        if self.a.arcade:
            E.append(("arcade", [], [], self.e_arcade, "ROM graphique d'arcade de SFA3 (--arcade) + phoenix.key"))
        else:
            E.append(("arcade", ["afs"], [os.path.join(CONSTR, "rom_iso.py"), os.path.join(U, "anthgfx.py"), os.path.join(U, "cps2rom.py"),
                                       os.path.join(os.path.dirname(U.rstrip("/")), "lz148778.py")],
                      self.e_arcade, "ROM graphique de SFA3 reconstruite depuis l'ISO (rom_iso.py) + phoenix.key"))
        for j in self.jeux_gfx():
            deps = ["module_" + JEUX[j]["module"], "afs", "arcade"] + (["gfx_upper"] if j == "hyper" else [])
            E.append(("gfx_" + j, deps, [U, M, os.path.dirname(U.rstrip("/"))], lambda j=j: self.e_gfx(j),
                      "tables de banques" + (" + ROM etendue + plans (hsfa_gfx/hsfa_plans)" if j != "sfa3" else "") + " de " + j))
        if self.decors():                          # (decors) lots des decors importes, seulement si la recette les demande
            T = os.path.join(DEPOT, "tools", "decors")
            E.append(("decors", ["afs", "module_ro2"],
                      arbre(os.path.join(T, "sfa1-iso")) + arbre(os.path.join(T, "sfa2-iso")) + arbre(os.path.join(T, "integration"))
                      + [os.path.join(self.O["mwo3"], "mwo3_codec.py"), os.path.join(self.O["untranspile"], "anthgfx.py"),
                         os.path.join(self.O["greffe"], HA_ETAT, "greffe", "decors", "decors_lots.py")], self.e_decors,
                      "lots des decors SFA1 / SFA2 importes depuis l'ISO (extrait_sfa1/2.py, convertit_decors.py, verifie_lot_upper.py)"))
        if "hyperarcade" in self.jeux:
            G = self.O["greffe"]
            E.append(("greffe_hyperarcade", ["module_ro5", "module_ro9", "afs", "son_hyper", "gfx_upper", "gfx_hyper"]
                      + (["decors"] if self.decors() else []),
                      [os.path.join(G, "greffe_ha.py"), os.path.join(G, "fige35.py"), os.path.join(G, "releves_tsv.py")]
                      + arbre(os.path.join(G, HA_ETAT)) + arbre(self.releves_greffe()),
                      self.e_greffe, "greffe du mode Arcade d'Upper dans Hyper (code fige %s, recette %s, greffe_ha.py)"
                      % (HA_ETAT, HA_RECETTE)))
        for j in [j for j in self.jeux if j != "hyperarcade"]:
            son = {"sfa3": ["son_sfa3"], "upper": ["son_upper", "sons_ps2_upper"], "hyper": ["son_upper", "sons_ps2", "son_hyper"]}.get(j, [])
            E.append(("paquet_" + j, ["prog_" + j, "gfx_" + j, "arcade"] + son, [self.O["paquet"]],
                      lambda j=j: self.e_paquet(j), "archive FBNeo %s.zip (paquet_fbneo.py)" % (JEUX[j]["zip"] or j)))
        if "hyperarcade" in self.jeux:
            E.append(("paquet_hyperarcade", ["greffe_hyperarcade", "gfx_upper", "gfx_hyper", "arcade", "son_upper", "sons_ps2", "son_hyper"],
                      [os.path.join(self.O["greffe"], HA_ETAT, "paquet")], self.e_paquet_ha,
                      "archive FBNeo sfa3hahsfa.zip (paquet_fbneo.py ro9a du code fige %s, construction %s)" % (HA_ETAT, HA_NOM)))
        if not self.a.sans_flux:
            E.append(("flux", ["module_ro9"], [self.O["flux"], self.O["son_table"]], self.e_flux,
                      "table du lecteur de flux ADX (gen_table_flux.py) -> systeme/fbneo/hsfa/"))
        if (self.uppermax or self.hyperarcademax) and self.a.max:
            E += [("psp", [], [os.path.join(DEPOT, "tools", "max", "iso_psp.py"), os.path.join(OUTILS_UM, "psp_region.py")], self.e_psp,
                   "ISO PSP de SFA3 MAX (EU ULES-00235 ou US ULUS-10062) : empreintes, BOOT.BIN (EBOOT en clair, disposition europeenne) et .pac des 4 persos"),
                  ("max_donnees", ["psp", "gfx_upper", "prog_upper", "afs", "arcade"],
                   [os.path.join(OUTILS_UM, "regen_max.py"), os.path.join(OUTILS_UM, "psp_region.py"), os.path.join(OUTILS_UM, "parcours_max.json"),
                    os.path.join(OUTILS_UM, "traduire_2b31.py"), os.path.join(DEPOT, "tools", "max")]
                   + arbre(os.path.join(DEPOT, "max", "outils")), self.e_max_donnees,   # arbre : sous-dossiers compris (revue max58)
                   "donnees MAX regenerees depuis l'ISO PSP (outils de max/, regen_max.py)"),
                  ("son_uppermax", ["son_upper", "max_donnees"], [os.path.join(OUTILS_UM, "son"), os.path.join(DEPOT, "max", "outils", "sons")],
                   self.e_son_uppermax, "ROM son MAX (voix, cris, voix d'Ingrid) depuis l'ISO PSP et la ROM hybride d'Upper"),
                  ] + ([("sons_ps2_uppermax", ["son_uppermax", "afs"], [os.path.join(self.O["son_hyper"], "sons_ps2.py")],
                   self.e_sons_ps2_uppermax, "sons propres au portage PS2 (provocation de Dee Jay, Birdie) : ROM son "
                   "d'Upper MAX = ROM son MAX + sons tires du X_DATA (sons_ps2.py --jeu uppermax)")] if self.uppermax else []) + \
                  ([("sons_ps2_hypermax", ["son_uppermax", "afs"], [os.path.join(self.O["son_hyper"], "sons_ps2.py")],
                   self.e_sons_ps2_hypermax, "(L1 ; L2 : with hyperarcademax) Hyper's PS2 "
                   "sounds at 0x2A000 on the MAX sound ROM, for the driver with MAX (sons_ps2.py --jeu hypermax)")]
                   if self.hyperarcademax or "sons_ps2_hypermax" in os.environ.get("HSFA_ETAPES_PLUS", "").split(",") else []) + \
                  ([("greffe_hyperarcademax", ["greffe_hyperarcade", "max_donnees", "psp"],
                     [os.path.join(self.O["greffe"], "greffe_ha.py"), os.path.join(self.O["greffe"], "fige35.py"),
                      os.path.join(OUTILS_UM, "fige.py")] + arbre(os.path.join(self.O["greffe"], HA_ETAT))
                     + arbre(os.path.join(OUTILS_UM, "integration_2b31")) + arbre(self.releves_greffe()),   # (L2, revue finale V2) arbre : sous-dossiers compris
                     self.e_greffe_max, "(L2) graft WITH the MAX characters : MAX base, prep_max_ro9.py, graft with MAX (code fige %s)" % HA_ETAT),
                    ("paquet_hyperarcademax", ["greffe_hyperarcademax", "sons_ps2_hypermax", "gfx_upper", "gfx_hyper", "arcade"],
                     [os.path.join(self.O["greffe"], HA_ETAT, "paquet")], self.e_paquet_hamax,
                     "(L2) archive FBNeo sfa3hamhsfa.zip (paquet_fbneo.py ro9a_max ; core patch 0033)")] if self.hyperarcademax else []) + \
                 ([
                  ("prog_uppermax", ["prog_upper", "gfx_upper", "psp", "max_donnees", "son_uppermax", "afs", "module_ro5"],
                   [os.path.join(OUTILS_UM, "um_prog.py"), os.path.join(OUTILS_UM, "fige.py")]
                   + arbre(os.path.join(OUTILS_UM, "integration_2b31")),   # arbre : sous-dossiers compris (revue max58)
                   self.e_prog_uppermax, "programme d'Upper MAX %s (integration MAX=1, etat 2b31 : prepare_max + mame_test)" % UM_ETAT),
                  ("paquet_uppermax", ["prog_uppermax", "son_uppermax", "sons_ps2_uppermax", "gfx_upper", "arcade"], [self.O["paquet"]],
                   self.e_paquet_uppermax, "archive FBNeo sfa3umhsfa.zip (paquet_fbneo.py upper_max)")] if self.uppermax else [])
        E.append(("max", [], [], self.e_max, "persos MAX depuis l'ISO PSP (--psp-iso ; avec --jeux ...,uppermax)"))
        E.append(("empreintes", [], [], self.e_empreintes, "empreintes de toutes les ROM et archives produites"))
        # every dependency is in the plan, before the step (a missing one was silently dropped: --jeux hyper alone ran
        # gfx_hyper without gfx_upper) ; checked for every combination of games by test_plan.py
        place = {}
        for k, (nom, deps, *_r) in enumerate(E):
            for d in deps:
                if d not in place:
                    raise Echec("plan incoherent (bug de hsfa_build.py) : l'etape %s depend de %s, %s / incoherent plan: "
                                "step %s needs %s" % (nom, d, "absente du plan" if d not in [e[0] for e in E] else
                                                      "placee apres elle", nom, d))
            place[nom] = k
        return E

    def liste(self):
        for nom, deps, _o, _f, desc in self.etapes():
            e = self.etat.get(nom, {})
            st = "faite %s" % e.get("date", "") if e.get("fait") else ("ECHEC : " + e.get("erreur", "")[:80] if e.get("erreur") else "a faire")
            print("%-14s %-60s [%s]" % (nom, desc, st))

    def params(self, nom):
        """parametres d'une etape qui entrent dans sa cle : seulement ce qui change la sortie"""
        params = dict(iso=os.path.abspath(self.a.anthology), outils=self.O)
        if nom == "max": params["max"] = self.a.max and os.path.abspath(self.a.max)
        if nom in ("psp", "max_donnees", "son_uppermax", "prog_uppermax", "paquet_uppermax"):
            params.update(psp=os.path.abspath(self.a.max), eboot=self.a.psp_eboot, uppermax=True)
        if nom.startswith("paquet_"):
            params.update(date_source=self.a.date_source, flux=self.a.flux_format, sans_flux=self.a.sans_flux,
                          rejeu=self.table_rejeu_source(), redirection=self.redirection())
        if nom == "greffe_hyperarcademax":     # (L2) recipe with MAX, PSP ISO
            params.update(ha_vars=self.vars_greffe(HA_RECETTE_MAX_BASE), psp=os.path.abspath(self.a.max), releves=self.releves_greffe(),
                          ha_vars_max=self.recette(HA_RECETTE_MAX))
        if nom == "greffe_hyperarcade":
            params.update(ha_nom=HA_NOM, ha_recette=HA_RECETTE, ha_vars=self.vars_greffe(),
                          voix=self.voix_greffe(), releves=self.releves_greffe())
        if nom in ("son_hyper", "prog_hyper"):
            params.update(rejeu=self.table_rejeu_source(), redirection=self.redirection())
        if nom.startswith("prog_") and nom[5:] in CLES_JEU: params["cles"] = cles_jeu(nom[5:])
        if nom == "prog_uppermax":           # (max60) l'interrupteur change le programme : il entre dans la cle
            params.update(um_etat=UM_ETAT, zones_psp=self.zones_psp())
        if nom.startswith("sons_ps2"):       # (sons_ps2_upper) l'interrupteur change la sortie : il entre dans la cle
            params["sons_ps2"] = os.environ.get("HSFA_SONS_PS2", "1")
        if nom == "arcade": params["source"] = "arcade" if self.a.arcade else "iso"
        if nom.startswith("gfx_"): params["plans_fenetre"] = self.plans_fenetre()
        if nom == "gfx_hyper": params["ombre_codes"] = self.ombre_codes()
        if nom == "iso": params["groupes"] = sorted({g for j in self.jeux for g in GROUPES_REQUIS[j]})
        return params

    def bornes(self, E):
        """(debut, fin) de --etape / --jusqua dans la table des etapes"""
        noms = [e[0] for e in E]
        if self.a.etape and self.a.etape not in noms: raise Echec("etape inconnue : %s (voir --liste)" % self.a.etape)
        if self.a.jusqua and self.a.jusqua not in noms: raise Echec("etape inconnue : %s (voir --liste)" % self.a.jusqua)
        return (noms.index(self.a.etape) if self.a.etape else 0), (noms.index(self.a.jusqua) + 1 if self.a.jusqua else len(E))

    def force(self, nom, k, debut):
        return self.a.force or (self.a.etape and k == debut) or nom == "empreintes"

    # ---- duree estimee et avancement ----------------------------------------------------------------------------------
    def prevoit(self, E=None):
        """plan de la construction SANS rien lancer : [(nom, a_faire, secondes estimees, jeu)] des etapes entre --etape
        et --jusqua. Une etape est a faire si elle est forcee, pas faite, si sa cle ou ses sorties ont change, ou si une
        etape dont elle depend est a faire (prevision prudente : elle peut finalement etre sautee)."""
        E = E or self.etapes(); debut, fin = self.bornes(E)
        jeu = self.jeu_des_etapes(E); vitesse = self.vitesse_poste()
        a_faire, plan = set(), []
        for k, (nom, deps, outils, _f, _d) in enumerate(E[:fin]):
            if k < debut: continue
            e = self.etat.get(nom, {})
            faire = bool(self.force(nom, k, debut) or not e.get("fait") or any(d in a_faire for d in deps))
            if not faire:
                try:
                    faire = e.get("cle") != self.cle(nom, deps, outils, self.params(nom)) or not self.sorties_intactes(e)
                except Echec:
                    faire = True
            if faire: a_faire.add(nom)
            plan.append((nom, faire, self.duree_estimee(nom, vitesse) if faire else 0, jeu[nom]))
        return plan

    def vitesse_poste(self):
        """rapport duree mesuree / duree de reference des etapes deja faites dans CETTE sortie (etat.json) : la vitesse
        de ce poste ; 1 sans mesure suffisante (moins d'une minute de reference)"""
        mes = ref = 0
        for nom, e in self.etat.items():
            if e.get("fait") and "duree" in e and DUREES_REF.get(nom, 0) >= 5:
                mes += e["duree"]; ref += DUREES_REF[nom]
        return min(max(mes / ref, 0.25), 8.0) if ref >= 60 else 1.0

    def duree_estimee(self, nom, vitesse=1.0):
        """duree mesuree sur ce poste (etat.json) si l'etape y a deja ete faite, sinon reference x vitesse du poste"""
        e = self.etat.get(nom, {})
        return e["duree"] if "duree" in e else DUREES_REF.get(nom, 30) * vitesse

    def jeu_des_etapes(self, E):
        """{etape -> jeu} : chaque etape compte pour le PREMIER jeu (ordre JEUX_AFFICHES) dont l'archive en depend ;
        une etape dont aucune archive ne depend (flux, max, empreintes...) compte pour le premier jeu construit. La
        somme des durees par jeu est donc le total."""
        archives = [j for j in JEUX_AFFICHES if "paquet_" + j in [e[0] for e in E]]
        deps = {e[0]: e[1] for e in E}
        besoin = {}                                # etape -> etapes dont elle depend, transitivement
        for nom, ds, *_r in E:
            besoin[nom] = set(ds).union(*[besoin[d] for d in ds])
        res = {}
        for nom in deps:
            j = next((j for j in archives if nom == "paquet_" + j or nom in besoin["paquet_" + j]), None)
            res[nom] = j or (archives[0] if archives else None)
        return res

    def annonce(self, plan):
        """« Duree estimee / estimated time: SFA3 ~3 min, ... ; total ~12 min » (journal, terminal, fenetre)"""
        par_jeu = {}
        for _n, faire, s, j in plan:
            if j: par_jeu[j] = par_jeu.get(j, 0) + s
        total = sum(s for _n, _f, s, _j in plan)
        n = sum(1 for p in plan if p[1])
        jeux = [(JEUX_LIBELLES[j], par_jeu[j]) for j in JEUX_AFFICHES if j in par_jeu]
        txt = ", ".join("%s %s" % (lib, duree_texte(s) if s else "à jour / up to date") for lib, s in jeux)
        self.log("Durée estimée / estimated time: %s ; total %s, %d étapes / steps (plus sur une machine lente / longer on "
                 "a slow machine)" % (txt, duree_texte(total), n), "")
        signale("plan", jeux=jeux, total=total, n=n, N=n)
        return total

    def run(self):
        E = self.etapes(); noms = [e[0] for e in E]
        debut, fin = self.bornes(E)
        self.log("=== hsfa_build : jeux %s, sortie %s" % (",".join(self.jeux + (["hyperarcademax"] if self.hyperarcademax else [])), self.S), "")
        plan = {p[0]: p for p in self.prevoit(E)}
        self.annonce(list(plan.values()))
        N = sum(1 for p in plan.values() if p[1]); n = 0
        prevu_fait = reel_fait = 0.0                     # temps restant recale sur la vitesse observee
        def reste(apres):
            f = min(max(reel_fait / prevu_fait, 0.25), 8.0) if prevu_fait >= 30 else 1.0
            return f * sum(p[2] for q, p in plan.items() if p[1] and noms.index(q) > apres)
        for k, (nom, deps, outils, f, desc) in enumerate(E[:fin]):
            if k < debut:
                if not self.etat.get(nom, {}).get("fait"):
                    raise Echec("--etape %s : l'etape anterieure %s n'est pas faite" % (self.a.etape, nom))
                continue
            prevu = plan[nom][2] if plan[nom][1] else 0
            if plan[nom][1]: n += 1
            cle = self.cle(nom, deps, outils, self.params(nom))
            e = self.etat.get(nom, {})
            if not self.force(nom, k, debut) and e.get("fait") and e.get("cle") == cle and self.sorties_intactes(e):
                self.log("[%s] a jour, sautee" % nom, ">> ")
                if plan[nom][1]:                         # prevue a faire, finalement a jour : rien n'a ete fait
                    signale("etape", n=n, N=N, nom=nom, reste=reste(k), fait=True)
                continue
            r = reste(k - 1)
            self.log("[%s] %s (étape/step %d/%d, reste/left %s)" % (nom, desc, n, N, duree_texte(r)), ">> ")
            signale("etape", n=n, N=N, nom=nom, reste=r, fait=False)
            t0 = time.time()
            try:
                sorties = f()
            except Echec as x:
                self.etat[nom] = dict(fait=False, erreur=str(x), date=time.strftime("%Y-%m-%d %H:%M:%S"))
                if isinstance(x, NonPrisEnCharge):
                    global MESSAGE_FIN; MESSAGE_FIN = str(x)
                self.sauve_etat()
                self.log("[%s] ECHEC : %s" % (nom, x), "!! ")
                if nom == "max":
                    continue                          # squelettes : on continue
                self.provenance("FAILED at step %s: %s" % (nom, x))
                return 1
            self.etat[nom] = dict(fait=True, cle=cle, date=time.strftime("%Y-%m-%d %H:%M:%S"),
                                  duree=round(time.time() - t0), sorties=self.note_sorties(sorties))
            self.sauve_etat()
            if prevu: prevu_fait += prevu; reel_fait += time.time() - t0
            r = reste(k)
            self.log("[%s] faite (%.0f s, %d sorties) (%d/%d, reste/left %s)" % (nom, time.time() - t0, len(sorties), n, N,
                                                                                 duree_texte(r)), "ok ")
            signale("etape", n=n, N=N, nom=nom, reste=r, fait=True)
        self.provenance("finished (steps up to %s)" % E[fin - 1][0])
        self.log("=== termine", "")
        return 0

    def provenance(self, issue):
        """(outillage 2, 17/11) hsfa-travail/PROVENANCE.txt : commit of the repository (+ DIRTY), versions and full recipe
        of the graft, options, environment, inputs, caches with their fingerprints, key of every step ; never in a zip,
        never a step output (no cache key changes) ; scripts/construction/provenance.py ; never fails the build"""
        try:
            sys.path.insert(0, CONSTR)
            import provenance as PV
        except ImportError as e:
            self.log("PROVENANCE.txt non ecrit : %s" % e); return
        finally:
            sys.path.pop(0)
        ha = "hyperarcade" in self.jeux
        um = self.uppermax or self.hyperarcademax
        env = sorted("%s=%s" % (k, v) for k, v in os.environ.items()
                     if k.startswith(("HSFA_", "HA_", "MAX_")) or k == "SOURCE_DATE_EPOCH")
        etapes = lambda: ["%-22s %s %s key %s" % (n, "done" if e.get("fait") else "NOT DONE", e.get("date", ""), e.get("cle", "-"))
                          for n, e in sorted(self.etat.items())]
        p = PV.ecrit(os.path.join(self.S, "PROVENANCE.txt"), "hsfa_build.py, games %s : %s" % (",".join(self.jeux), issue), [
            ("sources (git)", lambda: PV.git([os.path.join(DEPOT, d) for d in ("scripts", "tools", "src", "max")]
                                             + sorted({v for v in self.O.values() if isinstance(v, str)}))),
            ("versions built", ["HA_ETAT=%s HA_RECETTE=%s HA_NOM=%s (graft%s)" % (HA_ETAT, HA_RECETTE, HA_NOM, "" if ha else ", not built"),
                                "HA_RECETTE_MAX_BASE=%s HA_RECETTE_MAX=%s (graft with MAX%s)" % (HA_RECETTE_MAX_BASE, HA_RECETTE_MAX,
                                                                                         "" if self.hyperarcademax else ", not built"),
                                "UM_ETAT=%s UM_ZONES_PSP=%s, MAX_ZONES_PSP used: %s (Upper MAX%s)" % (UM_ETAT, UM_ZONES_PSP, self.zones_psp(),
                                                                                         "" if self.uppermax else ", not built")]),
            ("graft recipe (full)", lambda: ["%s%s" % ("HA_VARS (environment) : " if os.environ.get("HA_VARS") is not None else
                                                       "%s/greffe/%s : " % (HA_ETAT, HA_RECETTE), self.vars_greffe())] if ha else ["(graft not built)"]),
            ("options", ["%s=%s" % kv for kv in sorted(vars(self.a).items())]),
            ("environment (HSFA_*, HA_*, MAX_*, SOURCE_DATE_EPOCH)", env or ["(none)"]),
            ("inputs", lambda: ["ISO %s : %s bytes" % (self.a.anthology, os.path.getsize(self.a.anthology) if os.path.isfile(self.a.anthology) else "?"),
                                "PSP ISO %s" % (self.a.max or "(none)"), "arcade ROM %s" % (self.a.arcade or "(none: rebuilt from the ISO)"),
                                "replay table %s" % (self.table_rejeu_source() if "hyper" in self.jeux else "(Hyper not built)")]),
            ("caches (content fingerprints)", lambda: (["graft records %s : %s" % (self.releves_greffe(), PV.empreinte(self.releves_greffe()))] if ha else [])
                + (["MAX cache %s : %s" % (self.max_donnees(), PV.empreinte(self.max_donnees()))] if um and os.path.isdir(self.max_donnees()) else [])
                + (["MAX preparation %s : %s" % (os.path.join(self.cache, "max_prep_ro9"), PV.empreinte(os.path.join(self.cache, "max_prep_ro9")))]
                   if self.hyperarcademax and os.path.isdir(os.path.join(self.cache, "max_prep_ro9")) else [])
                or ["(no graft, no MAX)"]),
            ("steps (etat.json : date and cache key)", etapes),
            ("result", ["%s ; ROM and archive fingerprints: EMPREINTES.txt ; log: journal.txt" % issue]),
        ])
        if p: self.log("provenance : %s" % os.path.relpath(p, self.S))


def bilan_cible(a):
    """(--cible autre que fbneo-hsfa) annonce des concessions et des budgets, confirmation. Rend None pour un format
    disponible confirme (la construction continue : memes archives que fbneo-hsfa), sinon le code de sortie : 0 bilan
    confirme (aucune sortie), 1 erreur, 2 refus"""
    sys.path.insert(0, ICI)
    ancien, sys.dont_write_bytecode = sys.dont_write_bytecode, True     # mode bilan : rien d'ecrit, pas meme __pycache__
    import cibles
    sys.dont_write_bytecode = ancien
    lg = cibles.langue_defaut(); fr = lg == "fr"
    jeux = [j for j in a.jeux.split(",") if j]
    inconnus = [j for j in jeux if j not in cibles.JEUX_NOMS]
    if inconnus:
        print("ERREUR : jeux inconnus : %s" % ",".join(inconnus), file=sys.stderr); return 1
    ok = cibles.confirme(a.cible, jeux, oui=a.oui, langue=lg)
    print("")
    if not ok:
        print("Format non confirmé : rien n'est fait." if fr else "Format not confirmed: nothing done."); return 2
    if cibles.CIBLES[a.cible]["dispo"]:
        print("Format confirmé : construction des mêmes archives que pour FinalBurn Neo HSFA." if fr else
              "Format confirmed: building the same archives as for FinalBurn Neo HSFA.")
        return None
    print("Mode bilan : format confirmé mais pas encore disponible ; aucune archive n'est produite et rien n'est écrit."
          if fr else "Report mode: format confirmed but not available yet; no archive is produced and nothing is written.")
    return 0


def parseur():
    ap = argparse.ArgumentParser(description="Construit les jeux HSFA a partir de l'ISO de l'utilisateur.")
    ap.add_argument("--anthology", help="ISO PS2 de Street Fighter Alpha Anthology (USA, SLUS-21317) (obligatoire, sauf "
                    "mode bilan : --cible mister ou cps2-banques)")
    ap.add_argument("--max", "--psp-iso", dest="max", help="ISO PSP de Street Fighter Alpha 3 MAX, Europe (ULES-00235) ou USA (ULUS-10062) : "
                    "persos MAX du jeu uppermax (--jeux ...,uppermax) ; sans elle, uppermax = Upper sans MAX")
    ap.add_argument("--psp-eboot", help="(facultatif) EBOOT en clair (dump PPSSPP) : inutile, BOOT.BIN de l'ISO suffit ; "
                    "verifie s'il est donne")
    ap.add_argument("--vasm", help="(controle) vasmm68k_mot, avec HSFA_ASM=vasm ou compare ; par defaut le code MAX est "
                                   "assemble par tools/asm68k/hsfa_asm68k.py")
    ap.add_argument("--sortie", help="dossier de sortie : archives des jeux a la racine, le reste dans hsfa-travail/ "
                                     "(obligatoire, sauf mode bilan)")
    ap.add_argument("--cible", choices=("fbneo-hsfa", "fbneo-autonome", "mister", "cps2-banques"), default="fbneo-hsfa",
                    help="format de sortie (défaut fbneo-hsfa : la sortie actuelle) ; fbneo-autonome : version d'essai, "
                         "mêmes archives ; mister, cps2-banques : mode bilan, rien n'est construit (concessions et "
                         "budgets annoncés, confirmation)")
    ap.add_argument("--oui", "--yes", dest="oui", action="store_true",
                    help="(--cible autre que fbneo-hsfa) confirmer sans question")
    ap.add_argument("--jeux", default="sfa3,upper,hyper", help="sfa3,upper,hyper,uppermax,hyperarcade,hyperarcademax (defaut : les trois "
                    "premiers ; hyperarcade = Hyper + mode Arcade d'Upper greffe, ajoute upper et hyper ; experimental)")
    ap.add_argument("--arcade", action="append", help="(facultatif) ROM d'arcade de SFA3 (sfa3.zip ou dossier) : sz3.13m-20m ; "
                    "sans elle, la ROM graphique est reconstruite depuis l'ISO")
    ap.add_argument("--etape", help="reprendre a cette etape (les precedentes doivent etre faites)")
    ap.add_argument("--jusqua", help="s'arreter apres cette etape")
    ap.add_argument("--force", action="store_true", help="refaire toutes les etapes")
    ap.add_argument("--liste", action="store_true", help="lister les etapes et leur etat")
    ap.add_argument("--comparer", help="dossier <workspace>/work dont comparer les ROM programme (empreintes)")
    ap.add_argument("--iso-differente", action="store_true", help="continuer meme si les empreintes different")
    ap.add_argument("--sans-flux", action="store_true", help="ne pas produire la table du lecteur de flux ni mettre "
                    "les flux musique dans les archives d'Upper et d'Hyper")
    ap.add_argument("--flux-format", choices=("ogg", "adx"), default="ogg",
                    help="flux musique des archives : ogg (defaut, decision D6 ; hsfa_oggenc, gcc, g++ : tools/flux/oggenc) ou adx")
    ap.add_argument("--greffe-releves", help="(hyperarcade) releves de la greffe Arcade (tableaux "
                    "TSV ou fichiers d'origine) ; defaut : HSFA_GREFFE_RELEVES, sinon ceux du depot "
                    "(tools/greffe-arcade/construction/releves_%s)" % HA_ETAT)
    ap.add_argument("--rejeu-table", help="(Hyper) hsfa_rejeu_table.txt : rejeu QSound des sons SFA1 / SFA2, prioritaire "
                    "(defaut : tools/son-hyper/rejeu/hsfa_rejeu_table.txt si presente, sinon la table recreee depuis "
                    "l'ISO, etape rejeu_iso). Avec une table : redirection des voix (programme = v151) et rejeu")
    ap.add_argument("--sans-redirection", action="store_true", help="(Hyper) ni redirection des voix ni rejeu, meme "
                    "avec la table")
    ap.add_argument("--date-source", default=os.environ.get("SOURCE_DATE_EPOCH") or "315532800",
                    help="date fixe des archives (secondes Unix ; defaut : $SOURCE_DATE_EPOCH, sinon 1980-01-01) : zips "
                         "identiques a l'octet d'une construction a l'autre")
    ap.add_argument("--plans-fenetre", choices=("auto", "oui", "non"), default="auto",
                    help="tables de plans : preferer les codes de la fenetre du plan (defaut auto : oui sans --arcade, "
                         "non avec --arcade, pour des tables identiques a celles du banc)")
    ap.add_argument("--python-numpy", help="interpreteur Python avec numpy (etapes graphiques)")
    for k in OUTILS_DEFAUT:
        ap.add_argument("--outils-" + k.replace("_", "-"), dest="outils_" + k, help="dossier des outils : " + k)
    return ap


def prevision(argv):
    """(builder) announce the estimated duration of « hsfa_build.py ARGV » (journal, terminal, AVANCEMENT) without
    building anything, e.g. before unpacking a .chd ; returns the total in seconds"""
    c = Construction(parseur().parse_args(argv))
    return c.annonce(c.prevoit())


def main():
    global MESSAGE_FIN; MESSAGE_FIN = None
    if len(sys.argv) > 2 and sys.argv[1] == "_lancer":
        return _lancer(sys.argv[2])
    ap = parseur()
    a = ap.parse_args()
    produit = a.cible in ("fbneo-hsfa", "fbneo-autonome")           # formats qui produisent des archives
    if produit and (not a.anthology or not a.sortie):
        ap.error("--anthology et --sortie sont obligatoires")
    if a.cible != "fbneo-hsfa":
        r = bilan_cible(a)
        if r is not None:
            return r
    try:
        c = Construction(a)
        if a.liste: c.liste(); return 0
        return c.run()
    except Echec as x:
        print("ERREUR : %s" % x, file=sys.stderr); return 1

if __name__ == "__main__":
    sys.exit(main())
