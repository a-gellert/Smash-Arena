-- The camera: fits the arena into the free part of the screen, shakes, comes closer to the great moments.
local F = require("src.view.field")
local M = {}
local v3 = vmath.vector3
local rot_x, rot_y, rot_z = vmath.quat_rotation_x, vmath.quat_rotation_y, vmath.quat_rotation_z
local sin, cos, tan, exp, min, max, pi, abs = math.sin, math.cos, math.tan, math.exp, math.min, math.max, math.pi, math.abs
local CAM, URL = "/camera", "/camera#camera"

local s = { x = 0, y = 20, z = 14, tilt = 0.95, yaw = 0, fov = 0.6, trauma = 0, kick = 0, t = 0, zoom = 0, zx = 0, zz = 0, zt = 0, roll = 0, ox = 0, oz = 0 }
M.state = s
M.shake_on = true
M.w, M.h = 1920, 1080
local base = { x = 0, y = 20, z = 14, tilt = 0.95, yaw = 0, fov = 0.6 }

local function right_up(tilt)
	return 1, 0, 0, 0, cos(tilt), -sin(tilt), 0, -sin(tilt), -cos(tilt) -- right, up, forward
end

-- a point -> -1..1 of the screen for a camera without a turn
local function seen(px, py, pz, cx, cy, cz, tilt, ty, asp)
	local dx, dy, dz = px - cx, py - cy, pz - cz
	local u = dy * cos(tilt) - dz * sin(tilt)
	local f = -dy * sin(tilt) - dz * cos(tilt)
	return dx / (f * ty * asp), u / (f * ty), f
end

--- free = { left, right, bottom, top } shares of the screen (0..1) that the panels leave to the arena.
function M.fit(free)
	local asp = M.w / max(1, M.h)
	local wide = F.wide
	local tilt, fov = wide and 0.93 or 1.0, wide and 0.50 or 0.62
	local hx, hz = 6.7, 9.9
	if wide then hx, hz = 9.9, 6.7 end
	local ty = tan(fov / 2)
	local x0, x1, y0, y1 = free[1] * 2 - 1, free[2] * 2 - 1, free[3] * 2 - 1, free[4] * 2 - 1
	local lo, hi = 8, 90
	local best
	for _ = 1, 22 do
		local d = (lo + hi) / 2
		-- the point in the middle of the picture is moved until the arena is in the middle of the free place
		local tz, tx = 0, 0
		local ok
		for _ = 1, 8 do
			local cy, cz = d * sin(tilt), tz + d * cos(tilt)
			local ax, _, _ = seen(-hx, 0, hz, tx, cy, cz, tilt, ty, asp)
			local bx = seen(hx, 0, hz, tx, cy, cz, tilt, ty, asp)
			local _, low = seen(0, 0, hz, tx, cy, cz, tilt, ty, asp)
			local _, top = seen(0, 1.7, -hz, tx, cy, cz, tilt, ty, asp)
			ok = bx - ax <= x1 - x0 and top - low <= y1 - y0
			tz = tz - ((y0 + y1) / 2 - (low + top) / 2) * d * ty / sin(tilt) * -1
			tx = tx - ((x0 + x1) / 2 - (ax + bx) / 2) * d * ty * asp
		end
		if ok then hi = d best = { d, tx, tz } else lo = d end
	end
	best = best or { 40, 0, 0 }
	base.x, base.y, base.z, base.tilt, base.fov, base.yaw = best[2], best[1] * sin(tilt), best[3] + best[1] * cos(tilt), tilt, fov, 0
	M.dist = best[1]
end

--- A place of its own: the menu, the chest.
function M.look(x, y, z, tx, ty, tz, fov)
	local dx, dy, dz = tx - x, ty - y, tz - z
	base.x, base.y, base.z = x, y, z
	base.yaw = math.atan2(-dx, -dz)
	base.tilt = -math.atan2(dy, math.sqrt(dx * dx + dz * dz))
	base.fov = fov or 0.6
	M.dist = math.sqrt(dx * dx + dy * dy + dz * dz)
	s.zoom, s.zt = 0, 0
