#!/bin/bash
# banc_ref.sh — BANC UNIQUE de non-régression (banc_unique, 16/11) : CONSTRUCTION --contre REFERENCE [options] ;
# détail : banc_ref.py (docstring) ou banc_ref.sh --help. Résultat : runs/<nom>/RESUME.md. DISPLAY de l'atelier en dur
# (BANC_REF_DISPLAY, défaut :97 = Xvfb de banc_unique ; jamais :0).
# Arrêt (banc_unique2, 21/11) : kill $(cat <atelier>/runs/<nom>/banc.pid) = PID du PYTHON (exec ci-dessous : c'est aussi
# le PID de ce script, sauf s'il est lancé dans une enveloppe « bash -c » ou un sous-shell : lire banc.pid) ; le script
# arrête ses lance_emu et ses émulateurs. Ne pas commencer par lance_emu --arrete AGENT (le script lancerait la suite).
exec nice -n 19 python3 -B "$(dirname "$(readlink -f "$0")")/banc_ref.py" "$@"
