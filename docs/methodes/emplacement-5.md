# Slot 5: the HSFA bank (core patch 0036)

**Français : [emplacement-5.fr.md](emplacement-5.fr.md)**

## What it is

On PS2 an object carries a tile code **local** to a bank slot (bits 13-15 of the Y word of the raw object list). The
core (and the bench) translate it through the table of that slot (`HsfaEmplacements`, [coeur-fbneo](../architecture/coeur-fbneo.md) §5.1).
Slot 5 had no table: its tiles were removed. With patch 0036, the config key `commun_hsfa=<N>` gives slot 5 the table
`f<N>` of the archive.

The original games never emit slot 5 (measured on 22/11 over the parts of the graft's bench, with and without the
MAX characters: 85 endings, Arcade, VERSUS, CONTINUE, GAME OVER, P2, colours, stages; menus and attract mode only
partly; not played: Japanese, rare supers, secret endings, Dramatic Battle). Its 65,536 local codes are
therefore **separated from the original ones by construction**, whereas the "free" codes of a shared bank (f545, f351)
are only proven for one build: a code emitted out of table can move from one build to the next.

## Rule

- Slot 5 is for the objects **added** by the build: imported stage objects, menus, plates, option font, select
  previews: objects whose slot is a datum we write.
- **Never the HUD: a HUD object in slot 5 would slide with the stage in 16:9** (no HUD mark, see below). Nor any frame
  mixed with native records (type `$04`, HUD of Hyper and of the MAX characters):
  routing those would need a test on a native path (≈ 48 cycles per native tile, the reason why slot 5 was dropped in
  L2 of the MAX characters). The HUD stays in slot 1 (`plan2`).
- 16:9: slot 5 gets no HUD mark (patch 0023); in the stage-locked view (`stage`) it follows the scene, like slots 0,
  2-4 (right for stage objects; the menus are outside fights). An object of slot 5 that must stay fixed on screen
  DURING a fight in `stage` view would need the mark (one line): not done, to decide when such an object exists.

## How a build declares it

1. Tiles: placed by the build in `<construction>/decors_gfx/` + `plan.tsv` (as `fleches_menus.pose_gfx`), never in the
   repository.
2. Table and declaration: `emplacement5.pose(<construction>/banques_hx, {local code: global tile code})`
   (`tools/greffe-arcade/construction/ro9a41/greffe/etape3/emplacement5.py`) writes `banques_hx/f4000.bin` (one u32 per
   local code, little-endian, `$FFFFFFFF` = empty) and `banques_hx/emplacement5.txt` (one line `commun_hsfa=4000`).
   `N` = 4000: below 4096 (`HSFA_MAXFILE` of the core), outside the ISO files and the MAX banks (`38xx`).
3. Objects: bits 13-15 of Y = 5. For frame types `$00-$06` the slot is `$1A` of the object, ORed into Y:
   `MOVE.W #$A000,$1A(A6)` on an object of ours (proven on the arrow of the version list, 22/11: `$1A` is reset by
   the game when the phase ends). Other frame types: to be read per type before use.
4. Archive: `paquet_fbneo.py` (`emplacement5()`) reads the declaration, adds `commun_hsfa=<N>` to the `config` entry
   and requires `f<N>` (`HSFA_STRICT`). Without the file, `hsfa_tab.bin` is identical to the byte.
5. Bench: `banc_sprites.lua` takes `N` from `BANC_COMMUN_HSFA`, else from `banques_hx/emplacement5.txt` (the bench runs
   read the tables of the build: nothing to add to `banc_ref`). The declaration and `f<N>` enter the build's fingerprint.

## Older cores

A core without 0036 ignores the key: slot-5 objects are not drawn (removed like any tile without an entry), nothing
else changes, no crash, states fine (checked on the published cores of 12/11b). An archive that uses slot 5 must
therefore ship with cores that have 0036.
