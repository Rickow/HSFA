"""oracle_horloge.py — (banc_v0113, 28/11) enveloppe de oracle_ps2/outils/oracle.py : sa partie MAME (mame_oracle.sh, qui
lance MAME sous env -i) est jouée à l'horloge du 68000 du jeu (HSFA_CLOCK du fork, patch du cœur 0038), passée en VAR=val.
Usage (par banc_ref.py, partie oracle_ps2, côté dont l'horloge n'est pas 100 %) : oracle_horloge.py HSFA_CLOCK ORACLE.py ARGS…"""
import os
import runpy
import subprocess
import sys

clock, oracle = sys.argv[1], os.path.abspath(sys.argv[2])
_run = subprocess.run


def run(cmd, *a, **k):
    if isinstance(cmd, (list, tuple)) and len(cmd) > 1 and str(cmd[1]).endswith('mame_oracle.sh'):
        cmd = list(cmd) + ['HSFA_CLOCK=' + clock]
        print('oracle_horloge : partie MAME avec HSFA_CLOCK=%s' % clock, flush=True)
    return _run(cmd, *a, **k)


subprocess.run = run
sys.argv = [oracle] + sys.argv[3:]
runpy.run_path(oracle, run_name='__main__')
