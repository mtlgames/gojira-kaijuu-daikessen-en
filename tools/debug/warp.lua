-- Debug warp: from a cold boot to any screen of the game by scene name (the names: tools/debug/scenes.tsv).
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='moves_mothra'" --frames 1800
--   scene_states.py regen (python -X utf8 tools/debug/regen.py) also passes SCENE_FLAG/SCENE_VAL: then the run ends as
--   soon as the scene's steps are done, and SCENE_OK needs both that RAM byte and the screen's own resources (`need`),
--   loaded after the warp. Without SCENE_FLAG the game goes on, so --shot-every shows what follows (STOP=1 ends it).
--   --var GOD=1 keeps player 1's health up in a fight (WIN=1 empties player 2's instead). Without SCENE these are the
--   playtester's cheats (play.py --script); PAD2=1: on the VS select screen, player 1's L is player 2's A.
-- How it works: the main loop starts the logos and the title screen at $C0:80DA. The hook there writes the mode variables
-- and moves the PC to the branch that runs the wanted mode (docs/re/engine.md); then a coroutine waits on RAM and
-- presses buttons.
local mem = emu.memType.snesMemory
local function peek(a) return emu.read(0x7E0000 + a, mem) end
local function poke(a, v) emu.write(0x7E0000 + a, v, mem) end

local MODE, LEVEL, CHOSEN, ENEMY, BEATEN, STAGE_NO, SECRET = 0x0EA2, 0x0EA3, 0x0EA4, 0x0EB0, 0x0EAD, 0x0EAC, 0x0EA1
local P1, P2, STAGE, CPU1, CPU2 = 0x0566, 0x0568, 0x0542, 0x0EB2, 0x0EB4
local VS1, VS2, VS_STAGE, VS_STEP, CODES = 0x0EA7, 0x0EA9, 0x0EAA, 0x1CE0, 0x0EAE
local HP1, HP2, FIGHTING, WINS1, WINS2, TIME = 0x05E8, 0x05EA, 0x0541, 0x0564, 0x0565, 0x053D
local TITLE_READY, STAFF_PAGE, ROUND_RESULT = 0x0EED, 0x1DBC, 0x0539
-- Where to enter the main loop: mode dispatch, VS fight, normal fight, attract fight, after a lost fight.
local MAIN, VS_FIGHT, NORMAL_FIGHT, DEMO_FIGHT, LOST = 0x8110, 0x8180, 0x8155, 0x8108, 0x809F

-- Which resources (tools/lz.py ids) were loaded since the warp.
local loaded = {}
L.on_exec(0xC08723, 0xC08723, function() loaded[emu.getState()["cpu.a"] & 0xFF] = L.frame end)

-- Player 2 has no pad in the headless emulator: put A in the game's own "newly pressed" byte where VS select tests it.
local press2 = false
L.on_exec(0xC02423, 0xC02423, function()
  if press2 or PAD2 and peek(0x051B) & 0x20 ~= 0 then poke(0x0525, 0x80) end
end)

-- Steps, called from a scene's coroutine; `limit` frames without success fail the scene.
local function idle(n) for _ = 1, n do coroutine.yield() end end
local function wait(what, fn, limit)
  for _ = 1, limit or 1200 do
    if fn() then return end
    coroutine.yield()
  end
  error("no " .. what .. " by frame " .. L.frame, 0)
end
local function wait_ram(a, v) wait(string.format("$%04X=%02X", a, v), function() return peek(a) == v end) end
local function wait_res(id, limit) wait("resource " .. id, function() return loaded[id] end, limit) end
local function press(button, after) L.press(button, 5); idle(5 + (after or 20)) end

-- The jump out of the main loop. Scenes without a warp just let the game boot.
local jump
L.on_exec(0xC080DA, 0xC080DA, function()
  if not jump then return end
  for a, v in pairs(jump.ram) do poke(a, v) end
  emu.setState({ ["cpu.pc"] = jump.pc })
  loaded, jump = {}, nil
  L.log("WARP " .. SCENE .. " frame " .. L.frame)
end)
local function warp(ram, pc)
  jump = { ram = ram, pc = pc or MAIN }
  wait("main loop", function() return not jump end)
end
-- Set the cursor of PLAYERS MONSTER SELECT just before the screen first draws it.
local cursor
L.on_exec(0xC00A83, 0xC00A83, function() if cursor then poke(ENEMY, cursor); cursor = nil end end)

