# Adding an imported stage (SFA1 / SFA2) to the Hyper + Arcade graft

**Français : [ajouter-un-decor-importe.fr.md](ajouter-un-decor-importe.fr.md)**

Operational guide, drawn from the E2 / E3 work and the v0.1.13 pre-release (21-24/11/2026).
First imported stage in service: `$64`, M. Bison of SFA2.
Detailed references:
- `<workspace>/work/decors_e2/ETAT.md`;
- `<workspace>/work/decors_e2/RELECTURE_E3.md`;
- `<workspace>/work/prepub_decors/ETAT.md`.

## 1. The chain

1. **ISO -> inputs.**
   - Extractors: `tools/decors/sfa1-iso/extrait_sfa1.py`, `tools/decors/sfa2-iso/extrait_sfa2.py` (`--iso`).
   - They are run by the `decors` step of `hsfa_build.py` (P1 delivery, workshop `<workspace>/work/prepub_constructeur`).
2. **Inputs -> lots: converter v4.**
   - File: `tools/decors/integration/convertit_decors.py`, v4 (P1 delivery).
   - Animation step format: [flags, duration], aligned on 4.
   - The long of frames 0 / 2 is realigned on 4 (address alignment).
   - Record byte +6 = Upper layer (0 below 8, else 2).
   - With the v3 lots, the objects die at their first frame.
3. **Static check of a lot.**
   - `verifie_lot_upper.py` (workshop copy `<workspace>/work/decors_e2/convertisseur_v4/` ; converter v4) reads the lot as Upper's engine does.
   - Requirement: 0 defect for SFA1 and for SFA2.
4. **Objects with their own handler** (classes with no generic Upper equivalent).
   - `tools/decors/sfa2-iso/releve_classes.py` (workshop tool, MAME chrono run of the arcade) produces
     `tools/decors/integration/classes_mesurees.tsv`.
   - The converter READS that table; it never runs the tool.
   - This is a granted exception: the table is delivered with its provenance.
