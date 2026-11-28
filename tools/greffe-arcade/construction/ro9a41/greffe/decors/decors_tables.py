# (decors E2, work/decors_proto/PLAN_E2_ro9a45.md A1 / A3) DECORS_FAM=1 : UNIFIED STAGE TABLES indexed by $100 ($00-$B8,
# 93 entries : Upper $00-$4E, SFA2 $50-$72, SFA1 $A0-$B8), so that an imported stage is read by the SAME instructions as
# an Upper stage (no stub on the combat path : only the lui / addiu constant of each reader changes, done by greffe3.py).
# Called by etape3/greffe3.py (lines under `if DECORS_FAM:`). No game data here : Upper's tables are read in the graft
# data block, the imported data in the SFA1 / SFA2 lots (DECORS_DONNEES, stage converters, player's ISO).
#   - decors_tables.tsv : one line per table (name, kind, Upper address, side, entry size, bytes read per stage, room
#     before the header, slot size, lot section of each family, values of the activated stages, note) ;
#   - compose_t3()     : kinds `dec` (header of 40 signed offsets -> 93, body copied after it, imported data of both
#     families BEFORE the header : negative offsets, ADDA.W is signed), `directe` (40 -> 93 entries of e bytes) and `bib`
#     (BIB1 : Upper blocks then the SFA2 blocks, cell numbers -> super-tile numbers rebased on Upper's SUP1) ; all in T3
#     ($668000-$6FFFFF, 68K zone), at FIXED slots : DECORS_LISTE only changes VALUES (header words, entries), never an
#     address. A stage that is not activated reads its fallback : the entry of Upper's stage $00 ;
#   - tables_sauts()   : the 6 jump tables (genre code:93 of the L3 lot G code in greffe3.py) with their values.
# Checks (stop on failure) : offsets within +-32767, the 40 Upper entries give the same bytes as the original (proof P3),
# BIB1 <= 256 blocks, super-tile numbers multiple of 64 and < $10000, slots inside T3, the lot sections present.
import os, struct

TAG = 0x01000000
T3 = (0x668000, 0x700000)                            # T3 : reserved to the stages (re/allocations.tsv), 68K zone (D-C)
N0, N = 40, 93                                       # Upper entries ($00-$4E) ; unified entries ($00-$B8)
JEUX = (("sfa2", 3, 0x50), ("sfa1", 4, 0xA0))        # game, family, first $100
SUP1 = 0x69F3B0                                      # Upper super-tile library (scroll1 cells), read in place (not copied)
# plane bases ($804200-$804205, 64 KB units) of each imported family : where E1 put the plane tiles of the lot
# (decors_lots.TUILES : SFA2 $2850000, SFA1 $4C40000 ; layout of the stage converters, work/decors_proto/CONCEPTION.md
# §1.4 ; a tile is at base x $10000 + code x 128, codes of the lot = family code - addition of the engine, e.g. SFA1 s2
# codes + $D400 - $1C00) ; family 4 has no scroll1 (Hyper's $300, plane masked).
BASES_FAM = {3: (0x285, 0x292, 0x2A7), 4: (0x300, 0x45A, 0x456)}
FAM_DE = {0x50 + 2 * k: "sfa2" for k in range(18)}
FAM_DE.update({0xA0 + 2 * k: "sfa1" for k in range(13)})
# (DECORS_RAYONS) rays of the super finish : entries of a scroll3 page list (LST3, one byte per page of 8 x 8 cells of
# 32 px, page p = columns 8 (p & 7)..+7, rows 8 (p >> 3)..+7) shown by the effect (sx $440, sy 0 : pages 4 and 5) ;
# sources of the game's ray pages, in order of preference : (LST3, BIB3, read in the Hyper image ?, s3 base key)
# = Upper (base PLANS_UPPER s3) then Hyper (PLANS_HYPER s3) ; tables of the original programs (not of the built image)
RAYONS_ENTREES = (4, 5)
RAYONS_SOURCES = (("upper", 0x748344, 0x6EF3F0, False), ("hyper", 0x696048, 0x643C60, True))
SEC_OBJU = "OBJU"                                    # (E3) lot section of the stage object lists (stage converters)
PAGE3 = 192                                          # a BIB3 page : 64 codes (words) then 64 attribute bytes


