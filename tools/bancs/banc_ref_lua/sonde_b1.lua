-- sonde_b1.lua -- single bench probe (--sonde): draw stub ($FF7E20-23), scenes, plane bases (B1_BASES=1); B1_NUL=1 keeps both
-- lives at $90 in fights on stage B1_NUL_DECOR (default 64): rounds drawn on time (challenge without a winner). Wraps SONDE_SUITE.
-- (prepub_decors2, 28/11, B1 de RELECTURE_DELTA) sonde_b1.lua : sonde du banc (--sonde ; SONDE_SUITE, SONDE_OUT).
-- OBSERVATION, sauf B1_NUL. (1) Talon du tirage (stub_tirage, sites 1 et 2) : chaque écriture de $FF7E20-$FF7E23
-- (TIR_NONZ3 = 0 en tête du talon, TIR_ID = $103, NONZ3 = 1) est notée avec A1 et $103 / $116 / $117 de A1, $AD et $114
-- (adresse-indépendant : aucune adresse d'image). (2) Scènes : chaque changement de A5+0/4/8/C. (3) B1_BASES=1 : écritures
-- des bases des plans $804200-5 et du drapeau $FF7E10 (copie de prepub_decors/lua/sonde_bases.lua). (4) B1_NUL=1 (ÉCRIT
-- en RAM) : en combat sur le décor B1_NUL_DECOR (défaut 64), vies de J1 et J2 remises à $90 à chaque image : aucun K.O.,
-- fin de chaque manche au temps à vies égales (manche nulle).
local cpu = manager.machine.devices[":maincpu"]; local mem = cpu.spaces["program"]
local f = io.open(os.getenv("SONDE_OUT"), "w")
local n = 0
local NUL = os.getenv("B1_NUL") == "1"
local NUL_D = tonumber(os.getenv("B1_NUL_DECOR") or "64", 16)
local function etat() return string.format("%04x %04x %04x %04x", mem:read_u16(0xFF8000), mem:read_u16(0xFF8004), mem:read_u16(0xFF8008), mem:read_u16(0xFF800C)) end
local dern, nul_n = "", 0
-- registered AFTER dofile(SONDE_SUITE) (end of file) : runs after the part's Lua, its life writes win (B1_NUL)
local function image()
  n = n + 1
  local e = etat()
  if e ~= dern then
    f:write(string.format("SCENE %d %s decor=%04x J1 $103=%02x vie=%04x J2 $103=%02x vie=%04x $114=%04x\n", n, e, mem:read_u16(0xFF8100),
      mem:read_u8(0xFF8503), mem:read_u16(0xFF8450), mem:read_u8(0xFF8903), mem:read_u16(0xFF8850), mem:read_u16(0xFF8114)))
    f:flush(); dern = e
  end
  if NUL and mem:read_u16(0xFF8000) == 2 and mem:read_u16(0xFF8004) == 4 and mem:read_u16(0xFF8008) == 6
     and mem:read_u16(0xFF8100) == NUL_D then
    for _, a in ipairs({0xFF8450, 0xFF8452, 0xFF8850, 0xFF8852}) do mem:write_u16(a, 0x90) end
    nul_n = nul_n + 1
    if nul_n % 600 == 1 then f:write(string.format("NUL %d (%d images)\n", n, nul_n)); f:flush() end
  end
end
_G.B1_TIR = mem:install_write_tap(0xFF7E20, 0xFF7E23, "b1_tir", function(o, d, m)
  local a1 = cpu.state["A1"].value & 0xffffff
  for k = 0, 1 do
    if (m >> (8 * (1 - k))) & 0xff ~= 0 then
      local adr = (o & ~1) + k
      f:write(string.format("TIR %d pc=%06x %06x=%02x A1=%06x $103=%02x $116=%02x $117=%02x $AD=%02x $114=%04x scene %s\n", n,
        cpu.state["PC"].value & 0xffffff, adr, (d >> (8 * (1 - k))) & 0xff, a1, mem:read_u8(a1 + 0x103), mem:read_u8(a1 + 0x116),
        mem:read_u8(a1 + 0x117), mem:read_u8(0xFF80AD), mem:read_u16(0xFF8114), etat()))
    end
  end
  f:flush()
end)
if os.getenv("B1_BASES") == "1" then
  _G.B1_SB1 = mem:install_write_tap(0x804200, 0x804205, "b1_bases", function(o, d, m)
    f:write(string.format("BASE %d pc=%06x reg=%x val=%04x scene %s fe10=%02x\n", n, cpu.state["PC"].value & 0xffffff, o - 0x804200, d, etat(), mem:read_u8(0xFF7E10)))
    f:flush()
  end)
  _G.B1_SB2 = mem:install_write_tap(0xFF7E10, 0xFF7E11, "b1_fe10", function(o, d, m)
    if m & 0xff00 == 0 then return end
    f:write(string.format("FE10 %d pc=%06x ecrit=%02x scene %s\n", n, cpu.state["PC"].value & 0xffffff, (d >> 8) & 0xff, etat()))
    f:flush()
  end)
end
f:write("sonde_b1 nul=" .. tostring(NUL) .. "\n"); f:flush()
dofile(os.getenv("SONDE_SUITE"))
emu.register_frame_done(image)
