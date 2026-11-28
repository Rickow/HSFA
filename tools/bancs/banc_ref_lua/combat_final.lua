-- (banc_unique2, 21/11) combat_final.lua: part "final" of the single bench (banc_ref.py). Wraps an Arcade tour
-- (CF_SUITE = base Lua, run at the end); taken from yun_bison/harnais/intro_bison.lua (21/11).
-- Log CF_OUT:
--   "frame sc A5+0 A5+4 A5+8 A5+C | J1 .. | J2 .. | etape .. | J3 .. | J4 .." on each change (J: +1 +5 +$102 +$103);
--   "EN6 frame $13E $147 $132 $133 $C0C8" at the ENTRY of the final battle scene: J2 = boss CF_BOSS (+$103), J2 active
--   (+1), A5+4 = 4, A5+8 = 6 (A5+8 = 4 is the VS screen, not the scene);
--   "SNAPCF k frame": snapshots at EN6 + k * CF_PAS (k = 0 .. CF_N - 1), aligned on the scene (two builds whose scene
--   entry is shifted compare snapshot by snapshot); "FIN_CF frame", then MAME exits (CF_ARRET=0: it does not).
-- PC taps (CF_PCS="pc,pc", hex, opcodes space) from EN6 to the last snapshot: "PC frame pc D0 D1 D2 A0 A1 A4 A6 (A0)
-- J1id" in CF_PRISES (at most CF_PCN = 200 lines; not compared by the bench); a tap on an opcode also fires on
-- prefetch (yun_bison, 21/11): read it as a LIKELY pass.
-- Read only (no write to the game). No -state.
local cpu = manager.machine.devices[":maincpu"]; local mem = cpu.spaces["program"]
local ops = cpu.spaces["opcodes"] or mem
local f = io.open(os.getenv("CF_OUT"), "w")
local PAS = tonumber(os.getenv("CF_PAS") or "4"); local NS = tonumber(os.getenv("CF_N") or "75")
local BOSS = tonumber(os.getenv("CF_BOSS") or "0a", 16)
local ARRET = os.getenv("CF_ARRET") ~= "0"
local n, last, en6, ns, fin = 0, "", nil, 0, nil
local function u8(a) return mem:read_u8(a) end
local function u16(a) return mem:read_u16(a) end
local function st_j(b) return string.format("%02x %02x %02x %02x", u8(b + 1), u8(b + 5), u8(b + 0x102), u8(b + 0x103)) end
local fp, np, PCN = nil, 0, tonumber(os.getenv("CF_PCN") or "200")
_G.CF_TAPPC = {}
if (os.getenv("CF_PCS") or "") ~= "" then
  fp = io.open(os.getenv("CF_PRISES"), "w")
  for x in string.gmatch(os.getenv("CF_PCS"), "%x+") do
    local pc = tonumber(x, 16)
    _G.CF_TAPPC[#_G.CF_TAPPC + 1] = ops:install_read_tap(pc, pc + 1, "cf_pc" .. x, function(o, d, m)
      if o ~= pc or not en6 or fin or np >= PCN then return end
      local function r(nm) return cpu.state[nm].value end
      local a0 = r("A0") & 0xffffff
      np = np + 1
      fp:write(string.format("PC %d %06x D0=%08x D1=%08x D2=%08x A0=%06x A1=%06x A4=%06x A6=%06x (A0)=%02x J1id=%02x%02x\n", n, pc,
        r("D0"), r("D1"), r("D2"), a0, r("A1") & 0xffffff, r("A4") & 0xffffff, r("A6") & 0xffffff, u8(a0), u8(0xFF8502), u8(0xFF8503)))
      fp:flush()
    end)
  end
end
emu.register_frame_done(function()
  n = n + 1
  if fin then
    if ARRET and n >= fin + 2 then manager.machine:exit() end
    return
  end
  local p4, p8 = u16(0xFF8004), u16(0xFF8008)
  local st = string.format("sc %04x %04x %04x %04x | J1 %s | J2 %s | etape %04x | J3 %s | J4 %s",
    u16(0xFF8000), p4, p8, u16(0xFF800C), st_j(0xFF8400), st_j(0xFF8800), u16(0xFF8114), st_j(0xFF8C00), st_j(0xFF9000))
  if st ~= last then f:write(string.format("%6d %s\n", n, st)); f:flush(); last = st end
  if not en6 and u8(0xFF8903) == BOSS and u8(0xFF8801) ~= 0 and p4 == 4 and p8 == 6 then
    en6 = n
    f:write(string.format("EN6 %d $13E=%02x $147=%02x $132=%02x $133=%02x $C0C8=%02x\n", n, u8(0xFF813E), u8(0xFF8147),
      u8(0xFF8132), u8(0xFF8133), u8(0xFF40C8)))
  end
  if en6 and (n - en6) % PAS == 0 and ns < NS then
    manager.machine.video:snapshot()
    f:write(string.format("SNAPCF %d %d\n", ns, n)); ns = ns + 1
    if ns >= NS then fin = n; f:write(string.format("FIN_CF %d\n", n)); f:flush() end
  end
end)
dofile(os.getenv("CF_SUITE"))
