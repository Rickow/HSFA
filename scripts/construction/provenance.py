#!/usr/bin/env python3
"""provenance.py -- writes PROVENANCE.txt NEXT TO a build (never inside the ROMs nor the zips, so the bytes produced
do not change): git commit of each source tree used (+ "DIRTY" when tracked or untracked files differ), full recipe,
inputs and caches with their content fingerprints, date, command line. Used by hsfa_build.py (hsfa-travail/PROVENANCE.txt,
the 5 games) and by tools/greffe-arcade/construction/greffe_ha.py (constructions/<NOM>/PROVENANCE.txt, every graft,
workshop builds included). Never fails a build: an error is written into the file instead.

  python3 provenance.py PATH...        print the fingerprint of files / trees (same as in PROVENANCE.txt)
  ecrit(chemin, titre, sections)       sections = [(heading, [lines])] ; returns the path or None
  git(chemins)                         one line per git work tree that contains one of the paths
  empreinte(chemin)                    "<md5> (N files, S bytes)" of a file or a tree (links: their target, not followed)
HSFA_PROVENANCE=rapide : trees fingerprinted by names / sizes / dates only (no content read) ; =0 : no PROVENANCE.txt.
"""
import hashlib
import os
import subprocess
import sys
import time

MODE = os.environ.get("HSFA_PROVENANCE", "1")


def _git(top, *args):
    r = subprocess.run(["git", "-C", top] + list(args), capture_output=True, stdin=subprocess.DEVNULL, timeout=20)
    if r.returncode:
        raise OSError(r.stderr.decode("utf-8", "replace").strip() or "git %s: code %d" % (args[0], r.returncode))
    return r.stdout.decode("utf-8", "replace")


def git(chemins):
    """["<toplevel>: commit <sha> (<subject>), clean | DIRTY (N paths: ...)"] for the work trees containing `chemins` ;
    dirty = `git status --porcelain` limited to the paths used (untracked files included)"""
    arbres = {}
    for c in chemins:
        if not c or not os.path.exists(c):
            continue
        d = c if os.path.isdir(c) else os.path.dirname(c)
        try:
            top = _git(d, "rev-parse", "--show-toplevel").strip()
        except (OSError, subprocess.SubprocessError):
            arbres.setdefault("(not in a git work tree)", []).append(c)
            continue
        arbres.setdefault(top, []).append(os.path.relpath(os.path.realpath(c), os.path.realpath(top)))
    lignes = []
    for top, rel in sorted(arbres.items()):
        if top.startswith("("):
            lignes.append("%s: %s" % (top, ", ".join(sorted(set(rel)))))
            continue
        try:
            sha = _git(top, "rev-parse", "HEAD").strip()
            sujet = _git(top, "log", "-1", "--format=%s").strip()
            st = [l for l in _git(top, "status", "--porcelain", "--", *sorted(set(rel))).splitlines() if l.strip()]
            etat = "clean" if not st else "DIRTY (%d path(s): %s%s)" % (len(st), "; ".join(l.strip() for l in st[:8]),
                                                                        " ..." if len(st) > 8 else "")
            lignes.append("%s: commit %s (%s), %s ; paths used: %s" % (top, sha, sujet[:70], etat, ", ".join(sorted(set(rel)))))
        except (OSError, subprocess.SubprocessError) as e:
            lignes.append("%s: git unreadable (%s)" % (top, e))
    return lignes or ["no git work tree (frozen builder?)"]


def _lien(p):
    """symbolic link OR Windows junction (28/11: os.path.islink is False for a junction, and os.walk follows it; without
    symbolic-link rights src/hsfa/liens.py makes junctions, e.g. the sfa3max link of the MAX cache points to the cache itself: endless walk)"""
    if os.path.islink(p):
        return True
    f = getattr(os.path, "isjunction", None)            # Python 3.12+
    if f:
        return bool(f(p))
    try:                                                # older Python on Windows: reparse point attribute
        return bool(getattr(os.lstat(p), "st_file_attributes", 0) & 0x400)
    except OSError:
        return False


def _cible(p):
    try:
        return os.readlink(p)
    except OSError as e:
        return "(unreadable: %s)" % e


def empreinte(chemin):
    """content fingerprint of a file or a tree: md5 of the sorted (relative path, size, md5) lines ; neither symbolic
    links nor Windows junctions are followed (their target is hashed) ; __pycache__ skipped"""
    if not chemin or not os.path.lexists(chemin):
        return "ABSENT"
    if os.path.isfile(chemin) and not _lien(chemin):
        h = hashlib.md5()
        with open(chemin, "rb") as f:
            for b in iter(lambda: f.read(1 << 22), b""):
                h.update(b)
        return "%s (file, %d bytes)" % (h.hexdigest(), os.path.getsize(chemin))
    tot, n, h = 0, 0, hashlib.md5()
    for racine, ds, fs in os.walk(chemin):
        liens = [d for d in os.listdir(racine) if _lien(os.path.join(racine, d))]
        ds[:] = sorted(d for d in ds if d != "__pycache__" and d not in liens)
        for f in sorted(set(fs) | set(liens)):
            p = os.path.join(racine, f)
            rel = os.path.relpath(p, chemin).replace(os.sep, "/")
            if _lien(p):
                h.update(("%s -> %s\n" % (rel, _cible(p))).encode("utf-8", "replace"))
                continue
            st = os.stat(p)
            if MODE == "rapide":
                h.update(("%s %d %d\n" % (rel, st.st_size, int(st.st_mtime))).encode("utf-8", "replace"))
            else:
                hf = hashlib.md5()
                with open(p, "rb") as fd:
                    for b in iter(lambda: fd.read(1 << 22), b""):
                        hf.update(b)
                h.update(("%s %d %s\n" % (rel, st.st_size, hf.hexdigest())).encode("utf-8", "replace"))
            tot += st.st_size; n += 1
    return "%s (%d files, %d bytes%s)" % (h.hexdigest(), n, tot, ", names/sizes/dates only" if MODE == "rapide" else "")


def ecrit(chemin, titre, sections):
    """writes PROVENANCE.txt ; any error goes into the file (or to stderr), never to the caller"""
    if MODE == "0":
        return None
    t0 = time.time()
    s = ["# PROVENANCE -- %s" % titre,
         "# written %s by provenance.py ; not in the ROMs nor in the zip (does not change the bytes produced)"
         % time.strftime("%Y-%m-%d %H:%M:%S"),
         "command: %s" % " ".join(sys.argv),
         "python: %s (%s)%s" % (sys.version.split()[0], sys.platform, ", frozen builder" if getattr(sys, "frozen", False) else ""),
         "working directory: %s" % os.getcwd()]
    for titre_s, lignes in sections:
        s += ["", "## " + titre_s]
        try:
            s += ["- " + l for l in (lignes() if callable(lignes) else lignes)]
        except Exception as e:                  # a provenance error never stops a build
            s.append("- (error while reading: %s: %s)" % (type(e).__name__, e))
    s += ["", "(%.1f s to write this file)" % (time.time() - t0)]
    try:
        with open(chemin, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(s) + "\n")
        return chemin
    except OSError as e:
        print("provenance: %s not written (%s)" % (chemin, e), file=sys.stderr)
        return None


if __name__ == "__main__":
    for c in sys.argv[1:]:
        print("%s  %s" % (empreinte(c), c))
