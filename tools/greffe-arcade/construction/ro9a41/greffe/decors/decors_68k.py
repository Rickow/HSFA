# (decors E2, A7 ; decision of the user 12/11 : « petit code 68K propre au décor », voie D6) DECORS_68K=1 : 68K code of the
# stage handlers that no Upper handler reproduces, written in the reserve $380000-$39FFFF of the image (zero on entry,
# checked) by the translator (mame_test.py, after the assembly, like etape3/port_couleur.py), reached through the INERT
# trampolines of greffe3.py (DECORS_TREMPLINS : « MOVE.B #k,$FF7E13 ; RTS ») whose first 6 bytes become « JMP code.L ».
# Bison SFA2 ($64), scroll3 : the walk state of sfa2u's handler ($1BAEC) toggles $5A(A6) by $100 at each step (two
# alternating bands of the scroll3 tilemap) ; Upper's s3 plane object has the same field : the common tail 0x1594C0 adds
# $58(A6) / $5A(A6) to X / Y. Handler = the 1/2 - 1/2 handler of Upper (head 0x1575B0 : state table 0x158640 /
# 0x157620, then JMP 0x1594C0) with, in the walk state, EORI.W #$100,$5A(A6) ; state 0 = the family-3 copy of 0x158640
# (pages of the SFA2 library). Only reached when GEST3[$64] is activated (DECORS_LISTE) ; inert otherwise.
# Addresses : all read in the construction (greffe.json : blocs, decors_fam.copies_famille, synth) and in the map of
# the assembly (va -> image) ; nothing written by hand.
import struct

ZONE = (0x380000, 0x3A0000)
BASE = 0x1F0000


def _bison(etat0, etat2, queue):
    """68K words (big-endian) : MOVE.B 5(A6),D0 ; BNE.S marche ; JSR etat0.L ; JMP queue.L ;
    marche : EORI.W #$100,$5A(A6) ; JSR etat2.L ; JMP queue.L
    Upper's model head (0x1575B0) enters a state with D0.B = state, D1.W = table offset and the flags of a MOVE.W ; this
    head leaves D1 and the flags as they are. Equivalent for the two states (review F7, read on the MIPS of ro5,
    21/11) : neither reads D0, D1 nor the flags before writing them (state 0 = 0x158640 -> 0x1586C0 : first access to D0
    and to D1 is a word write ; walk = 0x157620 -> 0x158C20 and 0x1591F0 : first access to D0 is a word write, D1 not
    used) ; state 0 only adds 2 to the state byte, so the state is 0 or 2 and « not zero » = walk as in the 2-entry table."""
    m = [0x102E, 0x0005, 0x6600 | 12, 0x4EB9, etat0 >> 16, etat0 & 0xFFFF, 0x4EF9, queue >> 16, queue & 0xFFFF,
         0x0A6E, 0x0100, 0x005A, 0x4EB9, etat2 >> 16, etat2 & 0xFFFF, 0x4EF9, queue >> 16, queue & 0xFFFF]
    assert m[2] & 0xFF == 2 * (9 - 3), "BNE.S offset"      # from the BNE's next word (index 3) to « marche » (index 9)
    return m


def applique(img, va_img, greffe, journal=print):
    """img : bytearray 68K big-endian ; va_img {va MIPS : image offset} ; greffe : greffe.json of the construction"""
    B = sorted((int(a, 16), int(b, 16), int(c, 16)) for a, b, c in greffe['blocs'])
    F = [(f, int(a, 16), int(b, 16), int(c, 16)) for f, a, b, c in greffe['decors_fam']['copies_famille']]
    def copie(u):
        v = [c + u - a for a, b, c in B if a <= u < b]; assert len(v) == 1, "68K : %x not greffed" % u; return v[0]
    def copie_f(fam, u):
        v = [c + u - a for f, a, b, c in F if f == fam and a <= u < b]; assert len(v) == 1, "68K : %x not copied for family %d" % (u, fam); return v[0]
    vas = sorted(va_img)
    def img_(va):                                     # entry of a routine : 1st translated instruction at or after its va
        import bisect
        i = bisect.bisect_left(vas, va); assert i < len(vas) and vas[i] - va < 0x40, "68K : va %x absent from the map" % va
        return va_img[vas[i]]
    code = _bison(img_(copie_f(3, 0x158640)), img_(copie(0x157620)), img_(copie(0x1594C0)))
    a = ZONE[0]; fin = a + 2 * len(code)
    assert not any(img[ZONE[0]:ZONE[1]]), "68K : $%06X-$%06X not empty" % ZONE
    for i, w in enumerate(code): struct.pack_into('>H', img, a + 2 * i, w)
    t = img_(int(greffe['synth']['DECOR_S3_64'], 16) - BASE)
    assert img[t:t + 8] == bytes.fromhex('1b7c0001fe134e75'), "68K : trampoline DECOR_S3_64 at $%x : %s" % (t, img[t:t + 8].hex())
    struct.pack_into('>HI', img, t, 0x4EF9, a)
    journal("decors 68K : Bison SFA2 s3 ($64) $%06X-$%06X (state 0 $%06X, walk $%06X, tail $%06X) ; trampoline $%06X -> JMP $%06X"
            % (a, fin, code[4] << 16 | code[5], code[13] << 16 | code[14], code[7] << 16 | code[8], t, a))
    return [(a, fin), (t, t + 6)]
