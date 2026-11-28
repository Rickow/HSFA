-- decor_journal.lua -- single bench (banc_ref): "stage played per match" line, one line per match entry in DJ_OUT (requested /
-- played stage, flag $FE10, family $FE12, VERSUS flag, J2); observation only (write tap on $FF7E10), wraps DJ_SUITE.
-- (prepub_decors, 24/11, relecture E3 : « décor joué par match ») decor_journal.lua : OBSERVATION seule (aucune écriture,
-- aucun état), enrobe la Lua de la partie (DJ_SUITE, lancée à la fin). Prise d'ÉCRITURE sur l'octet $FF7E10 (drapeau du
-- décor, posé par les talons d'entrée de match vs_decor (Arcade) et d4_vs (VERSUS)) : à la 1re écriture d'une image, on
-- note le décor DEMANDÉ avant le repli ($100(A5) = $FF8100 et $174(A5) = $FF8174, que le talon n'a pas encore réécrits)
-- et le PC ; à la fin de l'image, le décor JOUÉ ($100), le drapeau ($FE10 : 0 Hyper, 1 Upper, $80 importé), la famille
-- ($FE12), le drapeau VERSUS ($FE11), J2 ($903(A5)) et les valeurs écrites dans l'image. Une ligne par entrée de match :
--   DECOR <image> pc=<pc> demande100=<$100> demande174=<$174> joue=<$100> drapeau=<FE10> famille=<FE12> vs=<FE11> j2=<id> ecrit=<v,...> etat=<A5+0>
-- Sortie DJ_OUT (decors_joues.txt, fichier non comparé du banc). Une prise ne change pas l'émulation.
local cpu = manager.machine.devices[":maincpu"]; local mem = cpu.spaces["program"]
local fdj = io.open(os.getenv("DJ_OUT"), "w")
-- The entry stub runs at every frame of the VS scene : consecutive frames with the same result (pc, played stage, flags,
-- J2) make ONE entry (first frame, its requested stage) ; etat = A5+0 ($FF8000 : 2 = game).
local ndj, att, dern_n, dern_t = 0, nil, -10, ""
emu.register_frame_done(function()
  ndj = ndj + 1
  if att then
    local t = string.format("pc=%06x joue=%02x drapeau=%02x famille=%02x vs=%02x j2=%02x", att.pc, mem:read_u16(0xFF8100),
      mem:read_u8(0xFF7E10), mem:read_u8(0xFF7E12), mem:read_u8(0xFF7E11), mem:read_u8(0xFF8903))
    if att.n ~= dern_n + 1 or t ~= dern_t then
      fdj:write(string.format("DECOR %d pc=%06x demande100=%02x demande174=%02x joue=%02x drapeau=%02x famille=%02x vs=%02x j2=%02x ecrit=%s etat=%x\n",
        att.n, att.pc, att.d100, att.d174, mem:read_u16(0xFF8100), mem:read_u8(0xFF7E10), mem:read_u8(0xFF7E12),
        mem:read_u8(0xFF7E11), mem:read_u8(0xFF8903), table.concat(att.w, ","), att.etat))
      fdj:flush()
    end
    dern_n, dern_t = att.n, t
    att = nil
  end
end)
_G.DJ_TAP = mem:install_write_tap(0xFF7E10, 0xFF7E11, "dj_7e10", function(o, d, m)
  if m & 0xff00 == 0 then return end
  if not att then
    att = {n = ndj, pc = cpu.state["PC"].value & 0xffffff, d100 = mem:read_u16(0xFF8100), d174 = mem:read_u16(0xFF8174), w = {},
           etat = mem:read_u16(0xFF8000)}
  end
  att.w[#att.w + 1] = string.format("%02x", (d >> 8) & 0xff)
end)
dofile(os.getenv("DJ_SUITE"))
