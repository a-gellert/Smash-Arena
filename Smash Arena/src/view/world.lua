-- The arena on the screen: the model, the painted floor, everything that moves or breaks on it.
local F = require("src.view.field")
local models = require("src.view.models")
local arenas = require("src.data.arenas_db")
local themes = require("src.data.themes_db")
local fx = require("src.view.fx")
local M = {}
local v3, v4 = vmath.vector3, vmath.vector4
local rot_y = vmath.quat_rotation_y
local sin, cos, pi, max, min, abs, floor, exp = math.sin, math.cos, math.pi, math.max, math.min, math.abs, math.floor, math.exp
local ANIM = hash("anim")

local HEAT = v4(1, 0.24, 0.12, 1)
local PORTAL = { v4(1.0, 0.62, 0.15, 1), v4(0.35, 0.65, 1.0, 1) }
local MUD = { default = v4(0.42, 0.29, 0.17, 0.95), candy = v4(0.86, 0.46, 0.14, 0.95) }

local packs = require("src.view.packs")
local cur, tex, floor_o, list, marks

--- A flat thing on the floor. kind: see art/materials/disc.fp
function M.disc(kind, x, y, h, sx, sy, tint, p, len, w, top)
	local o = models.take(top and "light" or "disc")
	go.set_position(F.at(x, y, h or 0.03), o.id)
	go.set_rotation(F.quat, o.id)
	go.set_scale(v3(sx, 1, sy or sx), o.id)
	models.tint(o, tint or v4(1))
	models.anim(o, v4(kind, p or 0, len or 1, w or 0))
	return o
end

local function drop()
	if not cur then return end
	for _, q in ipairs(list) do for _, o in ipairs(q.all) do if o.name == "disc" or o.name == "light" then models.give(o) else models.delete(o) end end end
	for _, o in ipairs(marks) do models.give(o) end
	list, marks, cur = nil, nil, nil
end

-- the floor is a JPEG in custom resources: ten times lighter than a texture of the archive
local function paint(id)
	local data = sys.load_resource("/art/arenas/" .. id .. ".jpg")
	local img = data and image.load_buffer(data)
	if not img then print("ERROR: no floor " .. id) return end
	local head = { type = graphics.TEXTURE_TYPE_2D, width = img.width, height = img.height, format = img.type == image.TYPE_RGBA and graphics.TEXTURE_FORMAT_RGBA or graphics.TEXTURE_FORMAT_RGB }
	if tex and M.tw == img.width and M.th == img.height and M.tf == head.format then resource.set_texture(tex, head, img.buffer)
	else
		if tex then pcall(resource.release, tex) end
		tex = resource.create_texture("/floor_" .. id .. ".texturec", head, img.buffer)
		M.tw, M.th, M.tf = img.width, img.height, head.format
	end
	floor_o = floor_o or models.new("floor")
	go.set(floor_o.url, "texture0", tex)
end

-- what stands for a thing of the arena: name of the model, its scale
local LOOK = {
	bumper = function(d, id) if d.big then return "bumper", 1 elseif d.donut then return "donut", 1 elseif id == "neon" then return "pinball", d.r end return "shroom", d.r end,
	pillar = function(d, id) return ({ crypt = "tombpillar", pirates = "mast", factory = "pipe", storm = "coil" })[id] or "tombpillar", 1 end,
	block = function(d) if d.cake then return "cupcake", d.r / 0.66 end return "ice", d.r / 0.80 end,
	barrel = function() return "barrel", 1 end, spikes = function() return "spikes", 1 end, saw = function() return "saw", 1 end, spinner = function() return "spinner", 1 end,
	orbit = function() return "obelisk", 1.12 end, portal = function(d) return "portal", d.r end,
	lane = function(d) return d.kind == "jet" and "dragonhead" or "cannon", 1.1 end,
}