5. **Recipe**: `vars_ro9a50_decors64.txt`. Switches, each 0 by default:
   - `DECORS_LOTS`, `DECORS_FAM` (tables read by `$100` unified to 93 entries in T3), `DECORS_BASES=ordre`, `DECORS_68K`,
     `DECORS_LOTS_F351=0`;
   - `DECORS_OBJ` then `DECORS_OBJETS` (objects: the lot's OBJU, unified ANIO, slot 5);
   - `DECORS_LISTE=<activated stages>`, `DECORS_D4` (the D4 rule reaches the activated stages);
   - `PLANS_DECOR_U=6400,4440,44a0` (aliases, see §3);
   - `DECORS_RAYONS` (background of the super finish);
   - `DECORS_RESULT=0`, since `RESULT_COUCHES=1` is in the base;
   - `DECORS_VICT_MARQUE` (victory screen, see §3), `DECORS_CONT_MARQUE` (Upper's CONTINUE / GAME OVER, see §5).
   - The assertions of `greffe3.py` enforce the dependencies.
6. **Core and zip**:
   - slot 5: patch 0036, key `commun_hsfa=4000`, table `f4000`; [emplacement-5](emplacement-5.md);
   - `bases_import`: patch 0037, written into the zip from `greffe.json` `decors_fam.bases_import`;
   - base mark `$8000`: patch 0017, `marque_upper=8000`.
   - A core without these patches shows the stage without its objects, with 1-3 scrambled frames at each transition
     (`<workspace>/work/prepub_decors/planches/p2_*.png`).

## 2. One more stage

- **Inputs**: the stage is in the lots (the 18 SFA2 and 13 SFA1 stages are converted): activating it means adding it to
  `DECORS_LISTE` (values only), and NOTHING else.
- **NEVER touch `decors/d4/regle_d4_l1.tsv`.** The rule already carries every SFA1 / SFA2 stage (`$50-$72`, `$A0-$B8`) for
  every version id. It is shared by the recipes in service, ro9a50 and MAX (`D4_REGLE`): changing it changes their D4 table
  and breaks the witnesses at 0.
- **One activated stage only, today.** With a 2nd one, the build stops on these assertions:
  - `vs_decor`: there is only ONE dead slot for the activated-stage test;
  - `d4_vs`: the cycle balance holds for one test only.
  - A **per-stage table** is then needed: an indexed read giving flag and family, with equal cycles on the native
    paths, to be proved with `tools/decors/preuves/cycles_talons.py`.
- **Codes and room**:
  - object codes in slot 5 (`f4000`: SFA2 `$8000-$9F6F`, SFA1 `$A000-$A32F`);
  - book them in `re/allocations.tsv`;
  - ANIO: 21 KB of imports out of 32 KB before the head: one more family does not fit (one head per family, or
    imports on both sides);
  - object palettes: ranks `$0F-$14` (PLOB[0..5]); an object beyond them is refused.
- **Handler objects**: chrono run of the stage, then `releve_classes.py`. Unresolved objects are listed and dropped.
- **Camera-anchored objects** (e.g. the B03 lens flares of `$64`, byte 9 <= 4: X + `$144(A6)`): NOT resolved.
  Either write their handler in 68K, or establish a law from a moving-camera run.

## 3. Known pitfalls (symptom -> proof)

- **A cycle at match entry shifts an ending.**
  - One `BRA.B` (+10 cycles) on the Upper-stage path desynchronised ending `08_Z2` from frame 17 512.
  - Proofs: bisection and RAM fingerprints (`<workspace>/work/decors_e2/ETAT.md` 23/11 17:30).
- **Fallback tests: equal cycles.**
  - `CMPI` + `BEQ` = +24 cycles per fallback match entry (review P4).
  - vs_decor: the fallback's dead slot takes that test. d4_vs: `CMPI.W #v,D0`, `BNE` taken and a tail copy.
  - Proof: `tools/decors/preuves/cycles_talons.py CAND REF`.
- **Plane bases outside the fight.**
  - VERSUS RESULT: fixed by `RESULT_COUCHES`.
  - Victory after a match on an imported stage: plans_vict set s1 = `$400` and the stage's own scroll1 showed stray tiles.
  - `DECORS_VICT_MARQUE` sets s1 = family | `$8000` (mark 0017); `DECORS_CONT_MARQUE` does the same for Upper's CONTINUE /
    GAME OVER (§5).
  - The MAME bench does not know the mark: check on FBNeo (`<workspace>/work/prepub_decors/planches/fb_victoire_64_avant_apres.png`).
- **False positives of rule 0037 outside the fight.**
  - Bit 7 of `$FE10` stays set after the match.
  - Any base equal to a `PLANS_DECOR_U` alias is then substituted.
  - The aliases `$6400/$4440/$44A0` are written by the "fight" groups only; do not reuse them elsewhere.
- **Scroll3 codes on 14 bits**: SFA2 cannot reach Upper's tiles from its s3 base. `DECORS_RAYONS` copies the ray tiles (`rayons_sfa2.bin`).
- **ANIO format**:
  - steps [flags, duration]; frame longs realigned on 4; layer at byte +6;
  - Upper's runs closed by `suites_pas` (end `$50ADFC` = first cited frame: `<workspace>/work/prepub_decors/preuves/fin_anio_p4a.txt`);
  - absolute jumps continue in the original (unchanged).
- **In the Arcade, an imported stage is reached through a CHALLENGER only.**
  - The draw takes the base character's stage; `T_D4A` is read by no stub (guard `garde_t_d4a`, §5); the final boss
    (rank `$14C`) is never drawn.
  - Rematch after a CONTINUE against a CPU drawn in ZERO 2 / ALPHA: measured on 28/11 (Bison ALPHA `$6A`, ending `17_Z3`;
    Cammy ALPHA `$7E`, ending `0f_A`; J1 loses then continues). The rematch goes through site 1 of the draw (copy of
    `0x24EA30`) AFTER Upper rewrites `$103` (base id `$0A` / `$16`): the version is drawn again and the stage is Upper's
    (`$2A` / `$2C`). Never `$64`. Runs `pd2_b1a_17Z3`, `pd2_b1a_0fA` (`<workspace>/work/prepub_decors2/ETAT.md`).
  - The 85 endings never reach the imported stage: do not rely on them for this.
- **Bench**:
  - `--decor XX` imposes flag 1 (Upper stage), not `$80`;
  - two `--sonde` in one part recurse (shared `SONDE_SUITE`);
  - an `emu.add_machine_stop_notifier` subscription must be kept in a global.

## 4. Mandatory proofs before delivering

1. Witnesses at 0:
   - recipe in service = its frozen copy (`md5sum -c`, PROVENANCE / env.sh only);
   - MAX = pM (`compare_arbres`).
Tools: `tools/decors/preuves/` (`cycles_talons.py`, `13_formes.py`, `traduit_sent.py`, `cycles_plans_scene.py`) and
`tools/bancs/banc_ref_lua/{decor_journal,sonde_b1}.lua` ("stage played per match" line of the single bench, installed on 28/11).

2. `tools/decors/preuves/cycles_talons.py` on vs_decor / d4_vs: native paths word for word or with equal cycles.
3. `tools/decors/preuves/13_formes.py`: only the intended forms change.
4. Full bench WITH the 85 endings and the twin (single bench, "stage played per match" line).
   - Qualified expectations: bd.txt `$1C` constant offset; sentinels: `tools/decors/preuves/traduit_sent.py --admis --attendus`.
   - Sentinels of the `$64` stage against the published version (ro9a50b): 70 endings out of 85 are identical after the
     addresses are translated.
   - The other 15 (01_Z, 03_A, 03_Z, 05_Z3, 06_A, 07_Z2, 08_A, 08_Z, 08_Z2, 0c_A, 0c_Z, 0c_Z2, 0d_Z2, 0e_Z2, 19_Z3) have 1 or 2
     lines more or less: 1 or 2 more or fewer events at the entry of the final fight (caller `$000C3E`). Snapshots and
     durations are identical. It is an EXECUTION difference against the published version, not a translated address: their
     30 expected lines are measured apart (not by `--attendus`).
   - Coverage: in the Arcade, the fallback of vs_decor is almost absent from the bench (1 entry, SFA1 fallback). Add the
     part `--parties j2 --defi-perso 01.Z2` (Ken ZERO 2: requests `$52`, SFA2 fallback).
5. The stage played through the natural D4 rule:
   - VERSUS (`--liste-vs`, J2 Bison / Cammy ZERO 2 / ALPHA);
   - challenge won and lost (`--defi-perso 0a.Z2 [--defi-perd continue|gameover]`);
   - challenge without a winner (`--defi-perso 0a.Z2 --sonde tools/bancs/banc_ref_lua/sonde_b1.lua --sonde-env B1_NUL=1,NF=20600`:
     equal lives, rounds drawn on time, then Upper's CONTINUE / GAME OVER on the imported stage).
6. FBNeo, up-to-date core (what the bench does not see: mark 0017, slot 5): `<workspace>/work/prepub_decors/outils/{fb_vict,fb_defi,fb}.sh`.
7. PS2 oracle on the screens touched. Tiles per frame (max 858 on `$64`, margin 165).

## 5. Screens after a match on an imported stage: one case fixed, one bordered case (guarded at build time)

1. **Upper's CONTINUE / GAME OVER after a match on an imported stage: FIXED (`DECORS_CONT_MARQUE`, 28/11).**
   - Measured cause (base probe, run `pp_b_cont64`, `$64` imposed): plans_s6 / plans_s8 (`stub_plans_scene`, `plans_scene_u`)
     set s1 = `$400` and the s2 / s3 aliases (`$4440/$44A0`, substituted by 0037); that s1 `$400` is shared with the Upper
     stages. The SFA2 stage's scroll1 shows stray tiles (`<workspace>/work/prepub_decors/planches/borde1_continue_gameover_64.png`).
   - Routine: stubs plans_s6 / plans_s8 (image `$0BF16A` in ro9a51_candidat_fige).
   - Never through the CPU: it is never on an imported stage, rematch after a CONTINUE included (§3, measured on 28/11).
   - REACHABLE by two humans (measured on 28/11, runs `pd2_b1b_nul2` / `pd2_b1b_nul3`): a challenge by a Bison / Cammy
     ZERO 2 / ALPHA challenger (stage `$64`) that ends without a winner (measured: 4 rounds drawn on time; a double K.O. was
     not played). Upper's scene 6 (J1's CONTINUE) shows on `$64` with the defect above
     (`<workspace>/work/prepub_decors2/planches/b1b_nul_scene6_64.png`), then the select screen (J1 goes on, J2's
     "CONTINUE?"); without Start, countdown then GAME OVER (scene 8, same stub). No hang.
   - Fix (user decision of 28/11): `DECORS_CONT_MARQUE=1`, the same way as `DECORS_VICT_MARQUE`. `_bases_flag(..., fam)` adds
     to plans_s6 / plans_s8 a `BMI` on bit 7 of `$FE10` to an out-of-line block (after the `RTS`): s1 = the family's s1 base |
     `$8000` (mark 0017: the family's tiles and Upper's common bank for the CONTINUE objects), s2 / s3 = the family's bases.
   - Agreed cost: +8 cycles per frame of scenes 6 / 8 on an Upper stage (`BMI` not taken), out of fights and match entries;
     Hyper stage: word for word. Proof: `tools/decors/preuves/cycles_plans_scene.py`
     (`<workspace>/work/prepub_decors2/preuves/cycles_plans_scene_p52.txt`); `13_formes`: only plans_s6 / plans_s8 change.
   - Measurements (bench and FBNeo, release core): `<workspace>/work/prepub_decors2/ETAT.md`.
2. **Ending after a final fight on an imported stage.**
   - Cause: the ending (scene A, plans_sA = `stub_plans_scene` without flag) sets `PLANS_UPPER` (`$400/$440/$4A0`) while
     the plane memory keeps the fight's SFA2 stage, hence stray tiles behind the post-fight dialogue.
   - Then scene 8 (plans_s8) sets the s2 / s3 aliases; with `$FE10` = `$80` still set, rule 0037 substitutes them.
   - Measured: `<workspace>/work/prepub_decors/ETAT.md` 24/11, base probe, run `pp_f_final64_p4b`. `DECORS_VICT_MARQUE` changes nothing
     there (83 / 83 identical snapshots). Sheet: `<workspace>/work/prepub_decors/planches/p3_final64_fin.png`.
   - Routines: scene A, stub plans_sA (image `$0BF250`); scene 8, plans_s8 (`$0BF1E8`).
   - Fix: a flag test in plans_sA, i.e. `TST.B $FE10(A5)` + `BMI` not taken ≈ 20 cycles per frame of EVERY native ending
     (needs approval), or clearing `$FE10` / the planes at the entry of the ending on that path only.
   - Unreachable: the final boss is not drawn.
3. **`$80` flag left set outside fights** (after a VERSUS on an imported stage, d4_vs outside VERSUS does not rewrite
   `$FE10`): TRAINING (MAME) and attract mode (FBNeo) tests with `$80` set: identical (`<workspace>/work/prepub_decors/ETAT.md`).
4. **Guard** (`greffe3.py`): the build STOPS if:
   - a ZERO 3 id (< `$30`: CPU, boss, rival) maps to an activated stage;
   - an emitted stub reads `T_D4A` (`garde_t_d4a`, after the stubs are assembled; only the biased bases of the mode table
     reads, `_adr_tm(k) - $80` after `D0 = TIR_V`, are allowed there);
   - `DECORS_D4` + `DECORS_LISTE` are set without `DECORS_VICT_MARQUE` or without `DECORS_CONT_MARQUE`.
   - Counter-tests: `<workspace>/work/prepub_decors/preuves/garde{1,2}_greffe_ha.log`, `<workspace>/work/prepub_decors2/preuves/garde{3,4}_greffe_ha.log`.

## 6. Open

- 2nd stage: per-stage table (§2).
- B03 flares (camera anchor); unresolved SFA2 classes (`<workspace>/work/decors_e2/e3/releves/releve_classes_sfa2_tous.txt`); SFA1 chrono run (`anim2.lua` format).
- Bordered case of §5 (ending after a final fight on an imported stage).
- MAX + stages recipe never built; Eagle and the MAX driver never played on an imported stage.
