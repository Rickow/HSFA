-- (banc_unique3, 22/11; copy of portraits_v2/harnais/sonde_pile.lua) STACK of the 16 tasks ($660000 + n x $380, n = 0..15;
-- the stack of task n goes down from $660000 + (n + 1) x $380): lowest address written in each block during the whole
-- part -> remaining margin (bytes between the bottom of the block and that address). File PT_OUT (rewritten every 300
-- frames and at the end; last line "FIN_PILE frame"); then dofile(PT_SUITE). Read only.
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local B, N, T = 0x660000, 16, 0x380
local bas = {}; for n = 0, N - 1 do bas[n] = B + (n + 1) * T end
local fr = 0
_G.tap_pile_b3 = mem:install_write_tap(B, B + N * T - 1, "pile_b3", function(off, data, mask)
  local n = (off - B) // T
  if off < bas[n] then bas[n] = off end
end)
local function ecrit()
  local f = io.open(os.getenv("PT_OUT"), "w")
  if not f then return end
  for n = 0, N - 1 do
    f:write(string.format("tache %2d bloc $%06x-$%06x plus bas $%06x marge %d\n", n, B + n * T, B + (n + 1) * T - 1, bas[n], bas[n] - (B + n * T)))
  end
  f:write(string.format("FIN_PILE %d\n", fr))
  f:close()
end
emu.register_frame_done(function() fr = fr + 1; if fr % 300 == 0 then ecrit() end end)
emu.add_machine_stop_notifier(ecrit)
dofile(os.getenv("PT_SUITE"))
