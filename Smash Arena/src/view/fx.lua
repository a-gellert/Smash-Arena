-- Effects: bursts of particles, rings, beams, missiles, marks on the floor. All coordinates are those of the battle.
local F = require("src.view.field")
local models = require("src.view.models")
local trails = require("src.view.trails")
local cam = require("src.view.cam")
local emitters = require("src.data.gen.fx_emitters")
local M = {}
local v3, v4 = vmath.vector3, vmath.vector4
local sin, cos, max, min, floor, pi, sqrt = math.sin, math.cos, math.max, math.min, math.floor, math.pi, math.sqrt
local rot_y = vmath.quat_rotation_y
local TINT = hash("tint")
local pool, at, N = {}, 0, 18
local flat, shots, waits = {}, {}, {}

function M.init()
	for i = 1, N do pool[i] = factory.create("/fx#once") end
	trails.init(factory.create("/fx#trail"))
end

function M.clear()
	for _, q in ipairs(flat) do models.give(q.o) end
	for _, q in ipairs(shots) do models.give(q.o) end
	flat, shots, waits = {}, {}, {}
	trails.clear()
	trails.update(0)
end

--- A burst turned to the camera.
function M.play(name, x, y, h, scale, tint, world)
	at = at % N + 1
	local id = pool[at]
	go.set_position(world and v3(x, h, y) or F.at(x, y, h or 0.8), id)
	go.set_rotation(cam.state.rot or vmath.quat(), id)
	go.set_scale(scale or 1, id)
	local url = msg.url(nil, id, name)
	particlefx.play(url)
	if tint and emitters[name] then for _, e in ipairs(emitters[name]) do particlefx.set_constant(url, e, TINT, tint) end end
end

