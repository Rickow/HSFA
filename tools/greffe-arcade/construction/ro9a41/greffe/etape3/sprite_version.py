#!/usr/bin/env python3
# (sprite_version, 21/11) SPRITE_VERSION=1 : on the version screen of Hyper's character select (ALPHA / ALPHA2 / ALPHA26 /
# ALPHA3, after the character is validated), the small SPRITE of the character and its name banner STAY on screen (Hyper
# slides them out as soon as the character is validated) and the sprite takes at once the palette of the HOVERED version,
# for the chosen button. Greffe "Hyper + Arcade" only (decision of 21/11: Hyper alone stays faithful).
# Probed on ro9a45 (work/menus_hyper/sprite_version/ETAT.md):
#   - sprite object (class $10 type 3, va 0x339250) and banner object (type 2, va 0x337150, 2 pieces) : sub-state $7 = 4
#     waits for BTST #0,$3D(A4) (player: character validated), then slides out (sub-state 6) and stops drawing ;
#   - the player's version choice (state +5 = 2, sub-state $4) : arrival va 0x31aa7c (timer $3A = $258), cursor move va
#     0x31adac.. ($103 = T_5c5380[$117 x 4 + column], then BSR va 0x321ba0, MOVE.B D1,$5C(A6)), validation sets
#     $3D bit 4 (va 0x31ae4c) ; a character WITHOUT versions has $3D bit 4 set with bit 0 (version screen skipped) ;
#   - colours: Hyper's combat loader (0x60D50) and the select-sprite loader (va 0x3429f0) read the SAME table T_6452E0, at
#     offset $129 x $A0, with the same X-ism rule ; the combat uses $103 (version), the select sprite $117 (base). After the
#     version is validated, $129 is masked by T_5c5550[$103] (va 0x31fbb4 ; 3 for the 4-colour SFA1 versions).
# Sites (character-select screens only ; nothing in combat ; no cycle added to the per-frame path of the grid) :
#   B1 va 0x3398e0 sprite   : BTST #0,$3D(A4) -> BTST #4,$3D(A4) (in place, same size and cycles) : the sprite stays
#                             until the VERSION is validated (unchanged for a character without versions)
#   B2 va 0x337720 banner   : same change
#   P1 va 0x31aa7c arrival  : ADDQ.B #2,$4(A6) ; MOVE.W #$258,$3A(A6) -> JSR sv_arrivee ; NOP ; NOP (once per arrival)
#   P2 va 0x31adfc-4 move   : BSR sub ; MOVE.B D1,$5C(A6) -> JSR sv_curseur ; NOP (once per cursor move)
#   Y1 va 0x76d98 labels    : y table of the 4 version labels (class $21 type 7, only reader) $AF $8F $6F $4F ->
#   Y2 va 0x340748 cursor   : y table of the version cursor (class $10 type 6, only reader)    $CC $BC $AC $9C (data,
#                             in place) : layout A chosen by the user (proposals of 19/11, version_A_liste_et_sprite.png :
#                             the list is packed above the kept sprite ; at the old place ALPHA26 / ALPHA3 and the cursor
#                             are drawn over the sprite). Label centres 36 / 52 / 68 / 84 px (mock-up : 41 / 59 / 77 / 96 ;
#                             tightened so that the tallest sprites, Sagat and Birdie, stay clear) ; x unchanged.
#                             SPRITE_VERSION_LISTE=0 : Y1 / Y2 not posed (list at Hyper's place, over the sprite).
#   R  va 0x339eac reload   : (SPRITE_VERSION_APPUI, default 1) MOVE.B $C(A6),D3 ; S5 ; BSR loader -> JSR sv_recharge ;
#                             NOP ; NOP in the follower's RELOAD branch only (run when ($3D, $3F, $55) change, e.g. the
#                             frame after the character's button) : between the character's button and the version's,
#                             palette of the version under the column cursor (the arrival one, ALPHA for most) instead of
#                             the ZERO 3 colour of the button (no more « flash ») ; else the original load.
#   F  va 0x340370 arrow    : (SPRITE_VERSION_FLECHE, default 1) ADDI.B #$18,D0 ; BRA anim -> JMP sv_fleche ; NOP at the
#                             start of the arrow object's VERSION phase only (the mode / X-ism lists keep Hyper's arrow) :
#                             our animation script (2 entries, J1 / J2) -> 2 copies of Hyper's arrow frames with 2 new
#                             slot-0 codes ($6FF0 / $6FF1) ; tiles made at build time from the ISO (fleches_menus.py :
#                             bank 545, reduction rule, <construction>/decors_gfx/menus_hsfa.bin + plan.tsv, f545.bin of the
#                             construction extended). Same palette (and palette animation), same offsets, same tip.
# Rare cases, PREVIEW ONLY (the chosen version and colour are set by Hyper at validation, unchanged ; combat unchanged) :
# Start held at validation (secret grid T_5c5420) : the sprite leaves in the hovered (normal grid) colours ; VERSUS mirror
# (+1 when both players take the same version and colour) : the preview shows the colour before the +1.
# The two hooks run the original instructions, then load the select-sprite palette (case $100 + 8, like the sprite object)
# with Hyper's own loader : id = T_5c5380[$117 x 4 + $5C] (the id Hyper writes in $103 on a cursor move ; $FF = none),
# colour = $129 AND T_5c5550[id] (the mask Hyper applies at validation ; the VERSUS mirror +1 is not anticipated), X-ism
# $133. No colour is added : 1st palette of the combat palettes of the version (same table, same index as 0x60D50).
# Tables, loader and the BSR target are read from the code (LEA / BSR operands found by va) : no image address in the code.
# SPRITE_VERSION=garde (proof only) : B1 + B2 alone (sprite kept, base palette, list not moved).  =0 (default) : nothing changes.
# Independent of PORT_COULEUR (with PORT_COULEUR=0 the grid sprite keeps colour 2, the hovered version uses the combat rule).
# Talons at SPRITE_VERSION_TALON (default $364000, re/allocations.tsv ; assertions : the block must be zero, and
# garde_tables : native data and translated code below it with MARGE_MENUS of free gap, review R1 22/11).
# Standalone use (prototype on a frozen build) : sprite_version.py CARTE_IMAGE ROMS_DIR [TALON_HEX]
import os, struct, sys

