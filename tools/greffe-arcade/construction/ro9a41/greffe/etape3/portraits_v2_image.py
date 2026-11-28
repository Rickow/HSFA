#!/usr/bin/env python3
# (portraits V2, 17/11) Pose de V2 dans l'image 68K de la greffe (appele par port_couleur.applique si PORT_COULEUR=2).
# Donnees : palettes de portrait CREEES (portraits_v2.cree) calculees ici depuis les modules de l'ISO ; rien n'est lu
# du depot. Place : sous les talons de V1 ($37FF80), dans la plage libre de l'image ($35E400-$37FFFF, re/allocations.tsv),
# assertion « zone nulle et au-dessus de la derniere instruction traduite ». Aucun site en combat :
#   VS d'Hyper : objet du VS (S4 de V1) -> talon_vs2 = talon_vs de V1 + pour une version : palettes V2 chargees par la
#                routine de copie du chargeur d'Hyper, puis retour APRES l'appel du chargeur (BSR.W, 4 o) ;
#   carte / face-a-face (Arcade) : talon port_carte de PORT_VERSION (traduit), chemin des VERSIONS seulement : ses 4 o
#                « BEQ.S +2 ; MOVEQ #2,D2 » -> « BNE.W tremplin » (le chemin de base garde BEQ pris -> BRA.W du chargeur ;
#                mesure 17/11 : un JSR sur le chemin commun decalait le deroulement de 10 fins sur 85, cycles) ; tremplin
#                de 6 o « JMP v2_carte » juste apres la derniere instruction traduite (a portee de 16 bits) ; v2_carte :
#                MOVEQ #2,D2 puis palettes V2 (retour direct a l'appelant de port_carte : port_carte finit par un saut
#                vers le chargeur, pile egale) ou repli JMP chargeur ;
#   victoire (Arcade, PORT_COULEUR_VICT=1) : talon port_vict (traduit), ses 6 o « MOVE.B #2,$129(A4) » (chemin des
#                versions seulement) -> JSR v2_vict ; avec palettes V2 : 8 palettes chargees + la fin de la routine de
#                victoire (BSR.S de la copie d'Upper), puis retour apres le JSR de la routine de victoire.
# Repli (aucune palette V2 pour l'id, couleur hors du bloc, X-isme $133 negatif = portrait de remplacement 4 -> 18,
# 6 -> 20) : comportement de V1 / PORT_VERSION (couleur 2), a l'identique. Le grand portrait de l'introduction
# (palettes du fichier PS2 charge, va 0xE55054 : $129 x $100) n'est pas couvert.
import os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import portraits_v2 as PV

VA_COPIE = 0x31FB30          # chargeur d'Hyper 0x31F854 : JSR de la routine de copie des palettes (MOVEQ #3,D7 avant)
VA_LEA_PAL = 0x31FAF4        # chargeur d'Hyper : LEA palettes d'objets,A1

def _reg(img, motif, nom):
    m = [x for x in re.finditer(motif, bytes(img), re.S)]
    assert len(m) == 1, '%s : %d occurrences du motif (PORT_VERSION=1 exige)' % (nom, len(m))
    return m[0]

def _asm(org, prog, adr):
    """prog : mots (int) ; ('L', nom) ; ('b8', op, nom) ; ('bw', op, nom) ; ('abs', nom). adr : adresses connues."""
    lab, pc = {}, org
    for t in prog:
        if isinstance(t, int): pc += 2
        elif t[0] == 'L': lab[t[1]] = pc
        elif t[0] in ('b8', 'pcx'): pc += 2
        else: pc += 4
    adr = dict(adr, **lab); out, pc = [], org
    for t in prog:
        if isinstance(t, int): out.append(t); pc += 2
        elif t[0] == 'L': continue
        elif t[0] == 'b8':
            d = adr[t[2]] - (pc + 2); assert -128 <= d <= 127 and d != 0, (t, d)
            out.append(t[1] | (d & 0xFF)); pc += 2
        elif t[0] == 'pcx':
            d = adr[t[1]] - pc; assert -128 <= d <= 127, (t, d)
            out.append(0x7000 | (d & 0xFF)); pc += 2
        elif t[0] == 'bw':
            d = adr[t[2]] - (pc + 2); assert -32768 <= d <= 32767, (t, d)
            out += [t[1], d & 0xFFFF]; pc += 4
        else:
            a = adr[t[1]]; out += [a >> 16, a & 0xFFFF]; pc += 4
    return out, lab