--- Something flat that lives for a while. o: { kind, x, y, h, r0, r1, sy, life, c, a, w, p, len, turn, ease }
function M.flat(o)
	local m = models.take(o.top == false and "disc" or "light")
	o.o, o.t = m, 0
	o.r1 = o.r1 or o.r0
	go.set_position(F.at(o.x, o.y, o.h or 0.08), m.id)
	go.set_rotation(o.turn or F.quat, m.id)
	models.anim(m, v4(o.kind, o.p or 0, o.len or 1, o.w or 0))
	models.tint(m, v4(o.c.x, o.c.y, o.c.z, 0))
	flat[#flat + 1] = o
	return o
end
function M.wave(x, y, r, c, life, w) M.flat({ kind = 11, x = x, y = y, h = 0.12, r0 = r * 0.15, r1 = r, life = life or 0.45, c = c, a = 1, w = w or 0.35 }) end
function M.scorch(x, y, r, c) M.flat({ kind = 15, x = x, y = y, h = 0.05, r0 = r, life = 7, c = c or v4(0.06, 0.04, 0.05, 1), a = 0.55, p = x * 3 + y, top = false, hold = true }) end
function M.crack(x, y, r) M.flat({ kind = 18, x = x, y = y, h = 0.055, r0 = r, life = 6, c = v4(0.08, 0.06, 0.10, 1), a = 0.6, p = x * 7 + y * 3, top = false, hold = true }) end
function M.glow(x, y, r, c, life) M.flat({ kind = 12, x = x, y = y, h = 0.10, r0 = r, r1 = r * 1.15, life = life or 0.35, c = c, a = 0.95 }) end

--- A ray between two points at the height h.
function M.beam(x1, y1, x2, y2, c, life, w, wild, h)
	local dx, dy = x2 - x1, y2 - y1
	local d = sqrt(dx * dx + dy * dy)
	if d < 0.01 then return end
	M.flat({ kind = 16, x = (x1 + x2) / 2, y = (y1 + y2) / 2, h = h or 1.0, r0 = d / 2, sy = w or 0.5, life = life or 0.3, c = c, a = 1, len = d, w = wild or 1, p = x1 * 3 + y2, turn = F.along(dx, dy), beam = true })
end

--- Lightning from the sky to the floor: a standing ribbon turned to the camera.
function M.bolt(wx, wz)
	for i = 1, 2 do
		local m = models.take("light")
		local tall = 7
		local q = { o = m, t = 0, life = 0.30 + 0.08 * i, r0 = tall, r1 = tall, sy = 1.7 - i * 0.5, beam = true, a = 1, c = i == 1 and v4(0.45, 0.65, 1, 1) or v4(0.9, 0.95, 1, 1) }
		-- the long side goes up, the plane looks at the camera
		local pitch = cam.state.tilt or 1
		go.set_position(v3(wx, tall * cos(0.15), wz), m.id)
		go.set_rotation(vmath.quat_rotation_x(pi / 2 - pitch * 0.4) * rot_y(pi / 2), m.id)
		models.anim(m, v4(16, wx * 3 + i, tall, 2.4))
		models.tint(m, v4(q.c.x, q.c.y, q.c.z, 0))
		flat[#flat + 1] = q
	end
end

local MISSILE = { arrow = "arrow", ball = "ballshot", turret = "orb", shot = "orb", card = "orb" }
--- A missile from one point to another in `time` seconds; hit() at the end.
function M.missile(kind, x1, y1, x2, y2, time, c, arc, hit)
	local o = models.take(MISSILE[kind] or "orb")
	if c then models.paint(o, c, c) end
	go.set_scale(v3(kind == "ball" and 1.5 or 1.35), o.id)
	shots[#shots + 1] = { o = o, x1 = x1, y1 = y1, x2 = x2, y2 = y2, t = 0, time = max(0.05, time), arc = arc or 0.9, hit = hit, kind = kind, c = c, key = "m" .. tostring(o.id) }
end

--- fn() in t seconds of the picture.
function M.wait(t, fn) waits[#waits + 1] = { t = t, fn = fn } end

local air
function M.air(name)
	if air then go.delete(air) air = nil end
	if not name then return end
	air = factory.create("/fx#air", v3(0, 2.5, 0))
	M.air_name = name
	particlefx.play(msg.url(nil, air, name))
end

function M.update(dt, t)
	if air and cam.state.rot then go.set_rotation(cam.state.rot, air) end
	for i = #waits, 1, -1 do
		local w = waits[i]
		w.t = w.t - dt
		if w.t <= 0 then table.remove(waits, i) w.fn() end
	end
	for i = #flat, 1, -1 do
		local q = flat[i]
		q.t = q.t + dt
		local f = q.t / q.life
		if f >= 1 then models.give(q.o) table.remove(flat, i)
		else
			local e = 1 - (1 - f) ^ 3
			local r = q.r0 + (q.r1 - q.r0) * e
			local a
			if q.hold then a = min(1, f * 12) * min(1, (1 - f) * 3) elseif q.beam then a = min(1, (1 - f) * 2.2) else a = (1 - f) ^ 1.3 end
			go.set_scale(v3(r, 1, q.sy and q.sy * (q.beam and (1 - f * 0.6) or 1) or r), q.o.id)
			models.tint(q.o, v4(q.c.x, q.c.y, q.c.z, q.a * a))
		end
	end
	for i = #shots, 1, -1 do
		local q = shots[i]
		q.t = q.t + dt
		local f = q.t / q.time
		if f >= 1 then
			models.give(q.o)
			table.remove(shots, i)
			if q.hit then q.hit() end
		else
			local x, y = q.x1 + (q.x2 - q.x1) * f, q.y1 + (q.y2 - q.y1) * f
			local h = 0.9 + q.arc * 4 * f * (1 - f)
			go.set_position(F.at(x, y, h), q.o.id)
			local wx, wz = F.xz(q.x2 - q.x1, q.y2 - q.y1)
			local up = q.arc * 4 * (1 - 2 * f)
			go.set_rotation(vmath.quat_rotation_y(math.atan2(wx, wz)) * vmath.quat_rotation_x(-math.atan2(up, sqrt(wx * wx + wz * wz))), q.o.id)
			if q.c then
				local px, pz = F.xz(-(q.y2 - q.y1), q.x2 - q.x1)
				local d = sqrt(px * px + pz * pz) + 1e-6
				local wx2, wz2 = F.xz(x, y)
				trails.feed(q.key, wx2, h, wz2, px / d * 0.16, pz / d * 0.16, q.c, t)
			end
		end
	end
	trails.update(t, 0.34)
end

--- The ribbon behind a hero that flies.
function M.ribbon(key, x, y, vx, vy, w, c, t)
	local wx, wz = F.xz(x, y)
	local px, pz = F.xz(-vy, vx)
	local d = sqrt(px * px + pz * pz) + 1e-6
	trails.feed(key, wx, 0.55, wz, px / d * w, pz / d * w, c, t)
end
return M
