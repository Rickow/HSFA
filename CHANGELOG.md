# Journal des modifications

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/). Depuis la v0.1 (2026-10-27), une entrée
par release publique ; avant, les entrées sont datées par jalon (date à laquelle la fonction a marché en jeu). Le détail de chaque point
est dans le [journal](docs/journal/HANDOFF.md) (« §N ») et dans les [rapports](docs/rapports/README.md).

> **Language**: from 2026-11-12 on, the entries of this changelog are written in English (starting with the
> v0.1.9 section below); the older entries stay in French.

## Unreleased

Not in v0.1.14, which is a maintenance release built from v0.1.13. Work described here is not in the released builder.

- **Single regression bench (`tools/bancs/banc_ref.py`, 08/12, repository only)**: the two diverging copies of the bench
  are merged; `obs_charge.lua` v2 reads where the code-address table lives in the build's own conversion core (no fixed
  address); new permanent observation `banc_ref_lua/obs_retires.lua` (Upper and Upper MAX): a player 1 / player 2 tile
  dropped in a fight because its bank has no entry, or a bank file missing in a fight, is a clear KO (`--sans-retires`
  gives "NOT CHECKED", never OK). Games and builds unchanged.
- **MAX endings, work in progress (08/12, repository only, all switches off by default, the 6 builds in service are
  byte-identical)**: phase 1 of the ending actor class `$49` (PSP per-frame routines, bounds guard), two engine calls for
  Ingrid's ending, Yun's ending background greyed from its own palette and in the PSP colours (`SFA3MAX_FOND_PSP`), end-stage
  tiles stored once when chained images are on, `hud_apercu_max.py` reads its JSON as UTF-8. The PSP version is the
  reference for everything specific to the MAX characters.

- **Hyper + Arcade, stages: per-stage table at the match entry (step T, `DECORS_T`, default 0; candidate recipes
  `vars_ro9b2.txt` / `vars_ro9b2_max.txt`, the builder still uses ro9b1)**: any number of imported stages can be activated
  together (`DECORS_LISTE`), where the build refused a second one. The head of the match-entry stubs is kept word for word
  (every Upper stage takes its path of today); the branch of the imported stages jumps to two small 68K switches that read
  ONE table of 88 words composed from the stage catalogue (new column `T_entree` = `repli:NN`, the Hyper stage played when
  a stage is not activated) and give exactly the cycles of today on every path (proved stage by stage on the bytes,
  `tools/decors/preuves/cycles_entree.py`; registers used by the switches proved dead, read in the code and measured by a
  bench probe). The D4 rule now has a single source for the MAX characters (`max_fiche.tsv`, tokens `fiche` / `@decor`)
  and frozen bytes (`decors/d4/t_d4_fige.tsv`). New permanent checks: requested stage even and `$00-$FE` (D4 rule, bench Lua,
  `tools/bancs/controle_decors_joues.py`), poses made after the translation listed by the translator
  (`b9/poses_apres_traduction.tsv`) and checked against the map (`tools/relecture/octets_carte.py`), `cycles_talons.py`
  stops on a stub posed after the translation, `x2_communes.py` compares the step-T table of both drivers. Recipes in
  service: unchanged (same ROM).

- **Upper and Upper MAX at 140 % 68000 clock** (decision of 01/12, until the optimisation pass): `sfa3uhsfa.zip` and
  `sfa3umhsfa.zip` get the key `cpu_68k=140` (core patch 0038, already in the v0.1.13 cores: no core change; checked on the
  release core for both drivers). One value per game, in `hsfa_build.py` (`CPU_68K`); the step `prog_<game>` writes it to
  `horloge.json` of the construction folder, `paquet_fbneo.py` puts it in the zip config and the builder reads the zip back
  (missing key = build error). Zips otherwise unchanged (only the `config` table of `hsfa_tab.bin`). At 100 % the combat of
  both games ran at « 2 lists for 3 frames » (combat frames without a list: Upper MAX 28.9 % over 64 VERSUS crossings,
  Upper 31.3 % on one Arcade run); at 140 %: 0.32 % and 0.07 %. Bench: `--horloge` and the
  game's clock now also apply to the games `upper` and `upper_max` (they were silently ignored).

- **Hyper + Arcade with the MAX characters (`sfa3hamhsfa`): same base as Hyper + Arcade (ro9b1)**: the MAX variant is no
  longer built on the old ro9a45 base. `vars_ro9b1_max.txt` = the `vars_ro9b1.txt` tokens, then MAX keys only (checked
  token by token by the builder); the MAX preparation is made on the Hyper + Arcade build of the same run; the variant
  keeps the imported stage `$64` (refusal lifted) and gets Eagle's own cries by version (`MAX_CRIS_VERSION`). One sheet
  for the four MAX characters (`greffe/max/max_fiche.tsv`, cross-checked against Upper MAX), no per-character value left
  in the code; Hyper's table T_5b4190 (lot E) is copied to T4 and its reader redirected (same instruction): the X2 window
  of the MAX driver is the one of Hyper + Arcade, checked at every build. Register `re/occupation.tsv`: one description
  for both drivers, emplacement 0 codes `$7000-$7FFF` / `$C000+` reserved for the MAX characters, T4 sub-places for the
  four. Hyper + Arcade itself: unchanged (same ROM). The old ro9a45 MAX recipe rebuilds at the commit « Builder: the MAX variant is built on the Hyper + Arcade build of the same run » (tag max-ro9b1-preuve-kM; proved: zip = the frozen one).

