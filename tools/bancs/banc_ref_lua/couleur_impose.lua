-- (banc_unique3, 22/11; copy of portraits_v2/harnais/force129.lua, generalized) IMPOSED COLOUR: writes $129 = CI_COULEUR
-- (and $103 = CI_ID if given) for the player CI_JOUEUR (1 or 2) at every frame between the validation of the version
-- ($3D bit 4 of that player) and the end of the selection scene (A5+4 = 2). RAM imposition (not an input): the colour
-- hook of the game may not run; use BOUTON_SEL for the real validation path. Line "IMPOSE frame" in CI_OUT at the first
-- write of each selection. Then dofile(CI_SUITE).
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local C = tonumber(os.getenv("CI_COULEUR") or "0", 16)
local ID = os.getenv("CI_ID") and tonumber(os.getenv("CI_ID"), 16)
local P = (os.getenv("CI_JOUEUR") == "2") and 0xFF8800 or 0xFF8400
local f = os.getenv("CI_OUT") and io.open(os.getenv("CI_OUT"), "w")
local k, actif = 0, false
emu.register_frame_done(function()
  k = k + 1
  if mem:read_u16(0xFF8004) == 2 and (mem:read_u8(P + 0x3D) & 0x10) ~= 0 then
    if not actif and f then f:write(string.format("IMPOSE %d $129 %02x -> %02x\n", k, mem:read_u8(P + 0x129), C)); f:flush() end
    actif = true
    mem:write_u8(P + 0x129, C); if ID then mem:write_u8(P + 0x103, ID) end
  else actif = false end
end)
dofile(os.getenv("CI_SUITE"))