local NAMES = { [0] = "godzilla", "anguirus", "ghidorah", "gigan", "megalon", "mechagodzilla", "biollante", "mothra",
  "mechagodzilla93", "supermecha", "gotengo" }
local SCENES = {}

-- Title, menu, set-up, attract mode ---------------------------------------------------------------------------------
local function title() wait_ram(TITLE_READY, 1); idle(60) end
SCENES.logo_toho = { need = { 0 }, run = function() wait_res(0); idle(200) end }
SCENES.logo_alfa = { need = { 1 }, run = function() wait_res(1); idle(340) end }
SCENES.title = { need = { 2 }, run = title }
SCENES.menu = { need = { 2, 26 }, run = function() title(); press("start", 60) end }
SCENES.setup = { need = { 2, 26 }, run = function()
  title(); press("start", 60); press("down"); press("down"); press("a", 90)
end }

-- Normal game -------------------------------------------------------------------------------------------------------
for c = 0, 7 do
  SCENES["moves_" .. NAMES[c]] = { need = { 7, 67 + c }, run = function()
    cursor = c
    warp { [MODE] = 1, [CHOSEN] = 0, [LEVEL] = 1 }
    wait("cursor", function() return not cursor end)
    idle(900)
  end }
end
-- The cursor starts on the last enemy fought ($0568); every other enemy is marked beaten, so this is the one left.
local function enemy(c, player, level)
  warp { [MODE] = 1, [CHOSEN] = 1, [LEVEL] = level or 1, [STAGE_NO] = c < 8 and 1 or 7, [P1] = player, [P2] = c,
    [BEATEN] = c < 8 and 0xFF ~ (1 << c) or 0xFF }
  wait_res(19)
  idle(360)
end
for c = 0, 7 do
  SCENES["enemy_" .. NAMES[c]] = { need = { 11, 67 + c }, run = function() enemy(c, c == 0 and 1 or 0) end }
  SCENES["card_" .. NAMES[c]] = { need = { 11, 19 }, run = function() enemy(c, c == 0 and 1 or 0); press("a", 255) end }
end
-- The last enemies, once all eight are beaten: the game picks one by itself (after stage 8 only with the Gotengo bit).
-- { level, stages won, secret bits }: stage 8 is Super Mechagodzilla on expert, the 1993 Mechagodzilla below it.
for name, v in pairs { mechagodzilla93 = { 1, 7, 0 }, supermecha = { 2, 7, 0 }, gotengo = { 2, 8, 1 } } do
  local function last_enemy()
    warp { [MODE] = 1, [CHOSEN] = 1, [LEVEL] = v[1], [STAGE_NO] = v[2], [SECRET] = v[3], [P1] = 0, [P2] = 7, [BEATEN] = 0xFF }
    wait_res(19); idle(820)  -- a red alarm flash comes first, then the plate shows for 100 frames
  end
  SCENES["enemy_" .. name] = { need = { 11, 19 }, run = last_enemy }  -- Gotengo's plate and portrait stay blank
  SCENES["card_" .. name] = { need = { 11, 19 }, run = function() last_enemy(); idle(320) end }
end

-- VS game -----------------------------------------------------------------------------------------------------------
local function vs_select(c, stage)
  -- 3 = both secret codes entered: the game loops for ever on a cursor over a character or stage still locked
  warp { [MODE] = 2, [VS1] = c, [VS2] = c, [VS_STAGE] = stage or 0, [CODES] = (c > 8 or stage == 9) and 3 or 0 }
  wait_res(24)
  idle(240)
end
for c = 0, 10 do
  SCENES["vs_" .. NAMES[c]] = { need = { 24, 67 + c }, run = function() vs_select(c) end }
end
local function vs_menu(stage)
  vs_select(0, stage)
  press("a", 60)
  press2 = true
  wait("both players ready", function() return peek(VS_STEP) & 6 == 6 end)
  press2 = false
  idle(90)
end
SCENES.vs_menu = { need = { 24 }, run = function() vs_menu(0) end }
for s = 0, 9 do
  SCENES["stage_" .. s] = { need = { 19, 24 }, run = function()
    vs_menu(s)
    press("down"); press("down"); press("a", 90)
  end }
end

-- Fights: the VS branch after its select screen, so all 11 characters and 9 stages are free to choose.
local function fight(a, b, stage)
  warp({ [MODE] = 2, [LEVEL] = 1, [P1] = a, [P2] = b, [STAGE] = stage or 0, [CPU1] = 0, [CPU2] = 0 }, VS_FIGHT)
