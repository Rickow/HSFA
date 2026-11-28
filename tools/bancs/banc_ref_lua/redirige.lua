-- (banc_unique3, 22/11; idea of carte_occupation/lua/occupation_carte.lua) REDIRECTION of the bench layers: the drivers
-- load banc_mem / banc_plans / banc_sprites.lua with a path written in them (<workspace>/work/mame); when the bench runs
-- with other layers (BANC_REF_MAME_LUA: test of an installation in a copy), every dofile of RD_DE/<name> is redirected to
-- RD_VERS/<name>. Positive witness: one line per redirected load in RD_OUT. Then dofile(RD_SUITE).
local DE, VERS = os.getenv("RD_DE"), os.getenv("RD_VERS")
local f = os.getenv("RD_OUT") and io.open(os.getenv("RD_OUT"), "w")
local dofile0 = dofile
_G.dofile = function(p)
  if type(p) == "string" and string.sub(p, 1, #DE + 1) == DE .. "/" and string.match(p, "/banc_%w+%.lua$") then
    local q = VERS .. string.sub(p, #DE + 1)
    if f then f:write(p .. " -> " .. q .. "\n"); f:flush() end
    p = q
  end
  return dofile0(p)
end
dofile(os.getenv("RD_SUITE"))