- **Hyper + Arcade, build: single stage catalogue (0 byte changed)**: everything that belongs to a stage is now written in
  ONE place, `decors/decors_catalogue.tsv` of the graft: one line per stage, Upper's 40 (GENERATED by the build from
  Upper's tables, which stops if the committed lines differ) and the 31 imported ones (family, plane bases, lot section or
  borrowing `=XX` of every table, handlers). T3, the 6 jump tables, the families and the family copies are composed from
  it (`decors_tables.tsv` keeps the tables' format only); each construction writes the resolved catalogue and its limits
  to `DECORS_CATALOGUE.tsv` and, with `HSFA_OCCUPATION`, reserves each counted resource in `re/occupation.tsv` (new
  genres `t3`, `fenetre_<TABLE>`, `blocs_bib1`, `pages_bib2_f<N>` / `pages_bib3_f<N>`). Adding a stage = filling one line
  (`docs/methodes/ajouter-un-decor-importe.md` §2). The recipes in service give their frozen copies byte for byte
  (`vars_ro9b1`, `vars_ro9b`, their twins, `vars_ro9a51` and its twin, `vars_ro9a45`); end-to-end check from the ISO
  (6 games, MAX variant included): the 6 zips identical to those of the ro9b1 control build.
- **Builder: Hyper + Arcade is now ro9b1, « case 1 » fixed at 0 cycle, in service** (`HA_RECETTE = "vars_ro9b1.txt"`,
  user decisions of 29/11 and 01/12, after a test of the trial zip): switch `CAS1_FRACTION` of the graft
  (`etape3/greffe3.py`, 0 / absent by default: the other recipes are unchanged byte for byte), recipe `vars_ro9b1.txt` =
  `vars_ro9b.txt` + `CAS1_FRACTION=1`. Case 1 is no longer an expected difference: it is fixed. The native handler of a stage object that falls and shakes (dust clouds and
  debris, `0x525198`) copied every frame an X fraction it never wrote (an original defect, also on the arcade: a leftover
  of the previous object, which changed with the layout of the data, ±1 pixel every other frame). Its state 0 had a
  redundant `CLR.W $000C(A6)`; it now clears the fraction, `CLR.W $0040(A6)`, as the programmers do elsewhere: same
  instruction, same length, 0 cycle. Only one 16-bit word of the image changes (`sz3ud.04c` `9f65b6dc` -> `9ee02fc5`);
  instruction forms, jump tables, core-read addresses and CONV unchanged. Single bench against `ro9b_fige` (`--listes`,
  140 %): journals, durations, seeds identical everywhere; only the positions of these objects and of the later occupants
  of their slot change (object lists, one sentinel, and in the stage part 33 of 160 captures by one pixel); cadence (turns,
  idle time, saturated frames) identical frame by frame at 140 % and 100 %. Expected differences:
  `tools/bancs/banc_ref_attendus/ro9b1_contre_ro9b.tsv`. Builder (construction `ro9b1_fige`): end to end from the ISO,
  twice, identical zips; the other games and the MAX variant unchanged; program ROMs = the frozen `ro9b1_fige`
  (`sz3ud.03c` `de18d5c2` unchanged). Journal §264, §265.
- **Builder: Hyper + Arcade is now ro9b** (`HA_RECETTE = "vars_ro9b.txt"`, user decision of 29/11, after a test of the
  trial zip): the restructured base of the graft, on which the next stages are built. **Visible change**: the world map
  shown before the first match of the ZERO / ZERO 2 / ALPHA versions. Their starting stages (the D4 rule) read Upper's
  start table beyond its 40 entries, so the cursor started from a wrong point that moved from one build to the next; it
  now starts from the character's country (a 96-entry table, data only, 0 cycle). Limit kept: for the stages that
  Upper treats as secret (Akuma, Sakura, Dhalsim in ZERO 2 / ALPHA, Adon, Guy in ZERO) the cursor stays still at the
  start, as before. The rest changes nothing on screen: the data of the image moved up to `$CA000` (40 780 bytes free
  for the translated code), the menus' stubs moved to the top of the stages' 68K reserve, the stage tables and their six
  jump tables have 128 entries (room for the next imported stages), the X2 tables block may grow to 128 KB, and the base
  was built and checked in the workshop with the occupation register in strict mode (`re/occupation.tsv`,
  `tools/greffe-arcade/construction/occupation.py`: nothing overlaps; the builder does not run this check). Fights and match entries keep their cycles (static checks of every step: instruction forms, jump
  tables, core-read addresses; single bench « same result », `tools/bancs/banc_ref.py --equivalence`: expected
  differences only, the world map and an invisible ±1 pixel of a falling stage object, an original defect of the
  game; captures 9 530 / 9 530 identical). `sz3ud.03c` `de18d5c2`, `sz3ud.04c` `9f65b6dc`, `sz3.09c` `f629f83f`; tiles,
  sound and config of the zip unchanged. Journal §263.

## v0.1.14 (2026-12-24)

Stable version, small fix release: it replaces v0.1.13 as the recommended version. Corrections of the translator only, each
one under its own switch, in the three translators (`src/hsfa`, graft e47, MAX integration 2b31). Same cores as v0.1.13. All
five games change: rebuild them. Programs (`sz3ud.03c`): SFA3 `9e57debb`, Upper `48bc2996`, Hyper `31e28d9a`, Upper MAX
`8270c3d3` (max63), Hyper + Arcade `a3a33e61` (ro9a52 = ro9a51 + the switches, `HA_RECETTE = "vars_ro9a52.txt"`).

- **Backward aerial Tatsumaki** (public issue 3; `SIGNE_ECH`, five games): Ryu, Evil Ryu, Ken, Akuma and Shin Akuma keep
  their speed. The sign of a long whose words are swapped in memory was read on the wrong word. Same cause: Chun-Li's Yoso
  Kyaku (five games), Vega's EX slide (Hyper, Hyper + Arcade); Guile's EX moves used the same faulty check (Hyper, Hyper +
  Arcade; no visible change seen).
- **Chip damage** (public issue 3; `JALR_TABLE`, Hyper and Hyper + Arcade): a guarded special or super dealt full damage; a
  call through a table was not translated.
- **Counter moves** (`BIT_LONG`, Hyper and Hyper + Arcade): Cammy's Cannon Revenge, Sodom's Shiraha Catch and V-ism Cody's
  dodges read the height of the attack in the wrong byte.
- **SFA3, VERSUS presentation** (`AIG_D1_SEUL`): the portraits slide in, as in the arcade game.
- Builder: `CLES_JEU` lists the switches of each game; `HSFA_CLES=` (empty) gives the v0.1.13 programs back, byte for byte.
- Builder on Windows: the zips it makes have the same contents as on Linux, file by file, but another md5 (the files are
  compressed differently; measured on 23/12 on the five games).
- **HSFA is free**: a notice in the README (EN / FR), the builder's LISEZMOI / README and the builder log (first line of a
  build): HSFA is a non-commercial fan project, nobody should charge for it; the only official source is the repository and
  its releases. Builder README: the Upper MAX PSP image can be USA or Europe (it said Europe only).
- Known defect, not fixed here: in Hyper and Hyper + Arcade, the SFA1 / SFA2 voices are too loud compared with the SFA3
  voices (it needs new cores).

## v0.1.13 (2026-11-28)

