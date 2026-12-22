-- HiROM: log each distinct (PC, 256-byte ROM page) data read between frames FROM..TO, with registers, from the whole of
-- banks $C0-$FF (the skill's snes_romreads.lua only watches $8000-$FFFF of each bank, so it misses half of a HiROM game).
--   emu.py ... --script tools/re/romreads.lua --var FROM=1828 --var TO=1900 [--var RLO=0xC00000 --var RHI=0xFFFFFF]
local from, to, seen = FROM or 0, TO or math.huge, {}
local function hook(addr, value)
  if L.frame < from or L.frame > to then return end
  local s = emu.getState()
  local pc = (s["cpu.k"] << 16) | s["cpu.pc"]
  local key = pc * 65536 + ((addr & 0x3FFFFF) >> 8)
  if seen[key] then return end
  seen[key] = true
  L.log(string.format("f%d pc=%06X read %06X=%02X A=%04X X=%04X Y=%04X DB=%02X", L.frame, pc,
    0xC00000 | (addr & 0x3FFFFF), value, s["cpu.a"], s["cpu.x"], s["cpu.y"], s["cpu.dbr"]))
end
emu.addMemoryCallback(L.safe(hook), emu.callbackType.read, RLO or 0xC00000, RHI or 0xFFFFFF,
  emu.cpuType.snes, emu.memType.snesMemory)
for bank = 0x80, 0xBF do
  emu.addMemoryCallback(L.safe(hook), emu.callbackType.read, (bank << 16) | 0x8000, (bank << 16) | 0xFFFF,
    emu.cpuType.snes, emu.memType.snesMemory)
end
for bank = 0x00, 0x3F do
  emu.addMemoryCallback(L.safe(hook), emu.callbackType.read, (bank << 16) | 0x8000, (bank << 16) | 0xFFFF,
    emu.cpuType.snes, emu.memType.snesMemory)
end
