-- The screen of a battle: both squads, bars over the heroes, numbers, words, the SMASH button.
local K = require("src.ui.kit")
local V = require("src.ui.view")
local X = require("src.ui.parts")
local app = require("src.app")
local cam = require("src.view.cam")
local units = require("src.view.units")
local fight = require("src.game.fight")
local i18n = require("src.platform.i18n")
local H = require("src.data.heroes_db")
local A = require("src.data.arenas_db")
local L = {}
local M = { on = false }
local C, t = K.C, i18n.t
local v3 = vmath.vector3
local min, max, floor, sin, abs = math.min, math.max, math.floor, math.sin, math.abs
local TEAM = { K.hex("46a6ff"), K.hex("ff5a5a") }

--- Shares of the screen that are left to the arena, for src/view/cam.lua.
function M.free()
	if V.wide then return { 176 / V.w, 1 - 176 / V.w, 74 / V.h, 1 - 30 / V.h } end
	return { 0.0, 1.0, 392 / V.h, 1 - 270 / V.h }
end

local function portrait(q, team)
	local B = fight.B
	local g = K.cur
	local w = q.w
	local u = q.u
	local x, y = q.x, q.y
	q.glow = K.box(x, y, w * 1.5, w * 1.75, "glow", team == 1 and C.gold or C.red, { a = 0 })
	q.nodes = {}
	local hh = w * 1.12
	q.nodes[1] = K.box(x, y, w * 0.9, hh - w * 0.1, "h_" .. u.key)
	q.nodes[2] = K.box(x, y, w, hh, "frame" .. H.by_key[u.key].rarity, nil, { l = "m", slice = 24 })
	q.lv = K.box(x - w * 0.40, y + hh * 0.40, w * 0.36, w * 0.38, team == 1 and "level" or "level_foe", nil, { l = "m" })
	K.text(x - w * 0.40, y + hh * 0.41, u.level or 1, w * 0.20, C.white, { flat = true })
	q.bar = K.bar(x - w * 0.52, y - hh * 0.5 - 13, w * 1.0, 15, team == 1 and C.green or C.red, { l = "m", late = true })
	q.dead = K.icon(x, y, w * 0.6, "s_close", C.red, { l = "m" })
	gui.set_enabled(q.dead, false)
	if team == 1 or fight.cfg.two then K.button({ id = "own" .. q.n, x = x, y = y, w = w, h = hh, kind = "none", on = function() M.tip(u) end, nodes = q.nodes, quiet = true })
	else K.button({ id = "foe" .. q.n, x = x, y = y, w = w, h = hh, kind = "none", on = function() M.tip(u) end, nodes = q.nodes, quiet = true }) end
	return q
end

