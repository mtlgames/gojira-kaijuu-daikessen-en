-- Log every resource load (id in A at $C0:8723, caller from the stack) and every decompression ($C0:884F source and end).
--   emu.py ... --script tools/re/reslog.lua
local mem = emu.memType.snesMemory
local function rd(a) return emu.read(a, mem) end
local function caller(depth)
  local s = emu.getState()
  local sp, out = s["cpu.sp"], {}
  for i = 0, depth - 1 do out[#out + 1] = string.format("%04X", rd(sp + 1 + i * 2) | rd(sp + 2 + i * 2) << 8) end
  return table.concat(out, " ")
end
L.on_exec(0xC08723, 0xC08723, function()
  L.log(string.format("f%d res %d stack %s", L.frame, emu.getState()["cpu.a"] & 0xFF, caller(3)))
end)
L.on_exec(0xC0884F, 0xC0884F, function()
  L.log(string.format("f%d lz from %02X%02X%02X stack %s", L.frame, rd(0x36), rd(0x35), rd(0x34), caller(3)))
end)
L.on_exec(0xC088D4, 0xC088D4, function()
  L.log(string.format("f%d lz end, %04X bytes", L.frame, emu.getState()["cpu.y"]))
end)
