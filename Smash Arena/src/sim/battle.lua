-- A battle without a single picture: discs, walls, abilities, turns. The same input gives the same battle on every
-- device, so the aiming line is exact, the computer can try its shots beforehand and a duel over the net needs only the shots.
--
--   local B = Battle.new({ arena = "training", seed = 7, teams = { { { id = 3, level = 1 }, ... }, { ... } } })
--   B:begin()                    B.phase == "aim", B.active: whose shot it is
--   B:shoot(dx, dy, power, smash)  power 0..1
--   B:update(dt)                 until B.phase == "aim" or "over"
--   B:drain()                    what has happened, for the picture and the sound
local G = require("src.sim.geom")
local R = require("src.sim.rng")
local heroes = require("src.data.heroes_db")
local arenas = require("src.data.arenas_db")
local AB = require("src.sim.abilities")

local M = {}
M.__index = M
local sqrt, abs, max, min, floor, cos, sin, pi, exp = math.sqrt, math.abs, math.max, math.min, math.floor, math.cos, math.sin, math.pi, math.exp

local DT = 1 / 120
local DRAG, FRICTION, SPEED, SLEEP = 0.85, 2.4, 30, 0.35
local VREF = 15          -- a blow at this speed does the full damage of the hero
local LIMIT = 5.0        -- seconds: after that everything is braked hard
local TIRE = 2.4         -- from this second whatever pushes (wind, kicks, belts, wells, saws) gets weaker, at LIMIT it is gone
local HARD = 6.2         -- seconds: whoever still moves stands still at once, so a shot always comes to its end
local JAM = 4            -- so many touches of the same two discs are lively, every next one is duller: no endless rattling
local HURT = 2.0         -- a blow against the health of the heroes: a battle takes about ten rounds
local MANY = 6           -- blows of one shot at one target that hurt
local AGAIN = { 1, 0.6, 0.45, 0.35, 0.3 } -- the same target again in one shot
local STORM = 11         -- from this round on everybody loses health: no endless battles
M.DT, M.SPEED, M.DRAG, M.FRICTION, M.STORM = DT, SPEED, DRAG, FRICTION, STORM
M.SMASH = 100

-- ================================================================== SET UP
local function make_things(arena)
	local list = {}
	for i, d in ipairs(arena.things) do
		local o = { d = d, i = i, x = d.x, y = d.y, a = 0, on = true, hp = d.hp or 0, back = 0 }
		if d.t == "spikes" then o.on = d.group == 0 end
		list[i] = o
	end
	return list
end