def _src(nom, table, decal):
    """A4 = joueur -> Z=1 et A0 = palettes V2 de ($103, $129), sinon Z=0 ; detruit D7, A0"""
    return [('L', nom),
            0x7E00, 0x1E2C, 0x0103,                  # MOVEQ #0,D7 ; MOVE.B $103(A4),D7
            0x0447, 0x0030, ('b8', 0x6500, nom + '_non'),   # SUBI.W #$30,D7 ; BCS.S non
            0x0C47, 0x0050, ('b8', 0x6400, nom + '_non'),   # CMPI.W #$50,D7 ; BCC.S non
            0xE54F, 0x41F9, ('abs', table),          # LSL.W #2,D7 ; LEA table.L,A0
            0x2070, 0x7000, 0x2E08,                  # MOVEA.L 0(A0,D7.W),A0 ; MOVE.L A0,D7
            ('b8', 0x6700, nom + '_non'),            # BEQ.S non (pas de palettes pour cet id)
            0x7E00, 0x1E2C, 0x0129,                  # MOVEQ #0,D7 ; MOVE.B $129(A4),D7
            0xBE58, ('b8', 0x6400, nom + '_non'),    # CMP.W (A0)+,D7 ; BCC.S non (couleur >= nombre du bloc)
            decal, 0xD0C7,                           # LSL.W #7|#8,D7 ; ADDA.W D7,A0
            0x7E00, 0x4E75,                          # MOVEQ #0,D7 (Z=1) ; RTS
            ('L', nom + '_non'), 0x7E01, 0x4E75]     # MOVEQ #1,D7 (Z=0) ; RTS

