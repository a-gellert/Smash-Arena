-- A battle from the first bow to the last blow: time, turns, the computer, the hand of the player. What it looks like is in show.lua.
local Battle = require("src.sim.battle")
local AI = require("src.sim.ai")
local F = require("src.view.field")
local cam = require("src.view.cam")
local world = require("src.view.world")
local units = require("src.view.units")
local aimv = require("src.view.aim")
local fx = require("src.view.fx")
local show = require("src.game.show")
local app = require("src.app")
local audio = require("src.platform.audio")
local portal = require("src.platform.portal")
local M = { speed = 1, auto = false }
local v4 = vmath.vector4
local sqrt, min, max, exp, abs, sin, pi = math.sqrt, math.min, math.max, math.exp, math.abs, math.sin, math.pi
local now = function() return socket and socket.gettime() or os.clock() end

local FULL, DEAD = 5.2, 0.75 -- how far the finger goes for a full shot, less than DEAD is a change of mind
local S = {}
M.S = S

--- cfg: { arena, seed, teams, first, skill, bonus, mode, looks = { stand, trail }, hint, two = both sides are people }
function M.start(cfg)
	M.stop()
	M.cfg = cfg
	M.B = Battle.new(cfg)
	show.start(M)
	S.t, S.state, S.wait, S.hold, S.slow, S.slow_t, S.smash, S.aim, S.ai, S.over = 0, "intro", 0, 0, 1, 0, false, nil, nil, nil
	S.n, S.stats, S.revived, S.told = 0, { smash = 0, best = 0, kos = 0, combo = 0, assist = 0, trap = 0 }, nil, nil
	for i, u in ipairs(M.B.units) do
		local q = units.add(u, u.team == 1 and cfg.looks or cfg.looks2 or { stand = { 0.55, 0.40, 0.34 } })
		q.k = 0.001
		q.wait = 0.35 + 0.09 * i
	end
	M.on, M.paused, M.queue = true, false, {}
	M.B:drain()
	world.danger(nil)
	cam.focus(0, 0, 0.35)
end

function M.stop()
	if not M.on then return end
	M.on, M.B = false, nil
	aimv.hide()
	aimv.ring(nil)
	world.danger(nil)
	units.clear()
	fx.clear()
	cam.relax()
end

--- 1: the player at the bottom, 2: the other side
function M.mine() return M.B and M.B.phase == "aim" and S.state == "play" and (M.B.team == (M.cfg.net or 1) or M.cfg.two) and not (M.auto and M.B.team == 1 and not M.cfg.two) end
function M.can_smash() return M.B and M.B.rage[M.B.team] >= 100 end
function M.toggle_smash()
	if not M.mine() or not M.can_smash() then return false end
	S.smash = not S.smash
	S.trace = nil
	audio.play(S.smash and "charge" or "back")
	return true
end
function M.stop_time(v) S.hold = max(S.hold, v) end
function M.slow(k, t) S.slow, S.slow_t = k, t end

-- ================================================================== THE HAND
local function drag_to(px, py)
	local x0, z0 = cam.floor(S.sx, S.sy)
	local x1, z1 = cam.floor(px, py)
	local ax, ay = F.back(x0, z0)
	local bx, by = F.back(x1, z1)
	local dx, dy = ax - bx, ay - by
	if M.direct then dx, dy = -dx, -dy end
	local d = sqrt(dx * dx + dy * dy)
	if d < DEAD then S.aim = { x = S.aim and S.aim.x or 0, y = S.aim and S.aim.y or 1, p = 0 } return end
	local p = min(1, (d - DEAD * 0.5) / (FULL - DEAD * 0.5))
	S.aim = { x = dx / d, y = dy / d, p = p }
	S.trace = nil
end
function M.down(px, py)
	if not M.mine() or M.paused then return false end
	S.sx, S.sy, S.dragging = px, py, true
	S.aim = nil
	audio.play("aim")
	return true
end
function M.move(px, py) if S.dragging and M.mine() then drag_to(px, py) end end
function M.up(px, py, lost)
	if not S.dragging then return end
	S.dragging = false
	if lost or not M.mine() then S.aim = nil return end
	drag_to(px, py)
	if S.aim and S.aim.p > 0.02 then M.fire(S.aim.x, S.aim.y, S.aim.p) else S.aim = nil end
end

--- Keys: turn the line, strength, shot.
function M.key(turn, more, shoot)
	if not M.mine() or M.paused then return end
	local a = S.aim
	if not a or a.p == 0 then a = { x = 0, y = M.B.team == 1 and 1 or -1, p = 0.8 } S.aim = a S.trace = nil end
	if turn ~= 0 then
		local c, s = math.cos(turn), math.sin(turn)
		a.x, a.y = a.x * c - a.y * s, a.x * s + a.y * c
		S.trace = nil
	end
	if more ~= 0 then a.p = max(0.1, min(1, a.p + more)) S.trace = nil end
	if shoot then M.fire(a.x, a.y, a.p) end
end

function M.fire(dx, dy, p)
	local smash = S.smash and M.can_smash()
	local n = M.B.active and M.B.active.n
	if not M.B:shoot(dx, dy, p, smash) then return end
	if M.cfg.net and M.on_shot and M.B.team == M.cfg.net then M.on_shot({ x = dx, y = dy, p = p, s = smash, n = n, k = S.n + 1 }) end
	S.aim, S.smash, S.trace, S.ai = nil, false, nil, nil
	S.dragging = false
	S.n = S.n + 1
	aimv.hide()
	if smash and M.B.team == 1 then S.stats.smash = S.stats.smash + 1 end
	if S.n == 1 then portal.gameplay_start() end
	app.tell("shot", M.B.team)
