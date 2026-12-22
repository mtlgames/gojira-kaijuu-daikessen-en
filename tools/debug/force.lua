-- Recon warp: when execution first reaches AT (default $C0:8110, just after the title screen ends), write FORCE into WRAM
-- and, with GOTO, continue at that address in bank $C0.
--   emu.py ... --script tools/debug/force.lua --var "FORCE=[[0EA2=3 0EA3=2 0EAC=8]]" [--var GOTO=0x809F] [--var AT=0xC08110]
-- HOLD=[[1234=56 ..]] rewrites those bytes every frame from then on.
local function pokes(s)
  local t = {}
  for a, v in (s or ""):gmatch("(%x+)=(%x+)") do t[#t + 1] = { 0x7E0000 + tonumber(a, 16), tonumber(v, 16) } end
  return t
end
local once, hold, fired = pokes(FORCE), pokes(HOLD), false
local mem = emu.memType.snesMemory
L.on_exec(AT or 0xC08110, AT or 0xC08110, function()
  if fired then return end
  fired = true
  for _, p in ipairs(once) do emu.write(p[1], p[2], mem) end
  if GOTO then emu.setState({ ["cpu.pc"] = GOTO }) end
  L.log("forced at frame " .. L.frame)
end)
L.on_frame(function()
  if fired then for _, p in ipairs(hold) do emu.write(p[1], p[2], mem) end end
end)
