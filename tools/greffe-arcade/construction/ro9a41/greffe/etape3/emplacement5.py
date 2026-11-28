#!/usr/bin/env python3
# (emplacement5, 22/11) Slot 5 = HSFA bank (core patch 0036, config key commun_hsfa=<N>). A construction that draws objects
# of its OWN (imported stage objects, menus, plates, option font, select previews) gives them slot 5 and puts their tiles
# in its table f<N>: <construction>/banques_hx/f<N>.bin (one u32 per local code, little-endian, $FFFFFFFF = empty) plus the
# declaration <construction>/banques_hx/emplacement5.txt (one line « commun_hsfa=<N> »), read by paquet_fbneo.py (config
# key of the zip) and by the bench (mame/banc_sprites.lua). The original games never emit slot 5 (measured on 22/11,
# graft with and without MAX): its 65 536 local codes are separated from the original ones by construction.
# NEVER the HUD or any frame mixed with native records (reason why slot 5 was dropped in L2 of the MAX characters).
# How an object gets slot 5: bits 13-15 of the Y word of the raw list = 5. Frame types $00-$06 OR the object's $1A into Y
# (MOVE.W #$A000,$1A(A6) on an object of ours); other frame types: per-frame, to be read (fiche 1 of the occupancy map).
# Without the declaration nothing changes (zip identical to the byte, bench identical). Nothing here calls the ISO: the
# caller gives global tile codes (tiles placed through decors_gfx/plan.tsv, as fleches_menus.pose_gfx does).
import os, struct

N = 4000                     # table number: < 4096 (HSFA_MAXFILE of the core), outside the ISO files and the MAX banks (38xx)
DECLARATION = "emplacement5.txt"
CODES = 0x10000              # local codes of slot 5
Y_EMPLACEMENT = 0xA000       # slot 5 in the Y word (and in $1A of an object whose frames are of types $00-$06)

def declaration(banques):
    """N declared by <banques>/emplacement5.txt, or None"""
    p = os.path.join(banques, DECLARATION)
    if not os.path.exists(p): return None
    L = [l.strip() for l in open(p, encoding='utf-8') if l.strip() and not l.startswith('#')]
    assert len(L) == 1 and L[0].startswith('commun_hsfa=') and L[0][12:].isdigit(), '%s : %r' % (p, L)
    return int(L[0][12:])

def pose(banques, entrees, n=N):
    """entrees {local code: global tile code (20 bits, + flip bits 29/30 as banques.py)} -> f<n>.bin of <banques>
    NEVER the HUD: a HUD object in slot 5 would slide with the stage in 16:9 (slot 5 has no HUD mark, patch 0023).
    (created or extended; every code must be free) + declaration; returns (entries before, entries after).
    Files removed then rewritten (never through a link)."""
    assert 0 < n < 4096, n
    d = declaration(banques)
    assert d in (None, n), 'slot 5 already declared with f%d' % d
    f = os.path.join(banques, 'f%d.bin' % n)
    V = []
    if os.path.exists(f):
        with open(f, 'rb') as h: b = h.read()
        V = list(struct.unpack('<%dI' % (len(b) // 4), b))
    avant = len(V)
    for c, g in sorted(entrees.items()):
        assert 0 <= c < CODES, 'code $%X' % c
        if len(V) <= c: V += [0xFFFFFFFF] * (c + 1 - len(V))
        assert V[c] == 0xFFFFFFFF, 'f%d.bin : code $%X already taken ($%X)' % (n, c, V[c])
        V[c] = g
    if os.path.exists(f): os.remove(f)
    with open(f, 'wb') as w: w.write(struct.pack('<%dI' % len(V), *V))
    p = os.path.join(banques, DECLARATION)
    if d is None:
        with open(p, 'w', encoding='utf-8', newline='\n') as w: w.write('commun_hsfa=%d\n' % n)
    return avant, len(V)