end
for c = 0, 10 do
  SCENES["splash_" .. NAMES[c]] = { need = { 38, 27 + c }, run = function()
    fight(c, (c + 1) % 11)
    wait_res(38); idle(150)
  end }
  SCENES["fight_" .. NAMES[c]] = { need = { 113 }, run = function()
    fight(c, (c + 1) % 11, c % 9)
    wait_ram(FIGHTING, 1); idle(60)
  end }
end

-- Fight results: `mine` / `theirs` = the health left when the round is called, after each side already won a round.
local function round(mode, mine, theirs, time)
  warp({ [MODE] = mode, [LEVEL] = 1, [STAGE_NO] = 0, [P1] = 0, [P2] = 1, [STAGE] = 0, [CPU1] = 0, [CPU2] = 0 },
    mode == 1 and NORMAL_FIGHT or VS_FIGHT)
  wait_ram(FIGHTING, 1); idle(60)
  poke(WINS1, 1); poke(WINS2, 1)
  if mine then poke(HP1, mine); poke(HP1 + 1, 0) end  -- nil: untouched, a perfect win
  poke(HP2, theirs); poke(HP2 + 1, 0)
  if time then poke(TIME, time); poke(TIME + 1, 0) end
  wait("result", function() return peek(ROUND_RESULT) ~= 0 end)
end
SCENES.demo = { need = { 113 }, run = function()
  warp({ [MODE] = 0 }, DEMO_FIGHT); wait_ram(FIGHTING, 1); idle(60)
end }
SCENES.pause = { need = { 113 }, run = function()
  warp({ [MODE] = 2, [P1] = 0, [P2] = 1, [STAGE] = 0, [CPU1] = 0, [CPU2] = 0 }, VS_FIGHT)
  wait_ram(FIGHTING, 1); idle(60); press("start", 40)
end }
SCENES.won = { need = { 113 }, run = function() round(1, 0x40, 0); idle(520) end }        -- STAGE n CLEAR
SCENES.lost = { need = { 113 }, run = function() round(1, 0, 0x40); idle(520) end }
SCENES.vs_won = { need = { 113 }, run = function() round(2, 0x40, 0); idle(520) end }
SCENES.draw = { need = { 113 }, run = function() round(2, 0, 0); idle(520) end }
SCENES.time_up = { need = { 113 }, run = function() round(1, 0x40, 0x20, 0x50); idle(30) end }
SCENES.bonus = { need = { 113 }, run = function() round(1, nil, 0); idle(1200) end }      -- the points tally
SCENES.vs_bonus = { need = { 113 }, run = function() round(2, nil, 0); idle(1000) end }

-- Continue, ending, staff roll --------------------------------------------------------------------------------------
local function continue()
  warp({ [MODE] = 1, [CHOSEN] = 1, [LEVEL] = 1, [0x053B] = 2, [P1] = 0, [P2] = 1 }, LOST)
  wait_res(40); idle(120)
end
SCENES.continue = { need = { 40 }, run = continue }
SCENES.game_over = { need = { 40, 42 }, run = function() continue(); wait_res(42); idle(120) end }

local staff_page  -- written just after the staff roll clears its page counter
L.on_exec(0xC063B1, 0xC063B1, function() if staff_page then poke(STAFF_PAGE, staff_page) end end)
local function ending(player, last)
  warp { [MODE] = 3, [LEVEL] = 1, [CHOSEN] = 1, [STAGE_NO] = 9, [P1] = player, [P2] = last }
  wait_res(43); idle(200)
end
for c = 0, 7 do
  SCENES["ending_" .. NAMES[c]] = { need = { 43, 44 }, run = function() ending(c, 8) end }
end
for page = 0, 8 do
  SCENES["staff_" .. page] = { need = { 46 + page }, run = function()
    staff_page = page
    ending(0, 8); wait_res(46 + page, 1800); idle(150)
  end }
end
-- The last page: which code it shows depends on the last enemy.
for name, last in pairs { supermecha = 9, gotengo = 10 } do
  SCENES["code_" .. name] = { need = { 46 + last }, run = function()
    staff_page = 9
    ending(0, last); wait_res(46 + last, 1800); idle(620)  -- the code line comes 8 s after the names
  end }
end