MODE = os.environ.get("SPRITE_VERSION", "0")
ACTIF = MODE in ("1", "garde")
PALETTE = MODE == "1"
LISTE = os.environ.get("SPRITE_VERSION_LISTE", "1") == "1"   # 0 : list left at its place (drawn over the sprite)
APPUI = os.environ.get("SPRITE_VERSION_APPUI", "1") == "1"   # 0 : ZERO 3 colour of the button until the list arrives
FLECHE = os.environ.get("SPRITE_VERSION_FLECHE", "1") == "1" # 0 : Hyper's big cursor arrow on the version list
TALON_DEFAUT = 0x364000
TAILLE_MAX = 0x200

SITES = {   # name : (va of the first line, offset from that line, expected bytes)
    'B1_sprite': (0x3398E0, 0, '082c0000003d'),
    'B2_bandeau': (0x337720, 0, '082c0000003d'),
    'P1_arrivee': (0x31AA7C, 0, '542e00043d7c0258003a'),
    'P2_curseur': (0x31ADFC, -4, '6100....1d41005c'),
    'T1_lea': (0x31AE78, 0, '41f9........'),          # LEA T_5c5380,A0 (validation)
    'M_lea': (0x31FBDC, 2, '41f9........'),           # LEA T_5c5550,A0 (colour mask), inside MOVE.B T(PC,D7.W),D7
    'L_bsr': (0x339EBC, 0, '6100....'),               # BSR loader (select sprite, va 0x3429f0)
    'Y1_etiquettes': (0x76D98, 0, '2f0841f9........3d7000000016'),   # MOVE.W T_5b4fa0(PC,D0.W),$16(A6)
    'Y2_curseur': (0x340748, 0, '2f0841f9........3d7000000016'),     # MOVE.W T_5c6b90(PC,D0.W),$16(A6)
    'R_recharge': (0x339EAC, 0, '162e000c....6100....'),            # follower, reload branch : MOVE.B $C(A6),D3 ; S5 ; BSR loader
    'F_init': (0x340370, 0, '060000186000....'),                    # arrow object, version phase : ADDI.B #$18,D0 ; BRA anim
}
FRAME_D = '0002000400030000........{a}0014{a}0054{b}0014{b}0054'        # right-pointing arrow frame (J1), a / b = tiles
FRAME_G = '0002000400030000........{b}0034{b}0074{a}0034{a}0074'        # left-pointing (J2), right after it
Y_AVANT = (0xAF, 0x8F, 0x6F, 0x4F)
Y_APRES = (0xCC, 0xBC, 0xAC, 0x9C)        # layout A, label centres 36 / 52 / 68 / 84 px (screen y = 240 - value)

