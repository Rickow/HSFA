#!/usr/bin/env python3
"""traduit_sent.py RUN CACHE_REF BUILD_CAND BUILD_REF [--admis] [--attendus F] -- sentinels of the 85 endings (bench) of a
candidate whose code MOVED, compared to a reference after translating the code addresses through the two maps; writes the
measured expected lines. Proof 4 of docs/methodes/ajouter-un-decor-importe.md."""
# Detail (from work/prepub_decors/outils/traduit_sent.py, 24/11/2026 ; French):
# (prepub_decors, 24/11) Sentinelles des fins (banc unique, sent.txt / sent.txt.totaux) d'un candidat dont le code est DÉCALÉ
# contre une référence : chaque valeur hexa de 6 ou 8 chiffres du candidat (champs séparés par espaces ou points) qui est le DÉBUT d'une instruction de sa carte
# (b9/carte_image.txt) est traduite vers l'adresse de la MÊME instruction dans la référence (alignement des deux cartes par
# difflib sur les textes normalisés : adresses et noms de tables effacés ; mis en cache dans RUN/correspondance_cartes.json),
# puis comparée à celle de la référence.
# Comparaison champ par champ : valeur du candidat = celle de la référence, ou sa traduction = celle de la référence (une donnée
# qui ressemble à une adresse reste comparée telle quelle) ; .totaux : lignes appariées sans ordre. Verdict par fin : IDENTIQUE APRÈS TRADUCTION (n valeurs traduites) ou ÉCART (1re ligne). Option --attendus F : écrit les
# lignes d'attendus du banc (valeurs mesurées : images des sentinelles qui diffèrent AVANT traduction) pour les seules fins
# identiques après traduction.
# --admis : 1re passe sur les sent.txt ; une routine dont les valeurs restées différentes ont TOUTES le même écart (valeur liée à
# la place du code, ex. D1 de 017fe6 +$E) est admise à cet écart à la 2e passe (affiché).
# Usage : traduit_sent.py RUN CACHE_REF CONSTR_CAND CONSTR_REF [--admis] [--attendus F]
import sys, os, re, json, bisect, collections, difflib

def carte(c):
    """instruction starts of a build's map, text normalised (addresses and table names blanked)"""
    L, vu = [], set()
    for l in open(os.path.join(c, 'b9', 'carte_image.txt'), encoding='utf-8', errors='replace'):
        p = l.rstrip('\n').split(None, 2)
        if len(p) < 3: continue
        try: i = int(p[0], 16)
        except ValueError: continue
        if i in vu: continue
        vu.add(i)
        t = re.sub(r'\[.*', '', p[2]); t = re.sub(r'[0-9a-f]{5,}', '#', t); t = re.sub(r'T_[0-9a-f]+', 'T', t)
        L.append((i, t.strip()))
    L.sort()
    return L

def correspondance(cc, cr, cache=None):
    """candidate image address -> reference image address of the SAME instruction : alignment of the two maps
    (difflib, normalised texts ; ~1 min ; result cached in a .json next to the run when cache is given)"""
    if cache and os.path.isfile(cache):
        return {int(k): v for k, v in json.load(open(cache, encoding='utf-8')).items()}
    A, B = carte(cc), carte(cr)
    sm = difflib.SequenceMatcher(None, [t for _, t in A], [t for _, t in B], autojunk=False)
    M = {}
    for b in sm.get_matching_blocks():
        for k in range(b.size): M[A[b.a + k][0]] = B[b.b + k][0]
    if cache: json.dump(M, open(cache, 'w', encoding='utf-8'))
    print('correspondance : %d / %d instructions du candidat alignées' % (len(M), len(A)))
    return M

def lit(f):
    return open(f, encoding='utf-8', errors='replace').read().splitlines() if os.path.isfile(f) else None

_DEB = {}
def tr(x, A, KB):
    """value x (6 or 8 hex digits) -> translated value (same width) or None ; an address inside an instruction line (return
    address after a composite line) : start of that line translated + same offset (< 64 bytes)"""
    if len(x) in (6, 8) and all(ch in '0123456789abcdef' for ch in x):
        v = int(x, 16)
        if v in A and A[v] in KB:
            return '%0*x' % (len(x), KB[A[v]])
        d = _DEB.get(id(A))
        if d is None: d = _DEB[id(A)] = sorted(A)
        k = bisect.bisect_right(d, v) - 1
        if k >= 0 and 0 < v - d[k] < 64 and A[d[k]] in KB:
            return '%0*x' % (len(x), KB[A[d[k]]] + v - d[k])
    return None

RESTES = collections.Counter()      # (champ, routine, cand, réf) of the tokens left different after translation
ADMIS = {}                          # routine (reference address) -> the ONE constant offset admitted (2nd pass)

