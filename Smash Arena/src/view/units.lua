-- Heroes on the screen: where they stand, how they lean, blink, fly off and come back. The battle knows nothing of it.
local F = require("src.view.field")
local models = require("src.view.models")
local cam = require("src.view.cam")
local fx = require("src.view.fx")
local heroes = require("src.data.heroes_db")
local M = { list = {} }
local v3, v4 = vmath.vector3, vmath.vector4
local rot_y = vmath.quat_rotation_y
local sin, cos, exp, max, min, abs, sqrt, pi, floor = math.sin, math.cos, math.exp, math.max, math.min, math.abs, math.sqrt, math.pi, math.floor

M.TEAM = { v4(0.16, 0.55, 1.0, 1), v4(1.0, 0.22, 0.26, 1) }
local function color(h) return v4(tonumber(h:sub(1, 2), 16) / 255, tonumber(h:sub(3, 4), 16) / 255, tonumber(h:sub(5, 6), 16) / 255, 1) end
M.color = {}
for _, h in ipairs(heroes.list) do M.color[h.key] = color(h.color) end

local U = {}
U.__index = U
local HEIGHT = 2.45

--- u: the hero of the battle; look: { stand = {r,g,b}, trail = ... }
function M.add(u, look)
	local self = setmetatable({ u = u, n = u.n, team = u.team, look = look or {}, s = u.r, k = 1, h = 0, vh = 0, lx = 0, ly = 0, vx = 0, vy = 0, swing = 0, squash = 0, vq = 0, flash = 0, face = 0, on = {},
		x = u.x, y = u.y, hp = u.hp, c = M.color[u.key], shown = true, jolt = 0 }, U)
	self.o = models.new(u.skin == "bones" and "skeleton" or u.key)
	self:paint()
	self.sh = models.new("shadow")
	models.tint(self.sh, v4(0.05, 0.04, 0.12, 0.5))
	self.fx = factory.create("/fx#loop")
	M.list[u.n] = self
	self:place(0, 0)
	return self
end

function U:paint()
	local s = self.look.stand or { 0.79, 0.54, 0.29 }
	models.paint(self.o, M.TEAM[self.team], v4(s[1], s[2], s[3], 1))
end

function M.clear()
	for _, q in pairs(M.list) do q:delete() end
	M.list = {}
end
function U:delete()
	models.delete(self.o)
	models.delete(self.sh)
	go.delete(self.fx)
	for _, n in ipairs({ "cap", "dizzy", "shell", "frogm" }) do if self[n] then models.give(self[n]) self[n] = nil end end
end

function U:loop(name, want)
	if self.on[name] == want then return end
	self.on[name] = want
	local url = msg.url(nil, self.fx, name)
	if want then particlefx.play(url) else particlefx.stop(url) end
end

-- something that hangs on a hero while it lasts
local function hang(self, slot, model, want, dt, setup)
	local kk = slot .. "_k"
	local k = self[kk] or 0
	local goal = want and 1 or 0
	if k == goal and k == 0 then return end
	k = goal > k and min(1, k + dt * 6) or max(0, k - dt * 7)
	if goal > 0 and not self[slot] then self[slot] = models.take(model) if setup then setup(self[slot]) end end
	self[kk] = k
	if k == 0 and self[slot] then models.give(self[slot]) self[slot] = nil end
	return self[slot], k
end

-- ================================================================== MOTIONS
--- A push of the figure: it bends in the direction (dx, dy) of the battle and swings back.
function U:kick(dx, dy, k)
	local wx, wz = F.xz(dx, dy)
	self.vx = self.vx + wz * k * 9
	self.vy = self.vy - wx * k * 9
end
function U:hit(dx, dy, k)
	self:kick(dx, dy, k)
	self.flash = min(1, 0.55 + 0.4 * k)
	self.vq = self.vq + 5 * k
end
function U:attack() self.swing = 1 self.vq = self.vq - 4 end
function U:hop(v) if self.h <= 0.01 then self.vh = v or 5 end end
function U:squeeze(v) self.vq = self.vq + v end
function U:pop() self.k = 0.01 self.popping = true end

--- Knocked out: flies off, turning over.
function U:die(dx, dy, strong)
	local d = sqrt(dx * dx + dy * dy)
	if d < 0.01 then dx, dy, d = 0, self.team == 1 and -1 or 1, 1 end
	self.dead = { t = 0, dx = dx / d, dy = dy / d, v = strong and 15 or 9, up = strong and 13 or 9, x = self.x, y = self.y, spin = (self.n % 2 == 0 and 1 or -1) * (strong and 11 or 7) }
	self.flash = 1
	for name in pairs(self.on) do self:loop(name, false) end
end
function U:fall(kind) self.falling = { t = 0, kind = kind } end
function U:back() self.falling = nil self.drop = 1 self.h = 7 self.vh = 0 self.k = 1 end
function U:revive() self.dead, self.gone, self.k = nil, nil, 0.01 self.popping = true msg.post(self.o.url, "enable") msg.post(self.sh.url, "enable") end

