#!/usr/bin/env python3
"""compare_zips.py A B -- compares HSFA zips member by member and names the likely CAUSE of each difference.
A and B: two zips, two folders of zips, or two build outputs (hsfa_build.py --sortie: zips at the root since v0.1.11,
in archives/ before). For each zip of the same name: md5, then every member that differs (content, or date only),
appears or disappears, with its cause (program, graphics ROM rebuilt from the ISO, PS2 sounds, replay table, music
streams, provenance...). `hsfa_info.txt` (provenance: sources, dates, paths) is ADMITTED by default: the verdict is
then « IDENTICAL except hsfa_info.txt », and its lines are compared by source md5 / size (paths and dates set aside).
  compare_zips.py A B [--strict] [--texte N]     --strict: hsfa_info.txt counts like any member ; --texte: lines shown
Exit code: 0 = identical (except hsfa_info.txt unless --strict), 1 = differences, 2 = zip missing on one side.
(outillage 2, 17/11/2026: merged from work/v0112_soir/outils/compare_zip.py and the former compare_zips.py of v159.)
"""
import argparse
import hashlib
import os
import re
import sys
import zipfile

# (pattern of the member name, cause) : first match wins ; causes seen on 16-17/11 (v0112_soir, release_v0112)
CAUSES = [
    (r'^hsfa_info\.txt$', 'provenance (sources, dates, paths of the build) -- admitted'),
    (r'^sz3ud\.0[34]c$|^sz3\.(0[5-9]c|10b)$', 'program ROM (translator, graft recipe, MAX state)'),
    (r'^sz3\.1[3-9]m$|^sz3\.20m$|^hsfa_gfx(_max)?\.bin$|^hsfa_tab\.bin$',
     'graphics: ROM rebuilt from the ISO (no --arcade) or bank tables / window planes / shadows'),
    (r'^(hx3|sz3)\.0[12]$|^(hx3|sz3)\.1[1-4]m$', 'sound ROM (PS2 sounds: HSFA_SONS_PS2 ; hybrid / MAX sound ROM)'),
    (r'^hsfa_rejeu(_table\.txt|\.bin)$', 'SFA1 / SFA2 replay (table given by --rejeu-table or rebuilt from the ISO)'),
    (r'^hsfa_flux(_table\.txt|\.bin)$', 'music streams (Ogg / ADX format, quality, ISO)'),
    (r'^hsfa_musique', 'scores (HSFA_PARTITIONS)'),
    (r'^ext_|^hsfa_ext\.bin$|^hsfa_trous\.bin$|^hsfa_plans', 'external blocks / data of the construction (graft data, relocations)'),
    (r'^phoenix\.key$|^dl-\d+\.bin$', 'key / CPS2 boot data'),
]


def cause(nom):
    return next((c for m, c in CAUSES if re.search(m, nom)), 'other')


def zips_de(chemin):
    """{name: path} of the zips designated by chemin (zip, folder of zips, build output)"""
    if os.path.isfile(chemin):
        return {os.path.basename(chemin): chemin}
    if not os.path.isdir(chemin):
        sys.exit('compare_zips: %s not found' % chemin)
    d = chemin
    if not any(f.endswith('.zip') for f in os.listdir(d)) and os.path.isdir(os.path.join(d, 'archives')):
        d = os.path.join(d, 'archives')         # outputs before v0.1.11
    return {f: os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith('.zip')}


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()


def sources_info(texte):
    """hsfa_info.txt -> sorted (md5, size) of its sources (paths, names and dates set aside)"""
    s = []
    for l in texte.splitlines()[2:]:
        c = l.split('  ')
        if len(c) >= 2 and l.strip():
            fin = c[-1].split()
            s.append((c[0], fin[-1] if fin else ''))
    return sorted(s)