end

-- ============================================================== THE COMPUTER
local function think(dt)
	local B = M.B
	if not S.ai then
		S.ai = AI.new(B, B.team == 1 and 0.75 or M.cfg.skill or 0.4, (M.cfg.seed or 1) + B.turn)
		S.ai_t = 0
	end
	S.ai_t = S.ai_t + dt * M.speed
	if not S.ai_done then
		local t0 = now()
		repeat S.ai_done = S.ai:think(120) until S.ai_done or now() - t0 > 0.006
		return
	end
	if S.ai_t < 0.45 then return end
	if not S.pick then
		local a, p, smash = S.ai:choice()
		S.pick = { a = a, p = p, smash = smash, t = 0 }
		S.smash = smash and M.can_smash()
		if S.smash then audio.play("charge") end
	end
	local q = S.pick
	q.t = q.t + dt * M.speed
	local k = min(1, q.t / 0.45)
	k = k * k * (3 - 2 * k)
	local a = q.a + (1 - k) * 0.7 * (B.turn % 2 == 0 and 1 or -1)
	S.aim = { x = math.cos(a), y = math.sin(a), p = q.p * (0.25 + 0.75 * k) }
	if k >= 1 and q.t > 0.62 then
		S.pick, S.ai_done = nil, nil
		M.fire(math.cos(q.a), math.sin(q.a), q.p)
	end
end

-- ==================================================================== FRAME
local WHITE, FIRE, FOE = v4(1, 1, 1, 1), v4(1, 0.66, 0.15, 1), v4(1, 0.50, 0.42, 1)
function M.update(dt)
	if not M.on then return end
	local B = M.B
	if M.paused then dt = 0 end
	S.t = S.t + dt
	local t = S.t
	-- time: stands still for a moment at every blow, goes slowly at the last one
	local q = dt * M.speed
	if S.hold > 0 then S.hold = S.hold - dt q = 0 end
	if S.slow_t > 0 then S.slow_t = S.slow_t - dt q = q * S.slow if S.slow_t <= 0 then S.slow = 1 end end
	if S.state == "intro" then
		for _, u in pairs(units.list) do
			if u.wait then
				u.wait = u.wait - dt
				if u.wait <= 0 then
					u.wait = nil
					u:back()
					u.k = 1
					audio.play("land", 0.9 + 0.03 * u.n, 0.5)
				end
			end
		end
		if t > 1.7 and not M.hold_start then
			S.state = "play"
			cam.relax()
			B:begin()
			app.tell("begin")
		end
	elseif S.state == "play" then
		if B.phase == "aim" and dt > 0 then
			if not M.mine() and S.hold <= 0 then
				if S.wait > 0 then S.wait = S.wait - dt elseif M.cfg.net then M.far() else think(dt) end
			end
		elseif B.phase == "roll" then
			B:update(q)
		elseif B.phase == "over" and not S.over then
			S.over = 0
			S.state = "end"
		end
	elseif S.state == "end" then
		S.over = S.over + dt
		if S.over > 2.1 and not S.told then S.told = true app.send("battle_over", B.winner) end
	end
	show.events(B:drain(), M)
	-- the line
	local a, view = S.aim, nil
	if B.phase == "aim" and a and a.p > 0 and S.state == "play" then
		local u = B.active
		if not S.trace or (B.team == 2 and not M.cfg.two and S.ai_done) then
			local clock = now()
			if not S.trace_at or clock - S.trace_at > 0.03 then
				S.trace_at = clock
				local far = B.team == 1 and (M.cfg.far or 1.15) or 0.45
				S.trace = { B:trace(a.x, a.y, a.p, S.smash, far) }
			end
		end
		if S.trace then aimv.draw(S.trace[1], S.trace[2], S.smash and FIRE or B.team == 1 and WHITE or FOE, a.p, t, u, B.team == 2 and not M.cfg.two and 0.75 or 1) end
		local wx, wz = F.xz(a.x, a.y)
		view = { wx, wz, a.p, n = u.n }
		view[2] = -view[2]
		if S.smash then view[3] = min(1.2, a.p * 1.25) end
	else aimv.hide() end
	M.power = a and a.p or 0
	aimv.ring(B.active, t, B.team, B.phase == "aim" and S.state == "play")
	units.update(q > 0 and q or dt * 0.15, t, B, view)
	world.update(q, t, B)
	show.update(dt, q, M)
end

--- Once a battle: two of the fallen stand up again.
function M.revive()
	local B = M.B
	B:revive(1)
	S.over, S.told, S.state = nil, nil, "play"
	S.revived = true
	cam.relax()
	show.events(B:drain(), M)
end

--- A duel over the net: the shots of the friend come here and are fired in their turn.
M.queue = {}
function M.far()
	local q = M.queue[1]
	if not q then return end
	table.remove(M.queue, 1)
	S.smash = q.s and true or false
	M.fire(q.x, q.y, q.p)
end

--- The next one to shoot, a pause between the turns.
function M.turn() S.wait = 0.30 S.ai, S.ai_done, S.pick, S.aim, S.trace, S.smash = nil, nil, nil, nil, nil, false end
return M