def lit_carte(chemin):
    """va fichier -> premiere adresse d'image (carte_image.txt : 'image va instruction')"""
    d = {}
    for l in open(chemin, encoding='utf-8'):
        p = l.split()
        if len(p) < 3: continue
        try: a, v = int(p[0], 16), int(p[1], 16)
        except ValueError: continue
        if v not in d or a < d[v]: d[v] = a
    return d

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

def _l(img, k): return struct.unpack_from('>I', img, k)[0]

ZONE_MENUS = TALON_DEFAUT       # (22/11, review R1) the menus' talon blocks : SPRITE_VERSION $364000, MODES_SHADALOO $364200
MARGE_MENUS = 0x400             # minimum free gap between the native data below and the lowest talon block

def garde_tables(img, va_img, talon, journal=print, nom=''):
    """(review R1, 22/11, as pose_v2 of the portraits) the translated code and the native data (animation tables)
    grow upwards from below the menus' talons : the end of the non-zero bytes under the LOWEST block (min of talon and
    ZONE_MENUS) plus MARGE_MENUS must stay under it ; also above the last translated instruction. Reads only."""
    bas = min(talon, ZONE_MENUS)
    m = bas
    while m > 0 and img[m - 1] == 0: m -= 1
    dern = max(va_img.values())
    assert dern < m <= bas, '%s : derniere instruction traduite $%x, fin des donnees $%x, talons $%x' % (nom, dern, m, bas)
    assert m + MARGE_MENUS <= bas, '%s : donnees natives jusqu a $%x : moins de $%x o sous les talons $%x' % (nom, m, MARGE_MENUS, bas)
    return m                    # (nothing written to the journal : construction.log stays identical, witnesses at the byte)
def _bsr(img, k): return k + 2 + struct.unpack_from('>h', img, k + 2)[0]

def talons(base, ori_p1, sous, t1, masque, chargeur):
    """sv_arrivee (base) et sv_curseur : mots 68K ; ori_p1 = 5 mots d'origine de P1"""
    hi, lo = lambda x: x >> 16, lambda x: x & 0xFFFF
    sauve, rend = [0x48E7, 0xF1C0], [0x4CDF, 0x038F]               # MOVEM.L D0-D3/D7/A0-A1,-(A7) / (A7)+
    arr = list(ori_p1) + sauve + [                                  # ADDQ.B #2,$4(A6) ; MOVE.W #$258,$3A(A6) ; MOVEM
        0x7000, 0x102E, 0x0117, 0xE548, 0xD02E, 0x005C,            # MOVEQ #0,D0 ; MOVE.B $117(A6),D0 ; LSL.W #2,D0 ; ADD.B $5C(A6),D0
        0x0A00, 0x0001, 0x41F9, hi(t1), lo(t1),                    # EORI.B #1,D0 (octet indexe XOR 1) ; LEA T_5c5380,A0
        0x1030, 0x0000, 0x6B00, 0x0240, 0x00FF, 0x6000]            # MOVE.B 0(A0,D0.W),D0 ; BMI.S fin ; ANDI.W #$FF,D0 ; BRA.S commun
    i_bmi_a, i_bra = len(arr) - 4, len(arr) - 1
    cur = [0x4EB9, hi(sous), lo(sous), 0x1D41, 0x005C] + sauve + [  # JSR sous (BSR d'origine) ; MOVE.B D1,$5C(A6) ; MOVEM
        0x7000, 0x102E, 0x0103]                                     # MOVEQ #0,D0 ; MOVE.B $103(A6),D0 (id ecrit par Hyper)
    com = [0x6B00,                                                  # commun : BMI.S fin
           0x3400, 0x0A02, 0x0001, 0x41F9, hi(masque), lo(masque),  # MOVE.W D0,D2 ; EORI.B #1,D2 ; LEA T_5c5550,A0
           0x1430, 0x2000, 0xC42E, 0x0129,                          # MOVE.B 0(A0,D2.W),D2 ; AND.B $129(A6),D2
           0x122E, 0x0133, 0x162E, 0x0100, 0x5003,                  # MOVE.B $133(A6),D1 ; MOVE.B $100(A6),D3 ; ADDQ.B #8,D3
           0x4EB9, hi(chargeur), lo(chargeur)]                      # JSR chargeur (va 0x3429f0)
    fin = rend + [0x4E75]
    w = arr + cur + com + fin
    i_cur, i_com, i_fin = len(arr), len(arr) + len(cur), len(arr) + len(cur) + len(com)
    def br(i, cible):                                               # Bcc.S : deplacement = cible - (i + 1) mots, en octets
        d = 2 * (cible - i - 1); assert 0 < d < 0x80; w[i] |= d
    br(i_bmi_a, i_fin); br(i_bra, i_com); br(i_com, i_fin)
    return w, base + 2 * i_cur