def pose_v2(img, va_img, talon_haut, modules, vict=True, journal=print):
    assert modules, 'PORT_COULEUR=2 : dossier des modules (EXTRACT_MODULES) absent'
    u, h = PV.lit_modules(modules)
    ecrans = ('sel', 'vic') if vict else ('sel',)
    res = PV.cree(u, h, ecrans)
    R = []
    # --- adresses lues dans l'image (aucune en dur)
    k = va_img[VA_COPIE]; assert img[k:k + 2] == b'\x4e\xb9', 'copie : %s' % img[k:k + 6].hex()
    copie = struct.unpack_from('>I', img, k + 2)[0]
    k = va_img[VA_LEA_PAL]; assert img[k:k + 2] == b'\x43\xf9', 'LEA palettes : %s' % img[k:k + 6].hex()
    pal = struct.unpack_from('>I', img, k + 2)[0]
    mc = _reg(img, rb'\x7e\x00\x1e\x2c\x01\x17\x3b\x47(..)\x7e\x00\x1e\x2c\x01\x03\xbe\x6d\1(\x67\x02\x74\x02)\x60\x00(..)\x4e\x75', 'port_carte')
    s_carte = mc.start(2)                             # BEQ.S +2 ; MOVEQ #2,D2 (4 o) ; puis BRA.W chargeur (copie de 0x25D730)
    chargeur = s_carte + 6 + struct.unpack('>h', mc.group(3))[0]
    dern = max(va_img.values())
    tremp = (dern + 2 + 0x10) & ~0xF                  # apres la derniere instruction traduite (zone nulle verifiee)
    assert not any(img[dern + 2:tremp + 0x40]), 'tremplin : $%x-$%x non nul' % (dern + 2, tremp + 0x40)
    assert -32768 <= tremp - (s_carte + 2) <= 32767, 'tremplin hors de portee'
    assert img[chargeur:chargeur + 3] == b'\x4a\x01\x6a', 'chargeur de carte (TST.B D1 ; BPL.S) : %s' % img[chargeur:chargeur + 4].hex()
    mv = _reg(img, rb'\x1b\x6c\x01\x29(..)\x7e\x00\x1e\x2c\x01\x17\x3b\x47(..)\x7e\x00\x1e\x2c\x01\x03\xbe\x6d\2\x67\x06'
                   rb'(\x19\x7c\x00\x02\x01\x29)\x4e\xb9(....)\x19\x6d\1\x01\x29\x4e\x75', 'port_vict')
    s_vict = mv.start(3); vic = struct.unpack_from('>I', mv.group(4))[0]
    mq = re.compile(rb'\x43\xf9(....)\x7e\x07\x4e\xb9(....)\x61\x02\x4e\x75', re.S).search(bytes(img[vic:vic + 0x80]))
    assert mq and struct.unpack('>I', mq.group(2))[0] == copie and struct.unpack('>I', mq.group(1))[0] == pal, 'victoire : fin non reconnue'
    queue = vic + mq.start() + 14 + 4                 # cible du BSR.S +2 (6 + 2 + 6 o apres le LEA ; fin de la routine de victoire)
    # --- donnees : blocs dedoublonnes (mot = nombre de couleurs, puis palettes 0RGB gros-boutistes)
    blocs, tab = {}, {}
    c2 = {}                                           # (v2_carte) ids < $30 dont $117 != $103 (ex. $12, $14) : couleur 2
    for v in range(0x30):                             # d'Upper du perso de base, x 6 ($129 0-5) ; les autres (jamais sur
        b_ = h[PV.T_BASE_H - PV.B + v]                # ce chemin : $103 == $117) pointent sur le premier de ces blocs
        if b_ == v: continue
        p_ = PV.port_u(u, b_, 2, 'sel')
        c2[v] = ('c2', struct.pack('>%dH' % len(p_), *p_) * 6)
        blocs.setdefault(c2[v], None)
    for v in range(0x30): c2.setdefault(v, next(iter(blocs)))
    for e in ecrans:
        tab[e] = []
        for v in PV.IDS:
            b = struct.pack('>H', len(res[e][v])) + b''.join(struct.pack('>%dH' % len(p), *p) for p in res[e][v])
            blocs.setdefault((e, b), None); tab[e].append((e, b))
    # --- code (adresses provisoires pour la taille, puis definitives)
    def prog():
        p = [('L', 'talon_vs2'),
             0x142C, 0x0129, 0x162E, 0x000C,             # MOVE.B $129(A4),D2 ; MOVE.B $C(A6),D3 (V1)
             0xB02C, 0x0103, ('b8', 0x6700, 'vs_fin'),  # CMP.B $103(A4),D0 (D0 = $117) ; BEQ.S fin
             0x143C, 0x0002,                             # MOVE.B #2,D2 (version : Hyper)
             0x4A01, ('b8', 0x6B00, 'vs_fin'),           # TST.B D1 ($133) ; BMI.S fin
             ('bw', 0x6100, 'src_sel'), ('b8', 0x6600, 'vs_fin'),
             0x0243, 0x001F, 0xEB4B, 0x43F9, ('abs', 'pal'), 0xD2C3,   # ANDI.W #$1F,D3 ; LSL.W #5,D3 ; LEA pal,A1 ; ADDA.W D3,A1
             0x7E03, 0x4EB9, ('abs', 'copie'),           # MOVEQ #3,D7 ; JSR copie
             0x5C97,                                     # ADDQ.L #6,(SP) : retour apres NOP + BSR.W du chargeur
             ('L', 'vs_fin'), 0x4E75,
             # v2_carte (version seulement, par le tremplin) : MEMES CYCLES que le chemin d'origine (chargeur 0x25D730 +
             # JSR copie + 2 RTS = 180, mesure 17/11 : 22 cycles de plus decalaient 1 fin sur 85) ; table de 128 pointeurs
             # (un par id $103, lue par (d8,PC,D7.W)) : versions -> palettes V2 ; autres ids (ZERO 3 dont $117 != $103,
             # ex. $12 / $14) -> couleur 2 d'Upper du perso de base (= PORT_VERSION) ; pas de test de bornes.
             ('L', 'v2_carte'),
             0x7402,                                     # MOVEQ #2,D2 (instruction remplacee, = PORT_VERSION)        4
             0x4A01, ('b8', 0x6B00, 'ca_non'),           # TST.B D1 ($133) ; BMI.S repli (X-isme)                   4 + 8
             0x7E00, 0x1E2C, 0x0103, 0xE54F,             # MOVEQ #0,D7 ; MOVE.B $103(A4),D7 ; LSL.W #2,D7         4 + 12 + 10
             0x207B, ('pcx', 'tab_carte'),               # MOVEA.L tab_carte(PC,D7.W),A0                           18
             0x7E00, 0x1E2C, 0x0129, 0xEF4F, 0xD0C7,     # MOVEQ #0,D7 ; MOVE.B $129(A4),D7 ; LSL.W #7 ; ADDA.W   4+12+20+8
             0x0243, 0x001F, 0xEB4B, 0x43F9, ('abs', 'pal'), 0xD2C3, 0x7E03,   # palettes d'objets, MOVEQ #3  8+16+12+8+4
             0x4EF9, ('abs', 'copie'),                   # JMP copie (retour a l'appelant de port_carte)           12 (+ RTS 16)
             ('L', 'ca_non'), 0x4EF9, ('abs', 'chargeur'),               # JMP chargeur (= BRA.W d'origine)
             ('L', 'tab_carte')] + [('abs', 'carte_%02x' % i) for i in range(0x80)]
        if vict:
            p += [('L', 'v2_vict'),
                  0x4A2C, 0x0133, ('b8', 0x6B00, 'vi_non'),             # TST.B $133(A4) ; BMI.S non
                  ('bw', 0x6100, 'src_vic'), ('b8', 0x6600, 'vi_non'),
                  0x43F9, ('abs', 'pal'), 0x7E07, 0x4EB9, ('abs', 'copie'),   # LEA pal,A1 ; MOVEQ #7,D7 ; JSR copie
                  0x4EB9, ('abs', 'queue'),                             # JSR fin de la routine de victoire
                  0x5C97, 0x4E75,                                       # ADDQ.L #6,(SP) : apres le JSR victoire ; RTS
                  ('L', 'vi_non'), 0x197C, 0x0002, 0x0129, 0x4E75]      # MOVE.B #2,$129(A4) ; RTS (= PORT_VERSION)
        p += _src('src_sel', 'tab_sel', 0xEF4F)
        if vict: p += _src('src_vic', 'tab_vic', 0xE14F)
        return p
    connus = {'pal': pal, 'copie': copie, 'queue': queue, 'chargeur': chargeur, 'tab_sel': 0, 'tab_vic': 0}
    connus.update({'carte_%02x' % i: 0 for i in range(0x80)})
    code, _ = _asm(0, prog(), connus)
    taille = 2 * len(code); taille = (taille + 3) & ~3
    t_tab = taille + sum(4 * 0x50 for _ in ecrans)
    t_blocs = sum(len(b) for (e, b) in blocs)
    base = (talon_haut - (t_tab + t_blocs)) & ~0xF
    fin = base + t_tab + t_blocs
    assert fin <= talon_haut
    assert not any(img[base:talon_haut]), 'V2 : $%x-$%x non vide' % (base, talon_haut)
    assert dern < base, 'V2 : derniere instruction $%x au-dessus de $%x' % (dern, base)
    # bas de la plage : tables d'animation natives (zone non nulle sous la zone libre) : marge restante
    m = base
    while m > 0 and img[m - 1] == 0: m -= 1
    # --- placement
    o = base + taille; adrt = {}
    for e in ecrans: adrt[e] = o; o += 4 * 0x50
    adrb = {}
    for (e, b) in blocs: adrb[(e, b)] = o; o += len(b)
    assert o == fin
    connus.update({'tab_sel': adrt['sel'], 'tab_vic': adrt.get('vic', 0)})
    for i in range(0x80):                             # v2_carte : versions -> donnees du bloc V2 (apres le mot de nombre)
        connus['carte_%02x' % i] = adrb[c2[i]] if i < 0x30 else adrb[tab['sel'][i - 0x30]] + 2
    code, lab = _asm(base, prog(), connus)
    zone = bytearray(fin - base)
    for i, w in enumerate(code): struct.pack_into('>H', zone, 2 * i, w)
    for e in ecrans:
        for i, cle in enumerate(tab[e]): struct.pack_into('>I', zone, adrt[e] - base + 4 * i, adrb[cle])
    for (e, b), a in adrb.items(): zone[a - base:a - base + len(b)] = b
    img[base:fin] = zone
    R.append((base, '00' * 4, bytes(zone[:4]).hex()))
    def pose(k, mots):
        avant = bytes(img[k:k + 2 * len(mots)])
        for i, w in enumerate(mots): struct.pack_into('>H', img, k + 2 * i, w)
        R.append((k, avant.hex(), bytes(img[k:k + 2 * len(mots)]).hex()))
    t = lab['v2_carte']; pose(tremp, [0x4EF9, t >> 16, t & 0xFFFF])            # tremplin : JMP v2_carte
    pose(s_carte, [0x6600, (tremp - (s_carte + 2)) & 0xFFFF])                    # port_carte : BNE.W tremplin
    if vict: t = lab['v2_vict']; pose(s_vict, [0x4EB9, t >> 16, t & 0xFFFF])   # port_vict : JSR v2_vict
    nb = {e: len({cle for cle in tab[e]}) for e in ecrans}; nb['c2'] = len(set(c2.values()))
    journal('PORT_COULEUR=2 (V2) : zone $%06x-$%06x (%d o : code %d, tables %d, palettes %d ; blocs %s) ; marge sous la zone '
            '(depuis la fin des donnees non nulles $%06x) : %d o ; copie $%06x, palettes $%x, port_carte $%06x (tremplin $%06x), port_vict $%06x%s'
            % (base, fin, fin - base, taille, t_tab - taille, t_blocs, nb, m, base - m, copie, pal, s_carte, tremp, s_vict,
               ', fin de victoire $%06x' % queue if vict else ' (victoire : PORT_COULEUR_VICT=0)'))
    return {'talon_vs2': lab['talon_vs2'], 'retouches': R, 'base': base, 'fin': fin, 'tab_sel': adrt['sel'], 'copie': copie,
            'pal': pal}


