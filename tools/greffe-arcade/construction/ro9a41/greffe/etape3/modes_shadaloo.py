#!/usr/bin/env python3
# (plaques SHADALOO, 22/11) MODES_SHADALOO=1 : on Hyper's MODE screen (NORMAL / MAZI / SAIKYO / CLASSIC), LEFT or RIGHT
# alone switches the mode under the cursor to its hidden S-ISM SHADALOO of the same colour and back (Hyper : Start held +
# left / right), and the chosen plate then shows the hidden mode's name : NORMAL <-> STALKER (SHADALOO-C), MAZI <-> SF III
# (B), SAIKYO <-> SF II' (D), CLASSIC <-> MVSC (A). Two small arrows (the reduced arrow of the version list, §248) frame
# the chosen plate instead of Hyper's big grey arrow. Greffe "Hyper + Arcade" only (decisions of 21/11, ATTENTES « Menus »).
# Probed on ro9a45 (work/menus_hyper/plaques/ETAT.md, 22/11) :
#   - mode cursor = player +$5C : 0-3 = the 4 modes, 4-7 = hidden (4 = SHADALOO-A CLASSIC, 5 = B MAZI, 6 = C NORMAL,
#     7 = D SAIKYO) ; the only writer on this screen (va 0x31bc0c..) : D1 = cursor + 8 (up) / + $10 (down), + $18 if
#     Start is held ($11A bit 7) and left / right is new, + $18 again if the character has no SF II' mode ($103 >= $24 or
#     T_d63d0[$117] = 0 : row 6 = same toggles except SAIKYO) ; cursor = T_d6380[D1]. Rows 1-2 (up / down) keep 4-7 : up /
#     down stay LOCKED on a hidden mode, as in Hyper. Validation reads $5C (4-7 -> $123 / $133 : the hidden mode).
#   - display : arrow object (class $10 type 6, phase « modes », va 0x341150..) : y = T_5c6c10[$5C] ($FFF0 for 4-7 : no
#     arrow), 4 plate palettes = T_5c6c20[$5C x 4 + i] (4-7 : all « not chosen ») ; plate objects (one per mode, row in
#     $3D, va 0x76a14..) : shifted 4 px when $5C = row ; animation $1A + row (table $0F8598) = 2 entries (the two phases of
#     the flickering frame), frames of 8 entries, the LAST one = the name (4-tile block, bank 545 codes $131C + 4 x row).
# Sites (mode screen only ; nothing in combat) :
#   E  va 0x31bc0c +6     : BEQ after BTST #7,$11A(A6) -> NOP : left / right toggle without Start (Start is ignored :
#                           Start + left / right still toggles, as left / right alone). Same table T_d6380, so up / down
#                           stay locked on a hidden mode and SAIKYO keeps its SF2' restriction.
#   Y  T_5c6c10 rows 4-7  : $FFF0 -> y of the plate of the same colour (data, in place ; only reader va 0x341530)
#   P  T_5c6c20 rows 4-7  : « all off » -> palettes of cursor 3 / 1 / 0 / 2 (the chosen state of that plate ; only reader)
#   Q  va 0x76a58 plate   : MOVE.B $5C(A0),D0 ; CMP.B $3D(A6),D0 -> JSR md_plaque ; NOP (per frame, 4 plates a player,
#                           mode screen only) : row of the cursor (hidden -> its plate) for the 4 px shift, and the plate of
#                           the hidden mode gets OUR script (same flags, copies of its 2 frames with the hidden name), by
#                           swapping the script pointer ($1C / $1E) phase for phase ; back to Hyper's script otherwise.
#                           Fast path (cursor 0-3 and Hyper's script) : 7 instructions.
#   F  va 0x341150 arrow  : ADDI.B #$18,D0 ; BRA anim -> JMP md_fleche ; NOP at the start of the arrow's MODE phase :
#                           our script (J1 / J2) -> one frame of 8 entries : the small arrow (fleches_menus.py, codes
#                           $6FF0 / $6FF1) on each side of the chosen plate, same palette (and palette animation) ; layer
#                           byte $8 = 0 instead of 2 (drawn over the plates : 4 px overlap on the frame, mock-up).
#   V  va 0x34139C arrow  : BSR.W anim_palette ; MOVEQ #0,D0 -> JMP md_vis (per frame, phases 2 / 4 / 6 of the arrow, also
#                           reached from the variant at img $A828E) : Hyper's routine, then visibility (decisions of
#                           22/11) : the small arrows only when the plates are in place (arrow phase 4 for DELAI = 8
#                           frames : the plate panels stop 3-4 frames after the arrow, measured J1 Arcade, J1 / J2 VERSUS ;
#                           slide tables asserted, GLISSE ; nothing during the slides in and out) and not on SAIKYO for a
#                           character without SF II' (S : Hyper's own test of the cursor) ; hidden = y $FFF0 (Hyper's own
#                           « no arrow »), counter = arrow byte $7F (0 outside phase 4). This is a DELAY, not a reading of
#                           the plates (no pointer from the arrow to the panel : RAM searched, 22/11).
#                           Cycles (outils/cycles_talon.py on the produced words, per arrow and frame, mode screen only) :
#                           Hyper 114 ; shown 250 (+136) ; SAIKYO with SF II' 344 (+230), without 320 (+206) ; delay 218
#                           (+104) ; slides 186 (+72).
#   S  va 0x31BD88        : CMPI.B #$24,$103(A6) ; BGE ; ... LEA T_sf2 (read only : the table of the SF II' test).
# Tiles (made at build time from the ISO, nothing of the game in the repository) : the 4 names are composed from the
# letters of Hyper's own plate names (bank 545, $131C-$132B : columns below) and from drawn letters (T, E, F, V « variant
# B » and the prime of SF II', decisions of 21/11) -> their non-empty tiles only (STALKER 4, SF III 3, SF II' 3, MVSC 4 :
# the frame's 4-tile block becomes a 3-tile block one tile to the right, with our own copy of the frame's positions),
# local codes $6FF2-$6FFF after the small arrow's $6FF0 / $6FF1 (the 16 reserved codes), placed by
# fleches_menus.pose_menus (ONE pose_gfx / f545 call with the small arrow).
# MODES_SHADALOO=0 (default) : nothing changes. Talons at MODES_SHADALOO_TALON (default $364200, re/allocations.tsv,
# $364200-$3647FF ; assertions : the block must be zero and above the last translated instruction ; sprite_version.
# garde_tables : the native data below the menus' talons end MARGE_MENUS under the lowest block, review R1 22/11).
# Standalone use (prototype on a frozen build) : modes_shadaloo.py CARTE_IMAGE ROMS_DIR [TALON_HEX]
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprite_version as SV
import fleches_menus as FM