Stable version: it replaces v0.1.12 as the recommended version. Hyper + Arcade **ro9a51**: the ZERO / ZERO 2 / ALPHA
portraits in the colour of the version and the button, the select sprite kept on the version screen, the hidden
SHADALOO modes with their plates, the VERSUS RESULT screen as on the PS2, and a first stage imported from *Alpha 2*
(Bison's SFA2 stage, built from your ISO), with the game's 68000 at 140 % by default; Upper MAX **max62**
(special fight intros of the MAX characters read on the PSP). **New cores** (core batch of 2026-11-24, RetroArch cores and
the standalone Windows test build): patches 0033 (driver of a test game), 0036 (slot 5), 0037 (plane bases of an
imported stage), 0038 (game's 68000 clock, option **CPU clock** renamed, on **Auto** by default); standalone W07.
Builder: imported-stage lots made from your ISO (step `decors`, a few seconds), Windows fix of the links (Errno 22).
Programs: SFA3 `a569c361`, Upper `ac053140`, Hyper `dbfd237d` (same programs as v0.1.12; their zips change only by
`hsfa_info.txt`, which no longer names your ISO file), Upper MAX `4b42f291` (max62), Hyper + Arcade `22a77f3c` (ro9a51).

- **Builder: Hyper + Arcade is now ro9a51** (`HA_RECETTE = "vars_ro9a51.txt"`): ro9a50 + the imported stage `$64`
  (stage switches written explicitly in the recipe: `DECORS_LOTS`, `DECORS_FAM`, `DECORS_BASES=ordre`, `DECORS_68K`,
  `DECORS_OBJ`, `DECORS_LISTE=64`, `DECORS_D4`, `D4_REPLI`, `PLANS_DECOR_U`, `DECORS_RAYONS`, `DECORS_OBJETS`,
  `DECORS_VICT_MARQUE`, `DECORS_UPPER=tous`, `DECORS_BUDGET`, `DECORS_CONT_MARQUE`) + `CPU_68K=140`. Bison's *Alpha 2* stage with
  its planes, its objects (turbine, railing, two soldiers, in slot 5: patch 0036) and the game's rays behind a super
  finish. It is reached by the D4 rule (the stage follows player 2): in VERSUS when player 2 takes Bison or Cammy in
  ZERO 2 / ALPHA; in the Arcade mode **only through a challenger** (the CPU opponents keep Upper's stages for now).
  After a match on that stage, the victory screen, the loser's "CONTINUE?", "HERE COMES A NEW CHALLENGER"
  (`DECORS_VICT_MARQUE`) and Upper's CONTINUE / GAME OVER after a challenge with no winner (`DECORS_CONT_MARQUE`, user
  decision of 28/11: +8 cycles per frame of those two scenes on an Upper stage, out of fights and match entries) are
  clean (checked with FinalBurn Neo on the final program, 4:3 and 16:9). The paths of the native stages keep
  their cycles (fallback paths word for word or with equal cycles, proven path by path and on the bench). The build
  stops if a ZERO 3 opponent could get an imported stage or if a stub reads the CPU's stage table (guards).
  `sz3ud.03c` `22a77f3c`. Needs the v0.1.13 cores: with older cores the stage shows without its objects and with 1 to 3
  garbled full-screen frames at each round entry, transition and match end. Journal §257, §260, §262; method: `docs/methodes/ajouter-un-decor-importe.md`.
- **Builder: imported-stage lots from your ISO** (step `decors`, run when the graft recipe sets `DECORS_LOTS=1`, with
  `module_ro2`; a few seconds): extractors of the SFA1 / SFA2 stages and converter v4 (`tools/decors/integration/`).
  No arcade ROM is read. Four tables of NUMBERS measured on the arcade board under MAME (*Alpha 2*), versed with their
  provenance and read as they are (user decision of 23-24/11: numbers only, never a byte of the arcade in the game):
  objects driven by their own handler (`classes_mesurees.tsv`), rowscroll effects (`effets_sfa2.tsv`), parallax
  (`parallaxe_sfa2.tsv`) and starting positions of planes 1 / 3 (`inits_sfa2.tsv`).
- **68000 at 140 % for Hyper + Arcade** (user decision of 23-24/11, "for now"): recipe switch
  `CPU_68K=140` (`greffe_ha.py` -> `greffe.json` -> `paquet_fbneo.py`: zip key `cpu_68k=140`); without it nothing is
  written. At 100 % the port renders 2 object lists for 3 frames in fights (about 90 game turns lost per round; effects
  that alternate every turn shown at random, e.g. the sparks of ALPHA / ZERO 2 Bison's Psycho Shot one shot out of two);
  at 140 % one list per frame and the exact timing (timed round: 4,471 frames instead of 4,539). The other games stay
  at 100 %. A complete optimisation of the converted code is planned near the end of the project to come back to 100 %.
  The regression bench runs at the same clock (references replayed at 140 %).
- **Core patch 0038: option "CPU clock" renamed, "Auto" by default** (journal §261): new key `fbneo-hsfa-cpu-clock`
  (RetroArch writes every option into its `.opt`, so the old key could never become Auto for an existing player): Auto =
  the zip key `cpu_68k` if present, else 100 %. **The former "CPU clock" setting (`fbneo-cpu-speed-adjust`) is no longer
  read**: set it again if you had changed it. An explicit value REPLACES the game's clock (never multiplied); a weak
  device can choose 100 % (the user's Retroid and Raspberry Pi 3B hold 140 %). 68000 of the CPS-2 only (not the QSound
  Z80); the clock is not in save states (a state taken on Auto loads normally). Standalone Windows **W07**: Misc > CPU
  clock on Auto per game (`hsfa_cpu_auto` in the game's `.ini`; an older `.ini` at `cpu 0x0100` becomes Auto), netplay
  forced to Auto; on Auto the dialog shows 100 and OK there sets a fixed 100 % (Reset CPU clock goes back to Auto).
- **Cores: new batch of 2026-11-24** (RetroArch cores for Android arm64, Linux x86_64, Windows x64, ROCKNIX aarch64
  and Recalbox armhf / aarch64, each in 4:3 and 16:9; Batocera takes the Linux x86_64 and the aarch64 ones; standalone
  FinalBurn Neo for Windows, test build): chain 0001-0027, 0029-0033, 0036-0038 + 0007b on libretro/FBNeo `af5d3f3` (standalone: W01-W07 on
  FinalBurn Neo `84faab7`). New: 0033 (driver of a test game), 0036 (slot 5 = an HSFA bank for the objects added by the
  build, zip key `commun_hsfa`, §254), 0037 (plane bases of an imported stage, zip key `bases_import`, §257), 0038
  (above). Without these keys the cores give the same pictures, sound and save states as the v0.1.12 cores (7 zips,
  4:3 and 16:9). The archives cite the upstream commit and the patch list (no local tree commit).
- **Builder on Windows: Errno 22 at the Upper MAX step fixed** (`src/hsfa/liens.py`): when symbolic links are allowed
  (developer mode or administrator), a relative link target is now written with backslashes; Windows test of a relative
  file target written with `/`.
- **Builder on Windows: "Done" now shows at the end without symbolic-link rights** (`scripts/construction/provenance.py`):
  without developer mode the links of the MAX cache are junctions, one of them points to its parent, and the fingerprint
  of `PROVENANCE.txt` walked through it endlessly after the last step (the zips were complete, the window kept counting);
  junctions are now treated as links (never followed); git is asked with a 20 s limit; Windows test of that loop.
  The progress bar is full only when the build is really over ("finishing…" during the last check).
- **Single regression bench, v0.1.13 (`tools/bancs/banc_ref.py`, repository only)**: a graft build with `cpu_68k` in
  `greffe.json` (core patch 0038) is played at the game's 68000 clock (`HSFA_CLOCK`, the core's rounding; 140 % =
  `1.03134765625`), `--horloge P` forces a clock on both sides; stage played per match (`decor_journal.lua`, observation
  out of the context), `--defi-perso` / `--defi-perd` / `--liste-vs`; part `oracle_ps2` (screens against Hyper PS2) and
  game `hyper`. Builds without the key and Upper MAX keep the same context and cache.
- **CI**: builder artifacts kept 7 days (Actions storage of the private repository was full). Repository only.

- **Builder: Hyper + Arcade is now ro9a50** (`HA_RECETTE = "vars_ro9a50.txt"`): ro9a49 + `RESULT_COUCHES=1`. The VERSUS
  RESULT screen is the PS2's: black background and the result table on every Upper stage (before, a brown pattern of
  Upper tiles, hiding the table on 24 stages); PS2 oracle conforming (§258). `sz3ud.03c` `7ed24720`; frozen workshop
  copy `ro9a50b_fige`.

- **Builder: Hyper + Arcade is now ro9a49** (`HA_RECETTE = "vars_ro9a49.txt"`, build folder `ro9a49_fige`):
  `vars_ro9a48_portraits.txt` + `SPRITE_VERSION=1 MODES_SHADALOO=1`, on the code and records of ro9a41. Portraits of
  the ZERO / ZERO 2 / ALPHA versions recoloured (VS, victory, Arcade intro, character select from the validation,
  Ryu's headband following the gi: §244, §249, §252); the small sprite stays on the version screen in the colour of
  the hovered version (§248); on the mode screen, left / right switch to the hidden SHADALOO modes (STALKER, SF III,
  SF II', MVSC) with their plates and small arrows (§253). `sz3ud.03c` `07f17b40`. The bytes are exactly the union of
  the two trial builds (portraits + sprite, modes + sprite); full single bench against ro9a45: expected differences
  only (journal §255). The stages E2 stay out.

- **Single regression bench 3 (`tools/bancs/banc_ref.py`, 22/11)**: converted object list recorded frame by frame and
  compared with `--listes` (a VERSUS with identical captures but other objects is no longer "identical"); a trace that
  exited with code 0 without its END line is not finished (disk full: Lua writes fail silently) and is replayed; disk
  guard and exit code 76 of `lance_emu` (no part is kept as "KO code 76"); `--sonde LUA`, `--pile` (stack margin of
  the 16 tasks), `--perso` / `--bouton` / `--couleur` / `--joueur 2`, `--rejoue-parties PART`, `--porte` (quick gate),
  `--cache-seul`; `HSFA_BASES_IMPORT` passed from `greffe.json`. Reviewer's toolbox `tools/relecture/`.
- **Single regression bench (`tools/bancs/banc_ref.py`), fixes of 21/11** (all five workarounds of the day removed):
  tiles owned by the build (`decors_gfx/`, `hsfa_gfx_max.bin`) are
  left out of the `HSFA_GFX` comparison key (their md5 stay in the build lines); a part whose emulator was killed
  (killed: exit 137 / 143 / 129 / 130, e.g. from `lance_emu --arrete`) is never "finished" (`tuee.txt`, replayed on resume; old
  truncated traces are refused too); reference cache found by fingerprint (`cache/<fingerprint>/`, old
  `cache/<name>_<fingerprint>/` still read), so two identical copies share it; contexts are compared canonically
  (bench Lua by name: the bench can run from `tools/bancs` or any copy without replaying the cache). New part
  `final` (on request: Arcade up to the final battle, captures aligned on the scene entry, optional PC taps, contact
  sheet; graft, Upper MAX, Upper oracle) and option `--decor XX` (stage imposed after the entry stub, for stages E2).
  `banc.pid` holds the Python PID to stop a bench.

- **Upper MAX max62** (built by default, `UM_ETAT`): max61 + the special fight intros of the four MAX characters read on
  the PSP (table `0x74C770`, switch `MAX_INTROS_PSP`, default 1; MAX session's `intros_max.py`). Before, Yun and Ingrid
  had Ryu's list: at the final battle Bison grabbed and threw a knocked-out KEN; now Yun gets Bison's normal entrance
  (and his own intro with Yang), Ingrid the PSP one (Bison already standing). PSP-only intros without an Upper handler
  stay normal (the PSP scene with Fei-Long knocked out is not made). Bench against max61: Arcade of the 4 MAX differs
  only from a fight whose intro changed, crossed 64/64 and native endings 35/35 identical; `MAX_INTROS_PSP=0` = max61
  byte for byte.
- **`hsfa_info.txt` no longer names the ISO file** (`paquet_fbneo.py`, both copies): the Y_DATA / X_DATA lines say
  « ISO <size> o » (or the canonical `Y_DATA.BIN` / `X_DATA.BIN` for an extracted file), and with `--date-source` /
  `SOURCE_DATE_EPOCH` their date is the fixed date, not the file's. Two PCs building from the same ISO under different
  file names now get byte-identical zips (proof: Upper built from the ISO under its name and under another name: same zip
  `01deb397` ; before: `hsfa_info.txt` differed by the name). The zips of the games with music streams (Upper, Hyper,
  Hyper + Arcade, Upper MAX) change by this member only. Repository only.
- **Provenance of every build** (`scripts/construction/provenance.py`): `hsfa_build.py` writes `hsfa-travail/PROVENANCE.txt`
  and `greffe_ha.py` writes `PROVENANCE.txt` next to `construction.log` of each graft (workshop builds included): git
  commit of the sources and « DIRTY » state of the paths used, full recipe, options, environment, inputs, caches (graft
  records, MAX cache, MAX preparation) with content fingerprints, key of every step, date, command line. Never inside a
  ROM or a zip, never a step output: the bytes produced do not change (graft ro9a45 rebuilt: `md5sum -c` of
  `ro9a45_fige` 34 / 35, only `env.sh` as before) ; never fails a build ; `HSFA_PROVENANCE=0` / `rapide`. Repository only.
- **Tools** (`tools/bancs/`): `compare_zips.py` names the likely cause of each differing member and admits
  `hsfa_info.txt` ; new `compare_arbres.py` ; `lance_emu` stops the launchers that wait for a slot and kills the
  emulator's group when it ignores SIGTERM ; `banc_jour.py --bilan` reads the single bench's summaries in place.
  Repository only.

## v0.1.12 (2026-11-17)

Stable version: it replaces v0.1.11 as the recommended version. A new builder (one check box per game with its
approximate time, Hyper + Arcade in the window, elapsed-time counter, a log that grows with the window, Hyper's replay
table rebuilt from your ISO, Windows fixes of the graft step, a macOS trial in the CI); Hyper + Arcade **ro9a45**
(Upper's after-fight dialogue and round-end bonuses, Arcade endings fixed, mode menu opening on ARCADE, ZERO 3 portraits
in the button colour, data copied from Upper kept as they are; journal §236-§243); Upper MAX **max61** (MAX endings
converted with Upper's measured rules, burns and flames of the MAX characters at the PSP positions, the scenes of
Eagle's and Yun's secret fights). Programs: SFA3 `a569c361` and Upper `ac053140` (same games as v0.1.11), Hyper
`dbfd237d` (per-version voices by default, the replay table now comes from your ISO), Hyper + Arcade `37799f69`,
Upper MAX `13650ed1`. Same cores as v0.1.11, v0.1.10 and v0.1.9 (core batch of 12/11b: 0001-0027, 0029-0032, 0007b).

- **Upper MAX max61** (built by default, `UM_ETAT`): max60 + Yun's secret-fight scene (before Juli + Juni, his 6 PSP lines with Fei-Long as partner; MAX session). Bench against max60: Arcade 4/4 (Yun differs only from the secret fight on, as expected), crossed 64/64, native endings 35/35 identical. Known: the stage behind that scene is tinted magenta (cause under study).
- **Builder window: approximate time under each game box, and the total** (« ≈ 2 min » under a game that will be
  built, « +≈ 2 min » under a free box: what ticking it adds; « Total ≈ 10 min » for the selection; the rounded parts add
  up to the total). The estimates are recalibrated on a user's measurement: the 5 games from an empty output folder in
  12 min on an i5-13500H (Windows) (`hsfa_build.py`: `DUREES_REF` = the former medians x `ECHELLE_REF` = 720 / 923, same
  share between steps). The log area now grows when the window is enlarged. The archives are unchanged.
- **CI: macOS trial** (`constructeur.yml`, pass `essai_windows=true`): a macOS arm64 job (`macos-15`) runs the portable
  parts of `test_windows.py` (paths: links, home folder, generated code, ISO path for the core; encoding; graft TSV
  reconstitution; `hsfa_rejeu_iso` replay; the executable as the steps' Python), with no game data. Green on the private
  repository. Seen there: the Ogg test signal is encoded byte for byte as on Linux, but its decoded PCM differs on macOS
  arm64 (decoding only serves the check), so the `flux` part is not in the Mac trial.
- **Builder: Hyper + Arcade is now ro9a45** (`HA_RECETTE = "vars_ro9a45.txt"`, build folder `ro9a45_fige`): ro9a44 +
  `DONNEES_BRUTES=1` (§243). 235 words of data copied from Upper (a word `$00A0`-`$00A7` next to another word: object
  X / Y, palette colours and offsets, AI scripts, animation records) were relocated as if they were Upper RAM pointers;
  they are now kept as they are, the 48 real RAM / video pointers stay relocated. Visible effects: the explosions of the
  base sequence in endings 0F, 10, 19 and 1A are at Upper's height (they were 24 pixels too low), and in fights
  on Zangief's stage the machine behind the pipes has its right colours (misaligned palette offset). Same program
  (`sz3ud.03c` `37799f69`); only data change (235 bytes). Against ro9a44 on the workshop bench: VERSUS, training,
  Arcade, continue, game over, second player and 40 stages identical; 85 / 85 endings complete with identical logs and
  durations, captures changed only in 0F, 10, 19 and 1A. Hyper + Arcade MAX keeps the ro9a41 recipes. With the arcade
  ROM, the workshop replay table and `HSFA_SONS_PS2=0`, the zip is the delivered ro9a45 one (CRC `9EAFF94E`) except
  `hsfa_info.txt`.
- **Builder: Hyper + Arcade is now ro9a44 (then ro9a45, entry above) and Upper MAX is max60** (what `hsfa_build.py` builds by default; the games
  ticked by default are unchanged). Hyper + Arcade: new constant `HA_RECETTE` next to `HA_ETAT`, the graft recipe
  (`vars_ro9a44.txt`: ro9a43 + the endings fixes, the credits budget, the mode menu opening on ARCADE and the portraits in
  the button colour, on the same code and records as ro9a41); the build folder is named after it (`ro9a44_fige`).
  Hyper + Arcade MAX keeps the ro9a41 recipes (`HA_RECETTE_MAX_BASE`, `HA_RECETTE_MAX`). Upper MAX: new constant
  `UM_ETAT = "max60"` = max59 with `MAX_ZONES_PSP=1` by default (burn points and flames on the MAX characters at the PSP
  positions, `impacts_max`); `MAX_ZONES_PSP=0` in the environment gives max59 byte for byte. Both switches are in the
  cache key: an old output folder rebuilds the graft and Upper MAX's program. Hyper + Arcade `sz3ud.03c` `37799f69`
  (= the workshop's ro9a44; with the arcade ROM, the workshop replay table and `HSFA_SONS_PS2=0`, the zip is the delivered
  ro9a44 one except `hsfa_info.txt`); Upper MAX `sz3ud.03c` `081343c9`, zip identical from the European and the US PSP
  ISO and to the `impacts_max` build; the graft step of the Windows executable under Wine gives the Linux outputs.
- **Builder on Windows: Hyper + Arcade builds again** (graft step, failed on 15/11 with the test executable of
  7bec8d6). Two Windows-only faults: the graft's MAME records (`releves_tsv.py`) were rebuilt with « \ » paths, so
  `ram.txt` stayed in range form (`ValueError ... 'ff0000-ff0182'`); then the translator split `HSFA_GREFFE_ZONE` on
  « : », drive letter included. Both fixed. Under Wine, the graft step of the Windows executable gives the Linux
  `sz3ud.03c` (`be88f3f9`) and the same outputs (the packaging step needs NumPy, which Wine 10 cannot load: the full
  build is still to be tried on Windows). Linux output unchanged, byte for byte. The Windows CI checks both faults with
  synthetic data (`test_windows.py`, part `greffe`).
- **Upper MAX endings** (max59): the MAX ending scripts are converted with the measured rules of Upper's ending
  engine. The text window is no longer black or cream in 6 places (Eagle, Maki, Yun, Ingrid), the orange titles of the
  final credits are back, the combat background under the dialogues and the credits are lit, Guile and Charlie keep
  their green, Eagle his white shirt, Bison his red in the first scene, the player objects the PSP does not show are
  gone (small lying Maki, Eagle's sitting figure). Maki shows at the PSP position and in her colour 1 in the "You're
  finished" scene. The 35 native endings are unchanged.
- **Upper MAX, Eagle's secret fight**: his PSP dialogue with Balrog ("You're the one who defeated Sagat?") now plays
  before the secret Balrog fight, under Balrog's portrait; it no longer shows after the Sagat fight under Sagat's.
- **Builder: choose the games one by one, Hyper + Arcade included** (window: one check box per game; console:
  `--jeux` / `--games`, default unchanged). What a game pulls in is read from `hsfa_build.py`'s own plan and shown as it
  is: Hyper + Arcade (experimental) also builds Upper and Hyper with their zips, Upper MAX builds Upper with its zip
  (ticked and greyed boxes); Hyper alone runs two of Upper's steps without its zip. Upper MAX is greyed until a PSP ISO
  is given; Hyper + Arcade MAX is not offered (core patch 0033). The estimated time follows the selection; a small
  counter shows the elapsed time, and the log ends with the total time. The archives are unchanged, byte for byte.
- **Hyper's replay table rebuilt from your ISO** (no `--rejeu-table` needed any more): the new build step `rejeu_iso`
  runs the original sound drivers of SFA1 and SFA2 that are on the disc (X_DATA entries 221 / 250) offline, with the
  same sweep protocol as the workshop measurement, and writes `hsfa_rejeu_table.txt` from their QSound writes
  (`tools/son-hyper/rejeu_iso`: `hsfa_rejeu_iso`, Z80 of `z80.h`, MIT; `gen_rejeu_iso.py`). Compared with the workshop
  table: the same 1 323 sounds, the same register writes in the same order, the same 19 truncated sounds; times within
  33 us at the 99th percentile (104 us at most, one QSound sample is 41.6 us). So every build from the ISO now has the
  ZERO / ZERO 2 / ALPHA voices: Hyper's program is the one built with the replay table (`sz3ud.03c` `dbfd237d`) and
  Hyper + Arcade takes the corrected module (`be88f3f9`), with no file from outside; compared with a build given the
  workshop table, the ROMs do not change, only the zip member `hsfa_rejeu_table.txt` (times). `--rejeu-table` stays and
  comes first. About 30 to 60 s more per build with Hyper (25 s for the drivers on the workshop PC). The builder carries
  the tool prebuilt (`natifs.py`), next to `fluxtool`; the table is the same byte for byte with every compiler tried
  (gcc, clang, mingw for Windows) and at -O0. The completed table is now written with LF line ends on every system (it
  would have been CRLF on Windows).

## v0.1.11 (2026-11-15)

Stable version: it replaces v0.1.10 as the recommended version. Fixes of the all-in-one builder only: the games are
the same as in v0.1.10, byte for byte (same programs: SFA3 `a569c361`, Upper `ac053140`, Hyper `ffc5eac1` without the
replay table, Upper MAX `2c647278`, Hyper + Arcade `be88f3f9`), so a v0.1.10 build that worked need not be redone. Same
cores as v0.1.10 and v0.1.9 (core batch of 12/11b: 0001-0027, 0029-0032, 0007b).

- **Fix: Upper MAX with the all-in-one builder** (Windows test of v0.1.10): every build step started with a single
  argument waited for Enter (build stuck at 0 % CPU), and the step `dialogues_max` died (« Failed to execute script »:
  the frozen executable ignored `PYTHONPATH`). The executable now answers like a real `python` for the steps
  (`PYTHONPATH`, current folder, `-B`, `-u`, `-I`..., exit codes) and never waits for Enter there; the steps never read
  the console. It also reuses the steps already done (a finished or interrupted build) instead of redoing everything
  at each launch. The archives are unchanged, byte for byte (checked with the executable itself, 4 games).
- **Builder output**: the game zips are now at the ROOT of the output folder; the work files go into its
  `hsfa-travail/` subfolder. An output folder of an earlier version is tidied up this way on the first run (its links
  are made again). End of build: system sound, window brought to the front, message « Done: N games in … » or the
  failure with the log path.
- **Windows: use the builder executable; `construire.bat` removed.** The releases no longer carry
  `hsfa-<version>-construction.zip`: Windows, Linux and macOS use the builder (`hsfa-constructeur-<system>.zip`);
  advanced use: clone the repository (or GitHub's "Source code" archive) and run `hsfa_build.py` / `construire.sh`.
- **Build: estimated time and progress** (builder and `hsfa_build.py`): before building, the estimated time per game
  and in total is announced (only the steps that will run count: the steps already up to date in the output folder
  count for nothing), from the medians of about a hundred builds, scaled by the speed of the machine once measured in
  the output folder. The builder's window shows a progress bar « step n / N » with the time left, updated at each step,
  without ever freezing; in a terminal, each step line shows the same. The archives are unchanged, byte for byte.
- **Fix: Hyper built without Upper** (`--jeux hyper`, `--jeux sfa3,hyper`, `--jeux hyper,hyperarcade`...): Upper's
  graphics step, on which Hyper's depends, was missing or came too late ("depend de gfx_upper, pas encore faite"); it
  is now added and placed before (without making Upper's archive), the games are always built in the same order
  whatever the order of `--jeux`, and a plan with a missing or misplaced dependency is refused instead of being run.
  `scripts/construction/test_plan.py` checks every combination of games, without game data. Hyper's archive built
  alone is the same, byte for byte, as in a full build.

- **Repository only, not in the release: Hyper + Arcade ro9a42** (switches `FINS_A`, `GENERIQUE_TITRES`, off by
  default, so `hsfa_build.py --jeux hyperarcade` still builds ro9a41): 26 routines of Upper's ending actors that were
  wired to unrelated Hyper routines become grafted ones, and the orange credits titles are read again; recipe
  `tools/greffe-arcade/construction/ro9a41/greffe/vars_ro9a42.txt`, endings bench `etape4/cmp_fins_upper.py` (§233).
- **Repository only, not in the released cores: Hyper + Arcade with the MAX characters** (new, test driver
  `sfa3hamhsfa`, core patch 0033, which the v0.1.11 cores do not have): step L2 of the MAX characters' integration.
  Eagle can be picked in VERSUS (both sides, the three isms) and fights with his own moves,
  throws, portrait, name and life-bar face; in Arcade his cell still shows "?". Built from the two discs with
  `hsfa_build.py --jeux hyperarcademax --psp-iso` (the PS2 Anthology and the PSP *SFA3 MAX* disc); the core needs the
  new driver (patch 0033: one more graphics member, 96 MB region for that driver only). The other games and drivers
  are unchanged byte for byte. Not done yet: Eagle's ending and Arcade route, eyes and banners of the victory screen,
  music; Maki, Yun and Ingrid come in the next steps. Natives in VERSUS play exactly as in ro9a41 (§231).

## v0.1.10 (2026-11-13)

Stable version: it replaces v0.1.7 as the recommended version (v0.1.9 was a pre-release). Same cores as v0.1.9 (core
batch of 12/11b: 0001-0027, 0029-0032, 0007b); rebuild your games from your ISO with this version.

- **Upper MAX** (max58): the 7 ending pieces that were missing are back (Ingrid's portrait in her dialogues, the scenes
  of her ending, Yun's credits in slot 4, `MAX_DECORS49`, `MAX_GENERIQUE_E4`); the fades of the converted PSP ending
  scripts follow the arcade's rules (`max/outils/convert/convertir_fin.py`), so Yun's final credits and Maki's scene with
  Bison are no longer black; Guy is drawn with his own tile bank in Maki's ending (`MAX_FIN_INVITE`); the scene palette
  sets match the PSP (Ingrid, Maki, Yun; `MAX_FIN_3204_IMAGE`). The PSP-aligned tables are on by default
  (`MAX_615940_PSP`: linked effect positions of the 4 MAX = PSP; `MAX_MASQUES_PSP`: route to the secret fight in Arcade
  like the natives); Yun's `$32D` is typed. Each switch at `0` gives back the previous build byte for byte. The 35
  natives' endings are identical to max57; Arcade of the 4 MAX to the end; cross fights 64/64. `hsfa_build.py` now
  hashes every file under `max/outils` and `integration_2b31` (sub-folders included), so a change there rebuilds the MAX
  steps (§229; [report](docs/rapports/INTEGRATION-MAX-UPPER.md) §8 quater).
- **Benches**: the endings bench no longer reports an empty measurement as OK (`VIDE`; `tools/banc-coups`, §229).
- **Reviews**: critical reviews of the translator, the graft, the MAX tables and Upper MAX in
  [`docs/rapports/reviews/`](docs/rapports/reviews/README.md).
- **Hyper + Arcade** (ro9a41): in the graft's data, 10 pairs of signed words (the (dx, dy) of an object attached to
  Ryu and to character 6, of a linked effect, offsets of Vega's claw, the child object of player 2 at the K.O.) were relocated as code
  pointers; they keep Upper's values again (`PAIRES_CODE`). No change was seen in the games played: none of these
  values is read there. Forcing ending $27 crashes Upper itself; it cannot be reached in Hyper + Arcade. The
  four stages whose objects still differ from Upper depend on the camera, the frame counter or the combat flags of
  Hyper's engine, not on the graft. With the switch off, the build gives ro9a40 byte for byte; VERSUS identical,
  all endings reached. `hsfa_build.py --jeux hyperarcade` builds ro9a41 (§230).
- **Hyper + Arcade** (ro9a40): three fixes seen in play. A CPU opponent or a player in ZERO, ZERO 2 or ALPHA keeps the
  colour of its version from the face-off to the end; it no longer jumps to another colour at "FIGHT" and back at each
  round (§225). The portraits of the map, the face-off and the victory screen of a character in a version use colour 2,
  as Hyper does for its own portraits (§226). Before the dialogue screen of a ZERO 3 rival (for example Sakura against
  Ryu) or of the final fight, the big green "A" of the transition no longer leaves a band of letter pieces in the middle
  of the screen (§227). With the four switches off, the build gives ro9a39 byte for byte; VERSUS identical, all endings
  reached. `hsfa_build.py --jeux hyperarcade` builds ro9a40 (§228).
- **Upper MAX: the US PSP disc of *SFA3 MAX* (ULUS-10062) is accepted**, as well as the European one (ULES-00235),
  original or "decrypted" ISO. Both give the same `sfa3umhsfa.zip`, byte for byte. The edition is read from the disc
  (`PARAM.SFO`); the Japanese one is refused with a message that names it. The US `BOOT.BIN` has its code 8 bytes
  lower (one screen function of the engine is shorter): the build moves it back to the European addresses that the
  MAX tools use. On the US disc, 6 lines of Eagle's, Yun's and Ingrid's texts spell "Shadowloo": they are rewritten
  "Shadaloo", as on the European disc and everywhere in the Anthology (`tools/integration-max/upper_max/psp_region.py`;
  BUILD §10.7).
- **Hyper + Arcade** (ro9a39): step L1 of the MAX characters' integration, **invisible to the player**. 54 per-character
  tables read by Upper's grafted code are now copied with 48 entries instead of 40 (entries 40-44 keep what the
  pseudo-ids read before, the new entries copy Ryu's), and their grafted readers point to the copies; Yun and Ingrid
  move to ids `$2D` / `$2E` in the stage table. No new character, portrait or sound: a character id `$28-$2F` forced
  by a cheat no longer reads past these tables (map, face-off, victory screen and ending tested with no exception
  for the MAX ids `$2D` / `$2E`; `$26` / `$27` are Upper's own slots). With the switches
  off, the build gives ro9a38 byte for byte; VERSUS identical to ro9a38, stages 40/40 unchanged. The sound tool gets a
  `hypermax` game (Hyper's PS2-only sounds moved to `0x2A000` on the MAX sound ROM, for the future driver with MAX);
  Hyper's and the graft's sound ROMs do not change. `hsfa_build.py --jeux hyperarcade` builds ro9a39 (§224).
- **Hyper + Arcade** (ro9a38): four fixes from the critical review of the graft. After a VERSUS played on an Upper
  stage, the next character select no longer shows its background in wrong tiles; when a new challenger joins during
  Upper's map, face-off or an Arcade fight, the 2-3 frames of full-screen wrong tiles are gone (a few black frames
  under the banner instead); 13 pieces of Upper's ending actors (Guy, Sagat and the endings of characters 0F, 10, 18,
  19, 1A, 1C) no longer run Hyper fight routines; 142 proven pointers of Upper's data are now converted. With the fixes
  off, the build gives ro9a37 byte for byte; VERSUS identical to ro9a37, stages unchanged, all endings reached.
  `hsfa_build.py --jeux hyperarcade` builds ro9a38 (§223).
- **Upper and Upper MAX: Dee Jay's taunt is no longer silent.** Like Hyper before v0.1.9, Upper keeps the hybrid sound
  ROM, whose Z80 has no sound for two commands that the PS2 port plays from its own sound banks: Dee Jay's taunt
  (`057D`) and entry 15 of Birdie's sound table (`040F`). The build adds them to Upper's and Upper MAX's sound ROMs from
  your ISO (`tools/son-hyper/sons_ps2.py --jeu upper|uppermax`, steps `sons_ps2_upper` / `sons_ps2_uppermax`, same
  switch `HSFA_SONS_PS2`; `0` = previous ROMs byte for byte); Hyper's sound ROM does not change
  ([report](docs/rapports/SONS-PS2-UPPER.md)).

## v0.1.9 (2026-11-12, pre-release)

- **Savestates: HSFA zone checked before being applied** (patch `0032`, core batch of 12/11b; v0.1.9
  review): a damaged state, padded with zeros by a frontend or from a future version, is no longer applied blindly
  (before: silent game and black 1st frame, or even a crash); it loads like a state from before v0.1.9, with a
  message. Valid states load as before, byte for byte. **Standalone FBNeo** (test, `W06`): rewind
  and run-ahead also restore the sound, the objects, the palette and the transparency of Upper / Hyper (like the
  file states): same sequence of pictures and sound as the libretro core.
- Upper MAX follows translator v161: the integration of the MAX characters no longer reads any hard-coded image address (sites found by pattern and cross-checked with the build map); the `$1B6B6` call of the ending actors (Maki's and Yun's endings) finally targets the right routine; the `prog_upper_v160` step is gone.
- **16:9: "Widescreen edges" = *Raw* by default** (patch `0031`, core batch of 12/11; standalone FBNeo: `W05`):
  the picture drawn by the game, free view in the PSP manner, as before v0.1.5. The view locked onto the stage art
  (*Stage-locked view*), *Mirror*, *Repeat* and *Black* remain options. Reason: near the ends of the arena, the locked
  view freezes the ground and makes the far layers slide the other way, up to three times faster than in the arcade,
  and some background tiles arrived late (filtered columns shown mirrored, then replaced). The 4:3 core does not
  change (byte for byte); in 16:9 with the option on *Stage-locked view*, pictures and sound are identical to the
  batch of 11/11. A setting already saved by RetroArch (or in `fbneo64ws.ini`) is kept: choose *Raw* in the menu.
- **Translator v161** (SFA3, Upper, Hyper, Hyper + Arcade): silent losses found by the critical review of the translator, fixed
  and proven against the arcade: MAZI mode ×1.5 damage bonus never applied, combo score bonus never added,
  hit character's shake missing (SFA3), 2nd letter of the initials written on the 4th (SFA3, Upper),
  and nine other comparisons or byte accesses (custom combo freeze, scrolling text, 2nd player's colour in mirror matches of Upper
  and Hyper…). The build now counts these losses and stops on an untranslated comparison or recompiler
  helper (§219).
  Upper MAX benefits too (see the Upper MAX line above, §220).
- **Hyper and Hyper + Arcade**: 21 sounds of the PS2 port were silent (empty commands in the arcade Z80s):
  parry in Mazi S-ISM (issue #1), ZERO 2 / ALPHA custom combo, Birdie, Sagat in Saikyo S-ISM, Cammy ALPHA (×14),
  Dee Jay's taunt, `0245`. The build adds them to Hyper's sound ROM from your ISO
  (`tools/son-hyper/sons_ps2.py`, `HSFA_SONS_PS2`), at the pitch and level of the PS2
  ([report](docs/rapports/SONS-PS2-HYPER.md)).
- **Building on Windows** (issue #2, fixed): Upper MAX builds without the right to create symbolic links (junctions or
  copies, `src/hsfa/liens.py`); three other Windows failures fixed (home folder, paths in the generated code,
  encoding); zips identical to Linux's (line endings, `.gitattributes`) (§215).
- **Hyper + Arcade** (ro9a36): CONTINUE, stages of Ryu, Sodom and Cammy, Ken's ending. `hsfa_build.py --jeux hyperarcade`
  now builds ro9a36 (with the arcade ROM and the replay table: zip as delivered, byte for byte except `hsfa_info.txt`) (§217).
- **Hyper + Arcade** (ro9a37) moves to translator v161: Mazi mode ×1.5 damage bonus, combo score bonus
  and 2nd player's colour in mirror matches, as in Hyper; VERSUS identical to ro9a36, stages
  unchanged. `hsfa_build.py --jeux hyperarcade` builds ro9a37 (zip as delivered, byte for byte except `hsfa_info.txt`, with `HSFA_SONS_PS2=0`) (§221).
- **Upper MAX**: round behaviour of the MAX characters aligned on the PSP (4 bytes).
- **Chun-Li**: the Kikosho arcs and the Kikoken wave were not missing (they flicker at 30 Hz as in the arcade;
  the old bench compared the wrong frame): removed from the known limits, nothing to fix (§214).
- **Ground shadow on the ISO-only route** (Hyper, Hyper + Arcade, ZERO / ZERO 2 characters): opaque instead of transparent, because
  its tiles took other codes in the extended ROM than the ones patch `0011` recognises. The build places these
  tiles (taken from the disc) at the core's codes (`HSFA_OMBRE_CODES`, `hsfa_gfx.py`); only `hsfa_gfx.bin` and
  `hsfa_tab.bin` change, and only the shadow changes on screen: ISO route = arcade route to the pixel (§216).
- **Cores** (batch of 11/11): complete and deterministic savestates (patch `0029`: run-ahead, rewind, netplay);
  Linux x86_64 core compatible with glibc 2.27 (the one of v0.1.7 / v0.1.8 required 2.43: refused by
  Batocera 43 and older distributions), same output byte for byte (`tools/linux/`). Batch of 12/11: patch `0030`
  (system folder of standalone FBNeo under Windows; libretro cores identical byte for byte) and `0031` (16:9, see above).
- **Output formats** (`--cible`, also a menu in the builder): `fbneo-hsfa` stays the default, with the same
  zips byte for byte. `fbneo-autonome` (standalone FinalBurn Neo HSFA for Windows, test build) states its concession
  (RetroArch savestates do not load in it), asks for confirmation, then builds the same zips byte for
  byte. `mister` and `cps2-banques` do not exist yet: the build states, game by game, the concessions of
  that format and the measured budgets, asks for confirmation, then stops without building anything
  (`scripts/construction/cibles.py`). Messages in French or English (`HSFA_LANGUE`, otherwise the system language).
- **Standalone FinalBurn Neo HSFA (Windows x64)**, test build, without RetroArch: official FBNeo `84faab7` (common
  base of libretro `af5d3f3`) + the repository's chain (0001-0027, 0029-0031) + 5 patches of the Windows interface
  (`patches/fbneo-autonome/`); two programs (4:3, 16:9); HSFA options in the DIPs, 16:9 in the Video menu;
  tried under Wine: pictures, game states and sound identical to the RetroArch core (within ±1 on a few samples of the
  Ogg streams). Not tried on a real Windows yet.
- **Batocera** (v43, tried on the official 43.1 PC image in a virtual machine): installer
  `tools/batocera/installer-hsfa-batocera.sh` (an `hsfa` service puts the cores in place at every boot: survives
  reboots and updates; uninstall with `retirer`), `es_systems_hsfa.cfg` system, guide FR + EN; the 5
  games up to the fight from the game list, in 4:3 and 16:9, with sound. ARM 64-bit: glibc checked, not tried;
  ARM 32-bit: not supported. **RetroBat**: installation note (`tools/retrobat/`, not tried).
- **`re/` index**: four contradictions with cps2recomp's notes settled on the MAME bench (cps2recomp was right);
  Upper → Hyper counterparts proposed by its `portmap.py` tool run locally (ro5 +284, ro9 +1,404); journal §213.
- **Research**: sheets J to R (`docs/rapports/recherche/`): cross-check with cps2recomp, neighbouring projects, room on
  a real CPS-2 (banks, budgets).

## v0.1.8 (2026-11-08, pré-version)

- **Hyper + Arcade** (pilote `sfa3hahsfa`), expérimental, première construction publique : `hsfa_build.py --jeux
  hyperarcade` (ou le constructeur). En Arcade, chaque adversaire de l'ordinateur prend un mode au hasard (ZERO / ZERO 2
  / ALPHA / ZERO 3, EX et S-ISM compris), avec son thème et son décor ; thèmes rival et final d'Upper quand les deux
  joueurs sont en ZERO 3 ; fins corrigées. Relevés d'adresses de la greffe versionnés (adresses seulement).
- **Cœurs** (patch `0027`) : les sprites arrivent à la même image que leur palette, comme sur la carte d'arcade.

## v0.1.7 (2026-11-08)

- **Constructeur tout-en-un** (`hsfa-constructeur-<système>.zip`, Windows / Linux / macOS, construit par GitHub) : rien à
  installer ; encodeur Ogg portable (mêmes octets partout : reconstruire Upper et Hyper une fois).
- **Upper MAX** (Eagle, Maki, Yun, Ingrid), expérimental, depuis vos deux disques (`--jeux uppermax --psp-iso`) ;
  assembleur 68000 du projet à la place de vasm.
- **SFA3** : écran du logo QSound et une tuile de l'intro comme sur PS2 (patch `0026`) ; curseur de la sélection sur Ryu
  (traducteur v159).
- **Hyper** : jauge de super des versions anciennes ; musiques rapides « vie basse » au bon seuil (traducteur v159-v160).

## v0.1.6 (2026-11-07)

- **SFA3** (traducteur v158 + patch 0025) : tuiles d'objets redessinées par le portage PS2, absentes de la ROM d'arcade
  (poupées de Shadaloo dans les fins de Cammy, E. Honda, R. Mika et Cody : 684 tuiles) ajoutées telles quelles en ROM
  graphique étendue (`hsfa_gfx.bin`, facultatif pour le pilote `sfa3hsfa`). Reconstruire SFA3 ; Upper et Hyper
  inchangés. Cœurs 0001-0025.
- README : état des chantiers (greffe Hyper + Arcade, Upper MAX, réorganisation en pause) ; crédits et index `re/`.

## v0.1.5 (2026-11-07)

- **Vrai 16:9** (patchs 0022-0023) : le cœur 16:9 dessine 512 × 224 au rapport exact (l'ancien 448 px était étiré de
  ~14 %) ; aux bouts de l'arène, où le décor peint s'arrête, la vue se cale sur le décor (« Stage-locked view », par
  défaut) : décor, persos et effets glissent, le HUD reste centré, le jeu ne change pas. Option « Widescreen edges » :
  mirror / repeat / black / raw ; « Screen format » 14:9 = ancien rendu 448.
- **SFA3** (traducteur v157 + patch 0024) : tuiles rangées en miroir par le portage PS2 et perdues à la conversion :
  ciel du décor de Ryu (traînées) et 155 autres cases sur 18 décors, 1 311 tuiles de sprites (ex. jambes de Dhalsim
  dans l'intro). Reconstruire SFA3 ; Upper et Hyper inchangés.
- Crédits (`CREDITS.md`).

## v0.1.4 (2026-11-04)

- Cœurs plus rapides (patchs 0019-0021c) : option « Skip idle loops (faster) », activée par défaut, qui saute les
  boucles d'attente du 68000 et du Z80 du son ; crochets Z80 / Musashi et filtre QSound plus rapides. 33 à 41 % de calcul
  en moins par image (sur PC ; davantage sur ARM), image, son et parties identiques. Recalbox et ROCKNIX : compilation
  -O3, LTO, sans -ffloat-store. Essayé sur Raspberry Pi 3 : Hyper + Arcade ne ralentit plus.
- Jeux inchangés (mêmes empreintes que la v0.1.3).

## v0.1.3 (2026-11-03)

- Option du cœur « Blood » (patch 0018) : sang rouge, non censuré, par défaut ; « blanc » = censuré, comme l'arcade US et
  la PS2. Elle porte sur les coups, les portraits (Zangief) et les fins, dans les 5 jeux et toutes les versions d'Hyper ;
  prise en compte au chargement ou au redémarrage du jeu. Les zips des jeux ne changent pas.
- Traducteur v154 (Hyper seulement ; SFA3 et Upper identiques à l'octet) : récupération du Hadoken de Sakura ZERO 3 en
  S-ISM rouge (39 → 55 images, comme la PS2) ; couleur des boules de feu de type Hadoken hors X-ism (visible quand Rose
  les renvoie). Programme d'Hyper : `dda35430` (depuis l'ISO), `b8e699cf` (avec la table du rejeu). Reconstruire Hyper.
- Recalbox : essayé sur Raspberry Pi 3B (cœur 32 bits) ; le lancement depuis la liste de jeux de Recalbox ne marche pas
  encore (charger le cœur depuis le menu de RetroArch).

## v0.1.2 (2026-11-02)

- Cœurs FBNeo HSFA avec les patchs 0001-0017 (et 0007b), construits le 2026-11-02. 0016 : dans Upper, Start tenu + un
  bouton sur Akuma / Balrog redonne Shin Akuma / EX Balrog (la roulette passe sur Pièce / Select, sur la grille
  seulement). 0015 et 0017 ne servent qu'à la greffe du mode Arcade (rien ne change pour SFA3, Upper et Hyper).
- Cœurs Recalbox 10 (Raspberry Pi 3 armhf, Pi 4 / 5 aarch64), script d'installation et guide
  ([installation-recalbox](docs/guide/installation-recalbox.md)) ; pas encore essayés sur le matériel.
- Jeux inchangés : `scripts/construction` est identique à la v0.1.1, mêmes empreintes.

## v0.1.1 (2026-10-28)

- Traducteur v153 : Guy se figeait au milieu d'une figure de sa Bushin dans Hyper (index d'état écrasé avant un test de
  version), ce qui pouvait bloquer une manche indéfiniment. SFA3 et Upper sont inchangés ; le programme d'Hyper vaut
  maintenant `f3641d03` (construit depuis l'ISO, voix de SFA3) ou `a5f7fae0` (avec la table du rejeu).
- Lanceurs en une étape `construire.sh` / `construire.bat`.

## [Non publié]

### Préparation de la release publique v0.1 (2026-10-27)
- `hsfa_build.py`, étape `son_hyper` : module `ro9` corrigé et bloc `$E70000` de la redirection des voix d'Hyper
  régénérés depuis l'ISO (`gen_redirection.py` paramétrable, `ids_102.tsv`) ; avec la table du rejeu, le programme
  d'Hyper est celui de la v151 (`39985037`) et le zip contient le rejeu.
- Flux Ogg reproductibles (`-fflags +bitexact`) : deux constructions donnent les mêmes zips.
- Licences par composant (`NOTICE.md`, `patches/fbneo/LICENSE-FBNeo.txt`) ; README « Play in 3 steps » ; guide
  BradyGames : plus de citation ni de transcription.

### Modifié
- Réorganisation du dépôt : traducteur et chaîne dans `src/hsfa/`, chaînes de construction et de validation dans
  `scripts/`, patchs des forks dans `patches/`, documentation rangée en `docs/guide`, `architecture`, `reference`,
  `methodes`, `journal`, `rapports` ; époque PNACH dans `legacy/`.
- README réécrits (français et anglais) ; ce journal des modifications au format Keep a Changelog.

### Ajouté
- Musique d'Hyper en partitions : plan d'action ([PLAN-SON-HYPER](docs/rapports/PLAN-SON-HYPER.md)) et étude
  ([PARTITIONS-HYPER](docs/rapports/PARTITIONS-HYPER.md)). `tools/son-hyper/partitions/` : lecture des pilotes Z80
  v1.04/v1.05, bancs Z80 (QSound, CPS-1), appariement des variantes. Établi : le jeu de variantes A vient de Super SF2.
- `config.example.env`, `src/hsfa/hsfa_config.py` et `scripts/localiser.py` : chemins locaux par variables
  d'environnement, copie exécutable du dépôt.
- `requirements.txt` (numpy, capstone, pillow).
- `scripts/qualite/verifier_liens.py` et `verifier_imports.py` : liens de la documentation, compilation et imports
  de tous les scripts Python.
- Guides (démarrage, construction depuis l'ISO, Android, ROCKNIX), documents d'architecture, de référence et de
  méthode.

## 2026-10-11

### Corrigé
- Hyper : jauge de super du P2 sans plafond et plantage en TRAINING. Un `CMP` mémoire-mémoire était perdu (règle
  `CMPMM`). Confirmé sur console (§145).
- Upper : glitch du grand portrait au face-à-face. Le fichier de l'emplacement 4 attend que ses objets ne soient
  plus affichés : `BANC_LAT4` au banc, `HSFA_LAT4` dans le cœur (§146).

### Ajouté
- Hyper : voix de SFA1 et de SFA2 selon la version du perso, rejouées sur un 2ᵉ QSound à partir des données de
  l'ISO, au fork et dans le cœur FBNeo (§144-§145).
- Archives « tout dans le jeu » : le zip d'Hyper contient la musique en flux et les données du rejeu (§145).
- Voie B, préparation : scènes nommées, cœur à greffer mesuré, table de relogement A5, règle `$102` → `$116`,
  prototype de greffe sans non-résolu (§145).

## 2026-10-10

### Ajouté
- Construction depuis l'ISO de l'utilisateur (`hsfa_build.py`, `rom_iso.py`) et outils d'extraction : ROM programme
  identiques (md5) au banc, voie « ISO seule », zips déterministes (§143-§144).
- `valide_tout.sh` : validation complète après chaque correctif du traducteur (§143).
- Pilote FBNeo `sfa3hhsfa` : Hyper dans le cœur HSFA (§143).
- Lecteur de flux musique ADX (fork et cœur) : musiques absentes du Z80 lues dans le `Y_DATA.BIN` de l'ISO (§142).
- Décors : export exact de tous les décors de SFA3 en PSD, réimportation PSD → tuiles CPS2, import d'un décor de
  SFA2 dans SFA3 traduit (§142, §144).
- MAX : tout le contenu des 4 persos converti vers l'image d'Upper (code, données, frames, animations, voix) (§144).
- Cœurs ROCKNIX (RGB10X, aarch64), 4:3 et 16:9 (§144).
- Réorganisation des données, étape A : journal des conversions, oracle RAM traduction ↔ arcade (§142).

### Corrigé
- Super boule d'Akuma et de Dan (`TAILBR`), boules multi-coups de Sakura et de Rose (`LUIDN`) (§143).
- Upper : tuiles de décor manquantes sur 16 décors (tuiles 32×32 vides opaques) (§142).

### Modifié
- Stratégie : le produit final part d'Hyper, avec la couche Arcade d'Upper greffée (voie B) (§144).

## 2026-10-07

### Ajouté
- Cœur libretro FBNeo « HSFA » : SFA3 et Upper sans MAME, Android et Linux, 4:3 et 16:9 (§136, §139).
- Hyper au fork : banques propres, balayage des modes et des 113 versions (§133).
- Balayage des fins, outil permanent (§131).

### Corrigé
- Audits du « code perdu » : écritures de registre et de mémoire sans traduction, dans SFA3, Upper et Hyper
  (§132, §137, §138) ; régression des fins de SFA3 corrigée (§137).
- Zones de registres prêtés A8/D8 à sorties latérales (combat miroir) (§130).
- Code C du portage : aiguilleurs par table de longs (fin de match VERSUS d'Hyper) (§140).

## 2026-10-04

### Ajouté
- SFA3 : partie Arcade complète jusqu'au générique ; les 32 fins conformes à l'arcade ; modes console dans la durée
  (§110-§112).
- Fork MAME `sfa3hx` : ROM graphique de 128 Mo, codes d'objet sur 20 bits, blocs externes, une base par plan
  (§116, §120).
- Upper : au banc, puis jouable de bout en bout avec ses 40 fins ; ROM son hybride (§108-§128).
- Documentation : architecture des outils (`OUTILS.md`), carte des symboles de SFA3, index du journal (§117, §123).
- MAX : Eagle affiché dans Upper sur le fork (§129).

## 2026-10-02 au 2026-10-03

### Ajouté
- SFA3 jouable : boucle de jeu complète, menu des modes, écran de combat complet (§80-§101).
- Test des commandes contre la ROM arcade : 42/42 (§93, §97).
- Visualiseur d'état PS2 dans MAME (§89).
- Conversion des adresses de code par hachage : cadence turbo de l'arcade retrouvée (§98).

## 2026-09-26 au 2026-09-27

### Ajouté
- Preuve que l'Anthology est une recompilation statique 68000 → MIPS ; traducteur par idiomes, assembleur 68000,
  recette mémoire « cps2 » (§1-§58).
- Premier démarrage du SFA3 traduit dans MAME, noyau de tâches 68K reconstruit, attraction stable, son validé à
  l'oreille (§59-§79).
- Étude de SFA3 MAX (PSP) : format des persos et des frames, conversion des tuiles vers la CPS2.

## Époque PNACH (PCSX2), avant le 2026-09-26

Conservée dans [`legacy/`](legacy/README.md).

### Ajouté
- Mode Arcade pour Hyper Street Fighter Alpha : parcours d'adversaires CPU, continue, fin, en MIPS injecté.
- Widescreen 16:9 natif, géométrie juste (modèle en anneau du compositeur de décor), validé sur Hyper et Upper.
- Tout débloqué : patch d'octets.

### Inachevé
- Cross-stage (chaque perso dans son décor) : compositeur, tables et palettes cartographiés, décompresseur LZ porté
  en Python à l'octet près, approche par repointage du contexte de couche validée.
