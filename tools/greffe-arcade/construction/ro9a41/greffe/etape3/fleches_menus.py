#!/usr/bin/env python3
# (sprite_version, 21/11) Small menu arrows of Hyper + Arcade, made at build time from the game's own arrow (no game data
# in the repository): the grey cursor arrow of Hyper's character select (slot-0 objects, 2 tiles of the common bank
# e545 + Y-flipped copies: top half of the arrow, the frame draws the bottom half mirrored) is read from the player's ISO
# (X_DATA, bank 545) and REDUCED by a fixed rule (1 pixel out of 2 in both directions on the top half, rows 5, 7 ... 15,
# columns 2, 4 ... 16 of the 32 x 16 pair), keeping the tip column (17) and the pens (palette bands, same palette
# animation). Result: two 16 x 16 tiles laid out like the originals (left / right of the pair), so a frame keeps its
# entries, attributes and offsets and only changes its tile codes. Reusable for other menus (mode screen, SHADALOO
# plates: arrows on both sides = the X-flipped frame of the same pair).
# Also here, reusable: bank tile reader (ISO), slot-0 table extension (f545 of the construction), extra graphics placed
# through <construction>/decors_gfx/plan.tsv (the stage mechanism of E1, read by paquet_fbneo.py and by the benches).
# Reserved (re/allocations.tsv): slot-0 local codes $6FF0-$6FFF ; graphics $284F000-$284FFFF (codes $509E0-$509FF).
# (plaques SHADALOO, 22/11) pose_menus : ONE pose_gfx / prolonge_e0 call per construction for every menu tile (small arrow
# of SPRITE_VERSION and of MODES_SHADALOO, hidden mode names of MODES_SHADALOO) ; the codes are these constants only
# (provisional numbers, to move here if the code-space map of work/carte_occupation says otherwise).
import csv, hashlib, os, struct, sys

CODES_E0 = (0x6FF0, 0x7000)          # slot-0 local codes for the menus (end excluded) : 16, ALL taken with MODES_SHADALOO
FLECHE_E0 = 0x6FF0                   # small arrow : 2 codes (left / right tile of the pair) ; then the hidden mode names
                                     # (MODES_SHADALOO : 4 + 3 + 3 + 4 consecutive codes, $6FF2-$6FFF), tiles 2-15
GFX = (0x284F000, 0x2850000)         # graphics range for the menus (end excluded) ; one 16 x 16 tile = 128 bytes
T = 128
NOM_GFX = "menus_hsfa.bin"

def _chemins():
    """manifest of the extracted modules and X_DATA of the ISO (placeholders of the build ; SV_EXTRACT / SV_XDATA / SV_UT
    for a standalone run)"""
    ext = os.environ.get("SV_EXTRACT", "@HA_EXTRACT@"); xd = os.environ.get("SV_XDATA", "@HA_XDATA@")
    ut = os.environ.get("SV_UT", "@HA_UT@")
    if ut not in sys.path: sys.path.append(ut)            # lz148778 (decompression of the bank files)
    return os.path.join(ext, "manifest.csv"), xd

def tuiles_banque(n, codes):
    """16 x 16 tiles (pens 0-15, 15 = transparent) of bank file n of the ISO for the given local codes"""
    man, xd = _chemins()
    import anthgfx                                        # translator folder (already on sys.path in the build)
    m = {int(r['idx']): (int(r['offset']), int(r['size'])) for r in csv.DictReader(open(man, encoding='utf-8'))}
    o, s = m[n]
    with open(xd, 'rb') as f:
        f.seek(o); buf = f.read(s)
    t = {mm: px for k, mm, px in anthgfx.tiles(buf) if k == 1 and mm in codes}
    assert all(c in t and t[c] is not None for c in codes), 'bank %d : tiles %s missing' % (n, [hex(c) for c in codes if c not in t])
    return {c: [[int(t[c][y][x]) for x in range(16)] for y in range(16)] for c in codes}

def petite_fleche(g, d):
    """two 16 x 16 tiles of the game's arrow (left g, right d : top half, tip on the right) -> two tiles of the small
    arrow, same layout : rows 5, 7 ... 15 and columns 2, 4 ... 16 of the pair, placed in rows 10-15, tip kept at column 17"""
    paire = [g[y] + d[y] for y in range(16)]
    L, C = list(range(5, 16, 2)), list(range(2, 17, 2))   # 6 rows x 8 columns
    pointe = 17
    toile = [[15] * 32 for _ in range(16)]
    for i, y in enumerate(L):
        for j, x in enumerate(C):
            toile[16 - len(L) + i][pointe - len(C) + 1 + j] = paire[y][x]
    for i in range(len(L)):                                # a filled triangle, rows widening towards the middle
        lig = toile[16 - len(L) + i]
        assert lig[pointe - len(C) + 1] != 15, 'small arrow : row %d does not start at the left edge' % i
    return [r[:16] for r in toile], [r[16:] for r in toile]

