-- smoke test: run some frames, tap START, screenshot, dump a few IO regs
local frame = 0
local out = os.getenv("SHOT_DIR") or "."
callbacks:add("frame", function()
  frame = frame + 1
  if frame == 120 then emu:addKey(C.GBA_KEY.START) end
  if frame == 124 then emu:clearKey(C.GBA_KEY.START) end
  if frame == 240 then
    emu:screenshot(out .. "/probe.png")
    console:log(string.format("DISPCNT=%04x TM0=%04x DMA1CNT=%04x", emu:read16(0x04000000), emu:read16(0x04000102), emu:read16(0x040000C6)))
    os.exit(0)
  end
end)