MODE = os.environ.get("MODES_SHADALOO", "0")
ACTIF = MODE == "1"
TALON_DEFAUT = 0x364200
TAILLE_MAX = 0x600
DELAI = 8       # V : images de la phase 4 de la flèche avant de montrer les petites flèches (voir talon_vis)

SITES = {   # name : (va of the first line, offset from that line, expected bytes)
    'E_start': (0x31BC0C, 0, '082e0007011a673e'),           # BTST #7,$11A(A6) ; BEQ.S (no left / right toggle)
    'Y_lea': (0x341530, 2, '41f9........3d700000'),         # LEA T_5c6c10,A0 ; MOVE.W (A0,D0.W),$16(A6)
    'P_lea': (0x34164C, 2, '43f9........d0f10000'),         # LEA T_5c6c20,A1 ; ADDA.W (A1,D0.W),A0
    'Q_plaque': (0x76A58, 0, '1028005cb02e003d660e'),       # MOVE.B $5C(A0),D0 ; CMP.B $3D(A6),D0 ; BNE.S
    'A_init': (0x76930, 0, '701ad02e003d'),                  # MOVEQ #$1A,D0 ; ADD.B $3D(A6),D0 (plate animation)
    'F_modes': (0x341150, 0, '060000186000....'),           # arrow, mode phase : ADDI.B #$18,D0 ; BRA anim
    'V_fleche': (0x34139C, 0, '6100....7000102c005cb02e005f67066100....61..4e75'),   # arrow, per frame (phases 2 / 4 / 6)
    'S_sf2': (0x31BD88, 0, '0c2e002401036c..7000102e01172f012f0841f9........41f00000'),   # cursor : no SF II' test
    # V : the slide tables are READ FROM THE CODE (LEA of their first word), never at a fixed image address : the image
    # data base moves (decors E2 : $C0000 -> $C2000 ; coordinator, 22/11)
    'G_fleche': (0x341094, 2, '41f9........3d7010000040'),  # arrow, phase 0 : LEA T,A0 ; MOVE.W (A0,D1.W),$40(A6)
    'G_pan1': (0x33C324, 4, '41f9........3d7010000040'),    # the 3 plate panels, phase 0 : same
    'G_pan2': (0x33CB14, 4, '41f9........3d7010000040'),
    'G_pan3': (0x33D1B4, 4, '41f9........3d7010000040'),
}
GLISSE = {      # V : slide tables (start x, rest x, speed, acceleration ; J1 then J2) of the arrow (site G_fleche) and of
    # the 3 plate panels (G_pan1-3) : the panels stop 3-4 frames after the arrow (measured 22/11, ETAT.md) -> DELAI
    # (ro9a45 : at img $D7AC0 and $D7810 / $D78E0 / $D7910 ; addresses taken from the code, see SITES)
    'G_fleche': 'ffb400180ccc ff3401cc0168f33400cc',
    'G_pan1': 'ffdc00400ccc ff3401a40140f33400cc', 'G_pan2': 'ffdc00400ccc ff3401a40140f33400cc',
    'G_pan3': 'ffdc00400ccc ff3401a40140f33400cc'}