-- Flows: played through as a player would, for the screens and fades between the scenes (tools/tour.py shoots them; they
-- are not in scenes.tsv, as no single state is their point) ----------------------------------------------------------
SCENES.flow_boot = { need = { 0, 1, 2, 113 }, run = function()  -- logos, title, attract fight, title again
  title(); wait("attract fight", function() return peek(FIGHTING) == 1 end, 3000)
  loaded[2] = nil; wait_res(2, 4000); idle(300)
end }
local function select_player(c)
  cursor = c
  warp { [MODE] = 1, [CHOSEN] = 0, [LEVEL] = 1 }
  wait("cursor", function() return not cursor end)
end
-- Every page typed out to the end, reached with the cursor: the text coverage runs.
for row, first in pairs { top = 0, bottom = 4 } do
  SCENES["flow_moves_" .. row] = { need = { 7 }, run = function()
    select_player(first); idle(900)
    for _ = 1, 3 do press("right", 900) end
  end }
end
-- The cursor moves on while a page is still being typed; then on into the first fight.
SCENES.flow_select = { need = { 7, 11, 19, 38, 113 }, run = function()
  select_player(0); idle(300)
  for _, step in ipairs { { "right", 4 }, { "right", 12 }, { "right", 40 }, { "down", 90 }, { "left", 150 }, { "left", 6 },
      { "left", 200 }, { "up", 3 }, { "down", 3 }, { "up", 700 } } do press(step[1], step[2]) end
  loaded[19] = nil; press("a", 60); wait_res(19); idle(560)
  press("right", 60); press("right", 60); press("a", 60); wait_res(38); wait_ram(FIGHTING, 1); idle(60)
end }
-- VS game: monster select, set-up with every stage name in turn, start, splash, fight.
SCENES.flow_vs = { need = { 24, 19, 38, 113 }, run = function()
  vs_select(0); press("right", 30); press("right", 30); press("left", 60)
  press("a", 60); press2 = true
  wait("both players ready", function() return peek(VS_STEP) & 6 == 6 end); press2 = false
  idle(90); press("down"); press("down"); press("a", 90)
  press("down"); press("down")
  for _ = 1, 10 do press("right", 30) end
  press("down"); press("a", 60); press("a", 60)  -- EXIT leaves the cursor on START
  wait_res(38); wait_ram(FIGHTING, 1); idle(60)
end }
-- After a won and a lost fight, on to the next choice.
SCENES.flow_won = { need = { 113, 11 }, run = function()
  round(1, 0x40, 0); loaded = { [113] = 0 }; wait_res(11, 3000); idle(500)
end }
SCENES.flow_continue = { need = { 40 }, run = function() continue(); press("start", 900) end }
SCENES.flow_vs_won = { need = { 113 }, run = function() round(2, 0x40, 0); idle(1800) end }
-- The ending and the whole staff roll, up to the last page's code line.
SCENES.flow_ending = { need = { 43, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55 }, run = function()
  ending(0, 9); wait_res(55, 9000); idle(1200)
end }

-- Driver ------------------------------------------------------------------------------------------------------------
local scene = SCENES[SCENE or ""]
if SCENE and SCENE ~= "" and not scene then error("warp.lua: no scene " .. tostring(SCENE)) end
local task = scene and coroutine.create(scene.run)
local function proven()
  for _, id in ipairs(scene.need) do if not loaded[id] then return false, "resource " .. id .. " not loaded" end end
  if SCENE_FLAG and emu.read(SCENE_FLAG, mem) ~= SCENE_VAL then
    return false, string.format("flag is %02X", emu.read(SCENE_FLAG, mem))
  end
  return true, ""
end
local function verdict(ok, why)
  if ok then L.log("PROVEN " .. table.concat(scene.need, " ")) end  -- regen.py adds these up over all scenes
  L.log(string.format("%s %s frame %d %s", ok and "SCENE_OK" or "SCENE_FAIL", SCENE, L.frame, why))
  task = nil
  if SCENE_FLAG or STOP then L.stop() end
end
L.on_frame(function()
  if peek(FIGHTING) == 1 then
    if GOD then poke(HP1, 0x60) end
    if WIN then poke(HP2, 0); poke(HP2 + 1, 0) end
  end
  if not task then return end
  local ok, err = coroutine.resume(task)
  if not ok then verdict(false, tostring(err))
  elseif coroutine.status(task) == "dead" then verdict(proven()) end
end)