def encode(px):
    """16 x 16 tile (pens) -> 128 bytes, MAME internal format (as src/hsfa/hsfa_gfx.py encode) : row = 2 groups of
    8 pixels, group = 4 bytes, byte b = bit b of the pens, pixel 0 = most significant bit"""
    out = bytearray()
    for y in range(16):
        for h in range(2):
            for b in range(4):
                v = 0
                for x in range(8): v |= ((px[y][8 * h + x] >> b) & 1) << (7 - x)
                out.append(v)
    return bytes(out)

def prolonge_e0(dossier, entrees):
    """f545.bin of <construction>/banques_hx : local code -> global tile code ; holes $FFFFFFFF ; the codes must be free ;
    file removed then rewritten (never through a link)"""
    f = os.path.join(dossier, "f545.bin")
    with open(f, 'rb') as h: d = h.read()
    V = list(struct.unpack('<%dI' % (len(d) // 4), d))
    for c, g in sorted(entrees.items()):
        assert CODES_E0[0] <= c < CODES_E0[1], 'code $%X out of $%X-$%X' % (c, CODES_E0[0], CODES_E0[1] - 1)
        if len(V) <= c: V += [0xFFFFFFFF] * (c + 1 - len(V))
        assert V[c] == 0xFFFFFFFF, 'f545.bin : code $%X already taken ($%X)' % (c, V[c])
        V[c] = g
    os.remove(f)
    with open(f, 'wb') as w: w.write(struct.pack('<%dI' % len(V), *V))
    return len(d) // 4, len(V)

def pose_gfx(construction, tuiles):
    """tiles -> <construction>/decors_gfx/menus_hsfa.bin at GFX[0] + plan.tsv line (appended ; file created if absent)"""
    S = os.path.join(construction, "decors_gfx"); os.makedirs(S, exist_ok=True)
    b = b"".join(tuiles); assert GFX[0] + len(b) <= GFX[1]
    with open(os.path.join(S, NOM_GFX), 'wb') as w: w.write(b)
    p = os.path.join(S, "plan.tsv")
    L = open(p, encoding='utf-8').read().splitlines() if os.path.exists(p) else \
        ["# name\taddress\tsize\tmd5 (extra tiles of hsfa_gfx.bin : stages E1, menus of Hyper + Arcade)"]
    assert not any(l.split('\t')[0] == NOM_GFX for l in L), 'plan.tsv : %s already there' % NOM_GFX
    L.append("%s\t%07X\t%d\t%s" % (NOM_GFX, GFX[0], len(b), hashlib.md5(b).hexdigest()))
    with open(p, 'w', encoding='utf-8', newline='\n') as w: w.write("\n".join(L) + "\n")
    return [(GFX[0] + T * i) // T for i in range(len(tuiles))]

_MENUS = {}

def pose_menus(construction, fleche, journal=print):
    """the menu tiles of the construction, in ONE pose_gfx / prolonge_e0 call : fleche = (g, d) tiles of the small arrow ;
    with MODES_SHADALOO=1 also the 4 hidden mode names (modes_shadaloo.tuiles_plaques : only their non-empty tiles, 14).
    Codes and tiles in the same order, from FLECHE_E0 / GFX[0] ; noms = [(first code, first tile in the band, tiles)]. Idempotent : the first caller
    (SPRITE_VERSION or MODES_SHADALOO) poses everything, later calls get the same codes. Without MODES_SHADALOO : exactly
    the 2 tiles and 2 codes of SPRITE_VERSION (21/11)."""
    cle = os.path.abspath(construction)
    if cle in _MENUS:
        assert _MENUS[cle][0] == fleche, 'pose_menus : another small arrow'
        return _MENUS[cle][1]
    tuiles = [encode(fleche[0]), encode(fleche[1])]
    noms, c = [], FLECHE_E0 + 2
    if os.environ.get("MODES_SHADALOO", "0") == "1":
        import modes_shadaloo as MS
        for prem, tt in MS.tuiles_plaques():          # per name : first non-empty tile of the band, its tiles
            noms.append((c, prem, len(tt))); c += len(tt)
            tuiles += [encode(t) for t in tt]
    assert c <= CODES_E0[1], 'menus : %d codes for %d' % (c - FLECHE_E0, CODES_E0[1] - FLECHE_E0)
    gl = pose_gfx(construction, tuiles)
    assert all(g >> 4 == gl[0] >> 4 for g in gl), 'menu tiles across 16 codes'
    codes = {FLECHE_E0 + i: gl[i] for i in range(len(gl))}
    n_av, n_ap = prolonge_e0(os.path.join(construction, 'banques_hx'), codes)
    if noms:
        journal('menus : noms caches : codes $%X-$%X -> tuiles $%X-$%X ; f545 %d -> %d' % (FLECHE_E0 + 2, c - 1, gl[2], gl[-1], n_av, n_ap))
    r = {'fleche': (FLECHE_E0, FLECHE_E0 + 1), 'gl': gl, 'noms': noms, 'f545': (n_av, n_ap)}
    _MENUS[cle] = (fleche, r)
    return r
