# (decors E2, work/decors_proto/CONCEPTION_E2E3_v2.md §9, decision V2-D1 b) FAMILY COPIES of Upper's plane routines :
# the scroll2 / scroll3 libraries of a family are the BIB2 / BIB3 sections of its lot, read in place by a SECOND copy of
# the routines that go from the handler head (entry of GEST2 / GEST3) to the page loader (0x1515C0 s2, 0x151A00 s3).
# Called by etape3/greffe3.py under DECORS_FAM=1 ; the copies are MIPS blocks of the same Upper ranges, placed in zone 2
# right after the plane block, relocated by a view of the graft (a call to a routine of the family list goes to the copy
# of the same family ; BIB2 / BIB3 constants -> sections of the lot ; the head's state table -> a table of the family).
#   - tetes(rows)        : heads per family, read in decors_tables.tsv (values `fN:VA` of the jump tables) ;
#   - tronc(heads, ...)  : closure : routines reached from the heads (calls jal / j, lui+addiu+jalr, state tables of the
#                          heads) that lead to a page loader ; the others stay the original copies ;
#   - etats(head, ...)   : state table of a head (lui / addiu constant of the head that points to 2 code pointers).
# No game data here (addresses of Upper's code only).
import struct

BASE = 0x1F0000
CHARGEURS = (0x1515C0, 0x151A00)                     # s2 / s3 page loaders (file va of Upper)
BIB = {0x6CF5F0: "BIB2", 0x6EF3F0: "BIB3"}            # Upper's s2 / s3 libraries (execution addresses), read by the loaders
AJOUT_S2 = 0x1C00                                    # ADDI.W #$1C00 of the s2 loader (lots made for it : header + $1A)


def tetes(rows):
    """{family: sorted heads (file va)} from the values `fN:VA` of decors_tables.tsv (all values, activated or not :
    the layout does not depend on DECORS_LISTE)"""
    T = {}
    for r in rows:
        for v in r["val"].values():
            if v[0] == "f" and ":" in v:
                f, va = v[1:].split(":"); T.setdefault(int(f), set()).add(int(va, 16))
    return {f: sorted(s) for f, s in T.items()}


def _mots(b5, a, z): return [(a + 4 * i, struct.unpack_from("<I", b5, a + 4 * i)[0]) for i in range((z - a) // 4)]


def consts(b5, a, z):
    """lui / addiu pairs (same register, <= 8 instructions apart) of [a, z) -> [(va lui, va addiu, value)]"""
    W = _mots(b5, a, z); out = []
    for i, (va, w) in enumerate(W):
        if w >> 26 != 0x0F: continue
        rg = (w >> 16) & 31
        for va2, w2 in W[i + 1:i + 9]:
            if w2 >> 26 == 0x09 and (w2 >> 21) & 31 == rg:
                out.append((va, va2, (((w & 0xFFFF) << 16) + ((w2 & 0xFFFF) - (0x10000 if w2 & 0x8000 else 0))) & 0xFFFFFFFF)); break
    return out


def etats(b5, E5, h):
    """state table of head h : (execution address, [2 entries, file va]) or None"""
    for _, _, v in consts(b5, h, E5[h]):
        p = v - BASE
        if not (0x1000 <= p < len(b5) - 8): continue
        e = [struct.unpack_from("<I", b5, p + 4 * k)[0] - BASE for k in range(2)]
        if all(x in E5 for x in e): return v, e
    return None


def tronc(b5, E5, heads):
    """routines to copy for these heads (sorted file va) and their state tables {head: (exec, entries)}"""
    G = {}; et = {}; pile = list(heads); vus = set()
    while pile:
        r = pile.pop()
        if r in vus: continue
        vus.add(r); z = E5[r]
        s = [((w & 0x3FFFFFF) << 2) - BASE for _, w in _mots(b5, r, z) if w >> 26 in (2, 3)]
        s += [v - BASE for _, _, v in consts(b5, r, z) if (v - BASE) in E5]
        if r in heads:
            e = etats(b5, E5, r); assert e, "family copies : head %x without a state table" % r
            et[r] = e; s += e[1]
        G[r] = [x for x in s if x in E5]; pile += G[r]
    mene = set(CHARGEURS); ch = True
    while ch:
        ch = False
        for r, s in G.items():
            if r not in mene and any(x in mene for x in s): mene.add(r); ch = True
    T = sorted({r for r in vus if r in mene} | set(heads))
    assert set(CHARGEURS) <= set(T) or not heads, "family copies : a loader is not reached"
    return T, et


def controle_chargeur(b5, E5):
    """the s2 loader adds AJOUT_S2 to each code (the lots are made for it) and reads BIB2 ; the s3 loader reads BIB3"""
    a, z = CHARGEURS[0], E5[CHARGEURS[0]]
    assert any(w >> 26 == 0x09 and w & 0xFFFF == AJOUT_S2 for _, w in _mots(b5, a, z)), "s2 loader : ADDIU $1C00 not found"
    assert {v for _, _, v in consts(b5, a, z)} & set(BIB) == {0x6CF5F0}, "s2 loader : BIB2 constant"
    assert {v for _, _, v in consts(b5, CHARGEURS[1], E5[CHARGEURS[1]])} & set(BIB) == {0x6EF3F0}, "s3 loader : BIB3 constant"
