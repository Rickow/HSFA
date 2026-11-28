#!/usr/bin/env python3
# (portraits V2, 17/11) Palettes de portrait CREEES pour les versions ZERO / ZERO 2 / ALPHA d'Hyper (ids $30-$7F), a partir
# de la palette de SPRITE de la version et du bouton. Etude : <workspace>/work/portraits_couleurs/ETUDE.md (voie V2) ;
# pilote : <workspace>/work/portraits_v2/PILOTE.md ; decision ATTENTES-ET-DECISIONS « Couleur choisie sur les portraits ».
# Hyper n'a qu'UN dessin de portrait par perso de base (celui de SFA3 / Upper) et l'affiche a la couleur 2 pour toutes les
# versions. Ici, pour chaque perso de base b et chaque ecran (selection / VS / carte / dialogue : 4 palettes, table
# d'Upper T_7251A0 ; victoire : 8 palettes, T_72BDF0), une REGLE par entree de palette est apprise sur les 6 couleurs
# d'Upper (ou le portrait et le sprite de b sont tous deux connus) :
#   - entree identique sur les 6 couleurs d'Upper -> gardee (fond, traits, parties fixes) ;
#   - sinon portrait[i] = sprite[j] + d (d = decalage par canal R, G, B, mediane ; j parmi les entrees des palettes de
#     sprite 0-2 qui VARIENT sur les couleurs d'Upper, hors entree 15) choisi pour coller au mieux aux 6 couleurs ;
#     repli : valeur fixe (mediane d'Upper) si aucune entree ne fait mieux ;
#   - entrees 15 / 31 / ... (16e mot de chaque palette : jamais affiche) : celle de la couleur 2 d'Upper (= Hyper).
# Puis la regle est appliquee a la palette de sprite d'Hyper de la version et de la couleur (T_6452E0[id] + couleur x 160) :
# les palettes de sprite de SFA1 / SFA2 / SFA3 d'un meme perso ont la MEME disposition (mesure, PILOTE.md §2).
# Exceptions a la main (si la regle donne une couleur aberrante) : portraits_v2_exceptions.tsv (entrees et regles, AUCUNE
# couleur). Aucune donnee de jeu ici : tout est CALCULE a la construction depuis les modules de l'ISO (ro5 = Upper,
# ro9 = Hyper).
import os, struct

B = 0x1F0000                     # adresse d'execution = decalage fichier + B
T_SPR_U = 0x6F72B0               # Upper : palettes de sprite (mots d'offset, 6 couleurs x 160 o)
T_CARTE_U = 0x7251A0             # Upper : portrait selection / VS / carte / dialogue (mots d'offset, 6 x $80)
T_VICT_U = 0x72BDF0              # Upper : portrait de victoire (pointeurs longs, 6 x $100)
T_SPR_H = 0x6452E0               # Hyper : palettes de sprite par id $102 (pointeurs longs, couleur x 160)
T_BASE_H = 0x5C5300              # Hyper : id $102 -> perso de base ($117 en 68K ; agent_hyper_index)
T_INDEX_U = 0x60AD90             # Upper : perso -> index du fichier anim par perso (octets ; copie greffee : assets.json « perso_table »)
T_MASQUE_H = 0x5C5550            # Hyper : masque de couleur par id (3 = ZERO, 1 = versions EX, $FF = 6 couleurs)
IDS = range(0x30, 0x80)          # versions ZERO ($30-$3F), ZERO 2 ($40-$5F), ALPHA ($60-$7F)
ECRANS = {'sel': (64, 0x80), 'vic': (128, 0x100), 'intro': (128, 0x100)}   # entrees (mots) et taille d'une couleur (octets)
# (21/11) 'intro' = grand portrait de l'introduction de l'Arcade : 8 palettes par couleur, prises par le jeu dans le fichier
# « anim » du perso (Upper : table 0x628470 par index, index = table 0x60AD90[perso]) a +4 + couleur x $100 ; les regles
# s'y apprennent comme pour les autres ecrans (cree(..., intro=...) recoit ces palettes, lues par la construction).
# Interrupteurs lus par la colonne « si » des exceptions (valeur par defaut si la variable est absente) :
DEFAUTS = {'PORT_COULEUR_BANDEAU_GI': '0'}
EXCEPTIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'portraits_v2_exceptions.tsv')