def talon_recharge(s5, t1, masque, chargeur):
    """sv_recharge (follower of the sprite, reload branch only : run when ($3D, $3F, $55) change) : original
    MOVE.B $C(A6),D3 and S5 word ; between the character's button ($3D bit 0) and the version's ($3D bit 4) : palette of
    the version under the column cursor (T_5c5380[$117 x 4 + $5C], $FF = none -> base) with the masked colour ; else
    the original load ($3D(A6) = base). Tail jump to the loader."""
    hi, lo = lambda x: x >> 16, lambda x: x & 0xFFFF
    w = [0x162E, 0x000C, s5,                                        # MOVE.B $C(A6),D3 ; S5 (EXT.W D2 / MOVEQ #2,D2)
         0x082C, 0x0000, 0x003D, 0x6700,                            # BTST #0,$3D(A4) ; BEQ.S charge
         0x082C, 0x0004, 0x003D, 0x6600,                            # BTST #4,$3D(A4) ; BNE.S charge
         0x7000, 0x102C, 0x0117, 0xE548, 0xD02C, 0x005C,            # MOVEQ #0,D0 ; MOVE.B $117(A4),D0 ; LSL.W #2,D0 ; ADD.B $5C(A4),D0
         0x0A00, 0x0001, 0x41F9, hi(t1), lo(t1), 0x1030, 0x0000,    # EORI.B #1,D0 ; LEA T_5c5380,A0 ; MOVE.B 0(A0,D0.W),D0
         0x6B00,                                                    # BMI.S base
         0x0240, 0x00FF, 0x3200, 0x0A01, 0x0001,                    # ANDI.W #$FF,D0 ; MOVE.W D0,D1 ; EORI.B #1,D1
         0x41F9, hi(masque), lo(masque), 0x1230, 0x1000, 0xC401,   # LEA T_5c5550,A0 ; MOVE.B 0(A0,D1.W),D1 ; AND.B D1,D2
         0x122E, 0x003F]                                            # MOVE.B $3F(A6),D1 (X-ism, as the original)
    i_charge = len(w); w += [0x4EF9, hi(chargeur), lo(chargeur)]    # charge : JMP chargeur
    i_base = len(w); w += [0x7000, 0x102E, 0x003D, 0x6000]          # base : MOVEQ #0,D0 ; MOVE.B $3D(A6),D0 ; BRA.S charge
    def br(i, cible):
        d = 2 * (cible - i - 1); assert -0x80 <= d < 0x80 and d != 0; w[i] |= d & 0xFF
    br(6, i_charge); br(10, i_charge); br(24, i_base); br(len(w) - 1, i_charge)
    assert w[6] & 0xFF00 == 0x6700 and w[10] & 0xFF00 == 0x6600 and w[24] & 0xFF00 == 0x6B00
    return w

def talon_fleche(base, script, regleur):
    """sv_fleche (arrow object, start of the version phase, once) : D0 = $100(A4) (0 J1, 1 J2) -> A0 = our script + 8 x D0
    ; JMP to Hyper's animation setter (after its table lookup)"""
    return [0x0240, 0x00FF, 0xE748, 0x41F9, script >> 16, script & 0xFFFF, 0xD0C0, 0x4EF9, regleur >> 16, regleur & 0xFFFF]

def _trouve(img, motif, n=1):
    """addresses (even) of the hex pattern (« .. » = any byte) in the image ; exactly n expected (None : any number)"""
    import re
    r = re.compile(b''.join(b'.' if motif[i:i + 2] == '..' else re.escape(bytes.fromhex(motif[i:i + 2]))
                            for i in range(0, len(motif), 2)), re.S)
    L = [m.start() for m in r.finditer(bytes(img)) if m.start() % 2 == 0]
    assert n is None or len(L) == n, 'motif %s : %d occurrences' % (motif[:40], len(L))   # n None : all (22/11)
    return L