# (21/11) PORT_COULEUR_SELECTION=1 (with PORT_COULEUR=2, default 1) : big portrait of the CHARACTER SELECT. Hyper shows it
# while the cursor is on the grid (ZERO 3, colour of the button since V1) and slides it out after the character's button
# (about 16 frames, still drawn) ; the version is chosen after, portrait hidden. The user accepts a colour change (« tant
# pis pour le flash ») : from the character's button on, the portrait takes the V2 palette of the version under the
# column cursor of the version list (the arrival one), as SPRITE_VERSION's sv_recharge does for the small sprite.
# Site : follower of the portrait (va 0x33BA90), RELOAD branch only (run when ($3D, $3F, $55) change : cursor moves on
# the grid, button) : MOVE.B $C(A6),D3 ; NOP (S2) ; BSR.W loader -> JSR v2_selp.L ; NOP x 2 (no cycle on the per-frame
# path ; on a reload : the talon's tests, like sv_recharge). v2_selp : original MOVE.B $C(A6),D3 ; between the character's
# button ($3D bit 0) and the version's ($3D bit 4), id = T_5c5380[$117 x 4 + 0] (column 0 = the arrival column of the list ;
# $5C may still hold the previous selection's column at that moment), colour = $55 (button) AND T_5c5550[id] (Hyper's
# mask at validation) ; $117 >= $28 (no row in the table) : original load ; id $30-$7F with a V2 block for that
# colour -> the 4 V2 palettes (same table as the VS, tab_sel) copied with Hyper's copy routine (as talon_vs2) ; else the
# original load (D0 = $3D(A6)), tail jump to the loader. X-ism ($133 < 0) not tested : $133 = 0 at the arrival of the
# version list (sprite_version, 21/11). The follower reloads only when ($3D, $3F, $55) change ; a button whose colour is
# already in $129 (MP at the 1st choice, same button as the previous match ; review B2, 21/11) gives no reload : that
# case is covered since 22/11 by pose_valid (palettes loaded at the character's validation, below).
# Cost of the hook on a reload (off combat, every cursor move on the grid) : +44 cycles (character not validated),
# +72 (version validated), about +150 (validated, no V2 block) ; proof : bench k5_contre_45 (fins identical).
N_PERSOS_H = 0x28              # T_5c5380 : 40 characters x 4 columns ($117 >= $28 : MAX ids of L4 / L5 would read T_5c5420)
VA_SEL_RECHARGE = 0x33BE64      # MOVE.B $C(A6),D3 of the portrait follower's reload branch (then S2, JSR loader)
VA_T_IDS = (0x31AE78, 0)        # LEA T_5c5380,A0 (Hyper, validation of the version) : sprite_version.SITES['T1_lea']
VA_T_MASQUE = (0x31FBDC, 2)     # LEA T_5c5550,A0 (colour mask) : sprite_version.SITES['M_lea']