def pages_rayons(lieu, nb_upper=N0):
    """the 2 ray pages of each source : {source: [(codes, attributes)] } ; checks that every stage list of the source
    (40 Upper stages ; Hyper's 4) points to the same pages at RAYONS_ENTREES, and that both sources have the same
    layout and attributes (codes shifted by a constant)"""
    out = {}
    for nom, a_lst, a_bib, hyp in RAYONS_SOURCES:
        _, lit = lieu(a_lst, hyp); _, lb = lieu(a_bib, hyp)
        h0 = struct.unpack("<h", bytes(lit(0, 2)))[0]; n_ = h0 // 2; assert nom != "upper" or n_ == nb_upper, (nom, n_)
        hdr = struct.unpack("<%dh" % n_, bytes(lit(0, 2 * n_)))
        pg = {tuple(bytes(lit(h + e, 1))[0] for e in RAYONS_ENTREES) for h in hdr}
        assert len(pg) == 1, "DECORS_RAYONS : %s stages do not share their ray pages (%s)" % (nom, pg)
        L = []
        for p in pg.pop():
            b = bytes(lb(PAGE3 * p, PAGE3)); assert len(b) == PAGE3, nom
            L.append((list(struct.unpack("<64H", b[:128])), b[128:]))
        out[nom] = L
    u, h = out["upper"], out["hyper"]; d = h[0][0][0] - u[0][0][0]
    assert all(hc - uc == d for (uc_, _), (hc_, _) in zip(u, h) for uc, hc in zip(uc_, hc_)), "DECORS_RAYONS : Upper / Hyper ray codes"
    assert all(ua == ha for (_, ua), (_, ha) in zip(u, h)), "DECORS_RAYONS : Upper / Hyper ray attributes"
    return out


RAYONS_CODE_MAX = 0x3FFF                             # scroll3 codes are 14 bits (MAME get_tile2_info, FBNeo cps_scr.cpp)


def rayons_famille(src, bases_src, base_s3, cible=None):
    """2 pages (bytes, PS2 order) whose codes reach the game's ray tiles from the family s3 base : the first source whose
    tiles are reachable (every code + shift in [0, RAYONS_CODE_MAX]) -> (bytes, source, shift, None) ; else (cible =
    graphics address of a free 64 KB-aligned slot reachable from the base) the tiles are COPIED there : codes renumbered
    in order from the slot -> (bytes, source, first code, [source tile addresses in order])"""
    for nom, _, _, _ in RAYONS_SOURCES:
        dc = ((bases_src[nom] - base_s3) << 16) // 512; assert ((bases_src[nom] - base_s3) << 16) % 512 == 0
        if all(0 <= c + dc <= RAYONS_CODE_MAX for codes, _ in src[nom] for c in codes):
            return b"".join(struct.pack("<64H", *(c + dc for c in codes)) + att for codes, att in src[nom]), nom, dc, None
    assert cible is not None, "DECORS_RAYONS : no source reachable from the s3 base $%X and no slot for a copy" % base_s3
    nom = RAYONS_SOURCES[-1][0]                       # copy of Hyper's tiles (= Upper's, checked by the construction)
    k0, r = divmod(cible - (base_s3 << 16), 512); assert r == 0 and k0 >= 0, "DECORS_RAYONS : slot $%X" % cible
    u = sorted({c for codes, _ in src[nom] for c in codes}); assert k0 + len(u) - 1 <= RAYONS_CODE_MAX, "DECORS_RAYONS : slot $%X too far" % cible
    m = {c: k0 + i for i, c in enumerate(u)}
    return (b"".join(struct.pack("<64H", *(m[c] for c in codes)) + att for codes, att in src[nom]), nom, k0,
            [(bases_src[nom] << 16) + c * 512 for c in u])


def retouche_lst3(b, nb, p100, pages):
    """imported LST3 section b (lists of 128 bytes behind biased offsets) : RAYONS_ENTREES of every list -> pages"""
    vus = set()
    for j in range(nb):
        d = struct.unpack_from("<h", b, 2 * j)[0] - p100
        if d in vus: continue
        vus.add(d); assert 0 <= d and d + max(RAYONS_ENTREES) < len(b), "LST3 : list %d" % j
        for e, p in zip(RAYONS_ENTREES, pages): b[d + e] = p
    return len(vus)