LIGNE = (0, 1, 2, 3, 3, 1, 0, 2)       # plate (row) of each cursor value : hidden 4 -> CLASSIC, 5 -> MAZI, 6 -> NORMAL, 7 -> SAIKYO
Y_CACHE = (0xFFF0,) * 4                 # Hyper : no arrow on a hidden mode

# ------------------------------------------------------------------ names (64 x 16 bands, pens ; 15 = transparent)
TR = 15
LETTRE = {8, 10, 11, 12, 13, 14}       # pens of the letters in Hyper's bands (8 = shadow, a-e = gradient by row)
SOURCES = {     # letter : (row of the source name, first column, last column) in Hyper's own bands
    'S': (3, 39, 47), 'A': (3, 20, 29), 'L': (3, 11, 18), 'C': (3, 53, 62), 'K': (2, 29, 38), 'R': (0, 23, 32),
    'M': (1, 14, 23), 'I': (3, 49, 51)}
DESSINS = {     # drawn letters, rows 1.. of the band ; 8 = shadow, a-e = body (the row's gradient : 1-3 e, 4-5 d, 6-7 c, 8-9 b, 10-13 a)
    'T': ['eeeeeee8', 'eeeeeee8', '88ee8888', '..dd8...', '..dd8...', '..cc8...', '..cc8...', '..bb8...', '..bb8...',
          '..aa8...', '..aa8...', '..aa8...', '..aa8...', '..888...'],
    'E': ['eeeeeee8', 'eeeeeee8', 'ee888888', 'dd8.....', 'dd8.....', 'ccccccc8', 'ccccccc8', 'bb888888', 'bb8.....',
          'aa8.....', 'aa8.....', 'aaaaaaa8', 'aaaaaaa8', '88888888'],
    'F': ['eeeeeee8', 'eeeeeee8', 'ee888888', 'dd8.....', 'dd8.....', 'ccccccc8', 'ccccccc8', 'bb888888', 'bb8.....',
          'aa8.....', 'aa8.....', 'aa8.....', 'aa8.....', '888.....'],
    'V': ['ee8....ee8', 'ee8....ee8', 'ee8....ee8', 'dd8....dd8', '.dd8..dd8.', '.cc8..cc8.', '.cc8..cc8.', '.bb8..bb8.',
          '..bb8bb8..', '..aa8aa8..', '..aa8aa8..', '...aaa8...', '...aaa8...', '...8888...'],
    "'": ['ee8', 'ee8', 'ee8', 'dd8', 'd8.', '8..'],
}
DEGRADE = {1: 'e', 2: 'e', 3: 'e', 4: 'd', 5: 'd', 6: 'c', 7: 'c', 8: 'b', 9: 'b', 10: 'a', 11: 'a', 12: 'a', 13: 'a'}
NOMS = {    # row : (elements : letter or blank columns, first column or None = centred, odd pixel on the left)
    0: (['S', 'T', 'A', 'L', 'K', 'E', 'R'], None),                       # STALKER (letters joined, like CLASSIC)
    1: (['S', 1, 'F', 5, 'I', 1, 'I', 1, 'I'], 16),                       # SF III : 1 px right of centre (16-49) : 3 tiles
    2: (['S', 1, 'F', 5, 'I', 1, 'I', 1, "'"], 17),                       # SF II' : SF II at its place (17-46), prime in tile 3
    3: (['M', 1, 'V', 1, 'S', 1, 'C'], None),                             # MVSC
}

def _vide(h, w): return [[TR] * w for _ in range(h)]

def glyphe(c, bandes):
    if c in DESSINS:
        L = DESSINS[c]; w = len(L[0]); g = _vide(16, w)
        for y, row in enumerate(L, 1):
            assert len(row) == w, (c, y)
            for x, ch in enumerate(row):
                if ch != '.':
                    g[y][x] = int(ch, 16)
                    assert ch == '8' or ch == DEGRADE[y], 'letter %s row %d : %s' % (c, y, ch)
        return g
    r, a, b = SOURCES[c]
    return [[v if v in LETTRE else TR for v in bandes[r][y][a:b + 1]] for y in range(16)]

def bande(n, bandes):
    el, x0 = NOMS[n]
    m = [[] for _ in range(16)]
    for e in el:
        g = _vide(16, e) if isinstance(e, int) else glyphe(e, bandes)
        for y in range(16): m[y] += g[y]
    w = len(m[0])
    if x0 is None: x0 = (64 - w + 1) // 2
    assert x0 + w <= 64, 'name %d : %d columns' % (n, w)
    return [[TR] * x0 + m[y] + [TR] * (64 - x0 - w) for y in range(16)]

