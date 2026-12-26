-- The menu: a line with the wealth, the tabs and the pages. Everything is drawn anew when something changes (app.redraw()).
local K = require("src.ui.kit")
local V = require("src.ui.view")
local X = require("src.ui.parts")
local app = require("src.app")
local i18n = require("src.platform.i18n")
local H = require("src.data.heroes_db")
local A = require("src.data.arenas_db")
local E = require("src.data.economy_db")
local L = require("src.data.looks_db")
local P = require("src.meta.profile")
local heroes = require("src.meta.heroes")
local chests = require("src.meta.chests")
local pr = require("src.meta.progress")
local shop = require("src.meta.shop")
local ladder = require("src.meta.ladder")
local clock = require("src.meta.clock")
local M = {}
local C, t, num = K.C, i18n.t, i18n.num
local v3 = vmath.vector3
local min, max, floor, ceil = math.min, math.max, math.floor, math.ceil
local ticks = {}
local go_to = function(page) return function() app.send("page", page) end end
local open = function(name, arg) return function() app.send("popup", name, arg) end end

local function area()
	if V.wide then return { l = 212, r = V.w - 26, t = V.h - 112, b = 22 } end
	return { l = 26, r = V.w - 26, t = V.h - 120, b = 182 }
end
--- Shares of the screen for the arena behind the main page.
function M.free()
	if V.wide then return { 330 / V.w, 1 - 640 / V.w, 0.05, 1 - 210 / V.h } end
	return { 0.06, 0.94, 640 / V.h, 1 - 400 / V.h }
end