def _w(b, a, n): return list(struct.unpack_from('<%dH' % n, b, a - B))
def spr_u(u, b, c): o = struct.unpack_from('<h', u, T_SPR_U - B + 2 * b)[0]; return _w(u, T_SPR_U + o + c * 160, 80)
def spr_h(h, v, c): p = struct.unpack_from('<I', h, T_SPR_H - B + 4 * v)[0]; return _w(h, p + c * 160, 80)
def port_u(u, b, c, ecran):
    if ecran == 'sel':
        o = struct.unpack_from('<h', u, T_CARTE_U - B + 2 * b)[0]; return _w(u, T_CARTE_U + o + c * 0x80, 64)
    p = struct.unpack_from('<I', u, T_VICT_U - B + 4 * b)[0]; return _w(u, p + c * 0x100, 128)

def ch(w): return ((w >> 8) & 15, (w >> 4) & 15, w & 15)
def mk(t): return (min(15, max(0, t[0])) << 8) | (min(15, max(0, t[1])) << 4) | min(15, max(0, t[2]))
CAND = [j for j in range(48) if j % 16 != 15]        # palettes de sprite 0-2 (le corps), sans l'entree 15

def apprend(S, P, n, cols):
    """S[c] sprite, P[c] portrait (Upper, couleurs cols) -> regle par entree : ('fixe', None) | ('spr', j, d) | ('med', v)"""
    R = []
    for i in range(n):
        if i % 16 == 15: R.append(('c2', None)); continue
        col = [P[c][i] & 0xFFF for c in cols]
        if len(set(col)) == 1: R.append(('fixe', None)); continue
        pv = [ch(P[c][i]) for c in cols]
        md = tuple(sorted(p[k] for p in pv)[len(cols) // 2] for k in range(3))
        best = (sum(abs(md[k] - p[k]) for p in pv for k in range(3)), None, md)
        for j in CAND:
            if len(set(S[c][j] & 0xFFF for c in cols)) == 1: continue   # entree de sprite constante : pas candidate
            sv = [ch(S[c][j]) for c in cols]
            d = tuple(sorted(p[k] - q[k] for p, q in zip(pv, sv))[len(cols) // 2] for k in range(3))
            e = sum(abs(min(15, max(0, q[k] + d[k])) - p[k]) for p, q in zip(pv, sv) for k in range(3))
            if e < best[0]: best = (e, j, d)
        R.append(('med', mk(best[2])) if best[1] is None else ('spr', best[1], best[2]))
    return R

def lit_exceptions(chemin=EXCEPTIONS):
    """base(hexa, ou idNN = un seul id $102) ecran(sel|vic|intro) entrees(i ou i-j, virgules) regle(spr:j:dR:dG:dB | spr:j |
    upper:c | fixe) raison [si] ; si (6e colonne, facultative) = VAR=valeur : ligne prise seulement quand l'interrupteur VAR
    (environnement, sinon DEFAUTS) vaut valeur"""
    E = {}
    if not os.path.exists(chemin): return E
    for l in open(chemin, encoding='utf-8'):
        l = l.rstrip('\n')
        if not l.strip() or l.startswith('#'): continue
        p = l.split('\t')
        b = ('id', int(p[0][2:], 16)) if p[0].startswith('id') else int(p[0], 16)
        ecran, ent, regle = p[1], p[2], p[3]
        assert ecran in ECRANS, l
        if len(p) > 5 and p[5].strip():
            var, _, val = p[5].strip().partition('=')
            assert var in DEFAUTS and val, l
            if os.environ.get(var, DEFAUTS[var]) != val: continue
        q = regle.split(':')
        if q[0] == 'spr':
            d = tuple(int(x) for x in q[2:5]) if len(q) > 2 else (0, 0, 0)
            r = ('spr', int(q[1]), d)
        elif q[0] == 'upper': r = ('upper', int(q[1]))
        elif q[0] == 'fixe': r = ('fixe', None)
        else: raise ValueError(l)
        for x in ent.split(','):
            a, _, z = x.partition('-')
            for i in range(int(a), int(z or a) + 1):
                assert i % 16 != 15, l
                E[(b, ecran, i)] = r
    return E

def regles(u, b, ecran, E=None, P=None):
    n = ECRANS[ecran][0]
    S = [spr_u(u, b, c) for c in range(6)]
    if P is None: P = [port_u(u, b, c, ecran) for c in range(6)]
    R = apprend(S, P, n, list(range(6)))
    for (bb, e, i), r in (E or {}).items():
        if bb == b and e == ecran: R[i] = r
    return R, P

def applique(R, P, Sv):
    """regle R, portraits d'Upper P[0..5] du perso de base, palette de sprite de la version Sv -> palette creee (0RGB)"""
    out = []
    for i, r in enumerate(R):
        if r[0] in ('fixe', 'c2'): out.append(P[2][i])
        elif r[0] == 'upper': out.append(P[r[1]][i])
        elif r[0] == 'med': out.append(r[1])
        else:
            q = ch(Sv[r[1]]); out.append(mk(tuple(q[k] + r[2][k] for k in range(3))))
    return out

def nb_couleurs(h, v):
    """couleurs utilisables de l'id v : taille du bloc de sprite (160 o par couleur), bornee par le masque (0x31FB70)"""
    p = struct.unpack_from('<I', h, T_SPR_H - B + 4 * v)[0]
    s = sorted(set(struct.unpack_from('<I', h, T_SPR_H - B + 4 * k)[0] for k in range(0x80)))
    i = s.index(p); n = (s[i + 1] - p) // 160 if i + 1 < len(s) else 6
    m = h[T_MASQUE_H - B + v]
    return min(n, m + 1) if m < 6 else min(n, 6)

def cree(u, h, ecrans=('sel', 'vic'), E=None, intro=None):
    """-> {ecran: {id: [palette couleur 0, 1, ...]}} (listes de mots 0RGB) pour les ids $30-$7F ; intro = {perso de base :
    [palettes du grand portrait de l'intro d'Upper, couleurs 0-5]} (exige si 'intro' est dans ecrans)"""
    if E is None: E = lit_exceptions()
    cache, res = {}, {e: {} for e in ecrans}
    for v in IDS:
        b = h[T_BASE_H - B + v]; nc = nb_couleurs(h, v)
        for e in ecrans:
            if (b, e) not in cache: cache[(b, e)] = regles(u, b, e, E, intro[b] if e == 'intro' else None)
            R, P = cache[(b, e)]
            Ri = [(i, r) for (k, ee, i), r in E.items() if k == ('id', v) and ee == e]
            if Ri:                                        # exceptions propres a cet id (disposition de sprite differente)
                R = list(R)
                for i, r in Ri: R[i] = r
            res[e][v] = [applique(R, P, spr_h(h, v, c)) for c in range(nc)]
    return res

def lit_modules(dossiers):
    """dossiers : un dossier ou une liste (le 1er qui a le fichier l'emporte) ; ro5 = Upper, ro9 = Hyper. La construction
    depuis l'ISO n'a que ro9 (corrige pour le son) dans les modules du son : ro5 est pris dans les modules extraits."""
    if isinstance(dossiers, str): dossiers = [dossiers]
    def lit(n):
        for d in dossiers:
            f = os.path.join(d, n)
            if d and os.path.isfile(f): return open(f, 'rb').read()
        raise FileNotFoundError('%s absent de %s' % (n, dossiers))
    return lit('ro5_usa_prog68k.bin'), lit('ro9_usa_prog68k.bin')
