-- (banc_unique3, 22/11; idea of decors_e2/lua/sonde_e2.lua + outils/cmp_sondes.py) CADENCE of a part, for the quick gate
-- (--porte): one line per frame "F frame A5+0 A5+4 A5+8 A5+C $FF7E10 $FF7E11 $804200 $804202 $804204" in CA_OUT (states,
-- flags, plane bases; no PC); the bench compares candidate and reference frame by frame (first different frame).
-- Read only; then dofile(CA_SUITE).
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local f = io.open(os.getenv("CA_OUT"), "w")
local k = 0
emu.register_frame_done(function()
  k = k + 1
  f:write(string.format("F %d %x %x %x %x %x %x %x %x %x\n", k, mem:read_u16(0xFF8000), mem:read_u16(0xFF8004), mem:read_u16(0xFF8008),
    mem:read_u16(0xFF800C), mem:read_u8(0xFF7E10), mem:read_u8(0xFF7E11), mem:read_u16(0x804200), mem:read_u16(0x804202), mem:read_u16(0x804204)))
end)
emu.add_machine_stop_notifier(function() f:write(string.format("FIN_CADENCE %d\n", k)); f:close() end)
dofile(os.getenv("CA_SUITE"))
