-- The four heroes of the player on the arena behind the main page.
local F = require("src.view.field")
local models = require("src.view.models")
local units = require("src.view.units")
local fx = require("src.view.fx")
local cam = require("src.view.cam")
local looks = require("src.data.looks_db")
local M = { on = false }
local v3, v4 = vmath.vector3, vmath.vector4
local sin, min, max, pi = math.sin, math.min, math.max, math.pi
local list = {}
local SPOTS = { { -3.9, -2.9 }, { -1.4, -4.7 }, { 1.4, -4.7 }, { 3.9, -2.9 } }
local WIDE = { { 4.4, -5.0 }, { 1.7, -2.7 }, { -1.3, -5.4 }, { -4.2, -2.9 } }
local S = 1.28

function M.clear()
	for _, q in ipairs(list) do models.delete(q.o) models.delete(q.sh) end
	list, M.on, M.sign = {}, false, nil
end
function M.show(deck, stand)
	local sign = table.concat(deck, ",") .. stand .. tostring(F.wide)
	if M.on and M.sign == sign then return end
	M.clear()
	M.on, M.sign = true, sign
	local c = looks.by_id[stand].c
	for i, key in ipairs(deck) do
		local p = (F.wide and WIDE or SPOTS)[i]
		local q = { key = key, x = p[1], y = p[2], h = 3 + i * 1.3, vh = 0, k = 1, vk = 0, swing = 0, n = i }
		q.o = models.new(key, F.at(q.x, q.y, 9), nil, v3(S))
		models.paint(q.o, units.TEAM[1], v4(c[1], c[2], c[3], 1))
		q.sh = models.new("shadow", F.at(q.x, q.y, 0.05), nil, v3(1.7 * S))
		models.tint(q.sh, v4(0.05, 0.04, 0.12, 0.5))
		list[i] = q
	end
end
function M.poke(i)
	local q = list[i]
	if not q then return end
	q.vh, q.swing = 7, 1
	fx.play("burst", q.x, q.y, 0.9, 0.7, units.color[q.key])
end
--- Which one is under the finger (pixels).
function M.find(px, py)
	for i, q in ipairs(list) do
		local x, y, k = cam.project(F.at(q.x, q.y, 1.4 * S).x, 1.4 * S, F.at(q.x, q.y).z)
		if math.abs(px - x) < 1.2 * S * k and math.abs(py - y) < 1.7 * S * k then return i end
	end
end
function M.update(dt, t)
	if not M.on then return end
	for i, q in ipairs(list) do
		if q.h > 0 or q.vh ~= 0 then
			q.vh = q.vh - 34 * dt
			q.h = q.h + q.vh * dt
			if q.h <= 0 then
				q.h = 0
				q.vk = -4
				q.vh = 0
				if not q.met then q.met = true fx.play("dust", q.x, q.y, 0.2, 1) end
			end
		elseif (t + i * 1.37) % 6.5 < dt then q.vh = 5 q.swing = 1 end
		q.vk = q.vk + ((1 - q.k) * 190 - q.vk * 11) * dt
		q.k = max(0.5, min(1.5, q.k + q.vk * dt))
		q.swing = max(0, q.swing - dt * 1.8)
		go.set_position(F.at(q.x, q.y, q.h), q.o.id)
		go.set_rotation(vmath.quat_rotation_y(0.14 * sin(t * 0.8 + i * 2)), q.o.id)
		go.set_scale(v3(S * (2 - q.k), S * q.k, S * (2 - q.k)), q.o.id)
		models.anim(q.o, v4(0.03 * sin(t * 1.7 + i), 0.05 * sin(t * 1.2 + i * 2), sin(q.swing * pi) * 0.9, 0.03 * sin(t * 2.4 + i)))
		local k = max(0.4, 1 - q.h * 0.12)
		go.set_scale(v3(1.7 * S * k), q.sh.id)
	end
end
return M