TUILES_NOMS = (4, 3, 3, 4)     # non-empty tiles of each name : 14 + the 2 of the small arrow = the 16 reserved codes

def tuiles_plaques():
    """the 4 hidden names (row 0..3) from bank 545 of the ISO : [(first non-empty tile of the 64-px band, [tiles 16 x 16,
    pens])], only the non-empty tiles (the frame's 4-tile block becomes a 3-tile block one tile to the right)"""
    T = FM.tuiles_banque(545, tuple(range(0x131C, 0x132C)))
    bandes = [[sum((T[0x131C + 4 * r + j][y] for j in range(4)), []) for y in range(16)] for r in range(4)]
    assert all(v in LETTRE | {TR} for b in bandes for l in b for v in l), 'bank 545 : names with other pens'
    out = []
    for n in range(4):
        b = bande(n, bandes)
        if n == 2:      # SF II' : columns 0-47 = Hyper's SF II band built the same way (prime alone in tile 3)
            assert all(v == TR for l in b for v in l[51:]), 'prime outside tile 3'
        tt = [[l[16 * j:16 * j + 16] for l in b] for j in range(4)]
        pleines = [j for j in range(4) if any(v != TR for l in tt[j] for v in l)]
        assert pleines == list(range(pleines[0], pleines[0] + TUILES_NOMS[n])), 'name %d : tiles %s' % (n, pleines)
        out.append((pleines[0], [tt[j] for j in pleines]))
    return out

