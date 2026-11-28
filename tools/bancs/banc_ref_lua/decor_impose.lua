-- (banc_unique2, 21/11) decor_impose.lua: option --decor XX of the single bench (stages E2, plan
-- decors_proto/PLAN_E2_ro9a45.md, B0: "the bench imposes the stage AFTER the entry stub"). Wrapper: DI_BASE = Lua of
-- the part, run at the end.
-- WRITE tap on byte $FF7E10 (flag "Upper stage", set at the end of vs_decor / d4_vs): during a game (A5+0 = 2,
-- A5+4 ~= 0), each write of the game to $FF7E10 becomes DI_DRAPEAU (hex, default 1) and word $100(A5) ($FF8100)
-- gets DI_DECOR (hex); DI_174=1: $174(A5) ($FF8174) too (as banc_decor_cam.lua does).
-- Log DI_OUT: "IMPOSE frame pc=... ecrit=XX decor_avant=YYYY" on each imposition (the bench verdict needs at least
-- one line). No other write; no -state.
local cpu = manager.machine.devices[":maincpu"]; local mem = cpu.spaces["program"]
local DEC = tonumber(os.getenv("DI_DECOR"), 16)
local DRAP = tonumber(os.getenv("DI_DRAPEAU") or "1", 16)
local D174 = os.getenv("DI_174") == "1"
local fdi = io.open(os.getenv("DI_OUT"), "w")
local ndi = 0
emu.register_frame_done(function() ndi = ndi + 1 end)
_G.DI_TAP = mem:install_write_tap(0xFF7E10, 0xFF7E11, "di_7e10", function(o, d, m)
  if m & 0xff00 == 0 or mem:read_u16(0xFF8000) ~= 2 or mem:read_u16(0xFF8004) == 0 then return end
  local avant = mem:read_u16(0xFF8100)
  mem:write_u16(0xFF8100, DEC)
  if D174 then mem:write_u16(0xFF8174, DEC) end
  fdi:write(string.format("IMPOSE %d pc=%06x ecrit=%02x decor_avant=%04x\n", ndi, cpu.state["PC"].value & 0xffffff, (d >> 8) & 0xff, avant))
  fdi:flush()
  return (d & 0x00ff) | (DRAP << 8)
end)
dofile(os.getenv("DI_BASE"))