def pose_sel(img, va_img, haut, dern, z, journal=print):
    k = va_img[VA_SEL_RECHARGE]
    assert img[k:k + 8] == bytes.fromhex('162e000c4e716100'), 'selection : site %s (S2 pose attendu)' % img[k:k + 12].hex()
    chargeur = k + 8 + struct.unpack_from('>h', img, k + 8)[0]                  # BSR.W loader
    a = va_img[VA_T_IDS[0]] + VA_T_IDS[1]; assert img[a:a + 2] == b'\x41\xf9', 'LEA T_5c5380 : %s' % img[a:a + 6].hex()
    t_ids = struct.unpack_from('>I', img, a + 2)[0]
    a = va_img[VA_T_MASQUE[0]] + VA_T_MASQUE[1]; assert img[a:a + 2] == b'\x41\xf9', 'LEA T_5c5550 : %s' % img[a:a + 6].hex()
    masque = struct.unpack_from('>I', img, a + 2)[0]
    prog = [('L', 'v2_selp'),
            0x162E, 0x000C,                                  # MOVE.B $C(A6),D3 (instruction replaced)
            0x082C, 0x0000, 0x003D, ('bw', 0x6700, 'charge'),   # BTST #0,$3D(A4) ; BEQ.W charge (character not validated)
            0x082C, 0x0004, 0x003D, ('bw', 0x6600, 'charge'),   # BTST #4,$3D(A4) ; BNE.W charge (version validated)
            0x7E00, 0x1E2C, 0x0117,                          # MOVEQ #0,D7 ; MOVE.B $117(A4),D7
            0x0C07, N_PERSOS_H, ('b8', 0x6400, 'base'),      # CMPI.B #$28,D7 ; BCC.S base (table of 40 characters : MAX ids)
            0xE54F, 0x0A07, 0x0001,                          # LSL.W #2,D7 ; EORI.B #1,D7 (column 0 = arrival column ; XOR 1)
            0x41F9, ('abs', 't_ids'), 0x1E30, 0x7000,        # LEA T_5c5380,A0 ; MOVE.B 0(A0,D7.W),D7 : id
            0x0C07, 0x0030, ('b8', 0x6500, 'base'),          # CMPI.B #$30,D7 ; BCS.S base (ZERO 3)
            0x0C07, 0x0080, ('b8', 0x6400, 'base'),          # CMPI.B #$80,D7 ; BCC.S base ($FF = none)
            0x0247, 0x00FF, 0x3007, 0x0A40, 0x0001,          # ANDI.W #$FF,D7 ; MOVE.W D7,D0 ; EORI.W #1,D0
            0x41F9, ('abs', 'masque'), 0x1030, 0x0000,       # LEA T_5c5550,A0 ; MOVE.B 0(A0,D0.W),D0
            0xC002, 0x0240, 0x00FF,                          # AND.B D2,D0 ; ANDI.W #$FF,D0 : colour
            0x0447, 0x0030, 0xE54F,                          # SUBI.W #$30,D7 ; LSL.W #2,D7
            0x41F9, ('abs', 'tab_sel'), 0x2070, 0x7000,      # LEA tab_sel,A0 ; MOVEA.L 0(A0,D7.W),A0
            0x2E08, ('b8', 0x6700, 'base'),                  # MOVE.L A0,D7 ; BEQ.S base
            0xB058, ('b8', 0x6400, 'base'),                  # CMP.W (A0)+,D0 ; BCC.S base (colour >= colours of the block)
            0xEF48, 0xD0C0,                                  # LSL.W #7,D0 ; ADDA.W D0,A0
            0x0243, 0x001F, 0xEB4B, 0x43F9, ('abs', 'pal'), 0xD2C3,   # ANDI.W #$1F,D3 ; LSL.W #5,D3 ; LEA pal,A1 ; ADDA.W D3,A1
            0x7E03, 0x4EF9, ('abs', 'copie'),                # MOVEQ #3,D7 ; JMP copie (returns after the site's JSR)
            ('L', 'base'), 0x7000, 0x102E, 0x003D,           # MOVEQ #0,D0 ; MOVE.B $3D(A6),D0 (as the original)
            ('L', 'charge'), 0x4EF9, ('abs', 'chargeur')]    # JMP loader
    connus = {'t_ids': t_ids, 'masque': masque, 'tab_sel': z['tab_sel'], 'pal': z['pal'], 'copie': z['copie'], 'chargeur': chargeur}
    code, _ = _asm(0, prog, connus)
    org = (haut - 2 * len(code)) & ~0xF
    assert not any(img[org:haut]), 'selection : $%x-$%x non nul' % (org, haut)
    assert dern < org, 'selection : derniere instruction $%x au-dessus de $%x' % (dern, org)
    code, lab = _asm(org, prog, connus)
    R = []
    def pose(a_, mots):
        avant = bytes(img[a_:a_ + 2 * len(mots)])
        for i, w in enumerate(mots): struct.pack_into('>H', img, a_ + 2 * i, w)
        R.append((a_, avant.hex(), bytes(img[a_:a_ + 2 * len(mots)]).hex()))
    pose(org, code)
    pose(k, [0x4EB9, org >> 16, org & 0xFFFF, 0x4E71, 0x4E71])   # JSR v2_selp ; NOP x 2 (10 o, as the original)
    journal('PORT_COULEUR_SELECTION : site $%06x -> JSR $%06x (%d o) ; chargeur $%06x, T_5c5380 $%x, T_5c5550 $%x'
            % (k, org, 2 * len(code), chargeur, t_ids, masque))
    return R, org


