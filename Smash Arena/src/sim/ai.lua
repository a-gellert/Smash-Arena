-- The computer opponent: tries shots on copies of the battle and takes a good one. A weaker opponent tries fewer
-- shots, sees them less clearly and has a shaky hand. The thinking is cut into pieces: call :think() every frame.
local R = require("src.sim.rng")
local M = { STEP = 1 / 60 } -- the copies run in bigger steps: twice as fast, nearly the same
M.__index = M
local sin, cos, pi, min, max = math.sin, math.cos, math.pi, math.min, math.max

--- skill 0..1
function M.new(B, skill, seed)
	local self = setmetatable({ B = B, skill = max(0, min(1, skill)), rng = R.new((seed or 1) + B.turn * 77), n = 0, best = nil, list = {} }, M)
	local u = B.active
	local tries = math.floor(5 + 21 * self.skill)
	local foes = {}
	for _, v in ipairs(B.units) do if v.alive and v.team ~= u.team then foes[#foes + 1] = v end end
	-- first straight at every enemy, then around, then anywhere
	for _, v in ipairs(foes) do self.list[#self.list + 1] = { math.atan2(v.y - u.y, v.x - u.x) + self.rng:range(-0.05, 0.05), self.rng:range(0.8, 1) } end
	while #self.list < tries do
		local a
		if self.rng:chance(0.55) and #foes > 0 then
			local v = self.rng:pick(foes)
			a = math.atan2(v.y - u.y, v.x - u.x) + self.rng:range(-0.35, 0.35)
		else a = self.rng:range(-pi, pi) end
		self.list[#self.list + 1] = { a, self.rng:chance(0.8) and self.rng:range(0.82, 1) or self.rng:range(0.45, 0.8) }
	end
	self.smash = B.rage[u.team] >= 100 and self.rng:chance(0.35 + 0.65 * self.skill)
	return self
end

function M.value(B, team, before)
	local s = 0
	for i, u in ipairs(B.units) do
		local was = before[i]
		if was then
			local hp = u.alive and u.hp + u.shield * 0.8 or 0
			local lost = (was - hp) / u.max
			local w = u.team == team and -0.85 or 1
			s = s + lost * w
			if was > 0 and not u.alive then s = s + 0.55 * w end
			if u.alive then s = s + w * (0.10 * min(1, u.stun) + 0.08 * u.slow + 0.10 * min(1, u.frog) + (u.burn * u.burn_d + u.pois * u.pois_d) / u.max * 0.8) end
		elseif u.alive then s = s + (u.team == team and 0.3 or -0.3) end
	end
	return s
end

--- Up to `budget` steps of thinking (all of it without an argument); true when the choice is made.
function M:think(budget)
	budget = budget or 1e9
	local B = self.B
	local team = B.active.team
	if not self.before then
		self.before = {}
		for i, u in ipairs(B.units) do self.before[i] = u.alive and u.hp + u.shield * 0.8 or 0 end
	end
	while budget > 0 do
		local c = self.copy
		if not c then
			self.n = self.n + 1
			local q = self.list[self.n]
			if not q then return true end
			c = B:clone()
			c.h = M.STEP
			c:shoot(cos(q[1]), sin(q[1]), q[2], self.smash)
			self.copy, self.steps = c, 0
		end
		while budget > 0 and c.phase == "roll" and self.steps < 20 / M.STEP do
			c:frame()
			self.steps, budget = self.steps + 1, budget - 1
		end
		if c.phase == "roll" and self.steps < 20 / M.STEP then return false end
		local q = self.list[self.n]
		local v = M.value(c, team, self.before) + self.rng:range(-1, 1) * 0.35 * (1 - self.skill)
		if not self.best or v > self.best.v then self.best = { v = v, a = q[1], p = q[2] } end
		self.copy = nil
	end
	return self.n >= #self.list and not self.copy
end

--- angle, power, smash
function M:choice()
	local b = self.best or { a = self.rng:range(0, 2 * pi), p = 1 }
	local shake = 0.16 * (1 - self.skill) ^ 1.3
	return b.a + self.rng:range(-shake, shake), max(0.3, min(1, b.p + self.rng:range(-0.1, 0.1) * (1 - self.skill))), self.smash
end

return M