local function build(id)
	local arena = arenas.by_id[id]
	list, marks = {}, {}
	for i, d in ipairs(arena.things) do
		local q = { d = d, i = i, all = {}, k = 1, hit = 0, y = 0, spin = 0 }
		list[i] = q
		local function put(o) q.all[#q.all + 1] = o return o end
		if d.t == "zone" then
			if d.kind == "lava" then put(M.disc(0, d.x, d.y, 0.03, d.r * 1.04))
			elseif d.kind == "heal" then put(M.disc(1, d.x, d.y, 0.03, d.r))
			elseif not d.sand then put(M.disc(2, d.x, d.y, 0.03, d.r * 1.08, nil, MUD[id] or MUD.default, i * 1.7)) end
		elseif d.t == "well" then
			if d.sand then put(M.disc(3, d.x, d.y, 0.02, d.r, nil, v4(0.93, 0.76, 0.45, 1))) else q.hole = put(M.disc(4, d.x, d.y, 0.04, d.r * 0.92)) end
		elseif d.t == "belt" then put(M.disc(8, d.x, d.y, 0.04, d.w / 2, d.h / 2, v4(1, 0.80, 0.20, 1), 0, d.h / d.w, d.ay > 0 and 0.55 or -0.55))
		else
			local name, s = LOOK[d.t](d, id)
			q.s = s
			for n = 1, d.t == "orbit" and d.n or d.t == "portal" and 2 or 1 do
				local o = put(models.new(name))
				q[n] = o
				local x, y = d.x, d.y
				if n == 2 and d.x2 then x, y = d.x2, d.y2 end
				go.set_position(F.at(x, y), o.id)
				go.set_scale(v3(s), o.id)
				go.set_rotation(F.quat, o.id)
				if d.t == "portal" then
					local c = PORTAL[d.n]
					models.paint(o, c, c)
					put(M.disc(5, x, y, 0.10, d.r * 0.94, nil, c))
				elseif d.t == "lane" then
					go.set_rotation(F.along(d.dx, 0), o.id)
					go.set_position(F.at(d.x - d.dx * 0.55, d.y), o.id)
				elseif d.t == "mast" then go.set_rotation(vmath.quat(), o.id) end
			end
			if d.t == "pillar" or d.t == "block" or d.t == "barrel" or d.t == "bumper" then go.set_rotation(vmath.quat(), q[1].id) end
			if d.t == "spinner" then q.shadow = put(M.shade(d.x, d.y, d.len * 0.62)) end
			if d.t == "pillar" or d.t == "block" or d.t == "barrel" or d.t == "bumper" or d.t == "saw" then q.shadow = put(M.shade(d.x, d.y, d.r * 1.45)) end
			if d.t == "orbit" then for n = 1, d.n do q["sh" .. n] = put(M.shade(d.x, d.y, d.r * 1.5)) end end
		end
	end
end

--- A soft spot under something.
function M.shade(x, y, r, a)
	local o = models.new("shadow")
	go.set_position(F.at(x, y, 0.05), o.id)
	go.set_scale(v3(r), o.id)
	models.tint(o, v4(0.05, 0.04, 0.12, a or 0.42))
	return o
end

--- done(ok) when the arena is on the screen; not ok: it could not be downloaded, the old one stays.
function M.show(id, done)
	if cur == id and M.wide == F.wide then M.want = id if done then done(true) end return end
	M.want = id
	packs.open(id, function(ok)
		if M.want ~= id then if ok and cur ~= id then packs.close(id) end return end
		if not ok then M.want = cur if done then done(false) end return end
		local old = cur
		drop()
		if old and old ~= id then packs.close(old) end
		cur, M.id, M.wide = id, id, F.wide
		msg.post("p_" .. id .. ":/a#place", "turn")
		paint(id)
		go.set_position(v3(0, 0, 0), floor_o.id)
		go.set_rotation(F.quat, floor_o.id)
		go.set_scale(v3(11, 1, 18), floor_o.id)
		build(id)
		M.theme(id)
		fx.air(themes[id].air)
		if done then done(true) end
	end)
end
function M.theme(id) msg.post("@render:", "theme", { id = id }) end
function M.current() return cur end

--- The field was turned on its side, or back: everything is put anew.
function M.again() local id = cur if id then drop() M.show(id, M.on_again) end end

local function each(i) return list and list[i] end
function M.bump(i, k) local q = each(i) if q then q.hit = max(q.hit, k or 1) end end
function M.gone(i) local q = each(i) if q then q.gone = true end end
function M.grow(i) local q = each(i) if q then q.gone, q.k, q.hit = nil, 0, 1 end end

--- Marks of what will strike at the end of this shot.
function M.danger(B)
	for _, o in ipairs(marks) do models.give(o) end
	marks = {}
	if not B then return end
	for _, d in ipairs(B.arena.things) do
		if d.t == "lane" and B:lane_ready(d) then
			marks[#marks + 1] = M.disc(7, d.x + d.dx * d.len / 2, d.y, 0.06, math.abs(d.dx) * d.len / 2, d.w / 2, HEAT, 0, d.len / 2)
		end
	end
	for _, b in ipairs(B.bolts) do marks[#marks + 1] = M.disc(6, b.x, b.y, 0.06, b.r, nil, v4(1, 0.88, 0.25, 1)) end
end

--- B: the battle whose things are shown, nil: a peaceful life in the menu.
function M.update(dt, t, B)
	if not cur then return end
	for i, q in ipairs(list) do
		local d = q.d
		local s = B and B.things[i]
		q.hit = max(0, q.hit - dt * 3.4)
		q.k = q.gone and max(0, q.k - dt * 9) or min(1, q.k + dt * 3)
		local bounce = q.hit > 0 and sin(q.hit * 9) * q.hit or 0
		if d.t == "bumper" then
			if q.hit > 0 or not q.still then
				q.still = q.hit <= 0
				go.set_scale(v3(q.s * (1 + bounce * 0.16), q.s * (1 - bounce * 0.24), q.s * (1 + bounce * 0.16)), q[1].id)
				go.set(q[1].url, "tint.w", max(0, q.hit - 0.55) * 1.3)
			end
		elseif d.t == "block" or d.t == "barrel" then
			local k = q.k
			if k ~= q.last or q.hit > 0 then
				q.last = k
				local e = k >= 1 and 1 or k * (1 + (1 - k) * 0.6)
				go.set_scale(v3(max(0.001, q.s * e * (1 + bounce * 0.10)), max(0.001, q.s * e * (1 - bounce * 0.14)), max(0.001, q.s * e * (1 + bounce * 0.10))), q[1].id)
				go.set(q[1].url, "tint.w", max(0, q.hit - 0.6) * 1.6)
				models.tint(q.shadow, v4(0.05, 0.04, 0.12, 0.42 * k))
			end
		elseif d.t == "pillar" then
			if q.hit > 0 then go.set(q[1].url, "tint.w", max(0, q.hit - 0.6) * 0.8) end
		elseif d.t == "spikes" then
			local on = s and s.on or not B and (floor(t / 2.4) + d.group) % 2 == 0
			q.y = q.y + ((on and 0 or -0.86) - q.y) * (1 - exp(-dt * (on and 22 or 9)))
			go.set_position(F.at(d.x, d.y, q.y), q[1].id)
		elseif d.t == "saw" then
			local a = s and s.a or t * 0.8
			local x, y = s and s.x or d.x + d.dx * sin(a), s and s.y or d.y + d.dy * sin(a)
			q.spin = q.spin + dt * 16
			go.set_position(F.at(x, y), q[1].id)
			go.set_rotation(rot_y(q.spin), q[1].id)
			go.set_position(F.at(x, y, 0.05), q.shadow.id)
		elseif d.t == "spinner" then
			local a = s and s.a or t * 0.7
			go.set_rotation(rot_y(a + F.turn), q[1].id)
			if q.hit > 0 then go.set(q[1].url, "tint.w", max(0, q.hit - 0.6)) end
		elseif d.t == "orbit" then
			local a0 = s and s.a or t * 0.3
			for n = 1, d.n do
				local a = a0 + 2 * pi * n / d.n
				local x, y = d.x + cos(a) * d.R, d.y + sin(a) * d.R
				go.set_position(F.at(x, y, 0.05 + 0.05 * sin(t * 3 + n * 2)), q[n].id)
				go.set_position(F.at(x, y, 0.05), q["sh" .. n].id)
			end
		elseif d.t == "lane" then
			local ready = B and B.phase == "aim" and B:lane_ready(d)
			local z = d.kind == "jet" and 0 or 0
			if ready then z = 0.05 * sin(t * 18) end
			go.set(q[1].url, ANIM, v4(0, z, z * 0.6 + q.hit * -0.35, 0))
			go.set(q[1].url, "tint.w", ready and 0.10 + 0.10 * sin(t * 9) or max(0, q.hit - 0.5))
		end
	end
end

--- Where the things of the arena are, for the effects.
function M.thing(i) return list and list[i] end
return M