def applique(img, va_img, talon=TALON_DEFAUT, journal=print, construction=None):
    """img : bytearray 68K big-endian. Retourne la liste des retouches (adresse, avant, apres). construction : dossier de
    la construction (banques_hx/f545.bin, decors_gfx/) pour la petite fleche (SPRITE_VERSION_FLECHE)."""
    assert MODE in ("0", "1", "garde"), 'SPRITE_VERSION=%s : 0, 1 ou garde' % MODE
    for v in ("SPRITE_VERSION_LISTE", "SPRITE_VERSION_APPUI", "SPRITE_VERSION_FLECHE"):
        assert os.environ.get(v, "1") in ("0", "1"), '%s : 0 ou 1' % v
    if not ACTIF: return []
    a = _cherche(img, va_img)
    R = []
    def pose(k, mots):
        avant = bytes(img[k:k + 2 * len(mots)])
        for i, w in enumerate(mots): struct.pack_into('>H', img, k + 2 * i, w)
        R.append((k, avant.hex(), bytes(img[k:k + 2 * len(mots)]).hex()))
    pose(a['B1_sprite'], [0x082C, 0x0004, 0x003D])                  # BTST #4,$3D(A4) : version validee
    pose(a['B2_bandeau'], [0x082C, 0x0004, 0x003D])
    if PALETTE:
        for n in (('Y1_etiquettes', 'Y2_curseur') if LISTE else ()):
            t = _l(img, a[n] + 4)
            assert struct.unpack_from('>4H', img, t) == Y_AVANT, '%s : table $%x = %s' % (n, t, bytes(img[t:t + 8]).hex())
            pose(t, list(Y_APRES))
        ori = struct.unpack_from('>5H', img, a['P1_arrivee'])
        t1, masque, chargeur = _l(img, a['T1_lea'] + 2), _l(img, a['M_lea'] + 2), _bsr(img, a['L_bsr'])
        w, t_cur = talons(talon, ori, _bsr(img, a['P2_curseur']), t1, masque, chargeur)
        assert not any(img[talon:talon + TAILLE_MAX]), 'talons : $%x-$%x non vide' % (talon, talon + TAILLE_MAX)
        garde_tables(img, va_img, talon, journal, 'SPRITE_VERSION')
        if APPUI:                                                    # colour of the arrival version from the button
            assert _bsr(img, a['R_recharge'] + 6) == chargeur
            t_r = talon + 2 * len(w); w += talon_recharge(struct.unpack_from('>H', img, a['R_recharge'] + 4)[0], t1, masque, chargeur)
        if FLECHE:                                                   # small arrow on the version list (own frames)
            assert construction, 'SPRITE_VERSION_FLECHE : dossier de la construction requis'
            b_ = a['F_init'] + 4 + 2 + struct.unpack_from('>h', img, a['F_init'] + 6)[0]   # BRA target : LEA table,A0 ; JMP setter
            assert bytes(img[b_:b_ + 2]).hex() == '41f9' and bytes(img[b_ + 6:b_ + 8]).hex() == '4ef9'
            tab, rech = _l(img, b_ + 2), _l(img, b_ + 8)
            assert bytes(img[rech:rech + 14]).hex() == '024000ffd04030300000d0c03d48', 'setter $%x' % rech
            n0 = struct.unpack_from('>H', img, a['F_init'] + 2)[0]
            scr = [tab + struct.unpack_from('>H', img, tab + 2 * (n0 + j))[0] for j in (0, 1)]
            kd = _trouve(img, FRAME_D.format(a='....', b='....'))[0]
            ca, cb = struct.unpack_from('>H', img, kd + 12)[0], struct.unpack_from('>H', img, kd + 20)[0]
            kd = _trouve(img, FRAME_D.format(a='%04x' % ca, b='%04x' % cb))[0]
            kg = _trouve(img, FRAME_G.format(a='%04x' % ca, b='%04x' % cb))[0]
            assert kg == kd + 28, 'cadres $%x / $%x' % (kd, kg)
            import fleches_menus as FM
            T = FM.tuiles_banque(545, (ca, cb))
            g, d = FM.petite_fleche(T[ca], T[cb])
            M_ = FM.pose_menus(construction, (g, d), journal)          # (22/11) one call for every menu tile
            gl, (na, nb), (n_av, n_ap) = M_['gl'], M_['fleche'], M_['f545']
            journal('SPRITE_VERSION : petite fleche : tuiles $%x $%x (banque 545) -> codes $%X $%X -> tuiles $%X $%X ; f545 %d -> %d'
                    % (ca, cb, na, nb, gl[0], gl[1], n_av, n_ap))
            t_f = talon + 2 * len(w); w += talon_fleche(0, 0, 0)
            if len(w) % 2: w.append(0)                                # script and frames 4-aligned like Hyper's (the frame
            t_s = talon + 2 * len(w); w += [0] * 8                   # reader aligns its long pointer on 4) ; 2 script entries
            t_c = talon + 2 * len(w)
            assert talon % 4 == 0 and t_s % 4 == 0 and t_c % 4 == 0 and kd % 4 == 0, 'alignement des cadres'
            for k in (kd, kg):                                       # 2 frames : copies with the new codes
                f_ = list(struct.unpack_from('>14H', img, k))
                f_ = [na if (i >= 6 and i % 2 == 0 and v == ca) else nb if (i >= 6 and i % 2 == 0 and v == cb) else v for i, v in enumerate(f_)]
                w += f_
            for j in (0, 1):                                         # script : flags of the original entry + frame address (low, high)
                e_ = list(struct.unpack_from('>4H', img, scr[j])); c_ = t_c + 28 * j
                w[(t_s - talon) // 2 + 4 * j:(t_s - talon) // 2 + 4 * j + 4] = e_[:2] + [c_ & 0xFFFF, c_ >> 16]
            w[(t_f - talon) // 2:(t_f - talon) // 2 + 10] = talon_fleche(t_f, t_s, rech + 12)
        assert 2 * len(w) <= TAILLE_MAX, '%d o de talons' % (2 * len(w))
        pose(talon, w)
        pose(a['P1_arrivee'], [0x4EB9, talon >> 16, talon & 0xFFFF, 0x4E71, 0x4E71])
        pose(a['P2_curseur'], [0x4EB9, t_cur >> 16, t_cur & 0xFFFF, 0x4E71])
        if APPUI: pose(a['R_recharge'], [0x4EB9, t_r >> 16, t_r & 0xFFFF, 0x4E71, 0x4E71])
        if FLECHE: pose(a['F_init'], [0x4EF9, t_f >> 16, t_f & 0xFFFF, 0x4E71])            # JMP sv_fleche ; NOP (was a BRA)
    for k, av, ap in R:
        journal('SPRITE_VERSION : $%06x %s -> %s' % (k, av if len(av) <= 32 else av[:32] + '..', ap if len(ap) <= 32 else ap[:32] + '..'))
    return R

ROMS = ['sz3ud.03c', 'sz3ud.04c', 'sz3.05c', 'sz3.06c', 'sz3.07c', 'sz3.08c', 'sz3.09c', 'sz3.10b']

def _swap(b):
    b = bytearray(b); b[0::2], b[1::2] = b[1::2], b[0::2]; return b

if __name__ == '__main__':
    carte, dossier = sys.argv[1], sys.argv[2]
    talon = int(sys.argv[3], 16) if len(sys.argv) > 3 else TALON_DEFAUT
    if os.environ.get("SV_TRAD"): sys.path.insert(0, os.environ["SV_TRAD"])     # anthgfx (traducteur), essai autonome
    img = bytearray()
    for r in ROMS: img += _swap(open(os.path.join(dossier, r), 'rb').read())
    R = applique(img, lit_carte(carte), talon, construction=os.path.dirname(os.path.dirname(os.path.abspath(carte))))
    if not R: print('SPRITE_VERSION=0 : rien'); sys.exit(0)
    touches = sorted({k // 0x80000 for k, av, ap in R} | {(k + len(ap) // 2 - 1) // 0x80000 for k, av, ap in R})
    for i in touches:
        p = os.path.join(dossier, ROMS[i])
        assert not os.path.islink(p), '%s est un lien : copier d\'abord' % p
        open(p, 'wb').write(_swap(img[i * 0x80000:(i + 1) * 0x80000]))
        print('ecrit', ROMS[i])