# ------------------------------------------------------------------ patch
def _cherche(img, va_img):
    a = {}
    for n, (va, dk, att) in SITES.items():
        k = va_img.get(va)
        assert k is not None, '%s : va %x absente de la carte' % (n, va)
        k += dk
        h = bytes(img[k:k + len(att) // 2]).hex()
        assert all(x == '.' or x == y for x, y in zip(att, h)), '%s : $%x vaut %s, attendu %s' % (n, k, h, att)
        a[n] = k
    return a

def _ext(construction, a, n):
    """n bytes at 68K address a of the external blocks of the construction (b9/ext_<base>.bin, ext_liste.txt)"""
    b9 = os.path.join(construction, 'b9')
    for x in open(os.path.join(b9, 'ext_liste.txt'), encoding='utf-8').read().split():
        d = open(os.path.join(b9, 'ext_%s.bin' % x), 'rb').read(); b = int(x, 16)
        if b <= a and a + n <= b + len(d): return d[a - b:a - b + n]
    raise AssertionError('ext : $%x absent' % a)

def _lh(v): return [v & 0xFFFF, v >> 16]          # long stored low word first (Hyper's script / frame pointers)
def _ps2(img, k): return struct.unpack_from('>H', img, k)[0] | struct.unpack_from('>H', img, k + 2)[0] << 16

def talon_plaque(base, lignes, carte, haut):
    """md_plaque (plate object, per frame) : A0 = player, A6 = plate ; out : D0 = row of the cursor, CCR of
    CMP.B $3D(A6),D0. carte = 4 rows x (O1, O2, M1, M2) : Hyper's 2 script entries and ours"""
    hi, lo = lambda x: x >> 16, lambda x: x & 0xFFFF
    w = [0x7000, 0x1028, 0x005C, 0x0C00, 0x0004, 0x6400,          # MOVEQ #0,D0 ; MOVE.B $5C(A0),D0 ; CMPI.B #4,D0 ; BCC.S plein
         0x0C6E, haut, 0x001E, 0x6700,                            # CMPI.W #haut,$1E(A6) ; BEQ.S plein (one of our scripts)
         0xB02E, 0x003D, 0x4E75]                                  # CMP.B $3D(A6),D0 ; RTS (Hyper's path)
    i_plein = len(w)
    w += [0x48E7, 0x6040, 0x0240, 0x0007,                         # MOVEM.L D1-D2/A1,-(A7) ; ANDI.W #7,D0
          0x43F9, hi(lignes), lo(lignes), 0x1231, 0x0000,         # LEA lignes,A1 ; MOVE.B 0(A1,D0.W),D1
          0x7400, 0x142E, 0x003D, 0x0242, 0x0003, 0xE94A,         # MOVEQ #0,D2 ; MOVE.B $3D(A6),D2 ; ANDI.W #3,D2 ; LSL.W #4,D2
          0x43F9, hi(carte), lo(carte), 0xD2C2,                   # LEA carte,A1 ; ADDA.W D2,A1
          0x342E, 0x001E, 0x4842, 0x342E, 0x001C,                 # MOVE.W $1E(A6),D2 ; SWAP D2 ; MOVE.W $1C(A6),D2
          0x0C00, 0x0004, 0x6500,                                 # CMPI.B #4,D0 ; BCS.S normal
          0xB22E, 0x003D, 0x6600]                                 # CMP.B $3D(A6),D1 ; BNE.S normal
    i_bcs, i_bne = len(w) - 4, len(w) - 1
    def suite(c1, c2, n1, n2):                                    # if D2 = c1 : D2 = n1 ; else if D2 = c2 : D2 = n2 ; else fin
        return [0xB4A9, 4 * c1, 0x6600, 0x2429, 4 * n1, 0x6000,   # CMP.L c1(A1),D2 ; BNE.S + ; MOVE.L n1(A1),D2 ; BRA.S ecrit
                0xB4A9, 4 * c2, 0x6600, 0x2429, 4 * n2, 0x6000]   # CMP.L c2(A1),D2 ; BNE.S fin ; MOVE.L n2(A1),D2 ; BRA.S ecrit
    i_cache = len(w); w += suite(0, 1, 2, 3)                      # hidden wanted : Hyper -> ours
    i_norm = len(w); w += suite(2, 3, 0, 1)                       # normal wanted : ours -> Hyper
    i_ecrit = len(w)
    w += [0x3D42, 0x001C, 0x4842, 0x3D42, 0x001E]                 # MOVE.W D2,$1C(A6) ; SWAP D2 ; MOVE.W D2,$1E(A6)
    i_fin = len(w)
    w += [0x1001, 0x4CDF, 0x0206, 0xB02E, 0x003D, 0x4E75]         # MOVE.B D1,D0 ; MOVEM.L (A7)+,D1-D2/A1 ; CMP.B $3D(A6),D0 ; RTS
    def br(i, cible):
        d = 2 * (cible - i - 1); assert 0 <= d < 0x80, (i, cible)
        if d == 0: assert w[i] == 0x6000; w[i] = 0x4E71           # BRA.S to the next word : NOP
        else: w[i] |= d
    br(5, i_plein); br(9, i_plein); br(i_bcs, i_norm); br(i_bne, i_norm)
    for i0 in (i_cache, i_norm):
        br(i0 + 2, i0 + 6); br(i0 + 5, i_ecrit); br(i0 + 8, i_fin); br(i0 + 11, i_ecrit)
    return w

def talon_fleche(script, regleur):
    """md_fleche (arrow object, start of the mode phase, once) : layer byte $8(A6) = 0 (Hyper : 2, under the plates ; 0 =
    over them : the small arrows overlap the plate frame by 4 px, seen 22/11) ; D0 = player -> A0 = our script + 8 x
    player ; JMP to Hyper's animation setter after its table lookup"""
    return [0x422E, 0x0008, 0x0240, 0x00FF, 0xE748, 0x41F9, script >> 16, script & 0xFFFF, 0xD0C0, 0x4EF9, regleur >> 16, regleur & 0xFFFF]

# positions (x, y) of the 8 entries of our arrow frame, relative to the arrow object (J1 : x 24 at rest, J2 : x 360)
# J1 : left arrow = X-flipped pair (tile b then a) with the tip at x 28 ; right arrow = pair (a, b), tip at x 107 ;
# chosen plate frame x 32-103 : 4 px of overlap on each side (mock-up validated by the user). J2 : measured (VERSUS).
POS_J1 = [(-10, -16), (-10, 0), (6, -16), (6, 0), (66, -16), (66, 0), (82, -16), (82, 0)]
ATTR_J1 = ['b', 0x34, 'b', 0x74, 'a', 0x34, 'a', 0x74, 'a', 0x14, 'a', 0x54, 'b', 0x14, 'b', 0x54]
POS_J2 = [(-98, -16), (-98, 0), (-82, -16), (-82, 0), (-22, -16), (-22, 0), (-6, -16), (-6, 0)]
ATTR_J2 = ['b', 0x34, 'b', 0x74, 'a', 0x34, 'a', 0x74, 'a', 0x14, 'a', 0x54, 'b', 0x14, 'b', 0x54]

def talon_vis(a7a, af2, a740, t_y, t_sf2):
    """md_vis (arrow object, per frame, phases 2 / 4 / 6 : JMP from va 0x34139C, A6 = arrow, A4 = player) : Hyper's
    routine (palette animation, y and plate palettes when the cursor changes), then the visibility of the small arrows
    (decisions of 22/11) : shown only in phase 4 (plates in place) after DELAI frames (the plate panels stop 3-4 frames
    after the arrow), and not on SAIKYO for a character without SF II' (same test as the cursor, va 0x31BD88 : $103 >= $24
    or table byte = 0) ; hidden = y $FFF0 (Hyper's own « no arrow » y, T_y rows 4-7 of the original) ; shown = T_y[$5C]
    (what Hyper writes). Counter : arrow byte $7F (0 outside phase 4)."""
    hi, lo = lambda x: x >> 16, lambda x: x & 0xFFFF
    w = [0x4EB9, hi(a7a), lo(a7a),                                  # JSR anim_palette
         0x7000, 0x102C, 0x005C, 0xB02E, 0x005F, 0x6700,           # MOVEQ #0,D0 ; MOVE.B $5C(A4),D0 ; CMP.B $5F(A6),D0 ; BEQ.S vis
         0x4EB9, hi(af2), lo(af2), 0x4EB9, hi(a740), lo(a740)]      # JSR ; JSR (cursor changed : y, palettes)
    i_beq = 8; i_vis = len(w)
    w += [0x0C2E, 0x0004, 0x0007, 0x6600,                           # CMPI.B #4,$7(A6) ; BNE.S hors4
          0x0C2E, DELAI, 0x007F, 0x6400,                            # CMPI.B #DELAI,$7F(A6) ; BCC.S pret
          0x522E, 0x007F, 0x6000]                                   # ADDQ.B #1,$7F(A6) ; BRA.S cache
    i_bne4, i_bcc, i_bra = i_vis + 3, i_vis + 7, i_vis + 10
    i_hors = len(w); w += [0x422E, 0x007F]                          # hors4 : CLR.B $7F(A6)
    i_cache = len(w); w += [0x3D7C, 0xFFF0, 0x0016, 0x4E75]         # cache : MOVE.W #$FFF0,$16(A6) ; RTS
    i_pret = len(w)
    w += [0x7000, 0x102C, 0x005C, 0x0C00, 0x0002, 0x6600,           # MOVEQ #0,D0 ; MOVE.B $5C(A4),D0 ; CMPI.B #2,D0 ; BNE.S montre
          0x0C2C, 0x0024, 0x0103, 0x6C00,                           # CMPI.B #$24,$103(A4) ; BGE.S cache
          0x7000, 0x102C, 0x0117, 0x41F9, hi(t_sf2), lo(t_sf2), 0xD0C0,   # MOVEQ #0,D0 ; MOVE.B $117(A4),D0 ; LEA t,A0 ; ADDA.W D0,A0
          0x2008, 0x0A00, 0x0001, 0x2040, 0x4A10, 0x6700,           # MOVE.L A0,D0 ; EORI.B #1,D0 ; MOVEA.L D0,A0 ; TST.B (A0) ; BEQ.S cache
          0x7002]                                                   # MOVEQ #2,D0
    i_bne2, i_bge, i_beq2 = i_pret + 5, i_pret + 9, i_pret + 22
    i_montre = len(w)
    w += [0xD040, 0x41F9, hi(t_y), lo(t_y), 0x3D70, 0x0000, 0x0016, 0x4E75]   # ADD.W D0,D0 ; LEA T_y,A0 ; MOVE.W 0(A0,D0.W),$16(A6) ; RTS
    def br(i, cible):
        d = 2 * (cible - i - 1); assert d != 0 and -0x80 <= d < 0x80, (i, cible); w[i] |= d & 0xFF
    br(i_beq, i_vis); br(i_bne4, i_hors); br(i_bcc, i_pret); br(i_bra, i_cache)
    br(i_bne2, i_montre); br(i_bge, i_cache); br(i_beq2, i_cache)
    return w

def applique(img, va_img, talon=TALON_DEFAUT, journal=print, construction=None):
    """img : bytearray 68K big-endian. Retourne la liste des retouches (adresse, avant, apres). construction : dossier de
    la construction (banques_hx/f545.bin, decors_gfx/) pour les tuiles (noms caches, petite fleche)."""
    assert MODE in ("0", "1"), 'MODES_SHADALOO=%s : 0 ou 1' % MODE
    if not ACTIF: return []
    assert construction, 'MODES_SHADALOO : dossier de la construction requis'
    assert talon % 4 == 0
    assert max(va_img.values()) < talon, 'talons $%x : sous la derniere instruction traduite $%x' % (talon, max(va_img.values()))
    SV.garde_tables(img, va_img, talon, journal, 'MODES_SHADALOO')   # review R1 : native data below the menus' talons
    a = _cherche(img, va_img)
    for n, att in GLISSE.items():                                  # slide tables, from their LEA in the code
        k = SV._l(img, a[n] + 2)
        assert bytes(img[k:k + 16]).hex() == att.replace(' ', ''), 'glissade %s $%x : %s' % (n, k, bytes(img[k:k + 16]).hex())
    R = []
    def pose(k, mots):
        avant = bytes(img[k:k + 2 * len(mots)])
        for i, v in enumerate(mots): struct.pack_into('>H', img, k + 2 * i, v)
        R.append((k, avant.hex(), bytes(img[k:k + 2 * len(mots)]).hex()))
    # E : left / right without Start
    pose(a['E_start'] + 6, [0x4E71])
    # Y / P : data of the hidden cursors = those of their plate
    ty, tp = SV._l(img, a['Y_lea'] + 2), SV._l(img, a['P_lea'] + 2)
    assert struct.unpack_from('>4H', img, ty + 8) == Y_CACHE, 'T_y $%x : %s' % (ty, bytes(img[ty:ty + 16]).hex())
    Y = struct.unpack_from('>8H', img, ty); P = [struct.unpack_from('>4H', img, tp + 8 * c) for c in range(8)]
    assert len({P[c] for c in range(4, 8)}) == 1 and len({P[c] for c in range(4)}) == 4, 'T_pal $%x' % tp
    pose(ty + 8, [Y[LIGNE[c]] for c in range(4, 8)])
    pose(tp + 32, [v for c in range(4, 8) for v in P[LIGNE[c]]])
    # animation table, setter, small-arrow tiles (as sprite_version : Hyper's arrow frame found by its pattern)
    f_ = a['F_modes']
    b_ = f_ + 4 + 2 + struct.unpack_from('>h', img, f_ + 6)[0]
    assert bytes(img[b_:b_ + 2]).hex() == '41f9' and bytes(img[b_ + 6:b_ + 8]).hex() == '4ef9'
    tab, rech = SV._l(img, b_ + 2), SV._l(img, b_ + 8)
    assert bytes(img[rech:rech + 14]).hex() == '024000ffd04030300000d0c03d48', 'setter $%x' % rech
    n0 = struct.unpack_from('>H', img, f_ + 2)[0]
    scr = [tab + struct.unpack_from('>H', img, tab + 2 * (n0 + j))[0] for j in (0, 1)]   # Hyper's arrow script (J1, J2)
    kd = [k for k in SV._trouve(img, SV.FRAME_D.format(a='....', b='....'), None)        # Hyper's frame (not the copy
          if struct.unpack_from('>H', img, k + 12)[0] not in (FM.FLECHE_E0, FM.FLECHE_E0 + 1)]   # of SPRITE_VERSION)
    assert len(kd) == 1, 'cadre de la fleche : %d' % len(kd)
    kd = kd[0]
    ca, cb = struct.unpack_from('>H', img, kd + 12)[0], struct.unpack_from('>H', img, kd + 20)[0]
    K = _ps2(img, scr[0] + 4) - kd                    # PS2 address -> 68K for these data (checked on every frame below)
    assert K > 0 and _ps2(img, scr[0] + 4) - K == kd
    T = FM.tuiles_banque(545, (ca, cb))
    g, d = FM.petite_fleche(T[ca], T[cb])
    M = FM.pose_menus(construction, (g, d), journal)
    na, nb = M['fleche']
    assert [n for c, p, n in M['noms']] == list(TUILES_NOMS), M
    # plates : Hyper's 2 script entries per row, their frames
    base_a = struct.unpack_from('>B', img, a['A_init'] + 1)[0]
    plaques = []
    for r in range(4):
        e1 = tab + struct.unpack_from('>H', img, tab + 2 * (base_a + r))[0]      # entry 1 (phase 1), then entry 2
        e2 = e1 + 8
        assert bytes(img[e1:e1 + 4]).hex() == '00010000' and bytes(img[e2:e2 + 4]).hex() == '80010000', 'script $%x' % e2
        assert _ps2(img, e2 + 8) - K == e1, 'script $%x : retour' % e2
        fr = [_ps2(img, e + 4) - K for e in (e1, e2)]
        for f in fr:
            h = struct.unpack_from('>4H', img, f)
            assert h[0] == 2 and h[2] == 7 and h[3] == 0, 'cadre $%x %s' % (f, h)
            c, at = struct.unpack_from('>2H', img, f + 12 + 4 * 7)
            assert c == 0x131C + 4 * r and at & 0xFF00 == 0x0300, 'cadre $%x : nom %x %x' % (f, c, at)
        plaques.append((e1, e2, fr))
    # block of talons
    assert not any(img[talon:talon + TAILLE_MAX]), 'talons : $%x-$%x non vide' % (talon, talon + TAILLE_MAX)
    w = []
    def ici(): return talon + 2 * len(w)
    def aligne():
        while (talon + 2 * len(w)) % 4: w.append(0)
    t_lignes = ici(); w += [(LIGNE[i] << 8) | LIGNE[i + 1] for i in range(0, 8, 2)]
    t_carte = ici(); w += [0] * 32                                 # 4 x 4 longs, filled below
    aligne()
    carte = []
    for r, (e1, e2, fr) in enumerate(plaques):                     # our frames : copies, name = our tiles
        code, prem, n = M['noms'][r]
        pos = _ps2(img, fr[0] + 8)                                 # positions of the 8 entries (shared by the 2 phases)
        assert pos == _ps2(img, fr[1] + 8), 'cadres $%x / $%x : positions' % tuple(fr)
        if prem:                                                   # block starts prem tiles to the right : own positions
            P8 = list(struct.unpack('>16h', _ext(construction, pos, 32)))
            P8[14] += 16 * prem
            aligne(); pos = ici(); w += [v & 0xFFFF for v in P8]
        m = []
        for f in fr:
            aligne(); m.append(ici())
            mots = list(struct.unpack_from('>22H', img, f))
            mots[4:6] = _lh(pos)
            mots[20] = code                                        # 8th entry (the name) : our first tile ...
            mots[21] = (mots[21] & 0xF0FF) | (n - 1) << 8          # ... and our block width
            w += mots
        aligne(); s1 = ici()                                       # our script : same flags, our frames, loop to s1
        w += list(struct.unpack_from('>2H', img, e1)) + _lh(m[0])
        s2 = ici()
        w += list(struct.unpack_from('>2H', img, e2)) + _lh(m[1]) + _lh(s1)
        carte.append((e1, e2, s1, s2))
    w[(t_carte - talon) // 2:(t_carte - talon) // 2 + 32] = [v for c in carte for x in c for v in (x >> 16, x & 0xFFFF)]
    aligne(); t_pos = []
    for P_ in (POS_J1, POS_J2):
        t_pos.append(ici()); w += [v & 0xFFFF for p in P_ for v in p]
    aligne(); t_cad = []
    for j, (P_, A_) in enumerate(((POS_J1, ATTR_J1), (POS_J2, ATTR_J2))):
        aligne(); t_cad.append(ici())
        w += [0x0002, len(P_), len(P_) - 1, 0x0000] + _lh(t_pos[j])
        w += [v for i in range(0, len(A_), 2) for v in ((na if A_[i] == 'a' else nb), A_[i + 1])]
    aligne(); t_s = ici()
    for j in (0, 1):                                               # script : flags of Hyper's entry + our frame
        w += list(struct.unpack_from('>2H', img, scr[j])) + _lh(t_cad[j])
    t_q = ici(); w += talon_plaque(t_q, t_lignes, t_carte, talon >> 16)
    t_f = ici(); w += talon_fleche(t_s, rech + 12)
    v_ = a['V_fleche']
    cible = lambda k, d: k + 2 + d
    a7a = cible(v_, struct.unpack_from('>h', img, v_ + 2)[0])
    af2 = cible(v_ + 16, struct.unpack_from('>h', img, v_ + 18)[0])
    a740 = cible(v_ + 20, struct.unpack_from('>b', img, v_ + 21)[0])
    assert bytes(img[a740:a740 + 10]).hex() == '1d40005fd0402f0841f9' and SV._l(img, a740 + 10) == ty, 'md_vis : $%x' % a740
    t_sf2 = SV._l(img, a['S_sf2'] + 20)
    t_v = ici(); w += talon_vis(a7a, af2, a740, ty, t_sf2)
    assert 2 * len(w) <= TAILLE_MAX, '%d o de talons' % (2 * len(w))
    assert all(x >> 16 == talon >> 16 for c in carte for x in c[2:]), 'scripts : mot haut different du talon'
    pose(talon, w)
    pose(a['Q_plaque'], [0x4EB9, t_q >> 16, t_q & 0xFFFF, 0x4E71])
    pose(f_, [0x4EF9, t_f >> 16, t_f & 0xFFFF, 0x4E71])
    pose(v_, [0x4EF9, t_v >> 16, t_v & 0xFFFF])
    journal('MODES_SHADALOO : noms caches -> codes %s ; fleche $%X $%X ; talons $%x-$%x (%d o)' % (' '.join('$%X+%d' % (c, n) for c, p, n in M['noms']), na, nb, talon, ici() - 1, ici() - talon))
    for k, av, ap in R:
        journal('MODES_SHADALOO : $%06x %s -> %s' % (k, av if len(av) <= 32 else av[:32] + '..', ap if len(ap) <= 32 else ap[:32] + '..'))
    return R

if __name__ == '__main__':
    carte, dossier = sys.argv[1], sys.argv[2]
    talon = int(sys.argv[3], 16) if len(sys.argv) > 3 else TALON_DEFAUT
    img = bytearray()
    for r in SV.ROMS: img += SV._swap(open(os.path.join(dossier, r), 'rb').read())
    R = applique(img, SV.lit_carte(carte), talon, construction=os.path.dirname(os.path.dirname(os.path.abspath(carte))))
    if not R: print('MODES_SHADALOO=0 : rien'); sys.exit(0)
    touches = sorted({k // 0x80000 for k, av, ap in R} | {(k + len(ap) // 2 - 1) // 0x80000 for k, av, ap in R})
    for i in touches:
        p = os.path.join(dossier, SV.ROMS[i])
        assert not os.path.islink(p), '%s est un lien : copier d\'abord' % p
        open(p, 'wb').write(SV._swap(img[i * 0x80000:(i + 1) * 0x80000]))
        print('ecrit', SV.ROMS[i])