def lit_tsv(chemin):
    L = open(chemin, encoding="utf-8").read().splitlines(); k = L[0].split("\t"); out = []
    for l in L[1:]:
        if not l.strip(): continue
        d = dict(zip(k, l.split("\t")))
        d["u"] = int(d["upper"], 16); d["e"] = int(d["e"], 16)
        d["hyper"] = [int(x, 16) for x in d["cote"][6:].split(",")] if d["cote"].startswith("hyper:") else []
        for c in ("lecture", "avant", "place"): d[c] = None if d[c] == "-" else int(d[c], 16)
        d["val"] = {} if d["valeurs"] == "-" else {int(a, 16): b for a, b in (x.split("=", 1) for x in d["valeurs"].split(","))}
        out.append(d)
    return out


def sections(lot, base):
    """lot directory (HSFADC01 header : n at +32, n x (name, tagged pointer) at +36) -> {name: (offset, size)}"""
    n = struct.unpack_from("<H", lot, 32)[0]; S = []
    for i in range(n):
        nom = lot[36 + 8 * i:40 + 8 * i].decode(); p = struct.unpack_from("<I", lot, 40 + 8 * i)[0]
        assert p & 0xFF000000 == TAG and base <= p & 0xFFFFFF < base + len(lot), "lot : section %s at $%08X" % (nom, p)
        S.append(((p & 0xFFFFFF) - base, nom))
    S.sort(); fin = struct.unpack_from("<I", lot, 16)[0] - TAG - base
    return {nom: (o, (S[i + 1][0] if i + 1 < len(S) else fin) - o) for i, (o, nom) in enumerate(S)}


def suites_pas(lit, racines, debut, fin):
    """(E3, ANIO) closure of animation step runs : lit(k, n) bytes (PS2 order) of a block whose offset 0 is an even
    address ; racines = offsets of the roots (tables of s16 offsets from the root to the 1st step of each animation ; a
    root table ends at its lowest step above it, or at its first entry that cannot be a step : odd or outside [debut,
    fin) ; measured on Upper's T_971E70 : root $B4C has 8 real entries, its 9th word is data) ; a step is 8 bytes, type byte = PS2 byte k ^ 1 : bit 7 = jump (absolute
    long at +8, the run ends at +12), bit 6 = held (ends at +8), else next step at +8 (Upper's step walker read in the
    68K : MOVE.B (A0),D0 ; BMI ; BTST #6 ; ADDQ.W #8,A0). Returns (end of the farthest run, number of runs) ; stops on a
    1st step outside [debut, fin) or a run that leaves it : a block copied byte for byte is then CLOSED for the walker"""
    fin_max = 0; n_suites = 0
    for r in sorted(set(racines)):
        prem = []
        for n in range(256):
            hauts = [p for p in prem if p > r]
            if hauts and r + 2 * n >= min(hauts): break
            p = r + struct.unpack("<h", bytes(lit(r + 2 * n, 2)))[0]
            if p % 2 or not debut <= p < fin: break
            prem.append(p)
        assert prem, "ANIO : root %x without a step in the block" % r
        for p in sorted(set(prem)):
            a = p
            for _ in range(4096):
                assert a + 8 <= fin, "ANIO : run from %x leaves the block at %x" % (p, a)
                t = bytes(lit(a ^ 1, 1))[0]
                if t & 0x80: e = a + 12; break
                if t & 0x40: e = a + 8; break
                a += 8
            else: raise AssertionError("ANIO : run from %x does not end" % p)
            assert e <= fin, "ANIO : run from %x ends at %x, beyond %x" % (p, e, fin)
            fin_max = max(fin_max, e); n_suites += 1
    return fin_max, n_suites


def retouche_obju(b, nb, p100, y_emplacement):
    """(E3) OBJU section of a lot (biased header of nb s16 + lists of 16-byte records, PS2 order, each ended by a negative
    word) -> (new section, report) : every list REBUILT with its class 00 records only (class = high byte of word 0) and
    word +$A (the object's $1A = slot of its frames of types $00-$06) REPLACED by y_emplacement (the lot carries the slot
    of its own port : $6000 = slot 3 in SFA2) ; records of other classes dropped and counted ; same biased header"""
    vus = {}; ordre = []; gardes = retires = 0
    for j in range(nb):
        d = struct.unpack_from("<h", b, 2 * j)[0] - p100
        if d not in vus:
            recs = b""; o = d
            while struct.unpack_from("<h", b, o)[0] >= 0:
                w = list(struct.unpack_from("<8H", b, o)); o += 16
                if w[0] >> 8 != 0x00: retires += 1; continue
                w[5] = y_emplacement; recs += struct.pack("<8H", *w); gardes += 1
            vus[d] = recs + struct.pack("<h", -1) + bytes(14)
        ordre.append(vus[d])
    out = bytearray(2 * nb); out += bytes(-len(out) % 4); pos = {}
    for j, l in enumerate(ordre):
        if l not in pos: pos[l] = len(out); out += l
        struct.pack_into("<h", out, 2 * j, pos[l] + p100)
    return bytes(out), "%d class 00 record(s) kept ($1A = $%04X), %d record(s) of other classes dropped" % (gardes, y_emplacement, retires)


