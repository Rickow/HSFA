#!/usr/bin/env python3
# (portraits V2, 21/11) PORT_COULEUR_INTRO=1 (with PORT_COULEUR=2, default 1) : the big portrait of the Arcade
# INTRODUCTION takes, for a version (ZERO / ZERO 2 / ALPHA, $103 >= $30), a CREATED palette (portraits_v2.cree, screen
# 'intro') instead of the ZERO 3 palette of its button. Probed 17/11 (work/portraits_v2/ETAT.md) : copy of Upper's intro
# scene (va 0xE55054..) : MOVEQ #0,D0 ; MOVE.B $129(A4),D0 ; LSL.W #8,D0 ; MOVEA.L $C0BC(A5),A0 + word swap ; JSR CONV_A0 ;
# LEA 4(A0,D0.W),A0 ; LEA palettes,A1 ; MOVEQ #7,D7 ; JSR copy : 8 palettes of the character's « anim » file (Upper:
# table 0x628470, index = table 0x60AD90[$117], see mame_test.py stub_pj), at +4 + colour x $100.
# This path is COMMON (every Arcade intro, ZERO 3 included) : the hook is CYCLE-EQUAL to the original on both paths
# (the 17/11 rule : 56 cycles on a common path shifted 10 endings out of 85) :
#   site (44 o) : first 6 o -> JMP intro.L (the rest is no longer reached) ; the talon jumps back to LEA palettes,A1 ;
#   ZERO 3 (and ids < $30) : JMP 12 + colour 28 + CMPI 16 + BCC.S 8 + MOVE.L / SWAP / MOVEA 24 + JSR CONV_A0 18 + LEA 12
#                            + JMP 12 = 130 = original (4 + 12 + 22 + 16 + 6 + 14 + 4 + 16 + 6 + 18 + 12), CONV_A0 the same ;
#   version : no CONV_A0 (its pointer is not used) ; table of pointers by $103 (read by (d8,PC,D7.W)) + colour, then a
#             delay loop so that the total equals the ZERO 3 path : the cycles of CONV_A0 for the intro files are
#             EVALUATED HERE on the built CONV tree (tiny 68000 evaluator, opcodes of the tree only) for every
#             character's file, and the build stops if they are not all equal ;
#   version with $133 < 0 (X-ism replacement file 4 -> $12, 6 -> $14 in stub_pj ; never seen for a version) : original
#             computation (24 cycles more, rare path).
# Data : one block per (id, colour), $100 o, 6 colours per id (the talon has no bound test : colours beyond the version's
# = the file's ZERO 3 palette, the original behaviour ; reachable only through the VERSUS mirror +1), in T2 $61A000-$65FFFF (re/allocations.tsv), served as ext_61a000.bin (banc :
# banc_mem.lua, ext_liste.txt ; core : hsfa_trous.bin, patch 0009, TROUS of paquet_fbneo.py). T2 is NOT declared as a
# direct 68K zone (no tagged pointer, nothing goes through CONV) : only this talon reads it, with absolute addresses.
# Code and table : in the image, just under the V2 zone (assertion : zero block, above the last translated instruction).
# No game data in the repository : palettes computed at build time from the ISO (modules, anim files of the build).
import struct

ZONE = (0x61A000, 0x660000)       # T2 (re/allocations.tsv) ; trou de la carte servi par le coeur (patch 0009)
SITE = bytes.fromhex('7000102c0129e148206dc0bcc18840e7484044dfc1884eb8') # MOVEQ.. MOVE.B $129.. LSL.. MOVEA $C0BC.. JSR $xxxx.W
SITE2 = bytes.fromhex('41f0000443f9')                                   # LEA 4(A0,D0.W),A0 ; LEA abs.L,A1


