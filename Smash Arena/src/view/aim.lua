-- The aiming line: dots along the way of the shot, where it meets somebody and where that one will fly.
local world = require("src.view.world")
local models = require("src.view.models")
local F = require("src.view.field")
local M = {}
local v3, v4 = vmath.vector3, vmath.vector4
local sqrt, min, max, sin, floor = math.sqrt, math.min, math.max, math.sin, math.floor
local dots, extra, ring = {}, {}, nil
local N, GAP = 34, 0.62
local GREEN, RED, WHITE = v4(0.45, 1, 0.45, 1), v4(1, 0.35, 0.30, 1), v4(1, 1, 1, 1)

local function hide(o) if o.up then o.up = false msg.post(o.url, "disable") end end
local function show(o) if not o.up then o.up = true msg.post(o.url, "enable") end end
local function piece(kind)
	local o = world.disc(kind, 0, 0, 0.14, 0.2, nil, WHITE, 0, 1, 0, true)
	o.up = true
	hide(o)
	return o
end
function M.init()
	for i = 1, N do dots[i] = piece(13) end
	extra.hit, extra.arrow, extra.head, extra.power = piece(17), piece(14), piece(14), piece(10)
	ring = piece(9)
end
function M.hide()
	for i = 1, N do hide(dots[i]) end
	hide(extra.hit) hide(extra.arrow) hide(extra.head)
end
function M.ring(u, t, team, on)
	if not u or not on then hide(ring) return end
	show(ring)
	go.set_position(F.at(u.x, u.y, 0.09), ring.id)
	local r = u.r * (1.62 + 0.05 * sin(t * 5))
	go.set_scale(v3(r, 1, r), ring.id)
	models.tint(ring, team == 1 and v4(0.45, 0.95, 1, 1) or v4(1, 0.45, 0.35, 1))
end

--- pts: the way from B:trace, hit: what it meets, c: colour, power 0..1, t: time
function M.draw(pts, hit, c, power, t, u, soft)
	local n = 0
	local size = 0.19 + 0.09 * power
	local need = u.r + 0.35 + (t * 1.4 % 1) * GAP -- the dots run forward
	local x, y = pts[1], pts[2]
	for i = 3, #pts - 1, 2 do
		local nx, ny = pts[i], pts[i + 1]
		local dx, dy = nx - x, ny - y
		local d = sqrt(dx * dx + dy * dy)
		if d > 3 then need = 0 x, y = nx, ny -- a portal
		else
			local at = need
			while at <= d and n < N do
				n = n + 1
				local o = dots[n]
				show(o)
				local k = at / max(d, 1e-6)
				go.set_position(F.at(x + dx * k, y + dy * k, 0.14), o.id)
				local f = 1 - n / (N + 6)
				local wave = 0.82 + 0.30 * max(0, sin(t * 9 - n * 0.65))
				local s = size * (0.55 + 0.55 * f) * wave
				go.set_scale(v3(s, 1, s), o.id)
				models.tint(o, v4(c.x, c.y, c.z, (soft or 1) * (0.35 + 0.65 * f)))
				at = at + GAP
			end
			need = at - d
			x, y = nx, ny
		end
	end
	for i = n + 1, N do hide(dots[i]) end
	-- the arrow by the hero shows the strength
	local dx, dy = pts[3] and pts[3] - pts[1] or 0, pts[4] and pts[4] - pts[2] or 1
	local d = sqrt(dx * dx + dy * dy) + 1e-6
	if hit then
		show(extra.hit) show(extra.arrow)
		local q = hit.ally and GREEN or RED
		go.set_position(F.at(hit.x, hit.y, 0.12), extra.hit.id)
		go.set_scale(v3(u.r, 1, u.r), extra.hit.id)
		models.tint(extra.hit, v4(c.x, c.y, c.z, 0.85 * (soft or 1)))
		local r = 1.15
		go.set_position(F.at(hit.x + hit.nx * (u.r + 2.25), hit.y + hit.ny * (u.r + 2.25), 0.16), extra.arrow.id)
		go.set_rotation(F.along(hit.nx, hit.ny) * vmath.quat_rotation_y(-math.pi / 2) * vmath.quat_rotation_y(math.pi), extra.arrow.id)
		go.set_scale(v3(0.62 * r, 1, 0.62 * r * (1 + 0.12 * sin(t * 10))), extra.arrow.id)
		models.tint(extra.arrow, v4(q.x, q.y, q.z, 0.95 * (soft or 1)))
	else hide(extra.hit) hide(extra.arrow) end
end
return M