def equiv(lc, lr, A, KB, note=False, ir=2):
    """lines equal token by token (tokens split on spaces and dots) : candidate token = reference token, or its translation
    = reference token ; -> (bool, number of translated tokens) ; note=True : the tokens left different go to RESTES"""
    tc, trf = lc.replace('.', ' .').split(' '), lr.replace('.', ' .').split(' ')
    if len(tc) != len(trf): return False, 0
    n = 0; ok = True
    for j, (x, y) in enumerate(zip(tc, trf)):
        if x == y: continue
        p = '.' if x.startswith('.') and y.startswith('.') else ''
        t = tr(x[len(p):], A, KB)
        if t is None or p + t != y:
            r = trf[ir] if len(trf) > ir else ''
            try: dlt = int(x[len(p):], 16) - int(y[len(p):], 16)
            except ValueError: dlt = None
            if r in ADMIS and dlt == ADMIS[r]: n += 1; continue
            ok = False
            if note: RESTES[(tc[j - 1] if j and not tc[j - 1].startswith('.') else 'champ%d' % j, r, x, y)] += 1
            else: return False, 0
        else: n += 1
    return ok, n

def compare(a, b, A, KB, trie):
    """-> (equal, translated tokens, first bad line or None) ; sent.txt : line by line, the tokens left different are
    noted (RESTES) ; .totaux : lines paired without order"""
    if len(a) != len(b): return False, 0, 'longueurs %d / %d' % (len(a), len(b))
    n = 0; mal = None
    if not trie:
        for x, y in zip(a, b):
            e, k = equiv(x, y, A, KB, note=True)
            if not e and mal is None: mal = 'cand %s | réf %s' % (x[:100], y[:100])
            n += k
        return mal is None, n, mal
    libres = list(b)
    for x in a:
        for j, y in enumerate(libres):
            e, k = equiv(x, y, A, KB, ir=1)
            if e: n += k; del libres[j]; break
        else: return False, n, 'cand %s sans homologue' % x[:100]
    return True, n, None

def images(la, lb):
    def img(l):
        t = l.split()
        return (t[1] if len(t) > 1 and t[0].isalpha() else t[0]) if t else ''
    return sorted({img(l) for l in set(la) ^ set(lb)} - {''}, key=lambda x: (len(x), x))

if __name__ == '__main__':
    run, cache, cc, cr = sys.argv[1:5]
    att = sys.argv[sys.argv.index('--attendus') + 1] if '--attendus' in sys.argv else None
    M = correspondance(cc, cr, os.path.join(run, 'correspondance_cartes.json'))
    A = {k: k for k in M}; KB = M
    if '--admis' in sys.argv:          # 1st pass (sent.txt only) : offsets left per routine ; a routine with ONE offset is admitted
        for k in sorted(os.listdir(os.path.join(run, 'cand', 'fins'))):
            a, b = lit(os.path.join(run, 'cand', 'fins', k, 'sent.txt')), lit(os.path.join(cache, 'fins', k, 'sent.txt'))
            if a and b and len(a) == len(b): compare(a, b, A, KB, False)
        dl = collections.defaultdict(set)
        for (c, r, x, y), nb in RESTES.items():
            try: dl[r].add(int(x.lstrip('.'), 16) - int(y.lstrip('.'), 16))
            except ValueError: dl[r].add(None)
        ADMIS.update({r: list(v)[0] for r, v in dl.items() if len(v) == 1 and None not in v})
        print('1re passe : écarts restants par routine : %s ; admis (un seul écart constant) : %s' % (
            {r: sorted('%+X' % d if d is not None else '?' for d in v) for r, v in dl.items()}, {r: '%+X' % d for r, d in ADMIS.items()}))
        RESTES.clear()
    ok, ko, L = 0, 0, []
    for k in sorted(os.listdir(os.path.join(run, 'cand', 'fins'))):
        if not os.path.isfile(os.path.join(run, 'cand', 'fins', k, 'fini.txt')): print(k, 'EN COURS'); continue
        for f in ('sent.txt', 'sent.txt.totaux'):
            a, b = lit(os.path.join(run, 'cand', 'fins', k, f)), lit(os.path.join(cache, 'fins', k, f))
            if a is None or b is None: print(k, f, 'ABSENT'); ko += 1; continue
            if a == b: continue
            eg, n, mal = compare(a, b, A, KB, f.endswith('.totaux'))
            if eg:
                ok += 1; L.append((k, f, images(a, b) if not f.endswith('.totaux') else (images(sorted(a), sorted(b)) or ['ordre']), n))
                print('%s %s : IDENTIQUE APRÈS TRADUCTION (%d valeurs traduites)' % (k, f, n))
            else:
                ko += 1
                print('%s %s : ÉCART : %s' % (k, f, mal))
    print('BILAN : %d fichiers identiques après traduction, %d écarts' % (ok, ko))
    if RESTES:
        print('Valeurs restées différentes après traduction (sent.txt ; champ, routine, cand, réf : nombre de lignes) :')
        for (c, r, x, y), n in RESTES.most_common(40): print('  %s routine %s : %s / %s : %d' % (c, r, x, y, n))
    if att:
        with open(att, 'a', encoding='utf-8') as fo:
            for k, f, im, n in L:
                fo.write('fins\t%s\t%s\t%s\n' % (k, f, ' '.join(im)))
    sys.exit(1 if ko else 0)