# (22/11, lot (a)) PORT_COULEUR_SELECTION=1 : the select portrait's follower reloads only when ($3D, $3F, $55) change, so a
# button that keeps $129 (MP at the 1st choice, same button as the previous match ; seen 21/11, and by the user with Dan /
# Rolento at HK) gave no V2 palette. Completed by a talon at the CHARACTER VALIDATION (va 0x31A5F8 : MOVE.B D0,$129(A6),
# once per validation, A6 = player) : it copies the 4 V2 palettes of the arrival version (column 0) for the button's
# colour (masked like Hyper does at the version's validation) into the portrait's palette case of THIS player (probed
# 22/11 : J1 = cases 0-3, J2 = cases 4-7, i.e. 4 x $100(player), in Arcade, VERSUS (31 selections), after a continue, for a
# challenger J2 ; follower objects $FFB780 / $FFB700). The follower's hook (pose_sel) is KEPT : when $129 changes it reloads
# in the same or next frame, through v2_selp, with the same palettes (same id, same colour) instead of overwriting them
# with the ZERO 3 colour. Site (10 o after the $129 write) : MOVE.B D0,$160(A6) ; MOVE.W #$20,$3A(A6) -> JSR v2_valid ;
# NOP ; NOP (the routine's RTS follows). Registers : D0-D1, D5-D7, A0-A1 saved (the copy routine uses D0, D5-D7, A0-A1) ;
# MOVE.W #$20,$3A(A6) replayed LAST (flags of the original at the return, independent review 22/11) ; $100(player)
# masked to 0 / 1 (cases 0-7 only). Stack : 4 (JSR) + 28 (MOVEM) + the copy routine's 4 + 2 more than the original.
# Cost per validation (off combat, once ; common path, ZERO 3 too) : computed at build time on the produced words
# (_cycles_valid, journal of the construction).
# cycles 68000 of the words of v2_valid : first word -> (words, cycles) ; Bcc.S : (1, None) handled apart
_CYC_V = {0x4EB9: (3, 20), 0x1D40: (2, 12), 0x48E7: (2, 64), 0x7E00: (1, 4), 0x1E2E: (2, 12), 0x0C07: (2, 8), 0xE54F: (1, 10),
          0x0A07: (2, 8), 0x41F9: (3, 12), 0x1E30: (2, 14), 0x0247: (2, 8), 0x3207: (1, 4), 0x0A41: (2, 8), 0x1230: (2, 14),
          0xC200: (1, 4), 0x0241: (2, 8), 0x0447: (2, 8), 0x2070: (2, 18), 0x2E08: (1, 4), 0xB258: (1, 8), 0xEF49: (1, 20),
          0xD0C1: (1, 8), 0x7200: (1, 4), 0x122E: (2, 12), 0x43F9: (3, 12), 0xD2C1: (1, 8), 0x7E03: (1, 4),
          0x4CDF: (2, 68), 0x3D7C: (3, 16), 0x4E75: (1, 16), 0x4E71: (1, 4)}