function M.build()
	M.close()
	local g = K.open("hud")
	M.on = true
	local B, cfg = fight.B, fight.cfg
	L = { t = 0, squads = { {}, {} }, bars = {}, words = {}, rage = -1, flash_a = 0 }
	local W, Hh = V.w, V.h
	local list = { {}, {} }
	for _, u in ipairs(B.units) do if not u.mini then local l = list[u.team] l[#l + 1] = u end end
	local solo = cfg.two
	if V.wide then
		for team = 1, 2 do
			local w = min(118, (Hh - 330) / #list[team] / 1.45)
			for i, u in ipairs(list[team]) do
				L.squads[team][u.n] = portrait({ u = u, n = i, w = w, x = team == 1 and 88 or W - 88, y = Hh / 2 + 70 + ((#list[team] + 1) / 2 - i) * w * 1.42 }, team)
			end
		end
		L.pause = K.button({ id = "pause", x = 66, y = Hh - 62, w = 92, h = 88, kind = "violet", icon = "s_pause", on = function() app.send("pause") end })
		L.fast = { x = W - 66, y = Hh - 62 }
		L.auto = { x = W - 168, y = Hh - 62 }
		L.smash = { x = 118, y = 116, s = 196 }
		L.info = { x = W / 2, y = 38, w = min(1000, W - 560) }
		L.mid = { x = W / 2, y = Hh * 0.60 }
		L.name = { x = W - 24, y = 60, pivot = "e", w = 300 }
		L.combo = { x = W - 360, y = 210 }
	else
		for team = 1, 2 do
			local n = #list[team]
			local w = team == 1 and 146 or 122
			for i, u in ipairs(list[team]) do
				local gap = w * 1.18
				local x = team == 1 and (solo and W / 2 or (W - 250) / 2 + 10) + (i - (n + 1) / 2) * gap or W / 2 + (i - (n + 1) / 2) * gap
				L.squads[team][u.n] = portrait({ u = u, n = i, w = w, x = x, y = team == 1 and 226 or Hh - 128 }, team)
			end
		end
		L.pause = K.button({ id = "pause", x = 72, y = Hh - 72, w = 100, h = 94, kind = "violet", icon = "s_pause", on = function() app.send("pause") end })
		L.fast = { x = W - 72, y = Hh - 72 }
		L.auto = { x = W - 72, y = Hh - 178 }
		L.smash = { x = W - 128, y = 224, s = 226 }
		L.info = { x = W / 2, y = 62, w = W - 40 }
		L.mid = { x = W / 2, y = Hh * 0.60 }
		L.name = { x = 24, y = Hh - 228, pivot = "w", w = 400 }
		L.combo = { x = W - 230, y = 430 }
	end
	-- who stands on the other side
	local name = cfg.mode == "tower" and t("floor_n", cfg.floor) or cfg.name and t("name_" .. cfg.name) or cfg.who or nil
	if name then K.text(L.name.x, L.name.y, name, 32, C.white, { pivot = L.name.pivot, w = L.name.w }) end
	-- what the hero can do
	L.plate = K.box(L.info.x, L.info.y, L.info.w, V.wide and 66 or 104, "plate")
	gui.set_enabled(L.plate, false) -- empty until the first turn
	L.tag = K.text(L.info.x - L.info.w / 2 + 30, L.info.y + (V.wide and 0 or 22), "", 32, C.gold, { pivot = "w" })
	L.what = K.text(L.info.x - L.info.w / 2 + 30, L.info.y - 24, "", 28, C.white, { pivot = "w" })
	-- SMASH
	if not (cfg.tutorial and cfg.tutorial < 3) then
		local s = L.smash
		s.glow = K.box(s.x, s.y, s.s * 2.0, s.s * 2.0, "rays", C.gold, { a = 0 })
		gui.animate(s.glow, "euler.z", -360, gui.EASING_LINEAR, 9, 0, nil, gui.PLAYBACK_LOOP_FORWARD)
		s.off = K.box(s.x, s.y, s.s, s.s, "smash_off", nil, { l = "m" })
		s.on = K.box(s.x, s.y, s.s, s.s, "smash_on", nil, { l = "m" })
		s.pie = gui.new_pie_node(v3(s.x, s.y + s.s * 0.015, 0), v3(s.s * 0.925, s.s * 0.925, 0))
		gui.set_perimeter_vertices(s.pie, 40)
		gui.set_inner_radius(s.pie, s.s * 0.395)
		gui.set_color(s.pie, C.orange)
		gui.set_fill_angle(s.pie, 0)
		gui.set_euler(s.pie, v3(0, 0, 90))
		gui.set_scale(s.pie, v3(1, -1, 1))
		gui.set_parent(s.pie, g.m, false)
		s.text = K.text(s.x, s.y - s.s * 0.42, "", s.s * 0.17, C.white, {})
		K.button({ id = "smash", x = s.x, y = s.y, w = s.s, h = s.s, kind = "none", quiet = true, on = function() app.send("smash") end, nodes = { s.off, s.on } })
	end
	M.speed()
	-- the line of wind
	if B.arena.wind then
		L.wind = K.icon(V.wide and W / 2 or 62, V.wide and Hh - 60 or Hh - 330, 70, "s_wind")
		L.arrow = K.icon(V.wide and W / 2 + 70 or 62, V.wide and Hh - 60 or Hh - 396, 60, "chevron")
	end
	L.over = K.box(W / 2, Hh / 2, W + 8, Hh + 8, "white", C.white, { a = 0, top = true })
	L.dim = K.box(W / 2, Hh / 2, W + 8, Hh + 8, "vign", K.hex("1a0530"), { a = 0 })
	M.bars()
	M.turn(B.team, B.active)
end

function M.close()
	if not M.on then return end
	M.on = false
	K.close("hud")
	K.close("side")
	K.close("tip")
	L = {}
end

--- Buttons "faster" and "by itself": drawn again when they change.
function M.speed()
	K.open("side")
	local cfg = fight.cfg
	if cfg.tutorial then return end
	local s = V.wide and 92 or 96
	K.button({ id = "fast", x = L.fast.x, y = L.fast.y, w = s, h = s * 0.95, kind = fight.speed > 1 and "main" or "violet", icon = "s_fast", on = function() app.send("fast") end })
	if not cfg.two then K.button({ id = "auto", x = L.auto.x, y = L.auto.y, w = s, h = s * 0.95, kind = fight.auto and "main" or "violet", icon = "s_robot", on = function() app.send("auto") end }) end
end

-- bars over the heads: one for every living hero
function M.bars()
	K.use("hud")
	local seen = {}
	for n, q in pairs(units.list) do
		seen[n] = true
		if not L.bars[n] then
			local u = q.u
			local w = u.boss and 150 or u.mini and 62 or 88
			local h = u.boss and 16 or 12
			local b = K.bar(0, 0, w, h, q.team == 1 and C.green or C.red, { late = true })
			b.w0, b.unit = w, q
			b.shield = K.box(0, 0, w, h * 0.6, "bar", K.hex("d8f0ff", 0.95), { pivot = "w" })
			L.bars[n] = b
		end
	end
	for n, b in pairs(L.bars) do
		if not seen[n] then
			for _, x in ipairs({ b.bg, b.node, b.late, b.shield }) do gui.delete_node(x) end
			L.bars[n] = nil
		end
	end
end

local function at(n)
	local q = units.list[n]
	if not q then return L.mid.x, L.mid.y end
	local x, y = cam.project(q:head())
	return V.px(x, y)
end

-- numbers fly off the heroes ------------------------------------------------
local STYLE = {
	hit = { 46, "ffffff" }, big = { 74, "ffd43a" }, chip = { 40, "ffe0b0" }, fire = { 44, "ff9a3a" }, pois = { 42, "b8f04a" }, heal = { 46, "7cf08a", "+" }, shield = { 40, "a8dcff", "+" }, block = { 34, "a8dcff" }, coin = { 44, "ffd43a", "+" },
}
local seq = 0
local function number(n, v, kind)
	local s = STYLE[kind] or STYLE.hit
	local x, y = at(n)
	seq = seq + 1
	local dx = (seq * 37 % 70) - 35
	K.use("hud")
	local node, k = K.text(x + dx * 0.5, y + 14, (s[3] or "") .. floor(v + 0.5), s[1], K.hex(s[2]))
	local icon
	gui.set_scale(node, v3(k * 0.3))
	gui.animate(node, "scale", v3(k * (kind == "big" and 1.25 or 1.1)), gui.EASING_OUTBACK, 0.16, 0, function() gui.animate(node, "scale", v3(k), gui.EASING_OUTQUAD, 0.1) end)
	gui.animate(node, "position", v3(x + dx, y + 84 + (seq * 13 % 26), 0), gui.EASING_OUTCUBIC, 0.75)
	gui.animate(node, "color.w", 0, gui.EASING_INCUBIC, 0.28, 0.62, function() gui.delete_node(node) end)
	gui.animate(node, "outline.w", 0, gui.EASING_INCUBIC, 0.28, 0.62)
end

local WORD = { execute = "ff5a6a", dodge = "a8ffd8", immune = "d8d0c0", burn = "ff9a3a", pois = "b8f04a", slow = "8ae4ff", stun = "ffe45a", frog = "8af06a", fall = "ff8a8a", skip = "ffe45a", again = "ffd86a", reborn = "ffb03a", trap = "ffb86a", slam = "ffd43a" }
local function word(n, k)
	local x, y = at(n)
	y = y + 46
	local last = L.words[n]
	if last and L.t - last < 0.5 then y = y + 42 end
	L.words[n] = L.t
	K.use("hud")
	local node, s = K.text(min(max(x, 130), V.w - 130), y, t("w_" .. k), 36, K.hex(WORD[k] or "ffffff"), { w = 320 })
	gui.set_scale(node, v3(s * 0.4))
	gui.animate(node, "scale", v3(s), gui.EASING_OUTBACK, 0.2)
	gui.animate(node, "position.y", y + 52, gui.EASING_OUTCUBIC, 1.0)
	gui.animate(node, "color.w", 0, gui.EASING_INCUBIC, 0.3, 0.8, function() gui.delete_node(node) end)
	gui.animate(node, "outline.w", 0, gui.EASING_INCUBIC, 0.3, 0.8)
end

--- Big letters in the middle of the screen for a moment.
function M.shout(s, color, size, y, time)
	K.use("hud")
	local node, k = K.text(L.mid.x, y or L.mid.y, s, size or 110, color or C.gold, { w = V.w * (V.wide and 0.5 or 0.86) })
	gui.set_scale(node, v3(k * 2.2))
	gui.set_alpha(node, 0)
	gui.animate(node, "color.w", 1, gui.EASING_OUTQUAD, 0.10)
	gui.animate(node, "scale", v3(k), gui.EASING_OUTBACK, 0.26)
	gui.animate(node, "scale", v3(k * 1.05), gui.EASING_LINEAR, time or 0.7, 0.26)
	gui.animate(node, "color.w", 0, gui.EASING_INCUBIC, 0.22, (time or 0.7) + 0.2, function() gui.delete_node(node) end)
	gui.animate(node, "outline.w", 0, gui.EASING_INCUBIC, 0.22, (time or 0.7) + 0.2)
end

local function combo(n, team)
	K.use("hud")
	if L.cn then gui.delete_node(L.cn) L.cn = nil end
	local c = n >= 7 and C.red or n >= 4 and C.orange or C.gold
	local node, k = K.text(L.combo.x, L.combo.y, t("combo", n), 58 + min(6, n) * 7, team == 1 and c or K.hex("ff9a9a"), { w = 360 })
	L.cn, L.cn_t = node, 1.1
	gui.set_euler(node, v3(0, 0, 6))
	gui.set_scale(node, v3(k * 1.7))
	gui.animate(node, "scale", v3(k), gui.EASING_OUTBACK, 0.22)
end

--- Whose turn: the hero, what it does.
function M.turn(team, u)
	if type(u) == "number" then u = fight.B.units[u] end
	if not u or not L.tag then return end
	L.active = u.n
	gui.set_enabled(L.plate, true)
	local own = team == 1 or fight.cfg.two
	local h = H.by_key[u.key]
	local name = t("h_" .. u.key)
	local text = t("a_" .. u.key, H.ability_value(h.id, u.level or 1))
	if V.wide then
		K.retext(L.tag, name .. ":", 32)
		gui.set_position(L.tag, v3(L.info.x - L.info.w / 2 + 30, L.info.y + 1, 0))
		local w = K.text_w(name .. ":", 32) + 14
		K.retext(L.what, text, 30, L.info.w - 60 - w)
		gui.set_position(L.what, v3(L.info.x - L.info.w / 2 + 30 + w, L.info.y + 1, 0))
	else
		K.retext(L.tag, name, 34)
		K.retext(L.what, text, 30, L.info.w - 60)
	end
	gui.set_color(L.tag, own and C.gold or C.red)
	for tm = 1, 2 do
		for n, q in pairs(L.squads[tm]) do
			local on = n == u.n
			gui.cancel_animations(q.glow, "color.w")
			gui.animate(q.glow, "color.w", on and 0.95 or 0, gui.EASING_OUTQUAD, 0.2)
		end
	end
end

--- A window over the squad: what a hero can do.
function M.tip(u)
	if L.tip == u.n then K.close("tip") L.tip = nil return end
	L.tip, L.tip_t = u.n, 6
	K.open("tip").passive = true
	local w = min(V.w - 60, 760)
	local x, y = V.w / 2, V.wide and V.h / 2 or (u.team == 1 and 520 or V.h - 420)
	local h = H.by_key[u.key]
	local text = t("a_" .. u.key, H.ability_value(h.id, u.level or 1))
	local th = K.text_h(text, 32, w - 80)
	local hh = 196 + th
	local n = K.box(x, y, w, hh, "panel_dark")
	K.pop(n, 0.9, 0.15)
	K.text(x - w / 2 + 40, y + hh / 2 - 48, t("h_" .. u.key), 42, C.rar[h.rarity], { pivot = "w", w = w * 0.6 })
	K.icon(x + w / 2 - 60, y + hh / 2 - 50, 54, "s_" .. h.role)
	K.text(x - w / 2 + 40, y + hh / 2 - 92, text, 32, C.white, { pivot = "nw", w = w - 80, wrap = true })
	K.icon(x - w / 2 + 62, y - hh / 2 + 52, 44, "s_heart", C.red)
	K.text(x - w / 2 + 92, y - hh / 2 + 52, i18n.num(max(0, u.hp)) .. " / " .. i18n.num(u.max), 32, C.white, { pivot = "w" })
	K.icon(x + 60, y - hh / 2 + 52, 44, "s_sword", C.gold)
	K.text(x + 92, y - hh / 2 + 52, i18n.num(u.atk), 32, C.white, { pivot = "w" })
end

local FEED = {
	num = number,
	word = word,
	combo = combo,
	smash = function() M.shout("SMASH!", C.orange, 150, nil, 0.45) end,
	last = function(team) M.shout(team == 2 and t("last_win") or t("last_lose"), team == 2 and C.gold or C.red, 104, V.h * 0.72, 1.3) end,
	turn = function(team, n, round)
		M.turn(team, n)
		if fight.cfg.two then M.shout(t(team == 1 and "player_1" or "player_2"), TEAM[team], 72, V.h * 0.62, 0.5)
		elseif round and round >= 14 and not L.hurry then L.hurry = true M.shout(t("hurry"), C.red, 64, V.h * 0.70, 1.4) end
	end,
	units = function() M.bars() end,
	flash = function(k) gui.cancel_animations(L.over, "color.w") gui.set_alpha(L.over, k) gui.animate(L.over, "color.w", 0, gui.EASING_OUTQUAD, 0.25) end,
	gloom = function() gui.set_alpha(L.dim, 0.7) gui.animate(L.dim, "color.w", 0, gui.EASING_INQUAD, 1.6) end,
	begin = function() if not fight.cfg.tutorial then M.shout(t("begin"), C.gold, 120, nil, 0.45) end end,
	cast = function(n)
		for tm = 1, 2 do local q = L.squads[tm][n] if q then for _, x in ipairs(q.nodes) do local s = gui.get_scale(x) gui.set_scale(x, v3(1.16, 1.16, 1)) gui.animate(x, "scale", v3(1, 1, 1), gui.EASING_OUTBACK, 0.3) end end end
	end,
	wind = function(x, y) L.wx, L.wy = x, y end,
}

--- fed: what the battle has told since the last frame
function M.tick(dt, feed)
	if not M.on or not fight.B then return end
	L.t = L.t + dt
	local B = fight.B
	for _, q in ipairs(feed) do local f = FEED[q.id] if f then f(q.a, q.b, q.c) end end
	-- over the heads
	for n, b in pairs(L.bars) do
		local q = b.unit
		local u = q.u
		local show = u.alive and not q.falling and not q.gone and (q.k or 1) > 0.6 and fight.S.state ~= "intro"
		if show ~= b.seen then b.seen = show b.show(show) gui.set_enabled(b.shield, show) end
		if show then
			local x, y, k = cam.project(q:head())
			x, y = V.px(x, y)
			b.move(x - b.w0 / 2 - 4, y + 12)
			b.set(u.hp / u.max, dt)
			local sh = min(1, u.shield / u.max)
			if sh ~= b.sh then b.sh = sh gui.set_size(b.shield, v3(max(0.01, b.w0 * sh), b.h * 0.6, 0)) gui.set_visible(b.shield, sh > 0.01) end
			gui.set_position(b.shield, v3(x - b.w0 / 2, y + 12 + b.h * 0.7, 0))
		end
	end
	for team = 1, 2 do
		for n, q in pairs(L.squads[team]) do
			q.bar.set(max(0, q.u.hp) / q.u.max, dt)
			local alive = q.u.alive
			if alive ~= q.alive then
				q.alive = alive
				gui.set_enabled(q.dead, not alive)
				gui.set_color(q.nodes[1], alive and C.white or K.hex("5a5470"))
				if not alive then K.pop(q.dead, 2.2, 0.25) end
			end
			if n == L.active and q.glow and B.phase == "aim" then
				local s = 1 + 0.05 * sin(L.t * 6)
				gui.set_scale(q.glow, v3(s, s, 1))
			end
		end
	end
	-- rage
	local s = L.smash
	if s and s.pie then
		local own = fight.cfg.two and B.team or 1
		local r = B.rage[own]
		L.rage = L.rage < 0 and r or L.rage + (r - L.rage) * min(1, dt * 8)
		gui.set_fill_angle(s.pie, 360 * L.rage / 100)
		local full = r >= 100
		local armed = fight.S.smash and fight.mine()
		if full ~= s.full or armed ~= s.armed then
			if full and not s.full then K.pop(s.on, 1.35, 0.35) end
			s.full, s.armed = full, armed
			gui.set_enabled(s.on, full) gui.set_enabled(s.off, not full)
			gui.set_alpha(s.glow, armed and 0.95 or full and 0.4 or 0)
			K.retext(s.text, armed and t("smash_on") or full and "SMASH" or "", s.s * 0.17, s.s * 1.2)
		end
		if not full then local p = floor(r) .. "%" if p ~= s.p then s.p = p K.retext(s.text, p, s.s * 0.16) end else s.p = nil end
		if full then local q = 1 + 0.035 * sin(L.t * 7) gui.set_scale(s.glow, v3(q, q, 1)) end
	end
	if L.cn then
		L.cn_t = L.cn_t - dt
		if L.cn_t < 0 then
			local n = L.cn
			L.cn = nil
			gui.animate(n, "color.w", 0, gui.EASING_OUTQUAD, 0.2, 0, function() gui.delete_node(n) end)
			gui.animate(n, "outline.w", 0, gui.EASING_OUTQUAD, 0.2)
		end
	end
	if L.arrow then
		local x, y = B.wind_x or 0, B.wind_y or 0
		if V.wide then x, y = y, -x end
		gui.set_euler(L.arrow, v3(0, 0, math.deg(math.atan2(y, x))))
		gui.set_visible(L.arrow, abs(x) + abs(y) > 0.1)
	end
	if L.tip then L.tip_t = L.tip_t - dt if L.tip_t < 0 or fight.S.dragging then K.close("tip") L.tip = nil end end
end

--- The SMASH button.
function M.smash_at() if L.smash then return L.smash.x + 10, L.smash.y end return V.w / 2, V.h / 2 end
--- Where a hero stands, in units: for the hand of the lessons.
function M.place(n)
	local q = units.list[n]
	if not q then return V.w / 2, V.h / 2 end
	local p = { q:head() }
	local x, y = cam.project(p[1], p[2] - 1.6, p[3])
	return V.px(x, y)
end
return M