function M.new(cfg)
	local arena = arenas.by_id[cfg.arena] or arenas.list[1]
	local self = setmetatable({ arena = arena, rng = R.new(cfg.seed or 1), units = {}, ev = {}, q = {}, phase = "new", team = cfg.first or 1, first = cfg.first or 1, turn = 0, round = 1,
		idx = { 0, 0 }, rage = { cfg.rage or 0, cfg.rage2 or 0 }, time = 0, combo = 0, things = make_things(arena), fresh = 1, wind_x = 0, wind_y = 0, bolts = {}, drops = {},
		h = DT, clock = 0, dmg = { 0, 0 }, best = 0, hits = 0, coins = 0, bonus = cfg.bonus or { {}, {} } }, M)
	local p, segs = arena.walls, {}
	local n = #p / 2
	for i = 1, n do
		local j = i % n + 1
		local e = arena.edges and arena.edges[i] or arena.wall or {}
		local x1, y1, x2, y2 = p[i * 2 - 1], p[i * 2], p[j * 2 - 1], p[j * 2]
		local lx, ly = x2 - x1, y2 - y1
		local len = sqrt(lx * lx + ly * ly)
		local nx, ny = -ly / len, lx / len -- towards the inside
		if not G.inside((x1 + x2) / 2 + nx * 0.05, (y1 + y2) / 2 + ny * 0.05, p) then nx, ny = -nx, -ny end
		segs[i] = { x1, y1, x2, y2, nx = nx, ny = ny, lx = lx, ly = ly, l2 = len * len, kind = e.kind, e = e.e or 0.92, k = e.k }
	end
	self.segs = segs
	for t = 1, 2 do
		local list = cfg.teams[t]
		local spots = arenas.spots[math.min(4, #list)]
		local s = t == 1 and 1 or -1
		for i, h in ipairs(list) do
			local q = spots[i] or { 0, -4.4 }
			self:add_unit(t, h, q[1] * s + self.rng:range(-0.25, 0.25), q[2] * s + self.rng:range(-0.25, 0.25), i)
		end
	end
	self:weather()
	return self
end

function M:add_unit(team, h, x, y, slot)
	local d = heroes.by_id[h.id]
	local st = heroes.stats(h.id, h.level)
	local bonus = self.bonus[team] or {}
	local k = h.k or 1 -- bosses and copies
	local lv = h.level or 1
	local u = { n = #self.units + 1, team = team, id = h.id, key = d.key, role = d.role, level = lv, slot = slot, d = d, x = x, y = y, hx = x, hy = y, vx = 0, vy = 0,
		r = d.r * (h.size or 1), m = d.m * (h.size or 1) ^ 2, hp = floor(st.hp * k * (bonus.hp or 1) + 0.5), atk = floor(st.atk * (h.katk or (k > 1 and 1 or k)) * (bonus.atk or 1) + 0.5), spd = d.spd, alive = true, shield = 0,
		burn = 0, burn_d = 0, pois = 0, pois_d = 0, slow = 0, stun = 0, frog = 0, cd = 0, turns = 0, used = 0, boost = 1, dodge = 0, skin = h.skin, boss = h.boss, mini = h.mini,
		assist_k = lv >= 3 and 1.5 or 1, ab = AB[d.key] or {} }
	u.max = u.hp
	u.a = d.a * ((lv >= 6 and d.of ~= "n") and 1.25 or 1)
	u.b = d.b
	if lv >= 9 then u.shield = floor(u.max * 0.15) end
	self.units[u.n] = u
	return u
end

--- What moves is copied, what stands is shared: thousands of copies are made while the computer thinks.
function M:clone()
	local c = setmetatable({}, M)
	for k, v in pairs(self) do c[k] = v end
	c.quiet, c.ev, c.q = true, {}, {}
	c.rng = R.new(self.rng.s)
	c.units = {}
	for i, u in ipairs(self.units) do
		local v = {}
		for k, w in pairs(u) do v[k] = w end
		c.units[i] = v
	end
	c.things = {}
	for i, o in ipairs(self.things) do
		local v = {}
		for k, w in pairs(o) do v[k] = w end
		c.things[i] = v
	end
	c.drops = {}
	for i, o in ipairs(self.drops) do
		local v = {}
		for k, w in pairs(o) do v[k] = w end
		c.drops[i] = v
	end
	c.idx, c.rage, c.dmg = { self.idx[1], self.idx[2] }, { self.rage[1], self.rage[2] }, { self.dmg[1], self.dmg[2] }
	if self.active then c.active = c.units[self.active.n] end
	return c
end

-- ================================================================= HELPERS
function M:emit(e) if not self.quiet then e.at = self.time self.ev[#self.ev + 1] = e end end
function M:drain() local e = self.ev self.ev = {} return e end
--- fn(B) in t seconds of the battle; the shot is not over before that.
function M:after(t, fn, a, b, c) self.q[#self.q + 1] = { t = self.time + t, fn = fn, a = a, b = b, c = c } end

function M:alive(team) local n = 0 for _, u in ipairs(self.units) do if u.alive and u.team == team then n = n + 1 end end return n end

function M:nearest(x, y, team, skip, far)
	local best, bd
	for _, u in ipairs(self.units) do
		if u.alive and u.team == team and u ~= skip and not (skip and u == skip) then
			local d = (u.x - x) ^ 2 + (u.y - y) ^ 2
			if (not bd or d < bd) and (not far or d < far * far) then best, bd = u, d end
		end
	end
	return best, bd and sqrt(bd)
end

function M:each(team, fn) for i = 1, #self.units do local u = self.units[i] if u.alive and u.team == team then fn(u) end end end

function M:heal(u, v, why)
	if not u.alive then return 0 end
	v = floor(min(v, u.max - u.hp) + 0.5)
	if v <= 0 then return 0 end
	u.hp = u.hp + v
	self:emit({ e = "heal", u = u.n, v = v, why = why })
	return v
end

function M:shield(u, v)
	if not u.alive then return end
	v = floor(v + 0.5)
	if v > u.shield then u.shield = v self:emit({ e = "shield", u = u.n, v = v }) end
end

--- kind: burn, pois (n rounds, d a round), slow (share), stun, frog (turns)
function M:status(u, kind, n, d)
	if not u.alive then return end
	if u.ab.immune then self:emit({ e = "text", u = u.n, k = "immune" }) return end
	if d then
		u[kind] = max(u[kind], n)
		u[kind .. "_d"] = max(u[kind .. "_d"], floor(d + 0.5))
	else u[kind] = max(u[kind], n) end
	self:emit({ e = "status", u = u.n, k = kind })
end

function M:push(u, nx, ny, v)
	if not u.alive then return end
	v = v / sqrt(u.m)
	u.vx, u.vy = u.vx + nx * v, u.vy + ny * v
	u.move = true
end

--- A wave from a point: pushes the enemies of `team` and hurts them.
function M:wave(x, y, r, team, dmg, push, src, kind)
	self:emit({ e = "wave", x = x, y = y, r = r, k = kind or "wave", team = team })
	for i = 1, #self.units do
		local u = self.units[i]
		if u.alive and u.team ~= team and u ~= src then
			local dx, dy = u.x - x, u.y - y
			local d = sqrt(dx * dx + dy * dy)
			if d < r + u.r then
				if d < 0.01 then dx, dy, d = 0, 1, 1 end
				local k = 1 - 0.45 * min(1, d / (r + u.r))
				if push ~= 0 then self:push(u, dx / d, dy / d, push * k) end
				if dmg > 0 then self:damage(u, dmg * k, src, kind or "wave") end
			end
		end
	end
end

--- Damage of any origin. src: the hero that did it (or nil: the arena).
function M:damage(u, v, src, kind, nx, ny)
	if not u.alive or self.phase == "over" then return 0 end
	if u.ab.guard then v = u.ab.guard(self, u, v, src, kind) end
	if u.dodge > 0 and src then u.dodge = 0 v = v * 0.5 self:emit({ e = "text", u = u.n, k = "dodge" }) end
	if self.round >= STORM and src then v = v * 1.25 end
	v = floor(v + 0.5)
	if v <= 0 then return 0 end
	local left = v
	if u.shield > 0 then
		local s = min(u.shield, left)
		u.shield, left = u.shield - s, left - s
		self:emit({ e = "block", u = u.n, v = s, gone = u.shield <= 0 })
	end
	if left > 0 then
		u.hp = u.hp - left
		self:emit({ e = "dmg", u = u.n, v = left, k = kind, src = src and src.n, nx = nx, ny = ny, combo = self.combo })
	end
	if src and src.team ~= u.team then self.dmg[src.team] = self.dmg[src.team] + v end
	if u.hp > 0 and src and src.ab.execute and u.hp < u.max * src.ab.execute(src) and src.team ~= u.team then
		u.hp = 0
		self:emit({ e = "text", u = u.n, k = "execute" })
	end
	if u.hp <= 0 then self:kill(u, src, nx, ny)
	elseif u.ab.hurt then u.ab.hurt(self, u, src, v, kind) end
	return v
end

function M:kill(u, src, nx, ny)
	if not u.alive then return end
	if u.ab.revive and u.ab.revive(self, u) then return end
	u.alive, u.hp, u.move = false, 0, false
	self:emit({ e = "die", u = u.n, src = src and src.n, nx = nx or 0, ny = ny or 1, last = self:alive(u.team) == 0 })
	if u.ab.death then u.ab.death(self, u, src) end
	for i = 1, #self.units do
		local v = self.units[i]
		if v.alive and v.team == u.team and v.ab.ally_died then v.ab.ally_died(self, v, u) end
	end
	if src and src.alive and src.team ~= u.team then
		self.rage[src.team] = min(100, self.rage[src.team] + 14)
		if src.ab.kill then src.ab.kill(self, src, u) end
	end
	u.vx, u.vy = 0, 0
end

-- ================================================================== PHYSICS
local function speed_of(u) return sqrt(u.vx * u.vx + u.vy * u.vy) end

--- The disc has touched something solid with the outer normal n at the depth `d`.
local function bounce(u, nx, ny, d, e)
	u.x, u.y = u.x + nx * d, u.y + ny * d
	local vn = u.vx * nx + u.vy * ny
	if vn < 0 then
		u.vx, u.vy = u.vx - (1 + e) * vn * nx, u.vy - (1 + e) * vn * ny
		return -vn
	end
	return 0
end

function M:touch_wall(u, s, nx, ny, d)
	local e = s.e
	if e > 1 then e = 0.92 + (e - 0.92) * self.fresh end
	local v = bounce(u, nx, ny, d, e)
	if v < 1.2 then return end
	if s.kind == "kicker" and v > 3 then
		local k = self:kick(u, 6)
		u.vx, u.vy = u.vx + nx * k, u.vy + ny * k
	end
	local sp = speed_of(u)
	local cap = SPEED * 1.3
	if sp > cap then u.vx, u.vy = u.vx * cap / sp, u.vy * cap / sp end
	self:emit({ e = "wall", u = u.n, x = u.x - nx * u.r, y = u.y - ny * u.r, nx = nx, ny = ny, s = v, k = s.kind })
	if s.k and not u.ab.steady then self:hazard(u, s.k, "wall", "spikes") end
	if u == self.active then
		self.walls = self.walls + 1
		if u.ab.wall then u.ab.wall(self, u, nx, ny, v) end
	elseif u.slam and v > 6 then
		local w = u.slam
		u.slam = nil
		self:damage(u, self.units[w].atk * self.units[w].a, self.units[w], "slam", nx, ny)
		self:emit({ e = "slam", u = u.n, x = u.x, y = u.y })
	end
end

--- The arena hurts everybody the same way, once a shot for every thing.
function M:hazard(u, k, key, kind)
	if u.haz and u.haz[key] == self.turn then return false end
	if not u.haz or self.quiet then
		local h = {}
		if u.haz then for a, b in pairs(u.haz) do h[a] = b end end
		u.haz = h
	end
	u.haz[key] = self.turn
	if u.ab.steady then k = k * 0.4 end
	self:damage(u, u.max * k, nil, kind)
	return true
end

function M:walls_of(u)
	local x, y, r = u.x, u.y, u.r
	for i = 1, #self.segs do
		local s = self.segs[i]
		local x1, y1 = s[1], s[2]
		local sd = (x - x1) * s.nx + (y - y1) * s.ny
		if sd < r and sd > -2 then
			local t = ((x - x1) * s.lx + (y - y1) * s.ly) / s.l2
			if t >= 0 and t <= 1 then
				if s.kind == "gap" then
					if sd < 0 then self:fall(u) return end
				else
					self:touch_wall(u, s, s.nx, s.ny, r - sd)
					x, y = u.x, u.y
				end
			elseif s.kind ~= "gap" and sd > 0 then
				-- a corner that sticks inside
				local cx, cy = t < 0 and x1 or s[3], t < 0 and y1 or s[4]
				local dx, dy = x - cx, y - cy
				local d = sqrt(dx * dx + dy * dy)
				if d < r and d > 1e-6 then
					self:touch_wall(u, s, dx / d, dy / d, r - d)
					x, y = u.x, u.y
				end
			end
		end
	end
	if (abs(x) > 5 or abs(y) > 8) and not G.inside(x, y, self.arena.walls) then
		-- past a corner: back in, or down when there is a gap in the railing
		if self.has_gap then self:fall(u) return end
		local best, bs
		for i = 1, #self.segs do
			local s = self.segs[i]
			local cx, cy, d = G.near(x, y, s[1], s[2], s[3], s[4])
			if not best or d < best[3] then best, bs = { cx, cy, d }, s end
		end
		u.x, u.y = best[1] + bs.nx * r, best[2] + bs.ny * r
	end
end

--- Out of the arena: hurt and put back to the place where the hero began.
function M:fall(u, k, kind)
	if not u.alive or u.away then return end
	u.away, u.vx, u.vy, u.move = true, 0, 0, false
	self:emit({ e = "fall", u = u.n, x = u.x, y = u.y, k = kind or "fall" })
	self:after(0.75, function(B, n)
		local v = B.units[n]
		B:damage(v, v.max * (k or B.arena.fall or 0.25), nil, "fall")
		if not v.alive then v.away, v.fell = nil, true return end
		v.away, v.x, v.y = nil, v.hx, v.hy
		for _, w in ipairs(B.units) do
			if w ~= v and w.alive and not w.away then
				local dx, dy = v.x - w.x, v.y - w.y
				local d, need = sqrt(dx * dx + dy * dy), v.r + w.r + 0.05
				if d < need then
					if d < 0.01 then dx, dy, d = 1, 0, 1 end
					v.x, v.y = w.x + dx / d * need, w.y + dy / d * need
				end
			end
		end
		B:walls_of(v)
		B:emit({ e = "back", u = v.n })
	end, u.n)
end

--- How much is left of a kick: less with the time of the shot and with every kick this hero has already got in it.
function M:kick(u, v)
	local n = self.kicks[u.n] or 0
	self.kicks[u.n] = n + 1
	return v * self.fresh * max(0.25, 1 - 0.05 * n)
end

local function solid(self, u, o, x, y, r, e, kick)
	local dx, dy = u.x - x, u.y - y
	local d = sqrt(dx * dx + dy * dy)
	if d >= u.r + r then return nil end
	if d < 1e-6 then dx, dy, d = 0, 1, 1 end
	local nx, ny = dx / d, dy / d
	local v = bounce(u, nx, ny, u.r + r - d, e)
	if kick and v > 0.3 then
		kick = self:kick(u, kick)
		local out = u.vx * nx + u.vy * ny
		if out < kick then u.vx, u.vy = u.vx + nx * (kick - out), u.vy + ny * (kick - out) end
	end
	return v, nx, ny
end

function M:explode(o)
	local d = o.d
	o.on, o.back = false, 5
	self:emit({ e = "boom", i = o.i, x = o.x, y = o.y, r = d.boom })
	for i = 1, #self.units do
		local u = self.units[i]
		if u.alive and not u.away then
			local dx, dy = u.x - o.x, u.y - o.y
			local q = sqrt(dx * dx + dy * dy)
			if q < d.boom + u.r then
				if q < 0.01 then dx, dy, q = 0, 1, 1 end
				local k = 1 - 0.5 * min(1, q / (d.boom + u.r))
				self:push(u, dx / q, dy / q, 20 * k)
				self:hazard(u, d.k * (0.5 + 0.5 * k), "boom" .. o.i, "boom")
			end
		end
	end
	for i = 1, #self.things do
		local p = self.things[i]
		if p.on and p.d.t == "barrel" and (p.x - o.x) ^ 2 + (p.y - o.y) ^ 2 < (d.boom + 0.4) ^ 2 then
			self:after(0.14, function(B, n) if B.things[n].on then B:explode(B.things[n]) end end, i)
		end
	end
end

function M:things_of(u)
	local DT = self.h
	for i = 1, #self.things do
		local o = self.things[i]
		local d = o.d
		local t = d.t
		if t == "bumper" then
			local v = solid(self, u, o, o.x, o.y, d.r, 1, d.kick)
			if v and v > 1 then
				self:emit({ e = "bump", i = i, u = u.n, x = o.x, y = o.y, s = v })
				if u == self.active and u.ab.wall then u.ab.wall(self, u, 0, 0, v, true) end
			end
		elseif t == "pillar" then
			local v, nx, ny = solid(self, u, o, o.x, o.y, d.r, 0.9)
			if v and v > 1.2 then self:emit({ e = "wall", u = u.n, x = o.x + nx * d.r, y = o.y + ny * d.r, nx = nx, ny = ny, s = v, i = i }) if u == self.active then self.walls = self.walls + 1 if u.ab.wall then u.ab.wall(self, u, nx, ny, v) end end end
		elseif t == "block" then
			if o.on then
				local v, nx, ny = solid(self, u, o, o.x, o.y, d.r, 0.8)
				if v and v > 1.5 then
					o.hp = o.hp - (v > 16 and 2 or 1)
					self:emit({ e = "chip", i = i, u = u.n, x = o.x + nx * d.r, y = o.y + ny * d.r, hp = o.hp })
					if o.hp <= 0 then
						o.on, o.back = false, 6
						self:emit({ e = "crack", i = i, x = o.x, y = o.y })
						if d.cake then self:heal(u, u.max * d.cake, "cake") end
					end
				end
			end
		elseif t == "barrel" then
			if o.on and (u.x - o.x) ^ 2 + (u.y - o.y) ^ 2 < (u.r + d.r) ^ 2 then self:explode(o) end
		elseif t == "spikes" then
			if o.on and G.in_zone(d, u.x, u.y, u.r * 0.35) then
				if self:hazard(u, d.k, "floor" .. i, "spikes") then self:emit({ e = "stab", i = i, u = u.n }) end
			end
		elseif t == "zone" then
			if G.in_zone(d, u.x, u.y) then
				if d.kind == "mud" and not u.ab.steady then
					local k = exp(-2.6 * DT)
					u.vx, u.vy = u.vx * k, u.vy * k
					u.inmud = i
				elseif d.kind == "lava" then self:hazard(u, d.k, "lava" .. i, "lava") end
			end
		elseif t == "belt" then
			if G.in_zone(d, u.x, u.y) and not u.ab.steady then u.vy = u.vy + (d.ay or 0) * 9 * DT * self.fresh end
		elseif t == "saw" then
			local v, nx, ny = solid(self, u, o, o.x, o.y, d.r, 0.95, 7)
			if v and v > 0.2 then
				if self:hazard(u, d.k, "saw" .. i, "saw") then self:emit({ e = "wall", u = u.n, x = o.x + nx * d.r, y = o.y + ny * d.r, nx = nx, ny = ny, s = 14, k = "saw", i = i }) end
			end
		elseif t == "orbit" then
			for q = 1, d.n do
				local a = o.a + 2 * pi * q / d.n
				local v, nx, ny = solid(self, u, o, o.x + cos(a) * d.R, o.y + sin(a) * d.R, d.r, 0.95)
				if v and v > 1.2 then self:emit({ e = "wall", u = u.n, x = u.x - nx * u.r, y = u.y - ny * u.r, nx = nx, ny = ny, s = v }) end
			end
		elseif t == "spinner" then
			local c, s = cos(o.a) * d.len / 2, sin(o.a) * d.len / 2
			local cx, cy, q, f = G.near(u.x, u.y, o.x - c, o.y - s, o.x + c, o.y + s)
			if q < u.r + d.w / 2 then
				local nx, ny
				if q > 1e-6 then nx, ny = (u.x - cx) / q, (u.y - cy) / q else nx, ny = -sin(o.a), cos(o.a) end
				-- the bar itself moves: its speed at the point of the blow is added
				local wk = d.speed * 2.2 * self.fresh
				local wx, wy = -(cy - o.y) * wk, (cx - o.x) * wk
				u.vx, u.vy = u.vx - wx, u.vy - wy
				local v = bounce(u, nx, ny, u.r + d.w / 2 - q, 0.95)
				u.vx, u.vy = u.vx + wx, u.vy + wy
				if v > 0.5 then
					local out = u.vx * nx + u.vy * ny
					local k = self:kick(u, d.kick)
					if out < k then u.vx, u.vy = u.vx + nx * (k - out), u.vy + ny * (k - out) end
					self:emit({ e = "wall", u = u.n, x = cx, y = cy, nx = nx, ny = ny, s = v + 6, k = "bar", i = i })
				end
			end
		elseif t == "well" then
			local dx, dy = o.x - u.x, o.y - u.y
			local q = sqrt(dx * dx + dy * dy)
			if q < d.r and q > 0.05 and not u.ab.steady then
				local g = d.g * (1 - 0.5 * q / d.r) * self.fresh
				u.vx, u.vy = u.vx + dx / q * g * DT, u.vy + dy / q * g * DT
				if d.core and q < d.core then self:fall(u, d.k, "hole") return end
			end
		elseif t == "portal" then
			local function go(ax, ay, bx, by)
				if (u.x - ax) ^ 2 + (u.y - ay) ^ 2 < (d.r * 0.8) ^ 2 and (u.port or 0) < self.time then
					u.x, u.y, u.port = bx, by, self.time + 0.45
					self:emit({ e = "port", u = u.n, i = i, x = ax, y = ay, x2 = bx, y2 = by })
					return true
				end
			end
			if not go(d.x, d.y, d.x2, d.y2) then go(d.x2, d.y2, d.x, d.y) end
		end
	end
end

--- Two discs. The one whose shot it is keeps rolling and strikes; the others are knocked about like billiard balls.
function M:pair(a, b)
	local dx, dy = b.x - a.x, b.y - a.y
	local rr = a.r + b.r
	local d2 = dx * dx + dy * dy
	if d2 >= rr * rr then return end
	local act = self.active
	if a == act or b == act then
		-- dx, dy stay as they are: below they push the two apart
		local u, v, k = a, b, 1
		if b == act then u, v, k = b, a, -1 end
		if u.ab.pierce and v.team ~= u.team then self:strike(u, v, dx * k, dy * k, speed_of(u)) return end
	end
	local d = sqrt(d2)
	if d < 1e-6 then dx, dy, d = 0, 1, 1 end
	local nx, ny = dx / d, dy / d
	local over = rr - d
	local ma, mb = a.m, b.m
	local s = ma + mb
	a.x, a.y = a.x - nx * over * mb / s, a.y - ny * over * mb / s
	b.x, b.y = b.x + nx * over * ma / s, b.y + ny * over * ma / s
	local vn = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny
	if vn <= 0.05 then return end
	local key = min(a.n, b.n) * 64 + max(a.n, b.n)
	local n = (self.touch[key] or 0) + 1
	self.touch[key] = n
	local live = n <= JAM and 1 or max(self.fresh, 1 - 0.2 * (n - JAM))
	if vn < 1.5 then live = live * vn / 1.5 end
	a.move, b.move = true, true
	if a == act or b == act then
		local u, v, sx, sy = a, b, nx, ny
		if b == act then u, v, sx, sy = b, a, -nx, -ny end
		local light = u.m / (u.m + v.m)
		-- the shooter bounces off with most of its speed, the target flies away; the duller the touch, the more they go on together
		local back = 1 - light + (light + 0.62 * (1.35 - light)) * live
		u.vx, u.vy = u.vx - sx * vn * back, u.vy - sy * vn * back
		local p = vn * (light + (min(1.25, 1.24 * light + 0.12) * (v.team ~= u.team and (u.ab.shove or 1) or 0.75) - light) * live)
		v.vx, v.vy = v.vx + sx * p, v.vy + sy * p
		if v.team ~= u.team then self:strike(u, v, sx * d, sy * d, vn) else self:assist(u, v) end
	else
		local j = (1 + 0.85 * live) * vn / (1 / ma + 1 / mb)
		a.vx, a.vy = a.vx - nx * j / ma, a.vy - ny * j / ma
		b.vx, b.vy = b.vx + nx * j / mb, b.vy + ny * j / mb
		if vn > 0.6 then self:emit({ e = "knock", a = a.n, b = b.n, x = a.x + nx * a.r, y = a.y + ny * a.r, nx = nx, ny = ny, s = vn }) end
		-- dominoes: an enemy thrown into another enemy hurts both a little
		if act and a.team == b.team and a.team ~= act.team and vn > 5 then
			local key = min(a.n, b.n) * 16 + max(a.n, b.n)
			if not self.domino[key] then
				self.domino[key] = true
				self:damage(a, act.atk * 0.22, act, "domino", -nx, -ny)
				self:damage(b, act.atk * 0.22, act, "domino", nx, ny)
			end
		end
	end
end

function M:strike(u, v, dx, dy, vn)
	if self.time < (self.hit_at[v.n] or -1) + 0.16 then return end
	if u.ab.pierce and self.inside[v.n] and self.time - (self.hit_at[v.n] or -9) < 0.6 then return end
	local blows = (self.blows[v.n] or 0) + 1
	if blows > MANY then return end
	self.blows[v.n] = blows
	self.inside[v.n] = true
	self.hit_at[v.n] = self.time
	local d = sqrt(dx * dx + dy * dy) + 1e-9
	local nx, ny = dx / d, dy / d
	local n = (self.hit_n[v.n] or 0) + 1
	self.hit_n[v.n] = n
	self.combo, self.hits = self.combo + 1, self.hits + 1
	local dmg = HURT * u.atk * max(0.45, min(1.2, vn / VREF)) * (AGAIN[n] or 0.3) * (1 + 0.05 * min(10, self.combo - 1)) * u.boost
	if u.frog > 0 then dmg = dmg * 0.5 end
	if self.smash then dmg = dmg * 1.6 end
	local king = 0
	for i = 1, #self.units do local k = self.units[i] if k.alive and k.team == u.team and k ~= u and k.ab.aura then king = max(king, k.a) end end
	dmg = dmg * (1 + king)
	if u.ab.power then dmg = dmg * u.ab.power(self, u, v, n) end
	self.rage[u.team] = min(100, self.rage[u.team] + (self.smash and 0 or 7))
	self:emit({ e = "hit", u = u.n, v = v.n, x = u.x + nx * u.r, y = u.y + ny * u.r, nx = nx, ny = ny, s = vn, combo = self.combo, smash = self.smash, big = vn > 18 or self.smash })
	local done = self:damage(v, dmg, u, "hit", nx, ny)
	self.best = max(self.best, u.team == 1 and done or 0)
	if u.ab.hit then u.ab.hit(self, u, v, done, nx, ny, n) end
	if v.ab.struck and v.alive then v.ab.struck(self, v, u) end
end

--- The hero of the shot has touched an ally: the ally helps in the way of its role, once a shot.
local ASSIST = {
	T = function(B, u, v) B:shield(u, v.atk * 0.9 * v.assist_k) end,
	F = function(B, u, v) B:wave(v.x, v.y, 3.0, v.team, v.atk * 0.40 * v.assist_k, 6, v, "assist") end,
	S = function(B, u, v)
		local t = B:nearest(v.x, v.y, 3 - v.team)
		if t then B:bolt(v, t, v.atk * 0.45 * v.assist_k, "shot") end
	end,
	H = function(B, u, v) B:heal(u, v.atk * 0.5 * v.assist_k, "assist") B:heal(v, v.atk * 0.25 * v.assist_k, "assist") end,
	C = function(B, u, v)
		local t = B:nearest(v.x, v.y, 3 - v.team)
		if t then B:emit({ e = "beam", u = v.n, v = t.n, k = "slow" }) B:status(t, "slow", 0.3 * v.assist_k) B:damage(t, v.atk * 0.15 * v.assist_k, v, "beam") end
	end,
	R = function(B, u, v)
		local s = speed_of(u)
		if s > 0.1 then local k = min(SPEED * 1.25, s + 9 * v.assist_k) / s u.vx, u.vy = u.vx * k, u.vy * k end
		B.hit_n = {}
	end,
}
function M:assist(u, v)
	if self.helped[v.n] or v.stun > 0 then return end
	self.helped[v.n] = true
	self:emit({ e = "assist", u = u.n, v = v.n, k = v.role })
	ASSIST[v.role](self, u, v)
	if v.ab.touched then v.ab.touched(self, v, u) end
	if u.ab.ally then u.ab.ally(self, u, v) end
	self.rage[u.team] = min(100, self.rage[u.team] + 5)
end

--- A missile: hits for sure, the picture needs the time of flight.
function M:bolt(u, t, dmg, kind, x, y)
	x, y = x or u.x, y or u.y
	local d = sqrt((t.x - x) ^ 2 + (t.y - y) ^ 2)
	local time = 0.12 + d / 34
	self:emit({ e = "bolt", u = u.n, v = t.n, x = x, y = y, k = kind, time = time })
	self:after(time, function(B, a, b, v)
		local src, dst = B.units[a], B.units[b]
		if dst.alive and not dst.away then
			local dx, dy = dst.x - x, dst.y - y
			local q = sqrt(dx * dx + dy * dy) + 1e-9
			B:damage(dst, v, src, kind, dx / q, dy / q)
			if dst.alive then B:push(dst, dx / q, dy / q, 4) end
		end
	end, u.n, t.n, dmg)
end

function M:step()
	local DT = self.h
	self.time = self.time + DT
	local units, n = self.units, #self.units
	-- things that move
	self.clock = self.clock + DT
	for i = 1, #self.things do
		local o = self.things[i]
		local d = o.d
		if d.t == "spinner" or d.t == "orbit" then o.a = (o.a + d.speed * DT) % (2 * pi)
		elseif d.t == "saw" then
			o.a = (o.a + d.speed * DT) % (2 * pi)
			local s = sin(o.a)
			o.x, o.y = d.x + d.dx * s, d.y + d.dy * s
		end
	end
	local drag = exp(-DRAG * (self.arena.drag or 1) * DT)
	local fr = FRICTION * (self.arena.drag or 1) * DT
	local age = self.time - self.start
	local tired = age > LIMIT and exp(-6 * DT) or 1
	local fresh = max(0, min(1, 1 - (age - TIRE) / (LIMIT - TIRE)))
	self.fresh = fresh -- 1: a new shot, 0: time to stop
	local wx, wy = self.wind_x * DT * fresh, self.wind_y * DT * fresh
	for i = 1, n do
		local u = units[i]
		if u.move and u.alive and not u.away then
			u.x, u.y = u.x + u.vx * DT, u.y + u.vy * DT
			if u == self.active then self.path = self.path + speed_of(u) * DT if u.ab.roll then u.ab.roll(self, u) end end
			local w = u.ab.steady and 0 or 1
			u.vx, u.vy = (u.vx + wx * w) * drag * tired, (u.vy + wy * w) * drag * tired
			local s = speed_of(u)
			if s > fr + SLEEP and age < HARD then u.vx, u.vy = u.vx * (s - fr) / s, u.vy * (s - fr) / s
			else u.vx, u.vy, u.move = 0, 0, false end
		end
	end
	for i = 1, n do
		local a = units[i]
		if a.alive and not a.away then
			for j = i + 1, n do
				local b = units[j]
				if b.alive and not b.away and (a.move or b.move) then self:pair(a, b) end
			end
		end
	end
	for i = 1, n do
		local u = units[i]
		if u.move and u.alive and not u.away then
			self:things_of(u)
			if u.alive and not u.away then self:walls_of(u) end
			if #self.drops > 0 and u.alive then self:drops_of(u) end
		end
	end
	local q = self.q
	if #q > 0 then
		local i = 1
		while i <= #q do
			if q[i].t <= self.time then
				local f = table.remove(q, i)
				f.fn(self, f.a, f.b, f.c)
			else i = i + 1 end
		end
	end
end

--- Things left on the floor by heroes: cake, trap, fire, turret.
function M:drop(o)
	o.n = (self.drop_n or 0) + 1
	self.drop_n = o.n
	self.drops[#self.drops + 1] = o
	self:emit({ e = "drop", n = o.n, k = o.k, x = o.x, y = o.y, team = o.team })
	return o
end
function M:undrop(o, why)
	for i, p in ipairs(self.drops) do if p == o then table.remove(self.drops, i) break end end
	self:emit({ e = "undrop", n = o.n, why = why })
end
function M:drops_of(u)
	for i = #self.drops, 1, -1 do
		local o = self.drops[i]
		if o and (u.x - o.x) ^ 2 + (u.y - o.y) ^ 2 < (u.r + o.r) ^ 2 then
			local f = AB.drops[o.k]
			if f and f(self, o, u) then self:undrop(o, "used") end
		end
	end
end

function M:resting()
	if #self.q > 0 then return false end
	for i = 1, #self.units do local u = self.units[i] if u.alive and (u.move or u.away) then return false end end
	return true
end

-- ==================================================================== TURNS
function M:begin()
	self.has_gap = false
	for _, s in ipairs(self.segs) do if s.kind == "gap" then self.has_gap = true end end
	self:next_turn(true)
end

function M:weather()
	local a = self.arena
	if a.wind then
		local w = self.rng:int(0, 7) * pi / 4
		self.wind_x, self.wind_y = cos(w) * a.wind, sin(w) * a.wind
	end
	if a.bolts then
		self.bolts = {}
		for i = 1, a.bolts do
			-- the strikes are aimed at both halves alike
			local s = i % 2 == 0 and 1 or -1
			self.bolts[i] = { x = self.rng:range(-4.6, 4.6), y = s * self.rng:range(1.4, 7.4), r = 1.5 }
		end
	end
	self:emit({ e = "weather" })
end

--- Which lanes fire at the end of this turn.
function M:lane_ready(d) return self.turn % d.every == d.phase end

function M:arena_turn()
	-- at the end of a shot: the arena makes its move
	for i, o in ipairs(self.things) do
		local d = o.d
		if d.t == "lane" and self:lane_ready(d) then
			self:emit({ e = "lane", i = i })
			local x0, x1 = d.x, d.x + d.dx * d.len
			for _, u in ipairs(self.units) do
				if u.alive and not u.away and abs(u.y - d.y) < d.w / 2 + u.r * 0.55 and u.x > min(x0, x1) - 1 and u.x < max(x0, x1) + 1 then
					self:after(0.18 + abs(u.x - x0) * 0.03, function(B, n, k)
						local v = B.units[n]
						if B:hazard(v, d.k, "lane" .. i, d.kind) and v.alive then
							if d.push then B:push(v, d.dx, 0, d.push) else B:status(v, "burn", 1, v.max * 0.03) end
						end
					end, u.n)
				end
			end
		elseif d.t == "belt" then
			for _, u in ipairs(self.units) do
				if u.alive and not u.away and G.in_zone(d, u.x, u.y) and not u.ab.steady then
					u.vy, u.move = u.vy + d.ay * 5.2, true
					self:emit({ e = "carry", u = u.n })
				end
			end
		elseif d.t == "zone" then
			for _, u in ipairs(self.units) do
				if u.alive and not u.away and u.team == self.team and G.in_zone(d, u.x, u.y) then
					if d.kind == "heal" then self:heal(u, u.max * d.k, "spring")
					elseif d.kind == "lava" then u.haz = nil self:hazard(u, d.k * 0.7, "lava" .. i, "lava") end
				end
			end
		end
	end
	if #self.bolts > 0 then
		for _, b in ipairs(self.bolts) do
			self:emit({ e = "strike", x = b.x, y = b.y, r = b.r })
			for _, u in ipairs(self.units) do
				if u.alive and not u.away and (u.x - b.x) ^ 2 + (u.y - b.y) ^ 2 < (b.r + u.r * 0.6) ^ 2 then self:hazard(u, self.arena.bolt_k, "bolt", "thunder") end
			end
		end
		self.bolts = {}
	end
end

--- Called when everything has stopped: stages of the end of a shot, each of them may set things in motion again.
function M:settle()
	local u = self.active
	self.stage = self.stage + 1
	-- what the end of the shot sets in motion gets its own second of free way, however long the shot was
	self.start = max(self.start, self.time - (LIMIT - 1.2))
	if self.stage == 1 then
		if u.alive and u.ab.stop then u.ab.stop(self, u) end
	elseif self.stage == 2 then
		for i = 1, #self.drops do
			local o = self.drops[i]
			if o and o.k == "turret" and o.team == self.team then AB.turret(self, o) end
		end
	elseif self.stage == 3 then
		self:arena_turn()
	elseif self.stage == 4 then
		for i = 1, #self.units do
			local v = self.units[i]
			if v.alive and v.team == self.team then
				if v.burn > 0 then v.burn = v.burn - 1 self:damage(v, v.burn_d, nil, "burn") if v.burn == 0 then v.burn_d = 0 end end
				if v.alive and v.pois > 0 then v.pois = v.pois - 1 self:damage(v, v.pois_d, nil, "pois") if v.pois == 0 then v.pois_d = 0 end end
			end
		end
		for i = #self.drops, 1, -1 do
			local o = self.drops[i]
			if o.life and o.team == self.team then
				o.life = o.life - 1
				if o.life <= 0 then self:undrop(o, "old") end
			end
		end
		if self.round >= STORM then
			self:emit({ e = "gloom" })
			self:each(self.team, function(v) self:damage(v, v.max * 0.05 * (self.round - STORM + 1), nil, "gloom") end)
		end
	else
		self:end_turn()
	end
end

function M:check_over()
	local a, b = self:alive(1), self:alive(2)
	if a > 0 and b > 0 then return false end
	self.phase = "over"
	self.winner = a > 0 and 1 or b > 0 and 2 or (3 - self.team) -- both fell: the one who shot has lost
	self:emit({ e = "over", winner = self.winner })
	return true
end

function M:end_turn()
	local u = self.active
	u.boost = 1
	if self:check_over() then return end
	if u.alive and u.again and not self.second then
		u.again = nil
		self.second = true
		self:emit({ e = "again", u = u.n })
		self.phase = "aim"
		return
	end
	self.second = nil
	self.team = 3 - self.team
	if self.team == self.first then self.round = self.round + 1 end
	self:next_turn()
end

--- A second chance: the two strongest of the fallen stand up with a part of their health and full rage, their side shoots.
function M:revive(team, k)
	local list = {}
	for _, u in ipairs(self.units) do if u.team == team and not u.mini then list[#list + 1] = u end end
	table.sort(list, function(a, b) if a.max ~= b.max then return a.max > b.max end return a.n < b.n end)
	for i = 1, min(2, #list) do
		local u = list[i]
		u.alive, u.hp, u.away, u.fell, u.move = true, floor(u.max * (k or 0.45)), nil, nil, false
		u.burn, u.pois, u.stun, u.slow, u.frog, u.shield = 0, 0, 0, 0, 0, 0
		u.x, u.y, u.vx, u.vy = u.hx, u.hy, 0, 0
		for _, w in ipairs(self.units) do
			if w ~= u and w.alive then
				local dx, dy = w.x - u.x, w.y - u.y
				local d, need = sqrt(dx * dx + dy * dy), u.r + w.r + 0.05
				if d < need then
					if d < 0.01 then dx, dy, d = 0, team == 1 and 1 or -1, 1 end
					w.x, w.y = u.x + dx / d * need, u.y + dy / d * need
					self:walls_of(w)
				end
			end
		end
		self:emit({ e = "reborn", u = u.n, second = true })
	end
	self.winner, self.q, self.second = nil, {}, nil
	self.rage[team] = 100
	self.team = team
	self.round = self.round + 1
	self:next_turn()
end

--- The next living hero of the team in the order of the slots.
function M:pick(team)
	local n = #self.units
	local i = self.idx[team]
	for _ = 1, n do
		i = i % n + 1
		local u = self.units[i]
		if u.team == team and u.alive then return u, i end
	end
end

--- Order of the coming shots of a team, for the panel.
function M:order(team)
	local out, i, n = {}, self.idx[team], #self.units
	for _ = 1, n do
		i = i % n + 1
		local u = self.units[i]
		if u.team == team and u.alive then out[#out + 1] = u end
	end
	return out
end

function M:next_turn(first)
	self.turn = self.turn + 1
	if not first then
		for i, o in ipairs(self.things) do
			if o.d.t == "spikes" then
				o.on = (self.turn + o.d.group) % 2 == 1
				self:emit({ e = "spikes", i = i, on = o.on })
			elseif not o.on then
				o.back = o.back - 1
				if o.back <= 0 then
					local free = true
					for _, u in ipairs(self.units) do if u.alive and (u.x - o.x) ^ 2 + (u.y - o.y) ^ 2 < (u.r + o.d.r + 0.1) ^ 2 then free = false end end
					if free then o.on, o.hp = true, o.d.hp or 0 self:emit({ e = "grow", i = i }) end
				end
			end
		end
		self:weather()
	end
	for _ = 1, #self.units + 1 do
		local u, i = self:pick(self.team)
		self.idx[self.team] = i
		self.active = u
		if u.stun > 0 then
			u.stun = u.stun - 1
			self:emit({ e = "skip", u = u.n })
			if self:alive(self.team) == 1 then
				-- the only one left is stunned: the other side shoots again
				self.team = 3 - self.team
				if self.team == self.first then self.round = self.round + 1 end
			end
		else break end
	end
	local u = self.active
	u.turns = u.turns + 1
	if u.cd > 0 then u.cd = u.cd - 1 end
	if u.ab.turn then u.ab.turn(self, u) end
	self.phase = "aim"
	self.combo = 0
	self:emit({ e = "turn", team = self.team, u = u.n, round = self.round })
end

function M:shoot(dx, dy, power, smash)
	if self.phase ~= "aim" then return false end
	local d = sqrt(dx * dx + dy * dy)
	if d < 1e-6 then return false end
	local u = self.active
	self.phase, self.stage, self.start = "roll", 0, self.time
	self.hit_at, self.hit_n, self.helped, self.domino, self.inside, self.touch, self.blows, self.kicks = {}, {}, {}, {}, {}, {}, {}, {}
	self.combo, self.walls, self.path = 0, 0, 0
	self.smash = smash and self.rage[u.team] >= 100 or false
	if self.smash then self.rage[u.team] = 0 end
	for i = 1, #self.units do self.units[i].slam = nil end
	local v = SPEED * (0.30 + 0.70 * max(0, min(1, power))) * u.spd * (1 - min(0.7, u.slow)) * (self.smash and 1.3 or 1)
	u.slow = 0
	u.vx, u.vy, u.move = dx / d * v, dy / d * v, true
	self:emit({ e = "launch", u = u.n, dx = dx / d, dy = dy / d, v = v, smash = self.smash })
	return true
end

function M:frame()
	self:step()
	if self:alive(1) == 0 or self:alive(2) == 0 then
		-- the last blow is seen to the end, but nothing more happens
		if self:check_over() then return end
	end
	if self:resting() then
		if self.active.frog > 0 and self.stage == 0 then self.active.frog = self.active.frog - 1 end
		self:settle()
	end
end

function M:update(dt)
	if self.phase ~= "roll" then return end
	self.acc = min(0.25, (self.acc or 0) + dt)
	while self.acc >= DT and self.phase == "roll" do
		self.acc = self.acc - DT
		self:frame()
	end
end

--- To the end of the shot at once.
function M:finish()
	local n = 0
	while self.phase == "roll" and n < 40 / self.h do n = n + 1 self:frame() end
	return n
end

-- ==================================================================== AIMING
--- The way of the shot up to the first hero (or `far` seconds): { x, y, x, y, ... }, what it meets, and where that one goes.
function M:trace(dx, dy, power, smash, far)
	local c = self:clone()
	if not c:shoot(dx, dy, power, smash) then return {} end
	c.tracing = true
	local u = c.active
	local pts, n = { u.x, u.y }, 0
	local hit
	local keep = c.pair
	c.pair = function(_, a, b)
		local ddx, ddy = b.x - a.x, b.y - a.y
		if ddx * ddx + ddy * ddy < (a.r + b.r) ^ 2 and (a == u or b == u) then
			local o = a == u and b or a
			if not (u.ab.pierce and o.team ~= u.team) then hit = o return end
			hit = hit or nil
		end
	end
	local limit = (far or 1.6) * 120
	while n < limit and not hit and u.move and u.alive and not u.away do
		n = n + 1
		c:step()
		if n % 4 == 0 or hit then pts[#pts + 1] = u.x pts[#pts + 1] = u.y end
	end
	c.pair = keep
	pts[#pts + 1] = u.x pts[#pts + 1] = u.y
	local out
	if hit then
		local ex, ey = hit.x - u.x, hit.y - u.y
		local d = sqrt(ex * ex + ey * ey) + 1e-9
		out = { u = hit.n, x = u.x, y = u.y, nx = ex / d, ny = ey / d, ally = hit.team == u.team }
	end
	return pts, out
end

return M