def _cycles_valid(code, lab, org):
    """cycles of v2_valid on its words : ZERO 3 path (BCS.S after CMPI #$30 taken) and version path with a V2 block (no
    branch taken, copy routine excluded) ; JSR of the site (20) and the 2 NOP after the return (8) included"""
    def suit(pris_bcs):
        i, c, n_bcs = 0, 20, 0
        while True:
            w = code[i]
            if w & 0xFF00 in (0x6400, 0x6500, 0x6700) and w & 0xFF:          # BCC.S / BCS.S / BEQ.S
                pris = w & 0xFF00 == 0x6500 and pris_bcs
                if pris:
                    c += 10; d = w & 0xFF; i = i + 1 + ((d - 256) if d > 127 else d) // 2; continue
                c += 8; i += 1; continue
            assert w in _CYC_V, 'validation : cycles de $%04x inconnus' % w
            n, t = _CYC_V[w]
            if w == 0x4EB9 and i > 0: t = 20                                # JSR copie (copy itself excluded)
            c += t
            if w == 0x4E75: return c + 8
            i += n
    return suit(True), suit(False)

VA_VALID = 0x31A60C             # MOVE.B D0,$160(A6) right after MOVE.B D0,$129(A6) (va 0x31A5F8), then MOVE.W #$20,$3A(A6)

