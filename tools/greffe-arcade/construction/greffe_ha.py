#!/usr/bin/env python3
"""greffe_ha.py -- etape « greffe » du jeu hyperarcade : enchaine la greffe (copie figee ro9a41 = HA_ETAT de hsfa_build.py, fige35.py ;
HA_FIGE=fige_ro9a22 + fige.py pour l'ancienne) comme
outils/construit_e3.sh, dans un dossier materialise, a partir d'entrees donnees par variables.

  python3 greffe_ha.py --dest DIR --nom NOM [--audit] [--vars "K=V ..."] HA_CLE=chemin ...
Cles (marques de fige.py) : HA_EXTRACT (anthology_extract : manifest.csv + decompressed/), HA_ANIMS (cache des
anims), HA_XDATA (X_DATA.BIN), HA_MODULES_SON (module ro9 corrige + bloc $E70000), HA_MAME_RO9 / HA_MAME_RO5
(dossiers de travail d'Hyper / d'Upper : banques_hx/). Les outils (HA_G, HA_EU, HA_CARTO, HA_UT) et HA_MAME (dossier
vide roms/sfa3ud : aucun lien vers une ROM) sont dans DIR. Toute autre marque -> chemin absent (fuite = echec).
--audit : journal de tous les fichiers ouverts (DIR/audit/ouverts_<pid>.txt), sous-processus compris.
Sortie : DIR/outils/greffe/constructions/NOM/ (b9/roms_ro9/sfa3ud, b9/ext_*.bin, banques_hx/, ...) et, a cote de
construction.log, PROVENANCE.txt (outillage 2, 17/11 : commits et etat « DIRTY » des clones, recette complete, entrees,
code, releves, cache MAX et preparation avec leurs empreintes, date, commande ; scripts/construction/provenance.py ;
hors des ROM et du zip ; HSFA_PROVENANCE=0 pour s'en passer, =rapide pour des empreintes sans lecture du contenu).
"""
import argparse, os, subprocess, sys, hashlib

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import fige35 as fige

SITECUSTOMIZE = r'''
import os, sys
_d = os.environ.get("HA_AUDIT_DIR")
if _d:
    _f = open(os.path.join(_d, "ouverts_%d.txt" % os.getpid()), "a")
    _f.write("# argv %r\n" % (sys.argv,))
    _vus = set()
    def _h(ev, args):
        if ev == "open" and args and isinstance(args[0], (str, bytes)):
            p = os.path.abspath(args[0] if isinstance(args[0], str) else args[0].decode("utf-8", "replace"))
            m = args[1] if len(args) > 1 else "r"
            k = (p, "w" if (m and any(c in str(m) for c in "wax+")) else "r")
            if k not in _vus:
                _vus.add(k); _f.write("%s %s\n" % (k[1], p)); _f.flush()
    sys.addaudithook(_h)
    _stat = os.stat
    def _st(p, *a, **k):                       # os.path.exists / isfile : lectures conditionnelles
        try:
            q = os.path.abspath(os.fsdecode(p)) if isinstance(p, (str, bytes)) else None
            if q and not q.startswith(("/usr/", "/proc/", "/sys/", "/dev/")) and ("s", q) not in _vus:
                _vus.add(("s", q)); _f.write("s %s\n" % q); _f.flush()
        except Exception: pass
        return _stat(p, *a, **k)
    os.stat = _st
'''

