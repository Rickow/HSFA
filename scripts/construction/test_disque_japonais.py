#!/usr/bin/env python3
"""test_disque_japonais.py -- the Japanese discs are recognised with a clear message (French / English), WITHOUT game
data: tiny fake ISO 9660 images and folders are made in a temporary folder. Standard library only.

  python3 scripts/construction/test_disque_japonais.py

1. Anthology: an ISO holding SLPM_664.09 (Street Fighter Zero Fighter's Generation, SLPM-66409), or an extracted folder
   holding it, stops the « iso » step with NonPrisEnCharge (« Disque japonais reconnu » / « Japanese disc
   recognised »); an ISO without SLUS_213.17 nor SLPM_664.09 still gets the usual « not the Anthology » failure;
2. run(): the message is kept in hsfa_build.MESSAGE_FIN and the builder's end box (message_fin) shows it; it is reset
   by the next main();
3. PSP: disc ID ULJM05082 (Street Fighter Zero 3 Double Upper) -> psp_region.RefusJapon, and the « psp » step stops
   with NonPrisEnCharge; another ULJM disc keeps the old refusal; ULES00235 / ULUS10062 are still accepted.
Exit code 0 if everything passes.
"""
import io, os, shutil, struct, sys, tempfile
from contextlib import redirect_stdout

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "..", ".."))
sys.path.insert(0, ICI)
sys.dont_write_bytecode = True
import hsfa_build as H

ECHECS = []


def verifie(nom, ok, detail=""):
    print("%s %s%s" % ("OK   " if ok else "ECHEC", nom, (" : %s" % detail) if detail and not ok else ""))
    if not ok: ECHECS.append(nom)


def fausse_iso(chemin, fichiers):
    """ISO 9660 minimale : PVD au secteur 16, repertoire racine au secteur 18, un secteur par fichier (contenu factice)"""
    S = H.SECTEUR; lba = 19; recs = b""; data = b""
    for nom, contenu in fichiers.items():
        n = (nom + ";1").encode("ascii"); ln = 33 + len(n) + (len(n) + 1) % 2
        r = bytearray(ln); r[0] = ln
        struct.pack_into("<I", r, 2, lba); struct.pack_into("<I", r, 10, len(contenu)); r[32] = len(n); r[33:33 + len(n)] = n
        recs += bytes(r); data += contenu.ljust(S, b"\0"); lba += 1
    pvd = bytearray(S); pvd[0] = 1; pvd[1:6] = b"CD001"
    racine = bytearray(34); racine[0] = 34; struct.pack_into("<I", racine, 2, 18); struct.pack_into("<I", racine, 10, len(recs))
    pvd[156:190] = racine
    with open(chemin, "wb") as f:
        f.write(b"\0" * 16 * S + bytes(pvd) + b"\0" * S + recs.ljust(S, b"\0") + data)


def construction(sortie, iso, psp=None):
    argv = ["--anthology", iso, "--sortie", sortie, "--jeux", "sfa3" + (",uppermax" if psp else "")]
    if psp: argv += ["--psp-iso", psp]
    with redirect_stdout(io.StringIO()):
        return H.Construction(H.parseur().parse_args(argv))


def message_de(f):
    try:
        with redirect_stdout(io.StringIO()):
            f()
    except H.Echec as x:
        return x
    return None