function U:place(dt, t)
	local s = self.s * self.k
	local p = F.at(self.x, self.y, max(-20, self.h))
	go.set_position(p, self.o.id)
	go.set_scale(v3(max(0.001, s)), self.o.id)
	go.set_position(F.at(self.x, self.y, 0.05), self.sh.id)
	local q = s * 1.42 * (1 / (1 + max(0, self.h) * 0.22))
	go.set_scale(v3(max(0.001, self.h < -0.2 and 0 or q)), self.sh.id)
end

function U:update(dt, t, B, aim)
	local u = self.u
	if self.gone then return end
	-- where it is
	if self.dead then
		local d = self.dead
		d.t = d.t + dt
		self.x, self.y = d.x + d.dx * d.v * d.t, d.y + d.dy * d.v * d.t
		self.h = max(-3, d.up * d.t - 13 * d.t * d.t)
		self.k = max(0.001, 1 - max(0, d.t - 0.45) * 1.6)
		self.flash = max(0, 1 - d.t * 3)
		self:place(dt, t)
		local wx, wz = F.xz(d.dx, d.dy)
		go.set_rotation(vmath.quat_axis_angle(vmath.normalize(v3(wz, 0.25, -wx)), d.spin * d.t), self.o.id)
		go.set(self.o.url, "tint.w", self.flash)
		if d.t > 1.05 then
			self.gone = true
			msg.post(self.o.url, "disable")
			msg.post(self.sh.url, "disable")
			for _, n in ipairs({ "cap", "dizzy", "shell", "frogm" }) do if self[n] then models.give(self[n]) self[n] = nil end end
		end
		return
	end
	if self.falling then
		local f = self.falling
		f.t = f.t + dt
		if f.kind == "hole" then self.k = max(0.001, 1 - f.t * 2.2) self.x, self.y = self.x * exp(-dt * 6), self.y * exp(-dt * 6)
		else self.h = -14 * f.t * f.t self.k = max(0.001, 1 - f.t * 0.9) end
		go.set_rotation(rot_y(self.face + f.t * 14), self.o.id)
		self:place(dt, t)
		return
	end
	local sp = sqrt(u.vx * u.vx + u.vy * u.vy)
	self.x, self.y = u.x, u.y
	if self.drop then
		self.vh = self.vh - 46 * dt
		self.h = self.h + self.vh * dt
		if self.h <= 0 then
			self.h, self.vh, self.drop = 0, 0, nil
			self.vq = 7
			fx.play("dust", self.x, self.y, 0.2, 1.2, v4(1, 0.95, 0.85, 1))
			cam.shake(0.25)
		end
	elseif self.vh ~= 0 or self.h > 0 then
		self.vh = self.vh - 34 * dt
		self.h = self.h + self.vh * dt
		if self.h <= 0 then self.h, self.vh = 0, 0 self.vq = self.vq + 3 end
	end
	if self.popping then
		self.pt = (self.pt or 0) + dt * 3.2
		local f = min(1, self.pt)
		self.k = 1 + 2.70158 * (f - 1) ^ 3 + 1.70158 * (f - 1) ^ 2
		if f >= 1 then self.k, self.popping, self.pt = 1, nil, nil end
	end
	-- the figure hangs on a spring: leans back when it speeds up and nods when it stops
	local wx, wz = F.xz(u.vx, u.vy)
	local ax, ay = -wz * 0.016, wx * 0.016
	if u.move and u == B.active and sp > 4 then ax, ay = wz * 0.020, -wx * 0.020 end
	if aim then ax, ay = -aim[2] * 0.42 * aim[3], aim[1] * 0.42 * aim[3] end
	ax, ay = max(-0.5, min(0.5, ax)), max(-0.5, min(0.5, ay))
	local n = max(1, math.ceil(dt / 0.012))
	local q = dt / n
	for _ = 1, n do
		self.vx = self.vx + ((ax - self.lx) * 260 - self.vx * 13) * q
		self.vy = self.vy + ((ay - self.ly) * 260 - self.vy * 13) * q
		self.lx, self.ly = self.lx + self.vx * q, self.ly + self.vy * q
		self.vq = self.vq + ((aim and 0.35 * aim[3] or 0) * 420 - self.squash * 420 - self.vq * 17) * q
		self.squash = self.squash + self.vq * q
	end
	self.lx, self.ly = max(-0.95, min(0.95, self.lx)), max(-0.95, min(0.95, self.ly))
	self.squash = max(-0.55, min(0.85, self.squash))
	self.swing = max(0, self.swing - dt * 3.2)
	self.flash = max(0, self.flash - dt * 4.6)
	-- the face follows the way of the shot, but is always seen
	local want = 0
	if aim then want = math.atan2(aim[1], 1.1 + max(0, aim[2])) elseif sp > 2 then want = math.atan2(wx, abs(wz) + sp * 0.7) end
	self.face = self.face + (want - self.face) * (1 - exp(-dt * 9))
	local stun = u.stun > 0
	go.set_rotation(rot_y(self.face + (stun and sin(t * 3) * 0.3 or 0)), self.o.id)
	self:place(dt, t)
	local frog = u.frog > 0
	local sw = self.swing > 0 and sin(self.swing * pi) or 0
	local a = v4(self.lx, self.ly, sw, self.squash)
	go.set(self.o.url, "anim", a)
	local cold = u.slow > 0
	self.cold = (self.cold or 0) + ((cold and 1 or 0) - (self.cold or 0)) * (1 - exp(-dt * 6))
	local k, pz = self.cold, u.pois > 0 and 0.35 or 0
	local tint = v4(1 - 0.45 * k - pz * 0.5, 1 - 0.12 * k + pz * 0.15, 1 + 0.15 * k - pz, self.flash)
	models.tint(self.o, tint)
	-- what hangs on it
	local o, e = hang(self, "frogm", "frog", frog, dt, function(m) models.paint(m, M.TEAM[self.team], v4(0.5, 0.9, 0.4, 1)) end)
	if frog ~= self.was_frog then self.was_frog = frog msg.post(self.o.url, frog and "disable" or "enable") end
	if o then
		go.set_position(F.at(self.x, self.y, self.h + abs(sin(t * 2.6 + self.n)) * 0.22), o.id)
		go.set_rotation(rot_y(self.face), o.id)
		go.set_scale(v3(self.s * 1.05 * e), o.id)
		go.set(o.url, "anim", a)
		models.tint(o, v4(1, 1, 1, self.flash))
	end
	o, e = hang(self, "cap", "icecap", cold, dt)
	if o then go.set_position(F.at(self.x, self.y, self.h), o.id) go.set_scale(v3(self.s * 1.1 * e, self.s * e, self.s * 1.1 * e), o.id) end
	o, e = hang(self, "dizzy", "stars", stun, dt)
	if o then go.set_position(F.at(self.x, self.y, self.h + HEIGHT * self.s), o.id) go.set_rotation(rot_y(t * 4), o.id) go.set_scale(v3(self.s * 1.1 * e), o.id) end
	local shield = u.shield > 0
	o, e = hang(self, "shell", "bubble", shield, dt, function(m) models.anim(m, v4(0.35, self.n, 0, 0)) end)
	if o then
		local g = 1 + 0.02 * sin(t * 5 + self.n) + self.flash * 0.10
		go.set_position(F.at(self.x, self.y, self.h + 1.05 * self.s), o.id)
		go.set_scale(v3(self.s * 1.40 * e * g), o.id)
		models.tint(o, v4(0.55, 0.80, 1, 0.80))
	end
	self:loop("l_burn", u.burn > 0)
	self:loop("l_pois", u.pois > 0)
	self:loop("l_slow", cold)
	self:loop("l_boost", u.boost > 1.05 and u.alive)
	self:loop("l_smash", B.smash == true and u == B.active and B.phase == "roll" and sp > 3)
	if cam.state.rot then
		go.set_position(F.at(self.x, self.y, self.h + 0.8 * self.s), self.fx)
		go.set_rotation(cam.state.rot, self.fx)
	end
	-- the ribbon of the one who flies
	if sp > 7 then
		local c = self.look.trail
		if c == "stars" then
			c = v4(1, 0.90, 0.42, 1)
			if t - (self.star or 0) > 0.05 then self.star = t fx.play("sparkle", self.x - u.vx * 0.02, self.y - u.vy * 0.02, 0.5, 0.3) end
		end
		if c == "rainbow" then local p = t * 6 c = v4(0.5 + 0.5 * cos(p), 0.5 + 0.5 * cos(p + 2.1), 0.5 + 0.5 * cos(p + 4.2), 1) end
		c = c or self.c
		local main = u == B.active
		if B.smash and main then c = v4(1, 0.5, 0.1, 1) end
		local al = min(1, (sp - 7) / 9) * (main and 0.85 or 0.4)
		fx.ribbon("u" .. self.n, self.x, self.y, u.vx, u.vy, self.s * (main and 0.75 or 0.5), v4(c.x, c.y, c.z, al), t)
	else fx.ribbon("u" .. self.n, 0, 0, 1, 0, 0, nil, t) end
end

--- Above the head, in the world: for the bars of health.
function U:head()
	local p = F.at(self.x, self.y, self.h + HEIGHT * self.s * self.k)
	return p.x, p.y, p.z
end

function M.update(dt, t, B, aim)
	for _, q in pairs(M.list) do q:update(dt, t, B, aim and B.active and aim.n == q.n and aim or nil) end
end
return M