def lance(cmd, cwd, env, log):
    with open(log, "a") as f:
        f.write("\n=== %s (cwd %s)\n" % (" ".join(cmd), cwd)); f.flush()
        r = subprocess.run((["nice", "-n", "19"] if os.name == "posix" else []) + cmd, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode: sys.exit("echec (%d) : %s ; voir %s" % (r.returncode, " ".join(cmd), log))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", required=True); ap.add_argument("--nom", default="ha")
    ap.add_argument("--audit", action="store_true"); ap.add_argument("--vars", default="")
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--code", help="partie CODE de la copie figee (defaut : copie complete fige_ro9a35b/)")
    ap.add_argument("--releves", help="RELEVES de la greffe (journaux MAME, pkl d'analyses) a joindre au code")
    ap.add_argument("cles", nargs="*")
    a = ap.parse_args()
    D = os.path.abspath(a.dest); O = os.path.join(D, "outils"); G = os.path.join(O, "greffe")
    val = {"@HA_G@": G, "@HA_EU@": os.path.join(O, "eu"), "@HA_CARTO@": os.path.join(O, "carto"),
           "@HA_UT@": os.path.join(O, "ut"), "@HA_MAME@": os.path.join(D, "mame_vide")}
    for c in a.cles:
        k, v = c.split("=", 1); val["@%s@" % k] = os.path.abspath(v)
    os.makedirs(os.path.join(D, "mame_vide", "roms", "sfa3ud"), exist_ok=True)
    rac = None
    releves_source = a.releves
    if a.releves and os.path.exists(os.path.join(a.releves, "RELEVES_TSV")):   # releves en TSV (depot) -> fichiers lus
        import releves_tsv
        R = os.path.join(D, "releves"); 
        if os.path.isdir(R): import shutil; shutil.rmtree(R)
        releves_tsv.reconstituer(os.path.abspath(a.releves), R); a.releves = R
    if a.code:
        rac = [os.path.abspath(a.code)] + ([os.path.abspath(a.releves)] if a.releves else [])
    fige.materialiser(O, val.items(), rac)
    # environnement propre (determinisme) ; Windows : variables systeme indispensables a Python ; constructeur
    # tout-en-un : chargeur PyInstaller (_PYI_*, sinon chaque etape re-extrait l'executable)
    GARDE = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "TEMP", "TMP", "SYSTEMROOT", "WINDIR", "COMSPEC", "USERPROFILE",
             "LOCALAPPDATA", "APPDATA", "PATHEXT", "HSFA_SANS_LIENS", "PYTHONUTF8")
    env = {k: v for k, v in os.environ.items() if k.upper() in GARDE or k.startswith("_PYI_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if a.audit:
        sc = os.path.join(D, "audit_site"); os.makedirs(sc, exist_ok=True)
        open(os.path.join(sc, "sitecustomize.py"), "w").write(SITECUSTOMIZE)
        os.makedirs(os.path.join(D, "audit"), exist_ok=True)
        env["PYTHONPATH"] = sc; env["HA_AUDIT_DIR"] = os.path.join(D, "audit")
    for kv in a.vars.split():                  # interrupteurs ; marques @HA_*@ permises (fichiers de la copie)
        k, v = kv.split("=", 1)
        for m, x in val.items(): v = v.replace(m, x)
        env[k] = v
    log = os.path.join(D, "greffe_ha.log"); py = a.python
    # = outils/construit_e3.sh NOM : plan seul -> table A5 -> module, bloc, traduction
    lance([py, "etape3/greffe3.py"], G, dict(env, NOM=a.nom, PLAN_SEUL="1"), log)
    lance([py, "etape3/relogement_a5_v3.py"], G, dict(env, GREFFER_PKL="donnees/greffe_v3.pkl"), log)
    lance([py, "etape3/greffe3.py", "--construire"], G, dict(env, NOM=a.nom), log)
    P = os.path.join(G, "constructions", a.nom)
    r = os.path.join(P, "b9", "roms_ro9", "sfa3ud", "sz3ud.03c")
    if not os.path.exists(r):                  # greffe3.py ne rend pas le code de la traduction (mame_test.py)
        cl = os.path.join(P, "construction.log")
        fin = open(cl, encoding="utf-8", errors="replace").read().splitlines()[-12:] if os.path.exists(cl) else []
        sys.exit("echec de la traduction (pas de sz3ud.03c) ; fin de %s :\n%s" % (cl, "\n".join(fin)))
    cpu_68k(a.vars, P)
    print("sz3ud.03c", hashlib.md5(open(r, "rb").read()).hexdigest())
    print(open(os.path.join(P, "construction.log")).read().splitlines()[-1])
    provenance(a, P, val, releves_source, r)

def cpu_68k(vars_, P):
    """(core patch 0038) recipe switch CPU_68K=<percent> (25-400) -> key "cpu_68k" of P/greffe.json, which paquet_fbneo.py
    writes into the archive's config (game's 68000 clock while the core's CPU clock is Auto) and the bench reads. Without
    the switch (or CPU_68K=0) greffe.json is left untouched."""
    v = dict(kv.split("=", 1) for kv in vars_.split() if "=" in kv).get("CPU_68K", "0")
    if not v.isdigit() or not (int(v) == 0 or 25 <= int(v) <= 400):
        sys.exit("CPU_68K=%s : integer 25-400 expected (0 = no key)" % v)
    if int(v) == 0: return
    import json
    gj = os.path.join(P, "greffe.json")
    J = json.load(open(gj, encoding="utf-8"))
    J["cpu_68k"] = int(v)
    json.dump(J, open(gj, "w", encoding="utf-8"), indent=1)
    print("greffe.json : cpu_68k=%s" % v)

def provenance(a, P, val, releves_source, r):
    """(outillage 2) P/PROVENANCE.txt : which sources, recipe, inputs and caches made this construction (never fails)"""
    try:
        sys.path.insert(0, os.path.join(ICI, "..", "..", "..", "scripts", "construction"))
        import provenance as PV
    except ImportError as e:
        print("(PROVENANCE.txt non ecrit : %s)" % e); return
    finally:
        sys.path.pop(0)
    entrees = {k.strip("@"): v for k, v in val.items() if k.strip("@") not in ("HA_G", "HA_EU", "HA_CARTO", "HA_UT", "HA_MAME")}
    ut_src = next((c.split("=", 1)[1] for c in a.cles if c.startswith("HA_UT=")), None)
    def resout(v):                              # marques @HA_*@ de la recette -> chemins de cette construction
        for m, x in val.items(): v = v.replace(m, x)
        return v
    vars_ = dict(kv.split("=", 1) for kv in a.vars.split() if "=" in kv)
    caches = [(k, vars_[k]) for k in ("MAX_CACHE", "MAX_PREP", "TRAD") if k in vars_]
    PV.ecrit(os.path.join(P, "PROVENANCE.txt"), "graft construction %s (greffe_ha.py)" % a.nom, [
        ("sources (git)", lambda: PV.git([os.path.abspath(__file__), a.code, releves_source, ut_src])),
        ("recipe (--vars, full, %d switches)" % len(a.vars.split()), [a.vars or "(empty)"]),
        ("code and records", lambda: ["code %s : %s" % (a.code, PV.empreinte(a.code)),
                                      "records %s : %s" % (releves_source, PV.empreinte(releves_source))]),
        ("MAX cache, MAX preparation, translator of the recipe", lambda: ["%s=%s : %s" % (k, v, PV.empreinte(resout(v)))
                                                                          for k, v in caches] or ["(none in the recipe)"]),
        ("inputs (HA_*)", lambda: ["%s=%s : %s" % (k, v, PV.empreinte(v)) for k, v in sorted(entrees.items())]
         + ["HA_UT=%s (translator, copied into the work folder) : %s" % (ut_src, PV.empreinte(ut_src))]),
        ("result", lambda: ["sz3ud.03c md5 %s" % hashlib.md5(open(r, "rb").read()).hexdigest(),
                            "construction.log: %s" % open(os.path.join(P, "construction.log"), encoding="utf-8",
                                                          errors="replace").read().splitlines()[-1]]),
    ])

if __name__ == "__main__":
    main()
