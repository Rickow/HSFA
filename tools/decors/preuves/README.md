# Proofs of an imported stage / Preuves d'un décor importé

Tools of the mandatory proofs of [ajouter-un-decor-importe](../../../docs/methodes/ajouter-un-decor-importe.md) §4
(FR : [ajouter-un-decor-importe.fr](../../../docs/methodes/ajouter-un-decor-importe.fr.md)). A build is a graft build
folder (`…/outils/greffe/constructions/ro9a41_fige` or a frozen copy with `greffe.json` and `b9/carte_image.txt`).

| file | proof |
|---|---|
| `cycles_talons.py CAND REF` | 2 — 68000 cycles of every path of `vs_decor` / `d4_vs`: native paths word for word or with equal cycles (exit 1 otherwise) |
| `13_formes.py A B [--max N]` | 3 — instruction forms (length, mnemonic) keyed by origin: only the intended forms change |
| `traduit_sent.py RUN CACHE_REF CAND REF [--admis] [--attendus F]` | 4 — sentinels of the 85 endings of the single bench (`RUN` = `runs/<name>`, `CACHE_REF` = the reference's cache folder) compared after translating code addresses; writes the measured expected lines |
| `cycles_plans_scene.py CAND REF` | §5 — 68000 cycles of the stubs `plans_s6` / `plans_s8` (Upper's CONTINUE / GAME OVER) per `$FE10` path (`DECORS_CONT_MARQUE`: Hyper stage word for word, Upper stage +8) |

The "stage played per match" line of the bench is `../../bancs/banc_ref_lua/decor_journal.lua` (observation only, out of
the bench context); the probe `../../bancs/banc_ref_lua/sonde_b1.lua` (`--sonde`) logs the draw stub and the plane bases and,
with `B1_NUL=1`, plays a challenge without a winner (Upper's CONTINUE / GAME OVER on an imported stage). The static lot check `verifie_lot_upper.py` (proof of chapter 1) is delivered with the converter.