def _cycles_conv(img, entree, a0):
    """cycles of the CONV_A0 routine at `entree` for A0 = a0 (MOVE SR / CMPA.L # / Bcc / BSR / ADDA.L # / MOVE CCR / RTS
    only ; anything else stops the build) -> (cycles from entry to the final RTS included, converted A0)"""
    pc, c, pile, n, carry = entree, 0, [], 0, False
    while True:
        n += 1; assert n < 400, 'CONV_A0 : boucle ?'
        op = struct.unpack_from('>H', img, pc)[0]
        if op == 0x40E7: c += 14; pc += 2                                 # MOVE SR,-(A7)
        elif op == 0x44DF: c += 16; pc += 2                               # MOVE (A7)+,CCR
        elif op == 0xB1FC:                                                # CMPA.L #imm,A0
            v = struct.unpack_from('>I', img, pc + 2)[0]; carry = (a0 & 0xFFFFFFFF) < v; c += 14; pc += 6
        elif op == 0xD1FC:                                                # ADDA.L #imm,A0
            a0 = (a0 + struct.unpack_from('>I', img, pc + 2)[0]) & 0xFFFFFFFF; c += 16; pc += 6
        elif op in (0x6500, 0x6400, 0x6000, 0x6100):                      # BCS.W / BCC.W / BRA.W / BSR.W
            d = struct.unpack_from('>h', img, pc + 2)[0]
            if op == 0x6100: c += 18; pile.append(pc + 4); pc = pc + 2 + d; continue
            pris = op == 0x6000 or (carry if op == 0x6500 else not carry)
            c += 10 if pris else 12; pc = pc + 2 + d if pris else pc + 4
        elif op & 0xFF00 in (0x6500, 0x6400, 0x6000) and op & 0xFF:      # BCS.S / BCC.S / BRA.S
            d = op & 0xFF; d = d - 256 if d > 127 else d
            pris = op & 0xFF00 == 0x6000 or (carry if op & 0xFF00 == 0x6500 else not carry)
            c += 10 if pris else 8; pc = pc + 2 + d if pris else pc + 2
        elif op == 0x4E75:                                                # RTS
            c += 16
            if not pile: return c, a0
            pc = pile.pop()
        else: raise AssertionError('CONV_A0 : instruction $%04x en $%x non evaluee' % (op, pc))


