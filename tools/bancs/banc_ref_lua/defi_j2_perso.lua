-- (prepub_decors, 24/11, P3 de la relecture E3) defi_j2_perso.lua : 2e JOUEUR QUI DÉFIE en cours d'Arcade, AVEC UN PERSO ET
-- UNE VERSION CHOISIS (DEFI_PERSO, format de tournee_arcade_menu : "0a.Z2" = M. Bison ZERO 2), par les ENTRÉES de J2
-- (curseur de la grille, colonne de version, bouton) : le décor du défi suit alors la RÈGLE D4 du jeu (challenger : T_D4 de
-- l'id étendu, sans forçage). COPIE adaptée de banc_unique/lua/defi_j2.lua (pièce, « 2 Players Start » serrés sur l'état
-- DEFI_ETAT) et de la sélection de banc_unique/lua/tournee_arcade_menu.lua (GRILLE, VERS, chemin, colonne ; joueur 2).
-- Enveloppe : charge LUA_BASE_D (graine_pc.lua -> tournee). Journal DEFI_OUT : « DEFI image etat », « SEL2 image et x y
-- $5C » à chaque changement d'état de la sélection de J2, puis une ligne toutes les 10 images (etat, J2 $103).
dofile(os.getenv("LUA_BASE_D"))
local cpu = manager.machine.devices[":maincpu"]; local mem = cpu.spaces["program"]
local ports = manager.machine.ioport.ports
local IMG = tonumber(os.getenv("DEFI_IMG") or "500")
local COIN = tonumber(os.getenv("DEFI_COIN") or "400")
local E = {}; for x in string.gmatch(os.getenv("DEFI_ETAT") or "2 4 2", "%x+") do E[#E + 1] = tonumber(x, 16) end
local fd = io.open(os.getenv("DEFI_OUT"), "w")
local im, debut = 0, nil
local FRAPPE = os.getenv("DEFI_FRAPPE") == "1"
local function pose(n, v) for _, pt in pairs(ports) do for fn, fl in pairs(pt.fields) do if fn == n then fl:set_value(v) end end end end
local function u8(a) return mem:read_u8(a) end
local function u16(a) return mem:read_u16(a) end
-- grille et versions : copies de tournee_arcade_menu.lua (banc_unique3)
local GRILLE = {0xff,0xff,0xa6,0x0a,0x67,0xff,0xff,0xff,0xff,0x20,0x03,0x04,0x0b,0x21,0xff,0xff,0x22,0x0c,0x07,0x1a,0x08,0x02,0x17,0x3f,0x00,0x18,0x1b,0x1d,0x1c,0x19,0x01,0x3f,0x1e,0x0f,0x06,0x16,0x05,0x10,0x1f,0x3f,0xff,0x23,0x0e,0x0d,0x11,0x15,0xff,0xff,0xff,0xff,0x69,0x09,0xa8,0xff,0xff,0xff,0xff,0xff,0x3f,0x3f,0x3f,0xff,0xff,0xff}
local VERS = {0x30,0x40,0x60,0x00,0x31,0x41,0x61,0x01,0x32,0x42,0x62,0x02,0x33,0x43,0x63,0x03,0x34,0x44,0x64,0x04,0x35,0x45,0x65,0x05,0x36,0x46,0x66,0x06,0x37,0x47,0x67,0x07,0x38,0x48,0x68,0x08,0x39,0x49,0x69,0x09,0x3a,0x4a,0x6a,0x0a,0x3b,0x4b,0x6b,0x0b,0x3c,0x4c,0x6c,0x0c,0x4d,0x6d,0x0d,0xff,0x4e,0x6e,0x0e,0xff,0x4f,0x6f,0x0f,0xff,0x50,0x70,0x10,0xff,0x51,0x71,0x11,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0x15,0xff,0xff,0xff,0x7e,0x16,0xff,0xff,0x57,0x77,0x17,0xff,0x18,0xff,0xff,0xff,0x19,0xff,0xff,0xff,0x1a,0xff,0xff,0xff,0x1b,0xff,0xff,0xff,0x1c,0xff,0xff,0xff,0x1d,0xff,0xff,0xff,0x1e,0xff,0xff,0xff,0x1f,0xff,0xff,0xff,0x20,0xff,0xff,0xff,0x21,0xff,0xff,0xff,0x22,0xff,0xff,0xff,0x23,0xff,0xff,0xff,0x32,0x42,0x62,0x02,0x15,0xff,0xff,0xff}
local spec = {base = 0, fam = "Z3"}
do
  local f = {}
  for x in string.gmatch(os.getenv("DEFI_PERSO") or "0a.Z2", "[^.]+") do f[#f + 1] = x end
  spec.base = tonumber(f[1], 16); spec.fam = f[2] or "Z3"
end
local function famille(id)
  if id < 0x30 then return "Z3" elseif id < 0x40 then return "Z" elseif id < 0x60 then return "Z2" else return "A" end
end
local function colonne(s)
  for c = 0, 3 do
    local id = VERS[s.base * 4 + c + 1]
    if id ~= 0xff and famille(id) == s.fam then return c end
  end
  return nil
end
local DIRS = {{"Right", 1, 0}, {"Left", -1, 0}, {"Down", 0, 1}, {"Up", 0, -1}}
local function pas(x, y, dx, dy, j)
  for _ = 1, 8 do
    x = (x + dx) & 7; y = (y + dy) & 7
    local c = GRILLE[y * 8 + x + 1]
    if c ~= 0x3f then
      if (c >> (6 + j)) & 1 == 1 then return nil end
      return x, y
    end
  end
  return nil
end
local function chemin(x0, y0, base, j)
  local vu, file = {[y0 * 8 + x0] = "ici"}, {{x0, y0}}
  local i = 1
  while i <= #file do
    local x, y = file[i][1], file[i][2]; i = i + 1
    if GRILLE[y * 8 + x + 1] & 0x3f == base then
      local k = y * 8 + x
      while vu[k] ~= "ici" and vu[k][2] ~= y0 * 8 + x0 do k = vu[k][2] end
      return vu[k] == "ici" and nil or vu[k][1]
    end
    for _, d in ipairs(DIRS) do
      local nx, ny = pas(x, y, d[2], d[3], j)
      if nx and not vu[ny * 8 + nx] then vu[ny * 8 + nx] = {d[1], y * 8 + x}; file[#file + 1] = {nx, ny} end
    end
  end
  return nil
end
local P = 0xFF8800                       -- J2
local CTRL = {"P2 Up", "P2 Down", "P2 Left", "P2 Right", "P2 Button 1"}
local et_dern = -1
local function selection_j2()
  local v = {}
  local et = u8(P + 5)
  if et ~= et_dern then
    fd:write(string.format("SEL2 %d et %x x %d y %d v %02x\n", im, et, u16(P + 0x12) & 7, u16(P + 0x16) & 7, u8(P + 0x5C))); fd:flush()
    et_dern = et
  end
  if et == 0 then
    local d = chemin(u16(P + 0x12) & 7, u16(P + 0x16) & 7, spec.base, 1)
    if d then if im % 8 < 3 then v["P2 " .. d] = 1 end
    elseif im % 16 >= 8 and im % 16 < 11 then v["P2 Button 1"] = 1 end
  elseif et == 2 then
    local c = colonne(spec) or 0
    if u8(P + 0x5C) ~= c then if im % 8 < 3 then v["P2 Down"] = 1 end
    elseif im % 16 >= 8 and im % 16 < 11 then v["P2 Button 1"] = 1 end
  elseif et == 4 or et == 6 or et == 8 or et == 0xA then
    if im % 8 < 3 then v["P2 Button 1"] = 1 end
  end
  for _, n in ipairs(CTRL) do pose(n, v[n] or 0) end
end
emu.register_frame_done(function()
  im = im + 1
  local a0, a4, a8 = mem:read_u16(0xFF8000), mem:read_u16(0xFF8004), mem:read_u16(0xFF8008)
  if im >= COIN and im < COIN + 120 then pose("Coin 2", ((im - COIN) % 30) < 4 and 1 or 0) end
  local vise = a0 == E[1] and a4 == E[2] and a8 == E[3]
  if not debut and im >= IMG and vise then
    debut = im; fd:write(string.format("DEFI %d etat %04x %04x %04x\n", im, a0, a4, a8)); fd:flush() end
  if debut and vise and im < debut + 600 then pose("2 Players Start", ((im - debut) % 6) < 3 and 1 or 0) end
  if debut and im >= debut + 60 and im < debut + 4000 and a0 == 2 and a4 == 2 then selection_j2() end
  -- DEFI_FRAPPE=1 : en combat (A5+4 = 4, A5+8 = 6), J2 avance vers J1 et frappe (défaite de J1 avec PERDRE_ETAPE / PERDRE_J2)
  if FRAPPE and debut and a0 == 2 and a4 == 4 and a8 == 6 then
    local av = (u16(0xFF8812) < u16(0xFF8412)) and "P2 Right" or "P2 Left"
    local t = im % 40
    pose("P2 Right", 0); pose("P2 Left", 0)
    if t < 10 then pose(av, 1) end
    pose("P2 Button 3", (t >= 7 and t < 10) and 1 or 0)
  end
  if debut and im < debut + 4000 and im % 10 == 0 then
    fd:write(string.format("img %d etat %04x %04x %04x J2 $101=%02x $103=%02x\n", im, a0, a4, a8, mem:read_u8(0xFF8801), mem:read_u8(0xFF8903))); fd:flush()
  end
end)