def compare(na, pa, pb, strict, n_texte):
    """prints the comparison of one pair of zips ; returns (members that differ, hsfa_info.txt admitted)"""
    ma, mb = md5(pa), md5(pb)
    print('%-22s A %s  B %s  %s' % (na, ma[:8], mb[:8], 'IDENTICAL' if ma == mb else 'DIFFERS'))
    if ma == mb:
        return 0, 0
    za, zb = zipfile.ZipFile(pa), zipfile.ZipFile(pb)
    ia = {i.filename: i for i in za.infolist()}
    ib = {i.filename: i for i in zb.infolist()}
    diff = admis = egaux = 0
    for m in sorted(set(ia) | set(ib)):
        a, b = ia.get(m), ib.get(m)
        if a is None or b is None:
            diff += 1
            print('   %-26s %s  [%s]' % (m, 'ONLY IN B' if a is None else 'ONLY IN A', cause(m)))
            continue
        if (a.CRC, a.file_size) == (b.CRC, b.file_size):
            if a.date_time != b.date_time:
                diff += 1
                print('   %-26s same content, date %s -> %s  [member date: SOURCE_DATE_EPOCH / --date-source]'
                      % (m, '%04d-%02d-%02d' % a.date_time[:3], '%04d-%02d-%02d' % b.date_time[:3]))
            else:
                egaux += 1
            continue
        if m == 'hsfa_info.txt' and not strict:
            admis += 1
            sa = sources_info(za.read(m).decode('utf-8', 'replace'))
            sb = sources_info(zb.read(m).decode('utf-8', 'replace'))
            print('   %-26s differs, ADMITTED: %s' % (m, 'same %d sources (md5, size): only paths / names / dates differ' % len(sa)
                                                       if sa == sb else 'sources differ: %d line(s) only in A, %d only in B'
                                                       % (len(set(sa) - set(sb)), len(set(sb) - set(sa)))))
        else:
            diff += 1
            print('   %-26s CRC %08X -> %08X  size %d -> %d  [%s]' % (m, a.CRC, b.CRC, a.file_size, b.file_size, cause(m)))
        if m.endswith('.txt') and n_texte:
            la = za.read(m).decode('utf-8', 'replace').splitlines()
            lb = zb.read(m).decode('utf-8', 'replace').splitlines()
            k = 0
            for u, v in zip(la, lb):
                if u != v and k < n_texte:
                    print('       - %s\n       + %s' % (u[:150], v[:150]))
                    k += 1
            if len(la) != len(lb):
                print('       (%d lines -> %d lines)' % (len(la), len(lb)))
    print('   members: %d / %d identical%s%s' % (egaux, len(set(ia) | set(ib)), ', hsfa_info.txt admitted' if admis else '',
                                                   ', %d different' % diff if diff else ''))
    if 'sz3ud.03c' in ia and 'sz3ud.03c' in ib:
        print('   sz3ud.03c CRC %08X / %08X' % (ia['sz3ud.03c'].CRC, ib['sz3ud.03c'].CRC))
    return diff, admis


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('A')
    ap.add_argument('B')
    ap.add_argument('--strict', action='store_true', help='hsfa_info.txt counts like any member')
    ap.add_argument('--texte', type=int, default=4, help='differing lines shown per .txt member (default 4)')
    a = ap.parse_args()
    if os.path.isfile(a.A) and os.path.isfile(a.B):     # two zips: compared whatever their names
        A, B = {os.path.basename(a.A): a.A}, {os.path.basename(a.A): a.B}
    else:
        A, B = zips_de(a.A), zips_de(a.B)
    tot_diff = tot_admis = manquants = 0
    for n in sorted(set(A) | set(B)):
        if n not in A or n not in B:
            print('%-22s only in %s' % (n, 'B' if n not in A else 'A'))
            manquants += 1
            continue
        d, ad = compare(n, A[n], B[n], a.strict, a.texte)
        tot_diff += d
        tot_admis += ad
    if not A and not B:
        print('VERDICT: no zip')
        return 2
    print('VERDICT: %s%s' % ('IDENTICAL' if not tot_diff and not tot_admis else
                             'IDENTICAL except hsfa_info.txt (provenance)' if not tot_diff else
                             '%d member(s) differ (causes in brackets)' % tot_diff,
                             ' ; %d zip(s) only on one side' % manquants if manquants else ''))
    return 2 if manquants else (1 if tot_diff else 0)


if __name__ == '__main__':
    sys.exit(main())
