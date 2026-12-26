-- Small geometry for the battle: everything in plain numbers, no Defold types.
local M = {}
local sqrt, cos, sin, pi = math.sqrt, math.cos, math.sin, math.pi

--- Nearest point of the segment a-b to p: x, y, distance.
function M.near(px, py, ax, ay, bx, by)
	local dx, dy = bx - ax, by - ay
	local t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)
	if t < 0 then t = 0 elseif t > 1 then t = 1 end
	local x, y = ax + dx * t, ay + dy * t
	local ex, ey = px - x, py - y
	return x, y, sqrt(ex * ex + ey * ey), t
end

--- Is the point inside a polygon given as { x1, y1, x2, y2, ... }?
function M.inside(px, py, p)
	local n, ok = #p, false
	local jx, jy = p[n - 1], p[n]
	for i = 1, n, 2 do
		local x, y = p[i], p[i + 1]
		if (y > py) ~= (jy > py) and px < (jx - x) * (py - y) / (jy - y) + x then ok = not ok end
		jx, jy = x, y
	end
	return ok
end

function M.round_poly(rx, ry, n, power, turn)
	local p, e = {}, 2 / (power or 2)
	for i = 0, n - 1 do
		local a = 2 * pi * (i + (turn or 0)) / n
		local c, s = cos(a), sin(a)
		p[#p + 1] = rx * (c < 0 and -1 or 1) * math.abs(c) ^ e
		p[#p + 1] = ry * (s < 0 and -1 or 1) * math.abs(s) ^ e
	end
	return p
end

--- Is the point in a zone { x, y, r } or { x, y, w, h, rot }?
function M.in_zone(z, px, py, pad)
	local dx, dy = px - z.x, py - z.y
	pad = pad or 0
	if z.r then return dx * dx + dy * dy < (z.r + pad) * (z.r + pad) end
	if z.rot then
		local c, s = cos(-z.rot), sin(-z.rot)
		dx, dy = dx * c - dy * s, dx * s + dy * c
	end
	return math.abs(dx) < z.w / 2 + pad and math.abs(dy) < z.h / 2 + pad
end

return M