def test_anthology(T):
    iso = os.path.join(T, "jp.iso"); fausse_iso(iso, {"SLPM_664.09": b"ELF factice", "SYSTEM.CNF": b"BOOT2"})
    x = message_de(construction(os.path.join(T, "s1"), iso).e_iso)
    verifie("ISO japonaise : NonPrisEnCharge", isinstance(x, H.NonPrisEnCharge), repr(x))
    verifie("ISO japonaise : message FR / EN", x is not None and "Disque japonais reconnu" in str(x)
            and "Japanese disc recognised" in str(x) and "SLPM-66409" in str(x) and "SLUS-21317" in str(x), x)
    d = os.path.join(T, "jp_dossier"); os.makedirs(d)
    open(os.path.join(d, "SLPM_664.09"), "wb").write(b"ELF factice"); open(os.path.join(d, "X_DATA.BIN"), "wb").write(b"AFS\0")
    x = message_de(construction(os.path.join(T, "s2"), d).e_iso)
    verifie("dossier japonais : NonPrisEnCharge", isinstance(x, H.NonPrisEnCharge), repr(x))
    autre = os.path.join(T, "autre.iso"); fausse_iso(autre, {"SYSTEM.CNF": b"BOOT2"})
    x = message_de(construction(os.path.join(T, "s3"), autre).e_iso)
    verifie("autre ISO : refus habituel", isinstance(x, H.Echec) and not isinstance(x, H.NonPrisEnCharge)
            and "ce n'est pas Street Fighter Alpha Anthology" in str(x), repr(x))
    # run() complet : message gardé pour la boîte de fin ; remis à zéro par main()
    sortie = os.path.join(T, "s4")
    sys.argv = ["hsfa_build.py", "--anthology", iso, "--sortie", sortie, "--jeux", "sfa3"]
    with redirect_stdout(io.StringIO()):
        r = H.main()
    verifie("main() : code 1", r == 1, r)
    verifie("main() : MESSAGE_FIN", H.MESSAGE_FIN and "Disque japonais reconnu" in H.MESSAGE_FIN, H.MESSAGE_FIN)
    sys.path.insert(0, os.path.join(DEPOT, "tools", "constructeur"))
    try:
        import hsfa_constructeur as C
    except Exception as e:                                # noqa : dependances du constructeur absentes
        print("INFO  constructeur non importable (%s) : boite de fin non verifiee" % e); C = None
    if C:
        m = C.message_fin(1, sortie)
        verifie("constructeur : boite de fin", "Japanese disc recognised" in m and "Build FAILED" in m, m)
    sys.argv = ["hsfa_build.py", "--anthology", autre, "--sortie", os.path.join(T, "s5"), "--jeux", "sfa3"]
    with redirect_stdout(io.StringIO()):
        H.main()
    verifie("main() suivant : MESSAGE_FIN remis a zero", H.MESSAGE_FIN is None, H.MESSAGE_FIN)
    if C:
        m = C.message_fin(1, os.path.join(T, "s5"))
        verifie("constructeur : boite habituelle", "japonais" not in m and m.startswith("ÉCHEC"), m)


def test_psp(T):
    c = construction(os.path.join(T, "p1"), os.path.join(T, "jp.iso"), os.path.join(T, "psp.iso"))
    open(os.path.join(T, "psp.iso"), "wb").write(b"\0" * 4096)
    PR = c._psp_region(); ancien = PR.disc_id
    try:
        PR.disc_id = lambda iso: "ULJM05082"
        x = message_de(c.e_psp)
        verifie("PSP ULJM05082 : NonPrisEnCharge", isinstance(x, H.NonPrisEnCharge), repr(x))
        verifie("PSP ULJM05082 : message FR / EN", x is not None and "Disque japonais reconnu" in str(x)
                and "Japanese disc recognised" in str(x) and "ULJM-05082" in str(x) and "ULES-00235" in str(x), x)
        PR.disc_id = lambda iso: "ULJM09999"
        x = message_de(c.e_psp)
        verifie("PSP autre ULJM : refus habituel", isinstance(x, H.Echec) and not isinstance(x, H.NonPrisEnCharge)
                and "japonaise" in str(x), repr(x))
        for ident in ("ULES00235", "ULUS10062"):
            PR.disc_id = lambda iso, i=ident: i
            verifie("PSP %s acceptee" % ident, PR.version(os.path.join(T, "psp.iso"))[0] == ident)
    finally:
        PR.disc_id = ancien


def main():
    T = tempfile.mkdtemp(prefix="hsfa_test_jp_")
    try:
        test_anthology(T)
        test_psp(T)
    finally:
        shutil.rmtree(T, ignore_errors=True)
    print("OK" if not ECHECS else "%d ECHECS" % len(ECHECS))
    return 1 if ECHECS else 0


if __name__ == "__main__":
    sys.exit(main())