def _attente(n):
    """words of a delay of exactly n cycles (n even, >= 0), D7 free : MOVEQ #k,D7 ; DBRA D7,* (18 + 10 k) + NOP (4) +
    EXG D7,D7 (6) ; returns the words"""
    assert n % 2 == 0 and n >= 0, n
    for e in (0, 1):                                  # EXG (6) count
        for k in range(-1, 128):
            r = n - 6 * e - (0 if k < 0 else 18 + 10 * k)
            if r >= 0 and r % 4 == 0 and r // 4 <= 6:
                w = [0xCF47] * e                      # EXG D7,D7
                if k >= 0: w += [0x7E00 | k, 0x51CF, 0xFFFE]   # MOVEQ #k,D7 ; DBRA D7,*
                return w + [0x4E71] * (r // 4)
    raise AssertionError('attente : %d cycles' % n)


# cycles 68000 des mots employes ici (et dans le site d'origine) : premier mot -> (mots, cycles) ; Bcc.S : (1, (pris, non pris))
_CYC = {0x7000: (1, 4), 0x102C: (2, 12), 0xE148: (1, 22), 0x206D: (2, 16), 0xC188: (1, 6), 0x40E7: (1, 14), 0x4840: (1, 4),
        0x44DF: (1, 16), 0x4EB8: (2, 18), 0x41F0: (2, 12), 0x1F2C: (2, 16), 0x301F: (1, 8), 0x4200: (1, 4), 0x0C2C: (3, 16),
        0x2E2D: (2, 16), 0x4847: (1, 4), 0x2047: (1, 4), 0x4EF9: (3, 12), 0x4A2C: (2, 12), 0x7E00: (1, 4), 0x1E2C: (2, 12),
        0xDE47: (1, 4), 0x207B: (2, 18), 0xD1FC: (3, 16), 0xCF47: (1, 6), 0x4E71: (1, 4)}

def _cycles_mots(b, K):
    """cycles d'une suite droite d'instructions (octets 68K) ; JSR CONV_A0.W compte 18 + K ; opcode inconnu : arret"""
    w = [struct.unpack_from('>H', b, i)[0] for i in range(0, len(b), 2)]
    i, c = 0, 0
    while i < len(w):
        assert w[i] in _CYC, 'intro : cycles de $%04x inconnus' % w[i]
        n, t = _CYC[w[i]]; c += t + (K if w[i] == 0x4EB8 else 0); i += n
    return c

def _chemins(code, lab, K):
    """cycles des chemins du talon, sur les mots produits : 'base' (id < $30 ou >= $80), 'ver' (version), 'xisme' (version,
    $133 < 0) ; JMP du site (12) compris, jusqu'au JMP retour inclus ; MOVEQ #k,D7 ; DBRA D7,* = 18 + 10 k"""
    def suit(i, pris):
        c = 12
        while True:
            w = code[i]
            if w & 0xFF00 in (0x6C00, 0x6B00):  # BGE.S / BMI.S
                if w & 0xFF00 in pris: c += 10; d = w & 0xFF; i = i + 1 + ((d - 256) if d > 127 else d) // 2; continue
                c += 8; i += 1; continue
            if w & 0xFF00 == 0x7E00 and code[i + 1] == 0x51CF:
                c += 18 + 10 * (w & 0xFF); i += 3; continue
            assert w in _CYC, 'intro : cycles de $%04x inconnus' % w
            n, t = _CYC[w]; c += t + (K if w == 0x4EB8 else 0)
            if w == 0x4EF9: return c
            i += n
    return {'base': suit(0, ()), 'ver': suit(0, (0x6C00,)), 'xisme': suit(0, (0x6C00, 0x6B00))}


def pose_intro(img, haut, dern, res, fichiers, journal=print):
    """img : 68K image (bytearray) ; haut : top (exclusive) for the code and the table (under the V2 zone) ; dern : last
    translated instruction ;
    res : {id: [palette c0, c1, ...]} (screen 'intro', 128 words each) ;
    fichiers : PS2 pointers of ALL the anim files of the per-character loader (cycles and offset of CONV_A0 evaluated for
    each : all equal, else the build stops).
    -> (retouches [(addr, before, after)], ext block bytes at ZONE[0], code start)"""
    k = bytes(img).find(SITE)
    assert k >= 0 and bytes(img).find(SITE, k + 1) < 0, 'intro : motif du site %s (une occurrence attendue)' % ('absent' if k < 0 else 'multiple')
    conv = struct.unpack_from('>H', img, k + len(SITE))[0]                      # JSR CONV_A0.W
    assert img[k + 26:k + 32] == SITE2, 'intro : LEA 4(A0,D0.W),A0 ; LEA palettes,A1 attendus : %s' % img[k + 26:k + 32].hex()
    retour = k + 30                                                             # LEA palettes,A1 (6) ; MOVEQ #7,D7 ; JSR copie
    assert img[retour + 6:retour + 10] == bytes.fromhex('7e074eb9'), 'intro : MOVEQ #7,D7 ; JSR copie attendus'
    cyc = {p: _cycles_conv(img, conv, p) for p in fichiers}
    K = set(c for c, _ in cyc.values())
    assert len(K) == 1, 'intro : CONV_A0 n\'a pas le meme cout pour tous les fichiers : %s' % sorted(cyc.items())
    K = K.pop()
    DEC = set((a - p) & 0xFFFFFFFF for p, (c, a) in cyc.items())    # (X-isme) CONV_A0 = un decalage constant pour ces fichiers
    assert len(DEC) == 1, 'intro : CONV_A0 ne convertit pas tous les fichiers par le meme decalage : %s' % sorted(DEC)
    DEC = DEC.pop()
    # --- data : per id $30-$7F, its colours as consecutive $100 o blocks (colour c at +c x $100) ; ids with the same
    # palettes share their blocks ; the table gives the address of colour 0
    blocs, adr2, tab = bytearray(), {}, {}
    for v in sorted(res):
        assert len(res[v]) == 6, 'intro : id %x : %d couleurs (6 attendues : pas de test de bornes dans le talon)' % (v, len(res[v]))
        cle = tuple(tuple(pal) for pal in res[v])
        if cle not in adr2:
            adr2[cle] = ZONE[0] + len(blocs)
            for pal in res[v]: blocs += struct.pack('>128H', *pal)
        tab[v] = adr2[cle]
    assert ZONE[0] + len(blocs) <= ZONE[1], 'intro : T2 depasse (%d o)' % len(blocs)
    # --- code (labels resolved in two passes ; table of 128 longs after the code, ids < $30 = 0, never read)
    def prog(d_att, d_att_x):
        p = [0x1F2C, 0x0129, 0x301F, 0x4200,           # MOVE.B $129(A4),-(A7) 16 ; MOVE.W (A7)+,D0 8 ; CLR.B D0 4
             0x0C2C, 0x0030, 0x0103,                   # CMPI.B #$30,$103(A4) 16
             ('bs', 0x6C00, 'ver'),                    # BGE.S ver 8 / 10 (signed : ids $80-$FF stay on the original path)
             ('L', 'base'),
             0x2E2D, 0xC0BC, 0x4847, 0x2047,           # MOVE.L $C0BC(A5),D7 16 ; SWAP D7 4 ; MOVEA.L D7,A0 4
             0x4EB8, conv,                             # JSR CONV_A0.W 18 (+ K)
             0x41F0, 0x0004,                           # LEA 4(A0,D0.W),A0 12
             0x4EF9, retour >> 16, retour & 0xFFFF,    # JMP retour.L 12
             ('L', 'ver'),
             0x4A2C, 0x0133, ('bs', 0x6B00, 'xisme'), # TST.B $133(A4) 12 ; BMI.S xisme 8 / 10
             0x7E00, 0x1E2C, 0x0103, 0xDE47, 0xDE47,   # MOVEQ #0,D7 4 ; MOVE.B $103(A4),D7 12 ; ADD.W D7,D7 x 2 8
             0x207B, ('pcx', 'tab'),                   # MOVEA.L tab(PC,D7.W),A0 18 (128 longs, ids < $30 = 0)
             0x41F0, 0x0000] + d_att + [               # LEA 0(A0,D0.W),A0 12 ; attente
             0x4EF9, retour >> 16, retour & 0xFFFF,    # JMP retour.L 12
             # version en X-isme ($133 < 0 : fichier de remplacement de stub_pj, palettes d'origine) : calcul d'origine
             # SANS CONV_A0 (meme decalage pour tous les fichiers anim, verifie ci-dessus) + attente : cycles egaux
             ('L', 'xisme'),
             0x2E2D, 0xC0BC, 0x4847, 0x2047,           # MOVE.L $C0BC(A5),D7 16 ; SWAP D7 4 ; MOVEA.L D7,A0 4
             0xD1FC, DEC >> 16, DEC & 0xFFFF,          # ADDA.L #decalage,A0 16 (= CONV_A0 de ces fichiers)
             0x41F0, 0x0004] + d_att_x + [             # LEA 4(A0,D0.W),A0 12 ; attente
             0x4EF9, retour >> 16, retour & 0xFFFF,    # JMP retour.L 12
             ('L', 'tab')]
        return p
    def asm(org, p):
        lab, pc = {}, org
        for t in p:
            if isinstance(t, int) or t[0] in ('bs', 'pcx'): pc += 2
            else: lab[t[1]] = pc
        out, pc = [], org
        for t in p:
            if isinstance(t, int): out.append(t); pc += 2
            elif t[0] == 'bs':
                d = lab[t[2]] - (pc + 2); assert -128 <= d <= 127 and d != 0, t
                out.append(t[1] | (d & 0xFF)); pc += 2
            elif t[0] == 'pcx':                        # extension word : D7.W index, d8 = tab - pc
                d = lab['tab'] - pc; assert -128 <= d <= 127, ('tab', d)
                out.append(0x7000 | (d & 0xFF)); pc += 2
        return out, lab
    orig = _cycles_mots(bytes(img[k:k + 30]), K)                   # original, sur les octets du site, jusqu'a LEA palettes,A1
    p = prog([], [])
    code, lab = asm(0, p)
    ch = _chemins(code, lab, K)                                    # cycles des 3 chemins sans attente (JMP du site compris)
    assert ch['base'] == orig, 'intro : chemin ZERO 3 %d cycles, original %d' % (ch['base'], orig)
    att, att_x = _attente(orig - ch['ver']), _attente(orig - ch['xisme'])
    p = prog(att, att_x)
    code, lab = asm(0, p)
    ch = _chemins(code, lab, K)
    assert ch == {'base': orig, 'ver': orig, 'xisme': orig}, 'intro : cycles %s, original %d' % (ch, orig)
    code, lab = asm(0, p)
    taille = 2 * len(code) + 4 * 0x80
    org = (haut - taille) & ~0xF
    assert not any(img[org:haut]), 'intro : $%x-$%x non nul' % (org, haut)
    assert dern < org, 'intro : derniere instruction traduite $%x au-dessus de $%x' % (dern, org)
    code, lab = asm(org, p)
    zone = bytearray(taille)
    for i, w in enumerate(code): struct.pack_into('>H', zone, 2 * i, w)
    t = lab['tab'] - org
    for v, a in tab.items():
        assert 0x30 <= v < 0x80; struct.pack_into('>I', zone, t + 4 * v, a)
    R = []
    avant = bytes(img[org:org + taille]); img[org:org + taille] = zone
    R.append((org, avant[:4].hex(), bytes(zone[:4]).hex()))
    avant = bytes(img[k:k + 6]); struct.pack_into('>HI', img, k, 0x4EF9, org)
    R.append((k, avant.hex(), bytes(img[k:k + 6]).hex()))
    journal('PORT_COULEUR_INTRO : site $%06x -> JMP $%06x (code + table %d o, retour $%06x) ; CONV_A0 $%x : %d cycles pour '
            'les %d fichiers ; 3 chemins (ZERO 3, version, version en X-isme) = original = %d cycles (CONV compris) ; T2 $%06x-$%06x '
            '(%d o, %d blocs de couleurs pour %d ids)'
            % (k, org, taille, retour, conv, K, len(cyc), orig, ZONE[0], ZONE[0] + len(blocs),
               len(blocs), len(blocs) // 0x100, len(res)))
    return R, bytes(blocs), org