-- a text that is counted every second
local function live(node, fn, size, w) ticks[#ticks + 1] = { n = node, fn = fn, size = size, w = w } end

-- =============================================================== FRAME OF THE MENU
local function top()
	local y = V.h - 60
	local d = P.data
	local x = V.wide and V.w - 26 or V.w - 24
	K.button({ id = "settings", x = x - 46, y = y, w = 92, h = 88, kind = "violet", icon = "s_gear", on = open("settings") })
	x = x - 112
	local function pill(w, icon, n, on, id)
		K.box(x - w / 2, y, w, 72, "plate")
		K.icon(x - w + 34, y + 2, 76, icon, nil, { l = "m" })
		local node = K.text(x - w / 2 + 14, y + 1, num(n), 38, C.white, { w = w - 150 })
		K.button({ id = id, x = x - 34, y = y, w = 64, h = 62, kind = "green", icon = "s_plus", isize = 40, on = on })
		x = x - w - 34
		return node
	end
	M.gems = pill(250, "i_gem", d.gems, open("jump", "gems"), "add_gems")
	M.gold = pill(280, "i_gold", d.gold, open("jump", "gold"), "add_gold")
	if app.page ~= "home" and (app.page == "road" or app.page == "tower" or app.page == "arenas") then
		K.button({ id = "back", x = V.wide and 252 or 72, y = y, w = 96, h = 88, kind = "violet", icon = "s_back", on = go_to("home") })
	elseif not V.wide then
		K.icon(56, y, 72, "i_trophy")
		K.text(100, y, num(d.trophies), 40, C.white, { pivot = "w", w = 150 })
	end
end

local TABS = { { "shop", "i_bag" }, { "heroes", "i_helmet" }, { "home", "i_swords" }, { "league", "i_trophy" }, { "tasks", "i_scroll" } }
local function nav()
	local b = app.badges or {}
	local on = app.page
	if on == "road" or on == "tower" or on == "arenas" then on = "home" end
	if V.wide then
		local w = 186
		K.box(w / 2, V.h / 2, V.h + 20, w, "nav", nil, { rot = -90 })
		local h = V.h / 5
		for i, q in ipairs(TABS) do
			local y = V.h - h * (i - 0.5)
			local sel = on == q[1]
			if sel then K.box(w / 2 + 2, y, w + 4, h, "nav_on") end
			local n = K.icon(w / 2, y + 18, sel and 116 or 96, q[2], nil, { l = "m" })
			K.text(w / 2, y - h / 2 + 34, t("tab_" .. q[1]), 28, sel and C.white or C.dim, { w = w - 16 })
			K.button({ id = "tab_" .. q[1], x = w / 2, y = y, w = w, h = h, kind = "none", on = go_to(q[1]), nodes = { n } })
			if b[q[1]] and b[q[1]] > 0 then K.badge(w - 38, y + h / 2 - 40, b[q[1]]) end
		end
		return
	end
	local h, w = 160, V.w / 5
	K.box(V.w / 2, h / 2 - 2, V.w + 20, h + 4, "nav")
	for i, q in ipairs(TABS) do
		local x = w * (i - 0.5)
		local sel = on == q[1]
		if sel then K.box(x, h / 2 + 8, w, h + 24, "nav_on") end
		local n = K.icon(x, sel and h / 2 + 34 or h / 2 + 20, sel and 124 or 100, q[2], nil, { l = "m" })
		K.text(x, 28, t("tab_" .. q[1]), 30, sel and C.white or C.dim, { w = w - 12 })
		K.button({ id = "tab_" .. q[1], x = x, y = h / 2, w = w, h = h, kind = "none", on = go_to(q[1]), nodes = { n } })
		if b[q[1]] and b[q[1]] > 0 then K.badge(x + w / 2 - 34, h - 22, b[q[1]]) end
	end
end

local function title(a, s, sub)
	K.text((a.l + a.r) / 2, a.t - 34, s, 52, C.white, { w = a.r - a.l - 200 })
	if sub then K.text((a.l + a.r) / 2, a.t - 78, sub, 30, C.dim, { w = a.r - a.l - 60 }) end
end
local function empty_back() K.box(V.w / 2, V.h / 2, V.w + 8, V.h + 8, "white", K.hex("1c1050", 0.90)) end

-- ==================================================================== THE MAIN PAGE
local function side(x, y, icon, label, o)
	o = o or {}
	local s = o.s or 132
	local n = K.box(x, y, s, s, "card")
	local q = K.icon(x, y + 14, s * 0.76, icon, nil, { l = "m" })
	K.text(x, y - s / 2 + 22, label, 25, o.color or C.white, { w = s - 6 })
	K.button({ id = o.id, x = x, y = y, w = s, h = s, kind = "none", on = o.on, nodes = { n, q } })
	if o.badge then K.badge(x + s / 2 - 12, y + s / 2 - 12, o.badge) end
	if o.shine then gui.animate(q, "euler.z", 7, gui.EASING_INOUTSINE, 0.5, 0, nil, gui.PLAYBACK_LOOP_PINGPONG) end
	return n
end

local function chest_slot(i, x, y, w, h)
	local c = P.data.chests[i]
	if not c then
		K.box(x, y, w, h, "hole")
		K.text(x, y, t("slot_empty"), 26, C.dim, { w = w - 24, wrap = true, h = h - 30, lead = 0.95 })
		return
	end
	local st, left = chests.state(i)
	local nodes = { K.box(x, y, w, h, st == "ready" and "card_on" or "card") }
	if st == "ready" then nodes[#nodes + 1] = X.glow(x, y + 16, w * 1.05, C.gold, { l = "m", a = 0.5 }) end
	local n = K.icon(x, y + 22, min(w, h) * 0.80, "i_chest" .. c.n, nil, { l = "m" })
	nodes[#nodes + 1] = n
	local ty = y - h / 2 + 30
	if st == "ready" then
		K.text(x, ty, t("open"), 34, C.white, { w = w - 16 })
		gui.animate(n, "scale", v3(1.08, 0.95, 1), gui.EASING_INOUTSINE, 0.35, 0, nil, gui.PLAYBACK_LOOP_PINGPONG)
	elseif st == "opening" then
		K.icon(x - w / 2 + 28, ty + 1, 34, "s_clock", nil, { l = "m" })
		live(K.text(x + 16, ty, X.time(left), 30, C.gold, { w = w - 60 }), function()
			local s, l = chests.state(i)
			if s == "ready" then app.redraw() end
			return X.time(l or 0)
		end, 30, w - 60)
	else K.text(x, ty, X.dur(left), 30, chests.busy() and C.dim or C.white, { w = w - 16 }) end
	K.button({ id = "chest" .. i, x = x, y = y, w = w, h = h, kind = "none", nodes = nodes, on = function() app.send("chest", i) end })
end

local function road_bar(x, y, w)
	local d = P.data
	local q = pr.road_next()
	local prev = 0
	for _, r in ipairs(pr.road()) do if r.at < q.at then prev = r.at end end
	local ready = pr.road_ready()
	K.box(x, y, w, 104, "plate")
	K.icon(x - w / 2 + 52, y, 84, "i_trophy", nil, { l = "m" })
	local a = A.list[P.arena()]
	K.text(x - w / 2 + 104, y + 24, t("ar_" .. a.id), 32, C.gold, { pivot = "w", w = w - 330 })
	local bw = w - 250
	X.meter(x - w / 2 + 104 + bw / 2, y - 20, bw, 38, (d.best - prev) / (q.at - prev), C.gold, num(d.trophies) .. " / " .. num(q.at))
	K.icon(x + w / 2 - 74, y + 4, 96, ready > 0 and "i_gift" or (X.prize(q.what)), nil, { l = "p" })
	K.button({ id = "road", x = x, y = y, w = w, h = 104, kind = "none", on = go_to("road"), nodes = {} })
	if ready > 0 then K.badge(x + w / 2 - 26, y + 40, ready) end
end

function M.home()
	local a = area()
	local d = P.data
	local W = a.r - a.l
	local b = app.badges or {}
	local free = chests.free_left()
	local function battle(x, y, w, h)
		local n = K.button({ id = "battle", x = x, y = y, w = w, h = h, kind = "main", text = t("battle"), size = 74, on = function() app.send("battle") end })
		gui.animate(n.bg, "scale", v3(1.025, 1.025, 1), gui.EASING_INOUTSINE, 0.8, 0, nil, gui.PLAYBACK_LOOP_PINGPONG)
		if d.streak >= 2 then K.text(x, y + h / 2 + 24, t("streak", d.streak), 32, C.gold, { w = w }) end
	end
	local function free_btn(x, y, s)
		side(x, y, free > 0 and "i_chest1" or "i_open1", free > 0 and "" or t("free"), { id = "free_chest", s = s, badge = free <= 0 and true or nil, shine = free <= 0, on = function() app.send("free_chest") end })
		if free > 0 then live(K.text(x, y - s / 2 + 22, X.time(free), 25, C.dim, { w = s - 8 }), function() local l = chests.free_left() if l <= 0 then app.redraw() end return X.time(l) end, 25, s - 8) end
	end
	local gift = { id = "login", badge = b.login, shine = b.login, on = open("login") }
	local pass = { id = "pass", badge = b.pass and b.pass > 0 and b.pass or nil, on = function() app.tab = "season" app.send("page", "tasks") end }
	local tower = { id = "tower", on = go_to("tower") }
	local train = { id = "arenas", on = go_to("arenas") }
	if V.wide then
		road_bar(a.l + 330, V.h - 60, 640)
		local x = a.l + 74
		side(x, a.t - 90, "i_gift", t("login"), gift)
		side(x, a.t - 240, "i_ticket", t("pass"), pass)
		side(x, a.t - 390, "i_tower", t("tower"), tower)
		side(x, a.t - 540, "i_flag", t("training"), train)
		if app.offer then side(x, a.t - 690, app.offer == "starter" and "i_gem3" or "i_crown", t("p_" .. app.offer), { id = "offer", color = C.gold, shine = true, on = open("offer", app.offer) }) end
		local px = a.r - 280
		K.box(px, 262, 580, 480, "panel_dark", nil, { a = 0.93 })
		battle(px, 128, 520, 170)
		local cw = 128
		for i = 1, 4 do chest_slot(i, px + (i - 2.5) * (cw + 8), 344, cw, 170) end
		K.text(px - 262, 464, t("chests"), 34, C.white, { pivot = "w", w = 220 })
		free_btn(a.r - 66, 588, 132)
		K.icon(px - 232, 588, 62, "s_sword", C.gold, { l = "m" })
		K.text(px - 194, 588, t("power_n", num(heroes.squad_power())), 36, C.white, { pivot = "w", w = 320 })
		return
	end
	road_bar(V.w / 2, a.t - 58, W)
	local y0 = a.t - 210
	side(a.l + 70, y0, "i_gift", t("login"), gift)
	side(a.l + 70, y0 - 150, "i_ticket", t("pass"), pass)
	side(a.r - 70, y0, "i_flag", t("training"), train)
	if app.offer then side(a.r - 70, y0 - 150, app.offer == "starter" and "i_gem3" or "i_crown", t("p_" .. app.offer), { id = "offer", color = C.gold, shine = true, on = open("offer", app.offer) }) end
	local cw = (W - 3 * 14) / 4
	for i = 1, 4 do chest_slot(i, a.l + cw / 2 + (i - 1) * (cw + 14), 296, cw, 210) end
	battle(V.w / 2, 506, 590, 176)
	free_btn(a.l + 90, 506, 172)
	side(a.r - 90, 506, "i_tower", t("tower"), { id = "tower", s = 172, on = go_to("tower") })
end

-- ========================================================================== HEROES
function M.sorted()
	local own, closed = {}, {}
	for _, h in ipairs(H.list) do local l = heroes.has(h.key) and own or closed l[#l + 1] = h end
	table.sort(own, function(x, y)
		local a, b = heroes.ready(x.key), heroes.ready(y.key)
		if a ~= b then return a end
		local p, q = heroes.power(x.key), heroes.power(y.key)
		if p ~= q then return p > q end
		return x.id < y.id
	end)
	table.sort(closed, function(x, y)
		local a, b = heroes.cards(x.key) > 0, heroes.cards(y.key) > 0
		if a ~= b then return a end
		if x.arena ~= y.arena then return x.arena < y.arena end
		return x.id < y.id
	end)
	return own, closed
end

function M.heroes()
	empty_back()
	local a = area()
	local pick = app.pick
	local gl, gt, gw
	local function deck(x, y, w, i)
		local k = P.data.deck[i]
		if pick then local n = X.glow(x, y, w * 2, C.gold, { a = 0.7 }) end
		X.hero(x, y, w, k, { id = "deck" .. i, lv = P.data.lv[k], on = function() if pick then app.send("swap", i) else app.send("popup", "hero", k) end end })
	end
	local head = pick and t("pick_who") or t("squad")
	if V.wide then
		local w = 176
		local cx = a.l + 210
		K.box(cx, (a.t + a.b) / 2, 420, a.t - a.b, "panel_dark")
		K.text(cx, a.t - 42, head, 40, pick and C.gold or C.white, { w = 380 })
		for i = 1, 4 do deck(cx + ((i - 1) % 2 - 0.5) * (w + 14), a.t - 190 - floor((i - 1) / 2) * (w * 1.25 + 16), w, i) end
		K.icon(cx - 150, a.b + 218, 54, "s_sword", C.gold, { l = "m" })
		K.text(cx - 114, a.b + 218, t("power_n", num(heroes.squad_power())), 34, C.white, { pivot = "w", w = 280 })
		if pick then K.button({ id = "cancel", x = cx, y = a.b + 80, w = 340, h = 104, kind = "violet", text = t("cancel"), on = function() app.send("cancel") end })
		else
			K.button({ id = "best", x = cx, y = a.b + 142, w = 360, h = 96, kind = "blue", text = t("best_squad"), on = function() app.send("best") end })
			K.button({ id = "looks", x = cx, y = a.b + 50, w = 360, h = 84, kind = "violet", icon = "s_brush", text = t("looks"), on = open("jump", "looks") })
		end
		gl, gt, gw = a.l + 444, a.t, a.r - a.l - 470
	else
		local w = 190
		K.box(V.w / 2, a.t - 178, a.r - a.l + 8, 372, "panel_dark")
		K.text(a.l + 26, a.t - 34, head, 40, pick and C.gold or C.white, { pivot = "w", w = 620 })
		K.icon(a.r - 210, a.t - 34, 50, "s_sword", C.gold, { l = "m" })
		K.text(a.r - 176, a.t - 34, num(heroes.squad_power()), 38, C.white, { pivot = "w", w = 150 })
		for i = 1, 4 do deck(a.l + 18 + w / 2 + (i - 1) * (w + 12), a.t - 194, w, i) end
		local bx = a.r - 98
		if pick then K.button({ id = "cancel", x = bx, y = a.t - 194, w = 176, h = 100, kind = "violet", text = t("cancel"), size = 30, on = function() app.send("cancel") end })
		else
			K.button({ id = "best", x = bx, y = a.t - 136, w = 176, h = 106, kind = "blue", icon = "s_star", on = function() app.send("best") end })
			K.button({ id = "looks", x = bx, y = a.t - 254, w = 176, h = 106, kind = "violet", icon = "s_brush", on = open("jump", "looks") })
		end
		gl, gt, gw = a.l + 6, a.t - 378, a.r - a.l - 26
	end
	local own, closed = M.sorted()
	local n = V.wide and max(5, floor(gw / 190)) or 5
	local gap = 14
	local w = (gw - gap * (n - 1)) / n
	local rh = w * 1.25 + w * 0.30 + 16
	local function rows(l) return ceil(#l / n) end
	local head_h = 66
	local full = rows(own) * rh + head_h * 2 + rows(closed) * rh + 20
	K.scroll("heroes", gl, gt, gw, gt - a.b, full, function()
		local y = -34
		K.text(4, y, t("heroes_own", #own, #H.list), 34, C.white, { pivot = "w", w = gw - 10 })
		y = y - 32
		for i, h in ipairs(own) do
			local cx, cy = ((i - 1) % n) * (w + gap) + w / 2, y - floor((i - 1) / n) * rh - w * 0.625
			X.hero(cx, cy, w, h.key, { id = "hero_" .. h.key, lv = P.data.lv[h.key], bar = true, new = not P.data.seen[h.key], on = function() app.send("popup", "hero", h.key) end })
		end
		y = y - rows(own) * rh - 30
		if #closed > 0 then
			K.text(4, y, t("heroes_closed"), 34, C.dim, { pivot = "w", w = gw - 10 })
			y = y - 32
			for i, h in ipairs(closed) do
				local cx, cy = ((i - 1) % n) * (w + gap) + w / 2, y - floor((i - 1) / n) * rh - w * 0.625
				X.hero(cx, cy, w, h.key, { id = "hero_" .. h.key, dark = true, bar = true, on = function() app.send("popup", "hero", h.key) end })
			end
		end
	end)
end

-- ============================================================================ SHOP
local function product(id, x, y, w, h)
	local q = E.iap_by[id]
	local price = app.price and app.price(id)
	local big = q.items[1][1] == "hero"
	K.box(x, y, w, h, id == "legend" and "card_on" or "card")
	local left = x - w / 2
	if big then X.hero(left + 100, y, min(156, h * 0.68), q.items[1][2], { role = false })
	else K.icon(left + 100, y, min(170, h * 0.74), ({ noads = "s_noads", pass = "i_ticket" })[id] or "i_gem2", nil, { l = "m" }) end
	local tx = left + 196
	local bw = V.wide and w - 220 or 280 -- the button: under the text, on a phone at the right
	local tw = V.wide and w - 220 or w - 220 - bw - 16
	K.text(tx, y + h / 2 - 44, t("p_" .. id), 40, C.white, { pivot = "w", w = tw })
	local lines = {}
	for i, it in ipairs(q.items) do
		if it[1] == "noads" then lines[#lines + 1] = t("p_noads_text") elseif it[1] == "pass" then lines[#lines + 1] = t("p_pass_text") else lines[#lines + 1] = X.prize_name(it) end
	end
	K.text(tx, y + h / 2 - 76, table.concat(lines, "\n"), 31, id == "legend" and C.white or C.dim, { pivot = "nw", w = tw, wrap = true, h = V.wide and h - 190 or h - 92 })
	X.price({ id = "buy_" .. id, x = V.wide and tx + bw / 2 or x + w / 2 - bw / 2 - 20, y = V.wide and y - h / 2 + 62 or y, w = bw, h = V.wide and 90 or 112, size = 38, kind = id == "legend" and "green" or "main", price = { "yan", price or "" }, on = function() app.send("iap", id) end })
end

function M.shop()
	empty_back()
	local a = area()
	local W = min(a.r - a.l - 24, 1500)
	local x0 = (a.l + a.r) / 2 - W / 2 - 6
	local gap = 18
	local list, y = {}, 0
	local anchors = {}
	local function head(key, s, sub, live_fn)
		anchors[key] = y
		local yy = y
		list[#list + 1] = function()
			K.text(6, yy - 38, s, 42, C.white, { pivot = "w", w = W * 0.6 })
			if sub then
				local n = K.text(W - 6, yy - 38, sub, 30, C.dim, { pivot = "e", w = W * 0.38 })
				if live_fn then live(n, live_fn, 30, W * 0.38) end
			end
		end
		y = y - 76
	end
	local function row(n, h, items, draw)
		local w = (W - gap * (n - 1)) / n
		for i, q in ipairs(items) do
			local cx, cy = ((i - 1) % n) * (w + gap) + w / 2, y - floor((i - 1) / n) * (h + gap) - h / 2
			list[#list + 1] = function() draw(q, cx, cy, w, h, i) end
		end
		y = y - ceil(#items / n) * (h + gap) - 14
	end
	-- packs for money
	if app.price then
		local l = {}
		for _, id in ipairs({ "starter", "legend", "pass", "noads" }) do if app.price(id) and shop.offered(id) then l[#l + 1] = id end end
		if #l > 0 then head("packs", t("shop_packs")) row(V.wide and 2 or 1, V.wide and 310 or 230, l, function(id, cx, cy, w, h) product(id, cx, cy, w, h) end) end
	end
	head("cards", t("shop_cards"), t("resets", X.time(clock.to_day())), function() return t("resets", X.time(clock.to_day())) end)
	local offers = shop.offers()
	row(4, 372, offers, function(q, cx, cy, w, h, i)
		K.box(cx, cy, w, h, "card")
		local cw = min(w - 40, 176)
		X.hero(cx, cy + h / 2 - 18 - cw * 0.625, cw, q.key, { count = q.n, role = false, on = function() app.send("popup", "hero", q.key) end })
		local by = cy - h / 2 + 52
		if q.sold then K.text(cx, by, t("sold"), 30, C.dim, { w = w - 20 })
		elseif q.free then X.price({ id = "offer1", x = cx, y = by, w = w - 22, h = 84, size = 32, kind = "green", price = q.video and { "ad" } or { "yan", t("free") }, on = function() app.send("offer", 1) end })
		else X.price({ id = "offer" .. i, x = cx, y = by, w = w - 22, h = 84, size = 34, price = { "gold", q.price }, on = function() app.send("offer", i) end }) end
		if not heroes.has(q.key) then K.text(cx, by + 58, heroes.cards(q.key) .. "/" .. E.UNLOCK[H.by_key[q.key].rarity], 26, C.dim, { w = w - 20 }) end
	end)
	head("chests", t("chests"))
	row(3, 330, E.GEM_CHEST, function(q, cx, cy, w, h, i)
		K.box(cx, cy, w, h, "card")
		K.icon(cx, cy + 46, 186, "i_chest" .. q[1], nil, { l = "m" })
		K.text(cx, cy + h / 2 - 30, t("chest_" .. E.CHESTS[q[1]].id), 30, C.white, { w = w - 24 })
		K.button({ id = "about" .. q[1], x = cx, y = cy + 40, w = w, h = 200, kind = "none", on = open("about", q[1]), nodes = {} })
		K.icon(cx + w / 2 - 34, cy + h / 2 - 70, 46, "s_info", nil, { l = "m" })
		X.price({ id = "gemchest" .. i, x = cx, y = cy - h / 2 + 54, w = w - 24, h = 86, size = 36, price = { "gems", q[2] }, on = function() app.send("gem_chest", i) end })
	end)
	if app.price and app.price("gems_s") then
		head("gems", t("gems"))
		row(3, 330, { "gems_s", "gems_m", "gems_l" }, function(id, cx, cy, w, h, i)
			K.box(cx, cy, w, h, i == 3 and "card_on" or "card")
			K.icon(cx, cy + 40, 180, "i_gem" .. (i == 1 and "" or i), nil, { l = "m" })
			K.text(cx, cy + h / 2 - 34, num(E.iap_by[id].items[1][2]), 42, C.white, { w = w - 24 })
			X.price({ id = "buy_" .. id, x = cx, y = cy - h / 2 + 54, w = w - 24, h = 86, size = 34, kind = "green", price = { "yan", app.price(id) }, on = function() app.send("iap", id) end })
		end)
	end
	head("gold", t("gold"))
	row(3, 330, E.GEM_GOLD, function(q, cx, cy, w, h, i)
		K.box(cx, cy, w, h, "card")
		K.icon(cx, cy + 40, 180, "i_gold" .. (i == 1 and "" or i), nil, { l = "m" })
		K.text(cx, cy + h / 2 - 34, num(q[2]), 42, C.gold, { w = w - 24 })
		X.price({ id = "gemgold" .. i, x = cx, y = cy - h / 2 + 54, w = w - 24, h = 86, size = 36, price = { "gems", q[1] }, on = function() app.send("gem_gold", i) end })
	end)
	local function look(q, cx, cy, w, h)
		local has = P.data.looks[q.id]
		local on = P.data[q.kind] == q.id
		K.box(cx, cy, w, h, on and "card_on" or "card")
		local c = q.c and vmath.vector4(q.c[1], q.c[2], q.c[3], 1) or K.hex("ffd45a")
		if q.kind == "stand" then
			local n = K.box(cx, cy + 34, w * 0.52, w * 0.24, "round", K.hex("1a0f42"), { l = "m" })
			K.box(cx, cy + 40, w * 0.50, w * 0.22, "round", c, { l = "m" })
			K.box(cx, cy + 46, w * 0.36, w * 0.14, "round", K.hex("2a8cff"), { l = "m" })
		else
			for k = 1, 6 do
				local cc = q.rainbow and K.hex(({ "ff4a4a", "ffa02a", "ffe83a", "5ae04a", "3ab8ff", "b05aff" })[k]) or c
				K.box(cx + (k - 3.5) * w * 0.10, cy + 40 + math.sin(k * 0.9) * 8, w * (0.06 + 0.026 * k), w * (0.06 + 0.026 * k), q.stars and "s_star" or "round", cc, { l = "m", a = 0.35 + 0.1 * k })
			end
		end
		K.text(cx, cy + h / 2 - 24, t(q.id), 26, C.white, { w = w - 16 })
		local by = cy - h / 2 + 44
		if on then K.text(cx, by, t("worn"), 28, C.white, { w = w - 16 })
		elseif has then K.button({ id = "wear_" .. q.id, x = cx, y = by, w = w - 20, h = 70, kind = "blue", text = t("wear"), size = 28, on = function() app.send("wear", q.id) end })
		elseif q.price then X.price({ id = "look_" .. q.id, x = cx, y = by, w = w - 20, h = 70, size = 32, price = { "gems", q.price }, on = function() app.send("look", q.id) end })
		else K.text(cx, by, t("from_" .. q.from), 24, C.dim, { w = w - 16, wrap = true, h = 60 }) end
	end
	head("looks", t("stands"))
	row(4, 234, L.stands, look)
	head("trails", t("trails"))
	row(4, 234, L.trails, look)
	if app.anchor and anchors[app.anchor] then K.keep = K.keep or {} K.keep.shop = -anchors[app.anchor] app.anchor = nil end
	K.scroll("shop", x0, a.t, W, a.t - a.b, -y + 20, function() for _, f in ipairs(list) do f() end end)
end

-- ========================================================================== LEAGUE
function M.league()
	empty_back()
	local a = area()
	pr.league_turn()
	local l = P.data.league
	local q = E.LEAGUES[l.rank]
	local col = V.wide and { l = a.l, r = (a.l + a.r) / 2 - 12 } or { l = a.l, r = a.r }
	local W, cx = col.r - col.l, (col.l + col.r) / 2
	local y = a.t
	K.box(cx, y - 150, W, 292, "panel")
	K.icon(col.l + 130, y - 146, 236, "i_" .. q.id, nil, { l = "m" })
	local tx = col.l + 262
	K.text(tx, y - 46, t("league_" .. l.rank), 46, C.gold, { pivot = "w", w = W - 290 })
	live(K.text(tx, y - 94, t("ends_in", X.time(clock.to_league())), 30, C.dim, { pivot = "w", w = W - 290 }), function() return t("ends_in", X.time(clock.to_league())) end, 30, W - 290)
	if q.up then
		X.meter(tx + (W - 290) / 2, y - 146, W - 290, 46, l.points / q.up, C.green, t("points_of", num(l.points), num(q.up)))
		K.text(tx, y - 196, l.points >= q.up and t("league_up_ok") or t("league_up", num(q.up)), 28, C.white, { pivot = "w", w = W - 290 })
	else
		X.meter(tx + (W - 290) / 2, y - 146, W - 290, 46, 1, C.pink, t("points_n", num(l.points)))
		K.text(tx, y - 196, t("league_top"), 28, C.white, { pivot = "w", w = W - 290 })
	end
	K.text(tx, y - 244, t("league_prize", num(q.gold), q.gems), 28, C.white, { pivot = "w", w = W - 290 })
	-- prizes for points
	y = y - 316
	local steps = pr.league_steps()
	K.text(col.l + 8, y - 24, t("league_steps"), 34, C.white, { pivot = "w", w = W - 20 })
	local s = 156
	K.hscroll("lsteps", col.l, y - 52, W, 236, #steps * (s + 12), function()
		for i, z in ipairs(steps) do
			local x = (i - 1) * (s + 12) + s / 2
			local n = K.box(x, -86, s, 168, z.state == "ready" and "card_on" or "card")
			X.tile(x, -86, 140, z.what)
			if z.state == "taken" then K.box(x, -86, s, 168, "soft", C.shade, { l = "m" }) K.icon(x, -80, 90, "s_check", C.green, { l = "t" }) end
			K.text(x, -198, num(z.at), 32, z.state == "far" and C.dim or C.gold)
			if z.state == "ready" then K.button({ id = "lstep" .. i, x = x, y = -86, w = s, h = 168, kind = "none", nodes = { n }, on = function() app.send("league_take", i) end }) end
		end
	end)
	-- the table
	local r = V.wide and { l = (a.l + a.r) / 2 + 12, r = a.r, t = a.t } or { l = a.l, r = a.r, t = y - 300 }
	W, cx = r.r - r.l, (r.l + r.r) / 2
	K.box(cx, (r.t + a.b) / 2, W, r.t - a.b, "panel_dark")
	K.text(r.l + 30, r.t - 42, t("board"), 36, C.white, { pivot = "w", w = W - 60 })
	local list = app.board
	local function note(s, button)
		K.text(cx, (r.t + a.b) / 2 + 40, s, 34, C.dim, { w = W - 100, wrap = true })
		if button then K.button({ id = "sign_in", x = cx, y = (r.t + a.b) / 2 - 90, w = 460, h = 108, kind = "blue", text = t("sign_in"), on = function() app.send("sign_in") end }) end
	end
	if app.board_native then note(t("board_native_text")) K.button({ id = "native", x = cx, y = (r.t + a.b) / 2 - 90, w = 460, h = 108, kind = "blue", text = t("board_open"), on = function() app.send("board_native") end })
	elseif not app.board_on then note(t("board_none"))
	elseif list == nil then note(t("loading"))
	elseif list == false then note(t("board_error"))
	else
		if #list == 0 then note(app.can_sign and t("board_sign") or t("board_empty"), app.can_sign) return end
		local bottom = a.b + (app.can_sign and 116 or 14)
		if app.can_sign then K.button({ id = "sign_in", x = cx, y = a.b + 62, w = 460, h = 90, kind = "blue", text = t("sign_in"), on = function() app.send("sign_in") end }) end
		K.scroll("board", r.l + 16, r.t - 76, W - 50, r.t - 76 - bottom, #list * 84, function()
			for i, z in ipairs(list) do
				local yy = -(i - 0.5) * 84
				K.box((W - 50) / 2, yy, W - 54, 76, z.me and "card_on" or "card")
				if i <= 3 then K.icon(50, yy, 70, "i_lg" .. (4 - i), nil, { l = "m" }) else K.text(50, yy, i, 34, C.dim, { w = 70 }) end
				K.text(100, yy, z.me and (z.name ~= "" and z.name or t("you")) or z.name ~= "" and z.name or t("player"), 34, C.white, { pivot = "w", w = W - 330 })
				K.text(W - 80, yy, num(z.points), 36, C.gold, { pivot = "e", w = 180 })
			end
		end)
	end
end

-- =========================================================================== TASKS
local function task_row(x, y, w, icon, text, have, need, state, prize, id, on)
	K.box(x, y, w, 126, state == "ready" and "card_on" or "card")
	K.icon(x - w / 2 + 66, y, 88, icon, nil, { l = "m" })
	K.text(x - w / 2 + 124, y + 24, text, 32, state == "taken" and C.dim or C.white, { pivot = "w", w = w - 360 })
	X.meter(x - w / 2 + 124 + (w - 370) / 2, y - 26, w - 370, 34, have / need, state == "ready" and C.green or C.blue, num(have) .. " / " .. num(need))
	local bx = x + w / 2 - 114
	if state == "taken" then K.icon(bx, y, 80, "s_check", C.green, { l = "m" })
	elseif state == "ready" then K.button({ id = id, x = bx, y = y, w = 200, h = 96, kind = "green", text = t("take"), size = 34, on = on })
	elseif prize[1] == "chest" then K.icon(bx, y, 112, (X.prize(prize)), nil, { l = "m" })
	else local img, s, c = X.prize(prize) K.icon(bx - 36, y, 76, img, nil, { l = "m" }) K.text(bx + 8, y, s, 34, c, { pivot = "w", w = 92 }) end
end

local TASK = { battle = "i_swords", win = "i_trophy", ko = "i_star", smash = "i_star", assist = "i_heart", combo = "i_star", chest = "i_chest2", upgrade = "i_cards", tower = "i_tower", trap = "i_flag", damage = "i_swords" }
local function tab_tasks(a, W, cx)
	pr.tasks_turn()
	local T = P.data.tasks
	local rows = {}
	local y = 0
	local function add(f, h) local yy = y rows[#rows + 1] = function() f(yy) end y = y - h end
	add(function(yy)
		K.text(6, yy - 30, t("daily"), 38, C.white, { pivot = "w", w = W * 0.5 })
		live(K.text(W - 6, yy - 30, t("resets", X.time(clock.to_day())), 28, C.dim, { pivot = "e", w = W * 0.45 }), function() return t("resets", X.time(clock.to_day())) end, 28, W * 0.45)
	end, 64)
	local n = V.wide and 2 or 1
	local w = (W - (n - 1) * 16) / n
	local function block(l, week)
		for i, q in ipairs(l) do
			local col = (i - 1) % n
			local yy = y - floor((i - 1) / n) * 138
			rows[#rows + 1] = function() task_row(w / 2 + col * (w + 16), yy - 63, w, TASK[q.key], t("q_" .. q.key, num(q.n)), q.have, q.n, pr.task_state(q), { "gems", week and E.WEEKLY_GEMS or E.DAILY_GEMS }, (week and "wtask" or "task") .. i, function() app.send("task", i, week) end) end
		end
		return #l
	end
	local st, done = pr.day_all()
	local k = block(T.daily, false)
	if n == 2 then
		local yy = y - 138
		rows[#rows + 1] = function() task_row(w / 2 + w + 16, yy - 63, w, "i_gift", t("q_all"), done, 3, st, E.DAILY_ALL, "task_all", function() app.send("task_all") end) end
		y = y - 276
	else
		y = y - 3 * 138
		add(function(yy) task_row(w / 2, yy - 63, w, "i_gift", t("q_all"), done, 3, st, E.DAILY_ALL, "task_all", function() app.send("task_all") end) end, 138)
	end
	y = y - 10
	add(function(yy)
		K.text(6, yy - 30, t("weekly"), 38, C.white, { pivot = "w", w = W * 0.5 })
		live(K.text(W - 6, yy - 30, t("resets", X.time(clock.to_week())), 28, C.dim, { pivot = "e", w = W * 0.45 }), function() return t("resets", X.time(clock.to_week())) end, 28, W * 0.45)
	end, 64)
	block(T.weekly, true)
	y = y - ceil(3 / n) * 138
	K.scroll("tasks", cx - W / 2, a.t - 100, W, a.t - 100 - a.b, -y + 10, function() for _, f in ipairs(rows) do f() end end)
end

local function tab_season(a, W, cx)
	pr.pass_turn()
	local p = P.data.pass
	local lv = pr.pass_level()
	local y = a.t - 100
	K.box(cx, y - 88, W, 172, "panel")
	K.icon(cx - W / 2 + 90, y - 86, 140, "i_ticket", nil, { l = "m" })
	local tx = cx - W / 2 + 180
	local paid_w = (not p.paid and app.price and app.price("pass")) and 300 or 0
	local mw = W - 210 - (paid_w > 0 and paid_w + 20 or 0)
	K.text(tx, y - 38, t("season_step", lv, #E.PASS.free), 38, C.gold, { pivot = "w", w = mw })
	X.meter(tx + mw / 2, y - 88, mw, 42, lv >= 30 and 1 or p.xp % E.PASS_XP / E.PASS_XP, C.violet, lv >= 30 and t("max_level") or (p.xp % E.PASS_XP) .. " / " .. E.PASS_XP)
	live(K.text(tx, y - 136, t("ends_in", X.time(clock.to_month())), 28, C.white, { pivot = "w", w = mw }), function() return t("ends_in", X.time(clock.to_month())) end, 28, mw)
	if paid_w > 0 then K.button({ id = "buy_pass", x = cx + W / 2 - paid_w / 2 - 20, y = y - 88, w = paid_w, h = 120, kind = "main", text = t("pass_buy"), sub = app.price("pass"), size = 34, on = open("offer", "pass") })
	elseif p.paid then K.text(cx + W / 2 - 20, y - 38, t("pass_on"), 30, C.green, { pivot = "e", w = 300 }) end
	y = y - 196
	local s = V.wide and 172 or 176
	local th = min(300, (y - a.b - 60) / 2 - 8)
	K.text(cx - W / 2 + 6, y - 20, t("pass_paid"), 30, C.gold, { pivot = "w", w = W * 0.5 })
	K.text(cx - W / 2 + 6, y - 40 - th * 2 - 44, t("pass_free"), 30, C.dim, { pivot = "w", w = W * 0.5 })
	if not (K.keep and K.keep.season) then K.keep = K.keep or {} K.keep.season = max(0, (lv - 2) * (s + 10)) end
	K.hscroll("season", cx - W / 2, y - 40, W, th * 2 + 30, 30 * (s + 10), function()
		for i = 1, 30 do
			local x = (i - 0.5) * (s + 10)
			for k, sd in ipairs({ "paid", "free" }) do
				local st = pr.pass_state(sd, i)
				local yy = k == 1 and -th / 2 or -th * 1.5 - 28
				local n = K.box(x, yy, s, th - 4, st == "ready" and "card_on" or "card")
				X.tile(x, yy + 6, min(s, th) * 0.86, E.PASS[sd][i])
				if st == "taken" then K.box(x, yy, s, th - 4, "soft", C.shade, { l = "m" }) K.icon(x, yy, 84, "s_check", C.green, { l = "t" })
				elseif st == "locked" or (sd == "paid" and not p.paid) then K.icon(x + s / 2 - 30, yy + th / 2 - 32, 46, "s_lock", nil, { l = "t" }) end
				if st == "ready" then K.button({ id = "pass_" .. sd .. i, x = x, y = yy, w = s, h = th, kind = "none", nodes = { n }, on = function() app.send("pass_take", sd, i) end }) end
			end
			K.box(x, -th - 14, s + 10, 10, "white", i <= lv and C.gold or K.hex("5a3ab0"), { l = "m" })
			K.box(x, -th - 14, 52, 40, "soft", i <= lv and C.gold or K.hex("5a3ab0"), { l = "m" })
			K.text(x, -th - 13, i, 28, i <= lv and C.ink or C.white, { flat = true })
		end
	end)
end

local function tab_awards(a, W, cx)
	local l = pr.achievements()
	table.sort(l, function(x, y)
		local o = { ready = 1, far = 2, taken = 3 }
		if o[x.state] ~= o[y.state] then return o[x.state] < o[y.state] end
		return x.have / x.n > y.have / y.n
	end)
	local n = V.wide and 2 or 1
	local w = (W - (n - 1) * 16) / n
	K.scroll("awards", cx - W / 2, a.t - 100, W, a.t - 100 - a.b, ceil(#l / n) * 138, function()
		for i, q in ipairs(l) do
			local x, y = w / 2 + ((i - 1) % n) * (w + 16), -floor((i - 1) / n) * 138 - 63
			task_row(x, y, w, "i_star", t("ach_" .. q.id), q.have, q.n, q.state, { "gems", q.gems }, "ach_" .. q.id, function() app.send("ach", q.id) end)
		end
	end)
end

function M.tasks()
	empty_back()
	local a = area()
	local W = min(a.r - a.l - 20, 1500)
	local cx = (a.l + a.r) / 2 - 6
	app.tab = app.tab or "daily"
	local b = app.badges or {}
	local tabs = { { "daily", t("tab_tasks"), b.daily }, { "season", t("pass"), b.pass }, { "awards", t("awards"), b.ach } }
	local tw = (W - 20) / 3
	for i, q in ipairs(tabs) do
		local on = app.tab == q[1]
		K.button({ id = "sub_" .. q[1], x = cx - W / 2 + tw / 2 + (i - 1) * (tw + 10), y = a.t - 44, w = tw, h = 84, img = on and "tab_on" or "tab", text = q[2], size = 34, on = function() app.tab = q[1] app.redraw() end, badge = q[3] and q[3] > 0 and q[3] or nil })
	end
	if app.tab == "season" then tab_season(a, W, cx) elseif app.tab == "awards" then tab_awards(a, W, cx) else tab_tasks(a, W, cx) end
end

-- ================================================================== THE TROPHY ROAD
function M.road()
	empty_back()
	local a = area()
	local d = P.data
	title(a, t("road"), t("road_text", num(d.best)))
	local W = min(a.r - a.l - 20, 960)
	local x0 = (a.l + a.r) / 2 - W / 2 - 6
	local rows = {}
	local road = pr.road()
	local i = 1
	for n, ar in ipairs(A.list) do
		while road[i] and road[i].at < ar.trophies do rows[#rows + 1] = { q = road[i], h = 142 } i = i + 1 end
		rows[#rows + 1] = { arena = ar, h = 240 }
	end
	while road[i] do rows[#rows + 1] = { q = road[i], h = 142 } i = i + 1 end
	local y, here = 0, 0
	for _, r in ipairs(rows) do
		r.y = y - r.h / 2
		y = y - r.h
		if (r.arena and r.arena.trophies or r.q.at) <= d.best then here = -y end
	end
	local vh = a.t - 104 - a.b
	K.keep = K.keep or {}
	if app.road_fresh ~= false then app.road_fresh = false K.keep.road = here - vh * 0.6 end
	K.scroll("road", x0, a.t - 104, W, vh, -y, function()
		K.box(70, y / 2, 22, -y, "white", K.hex("4a2fa8"))
		K.box(70, -here / 2, 14, here, "white", C.gold, { l = "m" })
		for _, r in ipairs(rows) do
			local at = r.arena and r.arena.trophies or r.q.at
			local got = d.best >= at
			if r.arena then
				local ar = r.arena
				K.box(W / 2 + 60, r.y, W - 130, 224, got and "panel" or "panel_dark")
				local iw, ih = 300, 188
				K.box(145 + iw / 2, r.y, iw, ih, "a_" .. ar.id, got and C.white or K.hex("6a6290"), { l = "p" })
				K.text(145 + iw + 26, r.y + 64, t("ar_" .. ar.id), 40, got and C.gold or C.white, { pivot = "w", w = W - iw - 210 })
				K.text(145 + iw + 26, r.y + 30, t("ard_" .. ar.id), 27, C.white, { pivot = "nw", w = W - iw - 210, wrap = true, h = 120, lead = 0.95 })
				if not got then K.icon(145 + iw / 2, r.y, 96, "s_lock", nil, { l = "t" }) end
			else
				local q = r.q
				K.box(W / 2 + 60, r.y, W - 130, 126, q.state == "ready" and "card_on" or "card")
				if q.what[1] == "hero" then X.hero(208, r.y, 90, q.what[2], { role = false }) else K.icon(208, r.y, 104, (X.prize(q.what)), nil, { l = "m" }) end
				K.text(276, r.y, X.prize_name(q.what), 34, q.state == "taken" and C.dim or C.white, { pivot = "w", w = W - 520 })
				local bx = W - 124
				if q.state == "ready" then K.button({ id = "road" .. q.at, x = bx, y = r.y, w = 200, h = 96, kind = "green", text = t("take"), size = 34, on = function() app.send("road_take", q.at) end })
				elseif q.state == "taken" then K.icon(bx, r.y, 74, "s_check", C.green, { l = "m" }) end
			end
			K.box(70, r.y, 108, 62, "soft", got and C.gold or K.hex("4a2fa8"), { l = "m" })
			K.text(70, r.y + 1, num(at), 30, got and C.ink or C.white, { flat = true, w = 96 })
		end
	end)
end

-- ======================================================================= THE TOWER
function M.tower()
	empty_back()
	local a = area()
	title(a, t("tower"), t("tower_text"))
	local d = P.data
	local W = min(a.r - a.l, 1100)
	local cx = (a.l + a.r) / 2
	X.meter(cx, a.t - 136, W - 40, 44, d.tower / E.FLOORS, C.violet, t("floors_done", d.tower, E.FLOORS))
	if d.tower >= E.FLOORS then K.icon(cx, (a.t + a.b) / 2 + 60, 360, "i_crown") K.text(cx, (a.t + a.b) / 2 - 180, t("tower_done"), 44, C.gold, { w = W, wrap = true }) return end
	local f = d.tower + 1
	local c = ladder.floor(f)
	local ph = min(640, a.t - 180 - a.b - 150)
	local y = a.t - 180 - ph / 2
	K.box(cx, y, W, ph, c.boss and "card_on" or "panel")
	K.text(cx, y + ph / 2 - 50, t("floor_n", f) .. (c.boss and " · " .. t("boss") or ""), 48, C.white, { w = W - 80 })
	K.text(cx, y + ph / 2 - 98, t("ar_" .. c.arena), 30, c.boss and C.white or C.dim, { w = W - 80 })
	local foe = c.teams[2]
	local cw = min(196, (ph - 300) / 1.25)
	local x = cx - (#foe - 1) / 2 * (cw + 18)
	for i, h in ipairs(foe) do
		local w = h.boss and cw * 1.14 or cw
		X.hero(x + (i - 1) * (cw + 18), y + ph / 2 - 140 - cw * 0.625, w, H.by_id[h.id].key, { lv = h.level })
	end
	local prize = E.floor_prize(f)
	K.text(cx - 250, y - ph / 2 + 84, t("prize"), 36, C.white, { pivot = "w", w = 180 })
	for i = 1, 2 do if prize[i] then X.tile(cx + (i - 1) * 190, y - ph / 2 + 90, 156, prize[i]) end end
	local p, q = 0, heroes.squad_power()
	K.button({ id = "floor", x = cx, y = y - ph / 2 - 84, w = 560, h = 134, kind = "main", text = t("fight"), size = 56, on = function() app.send("tower") end })
end

-- ================================================================= TRAINING AND DUELS
function M.arenas()
	empty_back()
	local a = area()
	title(a, t("training"), t("training_text"))
	local open_n = P.arena()
	local W = a.r - a.l - 24
	local n = V.wide and 4 or 3
	local gap = 14
	local w = (W - gap * (n - 1)) / n
	local h = w * 0.66 + 60
	local bh = 130
	app.arena = app.arena or A.list[open_n].id
	K.scroll("arenas", a.l, a.t - 104, W, a.t - 104 - a.b - bh, ceil(#A.list / n) * (h + gap), function()
		for i, ar in ipairs(A.list) do
			local x, y = ((i - 1) % n) * (w + gap) + w / 2, -floor((i - 1) / n) * (h + gap) - h / 2
			local ok = i <= open_n
			local on = app.arena == ar.id
			local nodes = { K.box(x, y, w, h, on and "card_on" or "card") }
			nodes[2] = K.box(x, y + 26, w - 24, h - 74, "a_" .. ar.id, ok and C.white or K.hex("5a5280"), { l = "p" })
			K.text(x, y - h / 2 + 30, ok and t("ar_" .. ar.id) or t("from_cups", num(ar.trophies)), 28, ok and C.white or C.dim, { w = w - 20 })
			if not ok then K.icon(x, y + 26, 80, "s_lock", nil, { l = "t" }) end
			K.button({ id = "arena_" .. ar.id, x = x, y = y, w = w, h = h, kind = "none", nodes = nodes, on = ok and function() app.arena = ar.id app.redraw() end or function() app.note(t("from_cups", num(ar.trophies)), "i_trophy") end })
		end
	end)
	local l = { { "train", t("train_ai"), "blue", "s_robot" }, { "duel", t("train_two"), "main", "s_two" } }
	if app.net then l[3] = { "net", t("train_net"), "green", "s_world" } end
	local bw = (W - gap * (#l - 1)) / #l
	for i, q in ipairs(l) do K.button({ id = q[1], x = a.l + bw / 2 + (i - 1) * (bw + gap), y = a.b + 56, w = bw, h = 112, kind = q[3], icon = q[4], text = q[2], size = 36, on = function() app.send(q[1], app.arena) end }) end
end

-- =============================================================================== all
function M.build(page)
	ticks = {}
	local g = K.open("menu")
	M[page]()
	top()
	nav()
	M.tt = 0
end

function M.tick(dt)
	M.tt = (M.tt or 0) + dt
	if M.tt < 0.5 then return end
	M.tt = 0
	for _, q in ipairs(ticks) do
		local s = q.fn()
		if s ~= q.s then q.s = s K.retext(q.n, s, q.size, q.w) end
	end
end
return M