def pose_valid(img, va_img, haut, dern, z, journal=print):
    k = va_img[VA_VALID]
    assert img[k - 4:k] == bytes.fromhex('1d400129'), 'validation : MOVE.B D0,$129(A6) attendu avant le site : %s' % img[k - 4:k].hex()
    assert img[k:k + 12] == bytes.fromhex('1d4001603d7c0020003a4e75'), 'validation : site %s' % img[k:k + 12].hex()
    a = va_img[VA_T_IDS[0]] + VA_T_IDS[1]; t_ids = struct.unpack_from('>I', img, a + 2)[0]
    a = va_img[VA_T_MASQUE[0]] + VA_T_MASQUE[1]; masque = struct.unpack_from('>I', img, a + 2)[0]
    prog = [('L', 'v2_valid'),
            0x1D40, 0x0160,                                  # MOVE.B D0,$160(A6) 12 (replaced)
            0x48E7, 0xC7C0,                                  # MOVEM.L D0-D1/D5-D7/A0-A1,-(A7) 64
            0x7E00, 0x1E2E, 0x0117,                          # MOVEQ #0,D7 4 ; MOVE.B $117(A6),D7 12
            0x0C07, N_PERSOS_H, ('b8', 0x6400, 'fin'),       # CMPI.B #$28,D7 8 ; BCC.S fin 10 / 8
            0xE54F, 0x0A07, 0x0001,                          # LSL.W #2,D7 10 ; EORI.B #1,D7 8 (column 0, image bytes XOR 1)
            0x41F9, ('abs', 't_ids'), 0x1E30, 0x7000,        # LEA T_5c5380,A0 12 ; MOVE.B 0(A0,D7.W),D7 14 : id
            0x0C07, 0x0030, ('b8', 0x6500, 'fin'),           # CMPI.B #$30,D7 8 ; BCS.S fin 10 / 8 (ZERO 3)
            0x0C07, 0x0080, ('b8', 0x6400, 'fin'),           # CMPI.B #$80,D7 8 ; BCC.S fin ($FF = no version)
            0x0247, 0x00FF, 0x3207, 0x0A41, 0x0001,          # ANDI.W #$FF,D7 ; MOVE.W D7,D1 ; EORI.W #1,D1
            0x41F9, ('abs', 'masque'), 0x1230, 0x1000,       # LEA T_5c5550,A0 ; MOVE.B 0(A0,D1.W),D1
            0xC200, 0x0241, 0x00FF,                          # AND.B D0,D1 (D0 = $129 just written) ; ANDI.W #$FF,D1 : colour
            0x0447, 0x0030, 0xE54F,                          # SUBI.W #$30,D7 ; LSL.W #2,D7
            0x41F9, ('abs', 'tab_sel'), 0x2070, 0x7000,      # LEA tab_sel,A0 ; MOVEA.L 0(A0,D7.W),A0
            0x2E08, ('b8', 0x6700, 'fin'),                   # MOVE.L A0,D7 ; BEQ.S fin
            0xB258, ('b8', 0x6400, 'fin'),                   # CMP.W (A0)+,D1 ; BCC.S fin (colour beyond the block)
            0xEF49, 0xD0C1,                                  # LSL.W #7,D1 ; ADDA.W D1,A0
            0x7200, 0x122E, 0x0100, 0x0241, 0x0001, 0xEF49,  # MOVEQ #0,D1 ; MOVE.B $100(A6),D1 (0 J1, 1 J2) ; ANDI.W #1,D1 ; LSL.W #7,D1
            0x43F9, ('abs', 'pal'), 0xD2C1, 0x7E03,          # LEA pal,A1 ; ADDA.W D1,A1 (case 4 x player) ; MOVEQ #3,D7
            0x4EB9, ('abs', 'copie'),                        # JSR copie
            ('L', 'fin'), 0x4CDF, 0x03E3,                    # MOVEM.L (A7)+,D0-D1/D5-D7/A0-A1 68
            0x3D7C, 0x0020, 0x003A, 0x4E75]                  # MOVE.W #$20,$3A(A6) 16 (replaced ; LAST : the original's flags) ; RTS 16
    connus = {'t_ids': t_ids, 'masque': masque, 'tab_sel': z['tab_sel'], 'pal': z['pal'], 'copie': z['copie']}
    code, _ = _asm(0, prog, connus)
    org = (haut - 2 * len(code)) & ~0xF
    assert not any(img[org:haut]), 'validation : $%x-$%x non nul' % (org, haut)
    assert dern < org, 'validation : derniere instruction $%x au-dessus de $%x' % (dern, org)
    code, lab = _asm(org, prog, connus)
    R = []
    def pose(a_, mots):
        avant = bytes(img[a_:a_ + 2 * len(mots)])
        for i, w in enumerate(mots): struct.pack_into('>H', img, a_ + 2 * i, w)
        R.append((a_, avant.hex(), bytes(img[a_:a_ + 2 * len(mots)]).hex()))
    pose(org, code)
    pose(k, [0x4EB9, org >> 16, org & 0xFFFF, 0x4E71, 0x4E71])   # JSR v2_valid ; NOP ; NOP (10 o) ; the RTS follows
    cz, cv = _cycles_valid(code, lab, org)
    journal('PORT_COULEUR_SELECTION (validation) : site $%06x -> JSR $%06x (%d o) ; T_5c5380 $%x, T_5c5550 $%x ; cycles (site '
            'compris, original 28) : ZERO 3 %d (+%d), version avec bloc V2 %d (+%d) + copie' % (k, org, 2 * len(code), t_ids, masque, cz, cz - 28, cv, cv - 28))
    return R, org
