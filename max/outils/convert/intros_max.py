"""INTROS SPÉCIALES des persos MAX (entrée en combat contre un adversaire donné), au format de la table d'Upper 0x74C770
(rel16, une liste par ID : paires (ID adverse, code), $FF = fin) — 21/11, demande yun_bison (work/echanges/MAX.md).
Upper : deux lecteurs (va 0x244CB0 : perso de gauche, sa liste, clé = ID adverse, codes T_61A930 ; va 0x2450D8 : perso de
droite, liste de l'ADVERSAIRE, clé = son propre ID, codes T_61A970), chacun pose son $32A. Ex. Ryu « 01 02 09 00 0A 04 » :
Bison (à droite) y trouve 0A:04 -> objet $42 « KO au sol » sous-type 0 = KEN. Sans bloc MAX, agrandit_max donne à Yun /
Ingrid la liste de Ryu (Bison jette Ken), à Maki celle de la place $27.
PSP : table de pointeurs 0x21D5A4 (EBOOT, un long par ID PSP 0-$29) -> paires (ID adverse, code PSP), « FF FF » = fin ;
code Upper = 2 x code PSP (contrôle : listes natives ID 0-$25 comparées à Upper, accord écrit dans la sortie).
Codes PSP absents d'Upper : les deux tables de codes d'Upper ont 16 entrées (pointeurs PS2) ; les entrées $0E et $0F y
sont NULLES, $10 n'existe pas (table suivante). Une paire dont le code n'a pas de gestionnaire dans les DEUX tables est
écartée (intro normale) et notée : Yun contre Bison ($0F, scène PSP propre), Yun contre Juli / Juni ($0E), Eagle contre
Bison ($10). Lus dans les données, jamais en dur.
Sortie : <racine SFA3MAX_CACHE>/converti/intros/intros_max.s (INTRO_xx, xx = 26 / 27 / 2D / 2E ; octets dans l'ordre de
stockage PS2, comme les listes natives).
Usage : python intros_max.py"""
import os, sys, struct
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tools", "max"))
import paths
VA, RB = 0x74, 0x1F0000
T_PSP, T_UP = 0x21D5A4, 0x74C770
CODES_UP = (0x61A930, 0x61A970)                 # tables de gestionnaires (16 pointeurs PS2 chacune), index = code PSP
MAX = [("Eagle", 0x26, 0x26), ("Maki", 0x27, 0x27), ("Yun", 0x2D, 0x28), ("Ingrid", 0x2E, 0x29)]   # (nom, ID Upper, ID PSP)
PSP_VERS_UP = {0x28: 0x2D, 0x29: 0x2E}


def main():
    E = open(paths.eboot(), "rb").read()
    UP = open(os.path.join(paths.anthology(), "decompressed", "ro5_usa_prog68k.bin"), "rb").read()
    u32 = lambda o: struct.unpack_from("<I", E, VA + o)[0]

    def psp(i):
        a = u32(T_PSP + 4 * i); out = []
        assert 0x200000 < a < 0x2D0000, "intros PSP : pointeur %d = %x" % (i, a)
        while E[VA + a:VA + a + 2] != b"\xff\xff":
            out.append((E[VA + a], E[VA + a + 1])); a += 2
            assert len(out) < 20, "intros PSP : liste %d sans fin" % i
        return out

    def upper(i):
        a = T_UP + struct.unpack_from("<H", UP, T_UP - RB + 2 * i)[0]; out = []
        while UP[a - RB] != 0xFF:
            out.append((UP[a - RB], UP[a - RB + 1])); a += 2
        return out

    gest = [struct.unpack_from("<16I", UP, t - RB) for t in CODES_UP]
    valide = lambda c: c < 16 and all(g[c] for g in gest)
    accord = sum(upper(i) == [(x, 2 * c) for x, c in psp(i)] for i in range(0x26))
    L = ["; intros spéciales des persos MAX (Upper 0x74C770, rel16 : liste (ID adverse, code), $FF = fin) — "
         "max/outils/convert/intros_max.py",
         "; source : PSP 0x21D5A4 (code Upper = 2 x code PSP) ; listes natives ID 0-$25 identiques à Upper : %d / 38" % accord,
         "; codes sans gestionnaire dans Upper (T_61A930 / T_61A970) : paire écartée (intro normale)", ""]
    for nom, uid, pid in MAX:
        garde, ecarte = [], []
        for x, c in psp(pid):
            (garde if valide(c) else ecarte).append((PSP_VERS_UP.get(x, x), c))
        L.append("INTRO_%02X:          ; %s (PSP $%02X) : PSP %s%s" % (
            uid, nom, pid, " ".join("%02X:%02X" % p for p in psp(pid)),
            " ; écartées (code PSP sans gestionnaire Upper) : " + " ".join("%02X:%02X" % p for p in ecarte) if ecarte else ""))
        L.append("        dc.b    " + "".join("$%02X, $%02X, " % (x, 2 * c) for x, c in garde) + "$FF")
    d = os.path.join(paths.CACHE, "converti", "intros"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "intros_max.s"), "w").write("\n".join(L) + "\n")
    print("écrit", os.path.join(d, "intros_max.s"), ": accord natif %d / 38" % accord)


if __name__ == "__main__":
    main()
