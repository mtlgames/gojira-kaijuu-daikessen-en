-- Log the first execution of every PC in LO..HI with its M/X widths, for trace65816.py --exec (code reached only through
-- RAM pointers or RTS tricks, which static tracing can't follow).
--   emu.py ... --script tools/re/execlog.lua [--var XLO=0xC00000 --var XHI=0xC1FFFF]
-- Writes <out>/exec.txt: "C0104B mX" per line (lower case = 8-bit).
local seen, buf = {}, {}
L.on_exec(XLO or 0xC00000, XHI or 0xC1FFFF, function(addr)
  if seen[addr] then return end
  seen[addr] = true
  local ps = emu.getState()["cpu.ps"]
  buf[#buf + 1] = string.format("%06X %s%s", addr, ps & 0x20 ~= 0 and "m" or "M", ps & 0x10 ~= 0 and "x" or "X")
end)
L.on_frame(function(n)
  if n % 60 == 0 then L.write_file("exec.txt", table.concat(buf, "\n") .. "\n") end
end)