end

function M.snap() for k, v in pairs(base) do s[k] = v end s.trauma, s.kick, s.zoom, s.zt = 0, 0, 0, 0 end
function M.glide(time) s.glide = time end
function M.shake(v) s.trauma = min(1, s.trauma + v) end
function M.punch(v) s.kick = max(s.kick, v) end
--- Comes closer to a point of the world, k 0..1.
function M.focus(x, z, k) s.zx, s.zz, s.zt = x, z, k end
function M.relax() s.zt = 0 end

function M.update(dt)
	s.t = s.t + dt
	local q = s.glide and 1 - exp(-dt * s.glide) or 1
	for k, v in pairs(base) do s[k] = s[k] + (v - s[k]) * q end
	s.zoom = s.zoom + (s.zt - s.zoom) * (1 - exp(-dt * (s.zt > 0 and 6 or 3)))
	s.trauma = max(0, s.trauma - dt * 1.9)
	s.kick = max(0, s.kick - dt * 3.2)
	local tr = M.shake_on and s.trauma ^ 2 or 0
	local size = (M.dist or 25) / 25
	local x, y, z = s.x, s.y, s.z
	if s.zoom > 0.001 then
		-- towards the point along the line of sight
		local k = s.zoom * 0.42
		local fx, fy, fz = -sin(s.yaw) * cos(s.tilt), -sin(s.tilt), -cos(s.yaw) * cos(s.tilt)
		local d = M.dist * (1 - k)
		local gx, gz = s.x + (-fx) * 0, 0
		local cx, cz = s.x + fx * (s.y / -fy), s.z + fz * (s.y / -fy) -- where the camera looks
		cx, cz = cx + (s.zx - cx) * s.zoom * 0.75, cz + (s.zz - cz) * s.zoom * 0.75
		gx = d
		x, y, z = cx - fx * gx, -fy * gx, cz - fz * gx
	end
	x = x + (sin(s.t * 71) + sin(s.t * 43 + 1)) * 0.32 * tr * size
	y = y + sin(s.t * 83 + 2) * 0.34 * tr * size
	z = z + sin(s.t * 57 + 4) * 0.30 * tr * size
	local fov = s.fov * (1 - 0.045 * s.kick)
	local rot = rot_y(s.yaw) * rot_x(-s.tilt) * rot_z(sin(s.t * 60 + 1) * 0.022 * tr)
	s.px, s.py, s.pz, s.rot, s.pf = x, y, z, rot, fov
	s.inv = vmath.conj(rot)
	go.set_position(v3(x, y, z), CAM)
	go.set_rotation(rot, CAM)
	go.set(URL, "fov", fov)
	go.set(URL, "aspect_ratio", M.w / max(1, M.h))
end

--- A point of the world -> pixels of the window; the third number: how large one unit is there, in pixels.
function M.project(x, y, z)
	if not s.inv then return 0, 0, 1 end
	local v = vmath.rotate(s.inv, v3(x - s.px, y - s.py, z - s.pz))
	local f = max(0.1, -v.z)
	local k = M.h / 2 / (f * tan(s.pf / 2))
	return M.w / 2 + v.x * k, M.h / 2 + v.y * k, k
end

--- Pixels of the window -> the point of the floor.
function M.floor(px, py)
	local ty = tan(s.pf / 2)
	local d = vmath.rotate(s.rot, v3((px / M.w * 2 - 1) * ty * M.w / M.h, (py / M.h * 2 - 1) * ty, -1))
	local t = -s.py / min(-0.05, d.y)
	return s.px + d.x * t, s.pz + d.z * t
end

function M.size(w, h) M.w, M.h = w, h end
return M