def compose_t3(rows, lieu, lots, liste, adr68, rayons=None, objets=None):
    """rows : decors_tables.tsv ; lieu(u, hyp) -> (execution address, lit(k, n)) of the table in the graft ; lots
    {game: dict(lot, base, nb, p100)} (decors_lots.charge) ; liste : activated $100 ; adr68(ps2) -> 68K address of a
    graft data address (SUP1) ; rayons (DECORS_RAYONS) : {game: 2 page numbers} written at RAYONS_ENTREES of every
    imported LST3 list (None : the lot bytes as they are) ; objets (E3, DECORS_OBJETS) : Y word of slot 5 written into
    the imported OBJU records (None : jalon B, one empty list ; the ANIO row is then not given). Returns (t3 bytes, PS2 order ; [dict(row, a, nv, taille, deux)] ; report lines)"""
    t3 = bytearray(); tab = []; rap = []
    sec = {j: sections(lots[j]["lot"], lots[j]["base"]) for j, _, _ in JEUX}
    def s_lot(jeu, nom):
        assert nom in sec[jeu], "DECORS_FAM : section %s absent from the %s lot" % (nom, jeu)
        o, n = sec[jeu][nom]; return lots[jeu]["lot"][o:o + n]
    nb_bib1 = (SUP1 - 0x69B830) // 128                # Upper BIB1 blocks (distance to SUP1, the next table)
    for r in rows:
        if r["genre"] == "code": continue
        assert r["place"] and len(t3) + r["place"] <= T3[1] - T3[0], "DECORS_FAM : T3 full (%s)" % r["nom"]
        hyp = bool(r["hyper"]); a, lit = lieu(r["u"], hyp); slot = len(t3); t3 += bytes(r["place"]); e = r["e"]
        if r["genre"] == "dec:liste":                  # (decors jalon B, D-E3-2) OBJ : lists of 16-byte records ended by a
            # negative word (read by 0x4C1B0) ; Upper's header + lists copied ; every activated imported stage reads ONE
            # empty list (a terminator record) : plans only, no object ; not activated : fallback (Upper's stage $00)
            hdr = struct.unpack("<%dh" % N0, bytes(lit(0, 2 * N0)))
            assert hdr[0] >= 2 * N0 and min(hdr) >= 2 * N0, "%s : header %s" % (r["nom"], hdr[:4])
            def bout(o):                              # end of the list at o (terminator record included)
                while struct.unpack("<h", bytes(lit(o, 2)))[0] >= 0: o += 16
                return o + 16
            fin = max(bout(h) for h in hdr); corps = bytes(lit(2 * N0, fin - 2 * N0)); assert len(corps) == fin - 2 * N0, r["nom"]
            H = slot + r["avant"]; dz = 2 * N - 2 * N0; vide = H + 2 * N + len(corps)
            assert vide + 16 <= slot + r["place"], "%s : slot too small" % r["nom"]
            t3[vide:vide + 16] = struct.pack("<h", -1) + bytes(14)      # the empty list (PS2 order : LE words)
            new = [h + dz for h in hdr]
            imp = {}                                     # (E3, objets) game -> (offset of its retouched OBJU in t3, p100, bytes)
            if objets is not None:                      # imported lists : the lot's OBJU, class 00 records only, $1A = slot 5
                q = vide + 16
                for jeu, fam, p100 in JEUX:
                    b, txt = retouche_obju(s_lot(jeu, SEC_OBJU), lots[jeu]["nb"], p100, objets)
                    q = (q + 3) & ~3; assert q + len(b) <= slot + r["place"], "%s : slot too small for the %s lists" % (r["nom"], jeu)
                    t3[q:q + len(b)] = b; imp[jeu] = (q, p100, b); q += len(b)
                    rap.append("%s : %s : %s, %d o" % (r["nom"], jeu, txt, len(b)))
            for i in range(N0, N):
                dd = 2 * i; jeu = FAM_DE.get(dd)
                if dd in liste and jeu in imp:
                    q, p100, b = imp[jeu]; j = (dd - p100) // 2
                    assert j < lots[jeu]["nb"], "%s : $%02X beyond the %s lot" % (r["nom"], dd, jeu)
                    new.append(q + struct.unpack_from("<h", b, 2 * j)[0] - p100 - H)
                else:
                    new.append(vide - H if dd in liste and jeu else new[0])
            assert all(-0x8000 <= v < 0x8000 for v in new), r["nom"]
            t3[H:H + 2 * N] = struct.pack("<%dh" % N, *new); t3[H + 2 * N:H + 2 * N + len(corps)] = corps
            for i in range(N0):                          # P3 : the 40 Upper entries read the same lists
                n_ = bout(hdr[i]) - hdr[i]
                assert t3[H + new[i]:H + new[i] + n_] == bytes(lit(hdr[i], n_)), "%s : entry %d differs" % (r["nom"], i)
            nv = TAG | (T3[0] + H); taille = fin
            rap.append("%s : header %d -> %d, lists %d o, %s for %s, $%06X" % (r["nom"], N0, N, len(corps),
                       "lists of the lot (E3)" if objets is not None else "empty list", ' '.join('$%02X' % d for d in sorted(liste)) or '-', T3[0] + H))
        elif r["genre"] == "dec:anio":                 # (E3, DECORS_OBJETS) ANIO : roots of the stage animations (T_971E70)
            # header 40 -> 93 ; Upper's block (header end -> end of the farthest step run, closed : suites_pas) copied
            # byte for byte after it ; the ANIU+ANIM sections of each lot (biased header + roots + steps, adjacent in the
            # lot) copied byte for byte BEFORE it ; steps hold absolute longs only (frames, jumps) that keep reading the
            # originals (zone, lots) ; root -> step offsets are internal to each block
            assert objets is not None, "%s : only with DECORS_OBJETS" % r["nom"]
            hdr = struct.unpack("<%dh" % N0, bytes(lit(0, 2 * N0)))
            assert min(hdr) >= 2 * N0, "%s : header %s" % (r["nom"], hdr[:4])
            fin, ns = suites_pas(lit, hdr, 2 * N0, 0x8000)
            corps = bytes(lit(2 * N0, fin - 2 * N0)); assert len(corps) == fin - 2 * N0, r["nom"]
            H = slot + r["avant"]; dz = 2 * N - 2 * N0; zones = {}; bas = H
            for jeu, fam, p100 in JEUX:
                if r[jeu] == "-": continue
                noms = r[jeu].split("+"); o0, _ = sec[jeu][noms[0]]; o1 = o0
                for nm in noms:
                    assert sec[jeu][nm][0] == o1, "%s : %s : section %s not adjacent" % (r["nom"], jeu, nm); o1 += sec[jeu][nm][1]
                b = bytes(lots[jeu]["lot"][o0:o1]); nb = lots[jeu]["nb"]
                racines = [struct.unpack_from("<h", b, 2 * j)[0] - p100 for j in range(nb)]
                fi, ni = suites_pas(lambda k, n: b[k:k + n], racines, 0, len(b))
                rap.append("%s : %s : %d roots, %d step runs closed in the %s block (%d o)" % (r["nom"], jeu, len(set(racines)), ni, r[jeu], len(b)))
                bas -= len(b); bas &= ~3; zones[jeu] = (bas, p100, b)
            assert bas >= slot and H - bas <= 0x8000, "%s : imported data do not fit before the header (%d o)" % (r["nom"], H - bas)
            for jeu, (z, p100, b) in zones.items(): t3[z:z + len(b)] = b
            new = [h + dz for h in hdr]
            for i in range(N0, N):
                dd = 2 * i; jeu = FAM_DE.get(dd)
                if dd in liste and jeu in zones:
                    z, p100, b = zones[jeu]; j = (dd - p100) // 2
                    assert j < lots[jeu]["nb"], "%s : $%02X beyond the %s lot" % (r["nom"], dd, jeu)
                    new.append(z + struct.unpack_from("<h", b, 2 * j)[0] - p100 - H)
                else: new.append(new[0])
            assert all(-0x8000 <= v < 0x8000 for v in new) and H + 2 * N + len(corps) <= slot + r["place"], r["nom"]
            t3[H:H + 2 * N] = struct.pack("<%dh" % N, *new); t3[H + 2 * N:H + 2 * N + len(corps)] = corps
            assert all(new[i] == hdr[i] + dz for i in range(N0)) and t3[H + 2 * N:H + 2 * N + len(corps)] == bytes(lit(2 * N0, len(corps))), r["nom"]   # P3
            nv = TAG | (T3[0] + H); taille = fin
            rap.append("%s : header %d -> %d, Upper block %d o (%d step runs closed), imported %s, $%06X" % (r["nom"], N0, N, len(corps), ns,
                       ' '.join("%s %d o" % (j, len(z[2])) for j, z in zones.items()) or '-', T3[0] + H))
        elif r["genre"].startswith("dec"):
            hdr = struct.unpack("<%dh" % N0, bytes(lit(0, 2 * N0))); lect = r["lecture"]
            assert hdr[0] == 2 * N0 and min(hdr) >= 2 * N0, "%s : header %s" % (r["nom"], hdr[:4])
            fin = max(hdr) + lect; corps = bytes(lit(2 * N0, fin - 2 * N0)); assert len(corps) == fin - 2 * N0, r["nom"]
            H = slot + r["avant"]; dz = 2 * N - 2 * N0                       # header grows by 106 bytes
            # imported data of both families just below the header (SFA2 nearest), whole lot sections (their small
            # biased header included : offsets inside the section are kept)
            zones = {}; bas = H
            for jeu, fam, p100 in JEUX:
                nom_s = r[jeu]
                if nom_s == "-": continue
                b = bytearray(s_lot(jeu, nom_s))
                if r["genre"] == "dec:bib1":           # LST1 : block numbers -> after Upper's BIB1 blocks
                    ll = s_lot(jeu, "LLEN"); vus = set()
                    for j in range(lots[jeu]["nb"]):
                        d = struct.unpack_from("<h", b, 2 * j)[0] - p100
                        if d in vus: continue
                        vus.add(d)
                        for k in range(ll[4 * j]): b[d + k] += nb_bib1; assert b[d + k] < 256, "LST1 : block > 255"
                if r["nom"] == "LST3" and rayons:       # (DECORS_RAYONS) ray pages of the family BIB3 copy
                    n_ = retouche_lst3(b, lots[jeu]["nb"], p100, rayons[jeu])
                    rap.append("LST3 : %s : %d list(s), entries %s -> pages %s (rays)" % (jeu, n_, RAYONS_ENTREES, ' '.join('$%02X' % p for p in rayons[jeu])))
                bas -= len(b); bas &= ~3; zones[jeu] = (bas, p100, bytes(b))
            assert bas >= slot and H - bas <= 0x8000, "%s : imported data do not fit before the header (%d o)" % (r["nom"], H - bas)
            for jeu, (z, p100, b) in zones.items(): t3[z:z + len(b)] = b
            new = [h + dz for h in hdr]
            for i in range(N0, N):
                dd = 2 * i; jeu = FAM_DE.get(dd)
                if dd in liste and jeu in zones:
                    z, p100, b = zones[jeu]; j = (dd - p100) // 2
                    assert j < lots[jeu]["nb"], "%s : $%02X beyond the %s lot" % (r["nom"], dd, jeu)
                    new.append(z + struct.unpack_from("<h", b, 2 * j)[0] - p100 - H)
                else:
                    new.append(new[0])                    # fallback : Upper's stage $00
                    if dd in liste: rap.append("%s : activated $%02X (%s) has no section (%s) : fallback entry 0 (Upper's stage $00)" % (r["nom"], dd, jeu, r[jeu] if jeu else '-'))   # (review D3) traced, e.g. PAL1 / LST1 of a SFA1 stage (no scroll1)
            assert all(-0x8000 <= v < 0x8000 for v in new) and H + 2 * N + len(corps) <= slot + r["place"], r["nom"]
            t3[H:H + 2 * N] = struct.pack("<%dh" % N, *new); t3[H + 2 * N:H + 2 * N + len(corps)] = corps
            for i in range(N0):                          # P3 : the 40 Upper entries read the same bytes
                assert t3[H + new[i]:H + new[i] + lect] == bytes(lit(hdr[i], lect)), "%s : entry %d differs" % (r["nom"], i)
            nv = TAG | (T3[0] + H); taille = fin
            rap.append("%s : header %d -> %d, body %d o, imported %s, $%06X" % (r["nom"], N0, N, len(corps),
                       ' '.join("%s %d o" % (j, len(z[2])) for j, z in zones.items()) or '-', T3[0] + H))
        elif r["genre"] == "directe":
            orig = bytes(lit(0, N0 * e)); assert len(orig) == N0 * e, r["nom"]
            out = bytearray(orig)
            for i in range(N0, N):
                dd = 2 * i; jeu = FAM_DE.get(dd); v = orig[:e]
                if dd in liste and dd in r["val"]: k = int(r["val"][dd], 16) // 2; v = orig[e * k:e * k + e]
                elif dd in liste and jeu and r[jeu] != "-":
                    p100 = dict((j, p) for j, _, p in JEUX)[jeu]; b = s_lot(jeu, r[jeu]); o = (dd - p100) // 2 * e
                    assert o + e <= len(b), "%s : $%02X beyond the section" % (r["nom"], dd); v = b[o:o + e]
                elif dd in liste: raise AssertionError("%s : activated $%02X has neither a value (tsv) nor a section of its lot" % (r["nom"], dd))
                out += v
            assert len(out) == N * e <= r["place"]
            t3[slot:slot + len(out)] = out; nv = TAG | (T3[0] + slot); taille = N0 * e
            assert out[:N0 * e] == orig
            rap.append("%s : %d -> %d entries of %d o, $%06X%s" % (r["nom"], N0, N, e, T3[0] + slot, ' (Hyper readers %s)' % ' '.join('%x' % h for h in r["hyper"]) if hyp else ''))
        elif r["genre"] == "bib":
            up = bytes(lit(0, 128 * nb_bib1)); assert len(up) == 128 * nb_bib1
            b1 = s_lot("sfa2", r["sfa2"]); cel = TAG | (lots["sfa2"]["base"] + sec["sfa2"]["CEL1"][0])
            s68 = adr68(lieu(SUP1, False)[0]); c68 = cel & 0xFFFFFF
            assert (c68 - s68) % 64 == 0 and c68 > s68, "BIB1 : CEL1 $%06X not on a 64-byte step from SUP1 $%06X (lot v3, D-F)" % (c68, s68)
            k0 = (c68 - s68) // 64; ws = struct.unpack("<%dH" % (len(b1) // 2), b1)
            assert max(ws) + k0 < 0x10000, "BIB1 : super-tile number > $FFFF"
            nouv = struct.pack("<%dH" % len(ws), *(w + k0 for w in ws)); nb = nb_bib1 + len(b1) // 128
            assert nb <= 256 and len(up) + len(nouv) <= r["place"], "BIB1 : %d blocks" % nb
            t3[slot:slot + len(up) + len(nouv)] = up + nouv; nv = TAG | (T3[0] + slot); taille = len(up)
            rap.append("BIB1 : %d Upper blocks + %d SFA2 blocks (super-tiles from $%04X : CEL1 $%06X, SUP1 $%06X), $%06X" % (nb_bib1, len(b1) // 128, k0, c68, s68, T3[0] + slot))
        else: raise AssertionError("DECORS_FAM : kind %s (%s)" % (r["genre"], r["nom"]))
        tab.append(dict(r=r, a=a, nv=nv, taille=taille, deux=(e == 4 and r["genre"] == "directe")))
    while len(t3) % 16: t3 += b"\0"
    return bytes(t3), tab, rap


def tables_sauts(rows, liste, resout):
    """6 jump tables -> rows in the shape of x2_tables.tsv for the lot G code of greffe3.py (genre code:93) ; activated
    stage values resolved by resout(text, table, $100) -> X2 value ('#K' = entry K of the same table, hex execution address) ;
    fallback of every imported entry : entry 0 (Upper's stage $00)"""
    out = []
    for r in rows:
        if r["genre"] != "code": continue
        v = ["28-5c=#0"]
        for dd in sorted(liste):
            assert dd in r["val"], "DECORS_LISTE : $%02X without a value in %s (decors_tables.tsv)" % (dd, r["nom"])
            v.append("%x=%s" % (dd // 2, resout(r["val"][dd], r["nom"], dd)))
        out.append(dict(lot="DEC", u=r["u"], adr=r["u"], hyp=False, cote="UPPER", genre="code:%d" % N, e=4, n0=N0, R=1,
                        valeurs=" ".join(v), sites=[], tous=True, consts=[], gardes=set(), hyper=[], nom=r["nom"]))
    return out
