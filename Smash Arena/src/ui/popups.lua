-- Windows over the menu and the battle. A window is a function without arguments: what it shows is in app.arg.
local K = require("src.ui.kit")
local V = require("src.ui.view")
local X = require("src.ui.parts")
local app = require("src.app")
local i18n = require("src.platform.i18n")
local H = require("src.data.heroes_db")
local A = require("src.data.arenas_db")
local E = require("src.data.economy_db")
local P = require("src.meta.profile")
local heroes = require("src.meta.heroes")
local rewards = require("src.meta.rewards")
local pr = require("src.meta.progress")
local audio = require("src.platform.audio")
local fight = require("src.game.fight")
local M = {}
local C, t, num = K.C, i18n.t, i18n.num
local v3 = vmath.vector3
local min, max, floor, ceil = math.min, math.max, math.floor, math.ceil
local close = function() app.send("popup") end

local function shade(a)
	local g = K.open("popup")
	g.modal = true
	local n = K.box(V.w / 2, V.h / 2, V.w + 8, V.h + 8, "white", K.hex("0e0730", a or 0.80))
	if not app.quiet then K.fade_in(n, 0.15) end
	return g
end
--- A window in the middle; returns x, y of the middle, width, height.
local function window(w, h, head, o)
	o = o or {}
	shade(o.a)
	w, h = min(w, V.w - 40), min(h, V.h - 60)
	local x, y = V.w / 2, V.h / 2 + (o.dy or 0)
	local n = K.box(x, y, w, h, o.img or "panel")
	if head then
		local rw = min(w * 0.94, max(420, K.text_w(head, 50) * 1.6))
		K.box(x, y + h / 2 + 4, rw, 112, o.blue and "ribbon_blue" or "ribbon", nil, { l = "m" })
		K.text(x, y + h / 2 + 16, head, 50, C.white, { w = rw * 0.66 })
	end
	if o.close ~= false then K.button({ id = "close", x = x + w / 2 - 34, y = y + h / 2 - 26, w = 90, h = 86, kind = "red", icon = "s_close", l = "m", on = o.on_close or close }) end
	if not app.quiet then K.pop(K.cur.node, 0.94, 0.16) local p = v3(V.w / 2 * 0.06, V.h / 2 * 0.06, 0) gui.set_position(K.cur.node, p) gui.animate(K.cur.node, "position", v3(), gui.EASING_OUTBACK, 0.16) end
	return x, y, w, h
end

-- ====================================================================== SETTINGS
local function toggle(x, y, w, icon, label, on, id, fn)
	K.box(x, y, w, 96, "card")
	K.icon(x - w / 2 + 54, y, 58, icon, nil, { l = "m" })
	K.text(x - w / 2 + 100, y, label, 34, C.white, { pivot = "w", w = w - 270 })
	K.button({ id = id, x = x + w / 2 - 82, y = y, w = 136, h = 76, kind = on and "green" or "off", text = on and t("on") or t("off"), size = 32, on = fn })
end
function M.settings()
	local s = P.data.settings
	local extra = app.extra or {}
	local more = {}
	if extra.rate then more[#more + 1] = { "rate", t("rate"), "i_star" } end
	if extra.home then more[#more + 1] = { "add_home", t("add_home"), "i_flag" } end
	if extra.fav then more[#more + 1] = { "favorite", t("favorite"), "i_heart" } end
	if extra.share then more[#more + 1] = { "share", t("share"), "i_globe" } end
	if extra.invite then more[#more + 1] = { "invite", t("invite"), "i_helmet" } end
	if extra.community then more[#more + 1] = { "community", t("community"), "i_globe" } end
	if app.can_sign then more[#more + 1] = { "sign_in", t("sign_in"), "i_helmet" } end
	if extra.games then more[#more + 1] = { "games", t("games"), "i_gift" } end
	local rows = ceil(#more / 2)
	local h = (app.touch and 610 or 670) + rows * 116
	local x, y, w = window(820, h, t("settings"))
	local yy = y + h / 2 - 130
	for _, q in ipairs({ { "sound", "s_sound" }, { "music", "s_music" }, { "shake", "s_shake" }, { "direct", "s_drag" } }) do
		local on = s[q[1]]
		if q[1] == "direct" then
			K.box(x, yy, w - 60, 96, "card")
			K.icon(x - w / 2 + 84, yy, 58, q[2], nil, { l = "m" })
			K.text(x - w / 2 + 130, yy, t("aim_way"), 34, C.white, { pivot = "w", w = 230 })
			K.button({ id = "direct", x = x + w / 2 - 210, y = yy, w = 330, h = 76, kind = "blue", text = on and t("aim_push") or t("aim_pull"), size = 30, on = function() app.send("set", "direct") end })
		else toggle(x, yy, w - 60, q[2], t("set_" .. q[1]), on, "set_" .. q[1], function() app.send("set", q[1]) end) end
		yy = yy - 108
	end
	for i, q in ipairs(more) do
		local bw = (w - 76) / 2
		K.button({ id = q[1], x = x - w / 2 + 30 + bw / 2 + ((i - 1) % 2) * (bw + 16), y = yy - floor((i - 1) / 2) * 116 - 4, w = bw, h = 104, kind = "blue", icon = q[3], text = q[2], size = 30, on = function() app.send(q[1]) end })
	end
	yy = yy - rows * 116
	if not app.touch then K.text(x, yy - 4, t("aim_note"), 26, C.dim, { w = w - 70, wrap = true, h = 60 }) end
	K.text(x, y - h / 2 + 34, "Smash Arena " .. (app.version or "") .. (app.uid and (" · " .. app.uid) or ""), 22, C.dim, { w = w - 60 })
end

-- ========================================================================= PAUSE
function M.pause()
	local s = P.data.settings
	local x, y, w, h = window(720, 640, t("pause"), { close = false })
	K.button({ id = "resume", x = x, y = y + 150, w = 540, h = 130, kind = "main", icon = "s_play", text = t("resume"), size = 48, on = function() app.send("resume") end })
	K.button({ id = "set_sound", x = x - 140, y = y + 10, w = 260, h = 110, kind = s.sound and "blue" or "off", icon = "s_sound", text = s.sound and t("on") or t("off"), size = 36, on = function() app.send("set", "sound") end })
	K.button({ id = "set_music", x = x + 140, y = y + 10, w = 260, h = 110, kind = s.music and "blue" or "off", icon = "s_music", text = s.music and t("on") or t("off"), size = 36, on = function() app.send("set", "music") end })
	K.button({ id = "leave", x = x, y = y - 126, w = 540, h = 116, kind = "red", text = t("give_up"), size = 42, on = function() app.send("leave") end })
	local m = fight.cfg and fight.cfg.mode
	K.text(x, y - 226, m == "ladder" and t("give_up_text", -E.lose(P.arena())) or t("give_up_free"), 28, C.dim, { w = w - 80, wrap = true, h = 70 })
end

-- ================================================================= A SECOND CHANCE
function M.chance()
	local x, y, w, h = window(800, 620, t("chance"), { close = false })
	local cfg = fight.cfg
	X.glow(x, y + 100, 420, C.gold, { l = "m" })
	K.icon(x, y + 104, 230, "i_heart", nil, { l = "m" })
	K.text(x, y - 56, t("chance_text"), 34, C.white, { w = w - 90, wrap = true, h = 120 })
	X.price({ id = "chance_yes", x = x + 150, y = y - 200, w = 420, h = 128, size = 40, text = t("chance_yes"), kind = "green", price = { "ad" }, on = function() app.send("chance", true) end })
	K.button({ id = "chance_no", x = x - 220, y = y - 200, w = 270, h = 110, kind = "violet", text = t("no"), size = 38, on = function() app.send("chance", false) end })
end

-- =================================================================== THE RESULT
function M.result()
	local g = shade(0.62)
	local r = app.result
	local x = V.w / 2
	local won = r.won
	local ladder, tower = r.mode == "ladder", r.mode == "tower"
	local free = r.mode == "duel" or r.mode == "training" or r.mode == "net"
	local two = r.mode == "duel"
	local rows = {}
	if ladder then rows[#rows + 1] = { "i_trophy", (r.cups >= 0 and "+" or "") .. num(r.cups), r.cups >= 0 and C.gold or C.red } end
	if not free then rows[#rows + 1] = { "i_gold", "+" .. num(r.gold), C.gold } end
	if ladder then rows[#rows + 1] = { "i_lg" .. P.data.league.rank, "+" .. r.league, C.blue } end
	if not free then rows[#rows + 1] = { "i_ticket", "+" .. r.xp, C.violet } end
	local h = free and 560 or 760
	local w = min(V.w - 50, 940)
	local y = V.h / 2 - 20
	K.box(x, y, w, h, "panel")
	local head = two and t(won and "player_1_won" or "player_2_won") or won and t("win") or t("lose")
	local rw = min(w, 860)
	if won or two then X.glow(x, y + h / 2 + 10, 700, C.gold, { a = 0.5 }) end
	local n = K.box(x, y + h / 2 + 12, rw, 128, (won or two) and "ribbon" or "ribbon_blue", nil, { l = "m" })
	local tn = K.text(x, y + h / 2 + 26, head, 66, C.white, { w = rw * 0.66 })
	if not app.quiet then K.pop(n, 0.3, 0.35) K.pop(tn, 0.3, 0.4, 0.05) end
	-- the squad with its marks
	local yy = y + h / 2 - 150
	local s = r.stats
	local marks = { { "s_star", t("st_ko"), s.kos }, { "s_bolt", t("st_combo"), "x" .. s.combo }, { "s_sword", t("st_damage"), num(s.damage or 0) } }
	for i, q in ipairs(marks) do
		local cx = x + (i - 2) * (w / 3 - 16)
		K.icon(cx - 86, yy, 64, q[1], C.gold, { l = "m" })
		K.text(cx - 44, yy + 18, q[3], 42, C.white, { pivot = "w", w = w / 3 - 110 })
		K.text(cx - 44, yy - 24, q[2], 25, C.dim, { pivot = "w", w = w / 3 - 110 })
	end
	yy = yy - 142
	if #rows > 0 then
		local cw = min(210, (w - 60) / #rows)
		for i, q in ipairs(rows) do
			local cx = x + (i - (#rows + 1) / 2) * (cw + 6)
			local b = K.box(cx, yy, cw - 6, 156, "card")
			local a = K.icon(cx, yy + 22, 92, q[1], nil, { l = "m" })
			local c = K.text(cx, yy - 50, q[2], 40, q[3], { w = cw - 20 })
			if not app.quiet then for _, z in ipairs({ b, a, c }) do K.pop(z, 0.2, 0.28, 0.25 + i * 0.09) end end
		end
		yy = yy - 158
	end
	if not free then
		-- a chest, or a word of comfort
		if r.chest then
			K.icon(x - w / 2 + 130, yy, 142, "i_chest" .. r.chest, nil, { l = "m" })
			K.text(x - w / 2 + 220, yy + 18, t("chest_" .. E.CHESTS[r.chest].id), 38, C.white, { pivot = "w", w = w - 260 })
			K.text(x - w / 2 + 220, yy - 26, t("chest_got"), 28, C.dim, { pivot = "w", w = w - 260 })
		elseif r.full then
			K.icon(x - w / 2 + 130, yy, 120, "i_chest1", K.hex("8a84ac"), { l = "m" })
			K.text(x - w / 2 + 220, yy, t("chest_full"), 32, C.dim, { pivot = "w", w = w - 260, wrap = true, h = 90 })
		elseif r.prize then
			for i = 1, 2 do if r.prize[i] then X.tile(x + (i - 1.5) * 190, yy, 150, r.prize[i]) end end
		else
			K.text(x, yy, app.hint or t("lose_text"), 32, C.white, { w = w - 90, wrap = true, h = 120 })
		end
	end
	-- the buttons
	local by = y - h / 2 + 84
	local wide = w - 60
	if free then
		K.button({ id = "again", x = x - wide / 4 - 4, y = by, w = wide / 2 - 12, h = 126, kind = "blue", icon = "s_retry", text = t("again"), size = 42, on = function() app.send("again") end })
		K.button({ id = "ok", x = x + wide / 4 + 4, y = by, w = wide / 2 - 12, h = 126, kind = "main", text = t("next"), size = 46, on = function() app.send("to_menu") end })
	else
		local ad = not r.doubled and app.ads and r.gold > 0
		if ad then X.price({ id = "double", x = x - wide / 4 - 4, y = by, w = wide / 2 - 12, h = 126, size = 40, text = t("gold_x3"), kind = "violet", price = { "ad" }, on = function() app.send("double") end }) end
		K.button({ id = "ok", x = ad and x + wide / 4 + 4 or x, y = by, w = ad and wide / 2 - 12 or 480, h = 126, kind = "main", text = t("next"), size = 46, on = function() app.send("to_menu") end })
	end
	app.quiet = true
end

-- ========================================================================== HERO
--- Where the 3D hero stands: shares of the screen, for src/view/studio.lua
function M.hero_free()
	if V.wide then return { 0.02, 0.47, 0.06, 0.94 } end
	return { 0.05, 0.95, 1 - 760 / V.h, 1 - 90 / V.h }
end
function M.hero()
	local key = app.arg
	local h = H.by_key[key]
	local g = K.open("popup")
	g.modal = true
	local lv = P.data.lv[key]
	local l, r, tp, bt
	if V.wide then l, r, tp, bt = V.w * 0.48, V.w - 40, V.h - 40, 30 else l, r, tp, bt = 24, V.w - 24, V.h - 740, 24 end
	local W, x = r - l, (l + r) / 2
	local n = K.box(x, (tp + bt) / 2, W, tp - bt, "panel_dark")
	K.button({ id = "close", x = V.w - 80, y = V.h - 76, w = 100, h = 96, kind = "red", icon = "s_close", l = "m", on = close })
	-- to the next and the previous one
	local own, closed = require("src.ui.pages").sorted()
	local all, at = {}, 1
	for _, q in ipairs(own) do all[#all + 1] = q.key end
	for _, q in ipairs(closed) do all[#all + 1] = q.key end
	for i, k in ipairs(all) do if k == key then at = i end end
	local ax, ay = V.wide and V.w * 0.24 or V.w / 2, V.wide and V.h * 0.42 or V.h - 420
	local aw = V.wide and V.w * 0.19 or V.w / 2 - 80
	K.button({ id = "prev", x = ax - aw, y = ay, w = 90, h = 110, kind = "violet", icon = "s_back", on = function() app.send("popup", "hero", all[(at - 2) % #all + 1]) end })
	K.button({ id = "following", x = ax + aw, y = ay, w = 90, h = 110, kind = "violet", icon = "s_next", on = function() app.send("popup", "hero", all[at % #all + 1]) end })
	local tx = V.wide and ax or V.w / 2
	K.text(tx, V.h - 66, t("h_" .. key), 62, C.white, { w = V.wide and V.w * 0.40 or V.w - 320 })
	K.text(tx, V.h - 122, X.rarity(h.rarity) .. " · " .. t("role_" .. h.role), 34, C.rar[h.rarity], { w = V.wide and V.w * 0.40 or V.w - 320 })
	-- numbers
	local y = tp - 74
	local st, nx = H.stats(h.id, lv or 1), lv and lv < H.MAX_LEVEL and H.stats(h.id, lv + 1)
	local cw = (W - 60) / 3
	local vals = { { "s_heart", C.red, st.hp, nx and nx.hp - st.hp, t("st_hp") }, { "s_sword", C.gold, st.atk, nx and nx.atk - st.atk, t("st_atk") }, { "s_bolt", C.blue, floor(h.spd * 100 + 0.5), nil, t("st_speed") } }
	for i, q in ipairs(vals) do
		local cx = l + 30 + cw * (i - 0.5)
		K.box(cx, y, cw - 10, 100, "card")
		K.icon(cx - cw / 2 + 44, y, 56, q[1], q[2], { l = "m" })
		local s = num(q[3])
		K.text(cx - cw / 2 + 80, y + 16, s, 36, C.white, { pivot = "w", w = cw - 170 })
		if q[4] then K.text(cx - cw / 2 + 88 + min(cw - 170, K.text_w(s, 36)), y + 16, "+" .. q[4], 26, C.green, { pivot = "w" }) end
		K.text(cx - cw / 2 + 80, y - 24, q[5], 24, C.dim, { pivot = "w", w = cw - 100 })
	end
	-- what it can do
	y = y - 74
	local text = t("a_" .. key, H.ability_value(h.id, lv or 1))
	local th = min(110, K.text_h(text, 33, W - 80))
	K.text(l + 36, y - 8, t("ability"), 28, C.gold, { pivot = "w", w = W - 80 })
	K.text(l + 36, y - 32, text, 33, C.white, { pivot = "nw", w = W - 76, wrap = true, h = 112 })
	y = y - 48 - th
	K.icon(l + 62, y - 22, 48, "s_" .. h.role, nil, { l = "m" })
	K.text(l + 98, y - 22, t("help_" .. h.role), 28, C.dim, { pivot = "w", w = W - 140, wrap = true, h = 66, lead = 0.95 })
	y = y - 66
	for i, q in ipairs(H.PERKS) do
		local got = lv and lv >= q.level
		local cy = y - 40 - (i - 1) * 72
		K.box(x, cy, W - 60, 64, got and "card_on" or "hole")
		K.icon(l + 66, cy, 40, got and "s_check" or "s_lock", got and C.green or C.dim, { l = "m" })
		K.text(l + 100, cy, t("lv", q.level), 28, got and C.gold or C.dim, { pivot = "w", w = 110 })
		K.text(l + 216, cy, t(q.key), 30, got and C.white or C.dim, { pivot = "w", w = W - 290 })
	end
	-- cards, price, buttons
	local by = bt + 76
	local need, gold = heroes.need(key)
	local can, why, _, _, wild = heroes.can(key)
	if need then
		local have = heroes.cards(key)
		local my = by + 112
		X.meter(x - 60, my, W - 200, 46, have / need, have >= need and C.green or C.blue, have .. " / " .. need)
		K.icon(l + 60, my, 72, "i_cards", nil, { l = "m" })
		if P.data.wild[h.rarity] > 0 then K.text(r - 34, my, "+" .. P.data.wild[h.rarity], 34, C.rar[h.rarity], { pivot = "e", w = 110 }) end
	end
	local in_deck = heroes.in_deck(key)
	if lv then
		local bw = (W - 76) / 2
		if in_deck then K.text(l + 30 + bw / 2, by, t("in_squad"), 34, C.green, { w = bw })
		else K.button({ id = "to_deck", x = l + 30 + bw / 2, y = by, w = bw, h = 118, kind = "blue", text = t("to_squad"), size = 38, on = function() app.send("pick", key) end }) end
		if need then
			K.button({ id = "upgrade", x = r - 30 - bw / 2, y = by, w = bw, h = 118, kind = can and "green" or "off", text = t("upgrade"), sub = num(gold), subicon = "i_gold", size = 38, subcolor = P.data.gold < gold and K.hex("ff9a9a") or C.gold, on = function() app.send("upgrade", key) end })
		else K.text(r - 30 - bw / 2, by, t("max_level"), 38, C.gold, { w = bw }) end
	elseif can then K.button({ id = "upgrade", x = x, y = by, w = W - 60, h = 118, kind = "green", text = t("unlock_wild", wild), size = 38, on = function() app.send("upgrade", key) end })
	else
		local where
		for _, q in ipairs(E.ROAD) do if q[2] == "hero" and q[3] == key then where = t("get_road", num(q[1])) end end
		K.text(x, by, where or t("get_chest", t("ar_" .. A.list[h.arena].id)), 32, C.dim, { w = W - 80, wrap = true, h = 110 })
	end
end

-- ================================================================ A CHEST AND PRIZES
-- app.loot = { chest = 2 or nil, items = { ... } }: the chest stands in the studio (src/view/studio.lua), a touch brings the next thing.
local L
function M.loot_free() return V.wide and { 0.2, 0.8, 0.02, 0.62 } or { 0.05, 0.95, 0.06, 0.52 } end

local function grid(items, y, h)
	local n = #items
	local per = V.wide and min(6, n) or min(3, n)
	local rows = ceil(n / per)
	local s = min(250, (V.w - 80) / per - 16, h / rows / 1.35)
	for i, q in ipairs(items) do
		local r = floor((i - 1) / per)
		local cnt = min(per, n - r * per)
		local x = V.w / 2 + ((i - 1) % per - (cnt - 1) / 2) * (s + 16)
		local yy = y + ((rows - 1) / 2 - r) * (s * 1.34)
		local hero = q[1] == "cards" or q[1] == "hero"
		local nodes = {}
		if hero then
			nodes = X.hero(x, yy + 10, s * 0.84, q[2], { count = q[1] == "cards" and not q.gold and q[3] or nil, role = false })
			K.text(x, yy - s * 0.60, q.new and t("new_hero") or q.gold and ("+" .. num(q.gold)) or t("h_" .. q[2]), 28, q.new and C.gold or q.gold and C.gold or C.white, { w = s })
		else
			K.box(x, yy, s * 0.92, s * 1.02, "card")
			local img, text, c = X.prize(q)
			nodes[1] = K.icon(x, yy + s * 0.12, s * 0.62, img, nil, { l = "m" })
			nodes[2] = K.text(x, yy - s * 0.34, text, s * 0.17, c, { w = s * 0.86 })
		end
		if not app.quiet then for _, z in ipairs(nodes) do K.pop(z, 0.2, 0.25, 0.05 * i) end end
	end
end

local function summary()
	K.close("popup")
	local g = shade(app.loot.chest and 0.55 or 0.80)
	local items = app.loot.items
	K.text(V.w / 2, V.h - (V.wide and 90 or 220), app.loot.title or t("prizes"), 64, C.gold, { w = V.w - 100 })
	grid(items, V.h / 2 + 30, V.h * 0.58)
	K.button({ id = "ok", x = V.w / 2, y = V.wide and 90 or 210, w = 460, h = 130, kind = "main", text = t("take"), size = 50, on = function() app.send("loot_next") end })
	app.quiet = true
end

local function step()
	L.i = L.i + 1
	local q = app.loot.items[L.i]
	if not q then
		L.done = true
		app.send("studio", "calm")
		summary()
		K.report()
		return
	end
	app.send("studio", "give", q)
	K.close("popup")
	local g = K.open("popup")
	g.modal = true
	K.button({ id = "tap", x = V.w / 2, y = V.h / 2, w = V.w, h = V.h, kind = "none", quiet = true, on = step })
	local y = V.h * (V.wide and 0.66 or 0.64)
	local x = V.w / 2
	local from = V.h * 0.30
	local left = #app.loot.items - L.i
	if left > 0 then
		K.box(V.w - 80, 90, 104, 104, "round", C.ink)
		K.text(V.w - 80, 92, left, 50, C.white)
	end
	local nodes, size = {}, V.wide and 250 or 400
	if q[1] == "cards" or q[1] == "hero" then
		local h = H.by_key[q[2]]
		local c = C.rar[h.rarity]
		local ray = X.glow(x, y, size * 3, c, { a = 0.75 })
		K.pop(ray, 0.1, 0.4, 0.15)
		nodes = X.hero(x, y, size, q[2], { role = false })
		-- the card turns over on the way
		local rar = K.text(x, y + size * 0.625 + 92, X.rarity(h.rarity), 34, c)
		local name = K.text(x, y + size * 0.625 + 44, t("h_" .. q[2]), 54, C.white, { w = V.w - 80 })
		local by = y - size * 0.625 - 46
		if q[1] == "hero" or q.new then
			local a = K.text(x, by, t("new_hero"), 58, C.gold, { w = V.w - 80 })
			K.pop(a, 0.2, 0.35, 0.35)
			K.text(x, by - 84, t("a_" .. q[2], H.ability_value(h.id, 1)), 34, C.white, { w = min(V.w - 90, 900), wrap = true, h = 90 })
		else
			K.text(x, by, q.gold and ("+" .. num(q.gold)) or ("x" .. q[3]), 58, q.gold and C.gold or C.white)
			local need = heroes.need(q[2])
			if need and not q.gold then
				local have = heroes.cards(q[2])
				local bw = size * 1.2
				K.box(x, by - 60, bw, 44, "bar_bg", nil, { l = "m" })
				local bar = K.box(x - bw / 2 + 3, by - 60, 8, 38, "bar", have >= need and C.green or C.blue, { pivot = "w", l = "m" })
				local k0, k1 = min(1, (q.was or 0) / need), min(1, have / need)
				gui.set_size(bar, v3(max(8, (bw - 6) * k0), 38, 0))
				gui.animate(bar, "size.x", max(8, (bw - 6) * k1), gui.EASING_INOUTQUAD, 0.45, 0.35)
				K.text(x, by - 59, have .. " / " .. need, 28)
				if have >= need then K.pop(K.icon(x + bw / 2 + 30, by - 58, 58, "s_up", C.green, { l = "m" }), 0.2, 0.3, 0.8) end
			end
			if q.gold then K.text(x, by - 58, t("card_gold"), 28, C.dim, { w = V.w - 100 }) end
		end
		for _, z in ipairs(nodes) do
			local p, s = gui.get_position(z), gui.get_scale(z)
			local off = p.x - x
			gui.set_position(z, v3(x, from + (p.y - y) * 0.3, 0))
			gui.set_scale(z, v3(0.05, s.y * 0.3, 1))
			gui.animate(z, "position", p, gui.EASING_OUTBACK, 0.42)
			gui.animate(z, "scale.y", s.y, gui.EASING_OUTBACK, 0.42)
			gui.animate(z, "scale.x", s.x, gui.EASING_OUTBACK, 0.30, 0.14)
		end
		K.fade_in(name, 0.2, 0.25) K.fade_in(rar, 0.2, 0.3)
		-- light runs over the card
		local sh = K.box(x - size * 0.2, y, size * 0.35, size * 1.1, "shine", C.white, { l = "m", a = 0, add = true })
		gui.animate(sh, "color.w", 0.8, gui.EASING_OUTQUAD, 0.12, 0.45, function() gui.animate(sh, "color.w", 0, gui.EASING_INQUAD, 0.25) end)
		gui.animate(sh, "position.x", x + size * 0.28, gui.EASING_INOUTQUAD, 0.40, 0.45)
	else
		local img, text, c = X.prize(q)
		local ray = X.glow(x, y, size * 2.4, c, { a = 0.6 })
		local ic = K.icon(x, y, size * 0.95, q[1] == "gold" and "i_gold2" or img, nil, { l = "m" })
		local tn = K.text(x, y - size * 0.62, "+" .. text, 84, c)
		for _, z in ipairs({ ic, tn }) do
			local p = gui.get_position(z)
			gui.set_position(z, v3(x, from, 0))
			gui.animate(z, "position", p, gui.EASING_OUTBACK, 0.40)
			K.pop(z, 0.1, 0.40)
		end
	end
	K.report()
end

function M.loot()
	if app.loot.chest then
		if app.quiet and L and L.done then summary() return end
		L = { i = 0 }
		local g = K.open("popup")
		g.modal = true
		K.text(V.w / 2, V.h - (V.wide and 110 or 260), t("chest_" .. E.CHESTS[app.loot.chest].id), 66, C.gold, { w = V.w - 100 })
		local n = K.text(V.w / 2, V.wide and 80 or 190, t("tap_open"), 42, C.white, { w = V.w - 100 })
		gui.animate(n, "color.w", 0.45, gui.EASING_INOUTSINE, 0.7, 0, nil, gui.PLAYBACK_LOOP_PINGPONG)
		K.button({ id = "tap", x = V.w / 2, y = V.h / 2, w = V.w, h = V.h, kind = "none", quiet = true, on = function() app.send("studio", "open") step() end })
	else summary() end
end

-- ===================================================================== SMALL WINDOWS
function M.login()
	local x, y, w, h = window(V.wide and 1240 or 960, V.wide and 640 or 1000, t("login"))
	local day = pr.login_day()
	local ready = pr.login_ready()
	local per = V.wide and 7 or 4
	local s = (w - 60) / per - 12
	for i = 1, 7 do
		local r = floor((i - 1) / per)
		local cnt = V.wide and 7 or (r == 0 and 4 or 3)
		local cx = x + ((i - 1) % per - (cnt - 1) / 2) * (s + 12)
		local cy = y + (V.wide and 60 or 224) - r * (s + 72)
		local got = i < day
		local now = i == day and ready
		local n = K.box(cx, cy, s, s + 56, now and "card_on" or "card")
		K.text(cx, cy + s / 2 + 2, t("day_n", i), 26, now and C.white or C.dim, { w = s - 16 })
		X.tile(cx, cy - 12, s * 0.86, pr.login_prize(i))
		if got then K.box(cx, cy, s, s + 56, "soft", C.shade, { l = "m" }) K.icon(cx, cy, 90, "s_check", C.green, { l = "t" }) end
	end
	K.text(x, y - h / 2 + 196, t("login_text"), 28, C.dim, { w = w - 80, wrap = true, h = 70 })
	if ready then K.button({ id = "ok", x = x, y = y - h / 2 + 92, w = 460, h = 124, kind = "green", text = t("take"), size = 48, on = function() app.send("login") end })
	else K.text(x, y - h / 2 + 92, t("login_done"), 34, C.white, { w = w - 80 }) end
end

--- What may be in a chest, with the chances.
function M.about()
	local n = app.arg
	local q = rewards.about(n, P.arena())
	local x, y, w, h = window(780, 800, t("chest_" .. E.CHESTS[n].id))
	K.icon(x - w / 2 + 170, y + 200, 240, "i_chest" .. n, nil, { l = "m" })
	local tx = x - w / 2 + 310
	local yy = y + 280
	local function row(icon, s) K.icon(tx + 30, yy, 62, icon, nil, { l = "m" }) K.text(tx + 74, yy, s, 34, C.white, { pivot = "w", w = w - 410 }) yy = yy - 74 end
	row("i_gold", num(q.gold[1]) .. " – " .. num(q.gold[2]))
	if q.gems then row("i_gem", q.gems[1] .. " – " .. q.gems[2]) end
	row("i_cards", t("stacks", q.stacks))
	yy = y + 20
	K.text(x, yy, t("odds"), 32, C.gold, { w = w - 80 })
	yy = yy - 58
	for r = 1, 4 do
		K.box(x, yy, w - 80, 58, "hole")
		K.text(x - w / 2 + 70, yy, X.rarity(r), 32, C.rar[r], { pivot = "w", w = w - 300 })
		K.text(x + w / 2 - 70, yy, q.odds[r] > 0 and (("%.1f"):format(q.odds[r]):gsub("%.0$", "") .. "%") or t("odds_later"), 32, C.white, { pivot = "e", w = 260 })
		yy = yy - 66
	end
	if q.sure then K.text(x, yy - 6, t("odds_sure", X.rarity(q.sure)), 28, C.white, { w = w - 80, wrap = true, h = 70 }) end
end

--- A chest of the battle that is not ready: start, speed up.
function M.slot()
	local chests = require("src.meta.chests")
	local i = app.arg
	local c = P.data.chests[i]
	if not c then return end
	local st, left = chests.state(i)
	local x, y, w, h = window(760, 660, t("chest_" .. E.CHESTS[c.n].id))
	K.icon(x, y + 130, 270, "i_chest" .. c.n, nil, { l = "m" })
	K.button({ id = "info", x = x + 210, y = y + 60, w = 84, h = 80, kind = "violet", icon = "s_info", on = function() app.send("popup", "about", c.n) end })
	K.text(x, y - 36, st == "opening" and t("opens_in", X.time(left)) or t("opens_for", X.dur(left)), 38, C.gold, { w = w - 80 })
	local busy = chests.busy()
	local by = y - 130
	local bw = (w - 76) / 2
	if st == "closed" and not busy then K.button({ id = "start", x = x, y = by, w = w - 60, h = 112, kind = "main", text = t("start_open"), size = 42, on = function() app.send("chest_start", i) end })
	elseif st == "closed" then K.text(x, by, t("chest_busy"), 30, C.dim, { w = w - 80, wrap = true, h = 80 })
	elseif app.ads and chests.ads_left() > 0 then X.price({ id = "ad_skip", x = x, y = by, w = w - 60, h = 112, size = 38, text = t("ad_skip", 30), price = { "ad" }, on = function() app.send("chest_ad", i) end }) end
	X.price({ id = "gem_skip", x = x, y = y - 254, w = w - 60, h = 112, size = 42, price = { "gems", chests.skip_price(i) }, on = function() app.send("chest_skip", i) end })
end

function M.arena()
	local a = A.list[app.arg]
	local x, y, w, h = window(900, 800, t("new_arena"), { close = false })
	local iw = w - 90
	K.box(x, y + 90, iw, iw * 0.58, "a_" .. a.id, nil, { l = "p" })
	K.text(x, y - 200, t("ar_" .. a.id), 54, C.gold, { w = w - 80 })
	K.text(x, y - 254, t("ard_" .. a.id), 30, C.white, { w = w - 90, wrap = true, h = 66 })
	K.button({ id = "ok", x = x, y = y - h / 2 + 56, w = 420, h = 116, kind = "main", text = t("next"), size = 44, on = close })
end

function M.league_result()
	local r = app.arg
	local x, y, w, h = window(820, 780, t("league_week"), { close = false })
	local up = r.to > r.from
	X.glow(x, y + 130, 520, up and C.gold or C.violet, { l = "m" })
	K.icon(x, y + 130, 300, "i_" .. E.LEAGUES[r.to].id, nil, { l = "m" })
	K.text(x, y - 56, t("league_" .. r.to), 50, C.gold, { w = w - 80 })
	K.text(x, y - 104, up and t("league_went_up") or r.to < r.from and t("league_went_down") or t("league_stayed"), 32, C.white, { w = w - 80 })
	for i, q in ipairs(r.prize) do X.tile(x + (i - (#r.prize + 1) / 2) * 170, y - 196, 140, q) end
	K.button({ id = "ok", x = x, y = y - h / 2 + 62, w = 420, h = 116, kind = "green", text = t("take"), size = 44, on = function() app.send("league_prize") end })
end

--- A pack for money.
function M.offer()
	local id = app.arg
	local q = E.iap_by[id]
	local x, y, w, h = window(880, 820, t("p_" .. id))
	local hero = q.items[1][1] == "hero" and q.items[1][2]
	if hero then
		X.glow(x, y + 170, 560, C.gold, { a = 0.6 })
		X.hero(x, y + 170, 250, hero, { role = false })
	else K.icon(x, y + 180, 280, ({ noads = "s_noads", pass = "i_ticket" })[id] or "i_gem2", nil, { l = "m" }) end
	local lines = {}
	for _, it in ipairs(q.items) do
		if it[1] == "noads" then lines[#lines + 1] = t("p_noads_text") elseif it[1] == "pass" then lines[#lines + 1] = t("p_pass_text")
		elseif it[1] == "hero" then lines[#lines + 1] = t("p_hero", t("h_" .. it[2])) else lines[#lines + 1] = X.prize_name(it) end
	end
	if q.once and id ~= "noads" then lines[#lines + 1] = t("p_once") end
	K.text(x, y - 130, table.concat(lines, "\n"), 36, C.white, { w = w - 90, wrap = true, h = 220 })
	X.price({ id = "iap", x = x, y = y - h / 2 + 90, w = 520, h = 130, size = 50, price = { "yan", app.price and app.price(id) or "" }, on = function() app.send("iap", id) end })
end

--- A question with two answers: app.arg = { text, yes, cmd, arg }
function M.ask()
	local q = app.arg
	local x, y, w, h = window(760, 460, q.head)
	K.text(x, y + 50, q.text, 36, C.white, { w = w - 90, wrap = true, h = 180 })
	K.button({ id = "no", x = x - 170, y = y - 130, w = 310, h = 116, kind = "violet", text = t("no"), size = 40, on = close })
	K.button({ id = "yes", x = x + 170, y = y - 130, w = 310, h = 116, kind = "main", text = q.yes, size = 40, on = function() app.send(q.cmd, q.arg) end })
end

--- Waiting for a friend: app.net_state = { text, code }
function M.net()
	local s = app.net_state or {}
	local x, y, w, h = window(780, 560, t("train_net"), { on_close = function() app.send("net_stop") end })
	local n = K.icon(x, y + 110, 170, "i_globe", nil, { l = "m" })
	gui.animate(n, "euler.z", 360, gui.EASING_LINEAR, 6, 0, nil, gui.PLAYBACK_LOOP_FORWARD)
	K.text(x, y - 30, s.text or t("net_wait"), 36, C.white, { w = w - 80, wrap = true, h = 110 })
	if s.invite then K.button({ id = "invite", x = x, y = y - 180, w = 460, h = 116, kind = "blue", text = t("invite"), size = 40, on = function() app.send("net_invite") end }) end
end

-- ============================================================================ NOTES
function M.toast(o, again)
	local g = K.open("toast")
	g.passive = true
	local w = min(V.w - 80, K.text_w(o.text, 36) + (o.icon and 150 or 80))
	local x, y = V.w / 2, V.h - (V.wide and 170 or 290)
	K.box(x, y, w, 92, "plate", C.white)
	K.box(x, y, w, 92, "plate", C.white)
	if o.icon then K.icon(x - w / 2 + 54, y, 66, o.icon, nil, { l = "m" }) end
	K.text(x + (o.icon and 30 or 0), y + 1, o.text, 36, o.color or C.white, { w = w - (o.icon and 130 or 60) })
	if not again then
		local p = gui.get_position(g.node)
		gui.set_position(g.node, p + v3(0, 90, 0))
		gui.animate(g.node, "position", p, gui.EASING_OUTBACK, 0.25)
	end
end

-- =========================================================================== LESSONS
--- The hand that shows what to do in the first battles: from (x, y) towards (dx, dy).
function M.lesson(o)
	local g = K.open("lesson")
	g.passive = true
	local w = min(V.w - 60, 900)
	local y = V.wide and V.h - 110 or V.h - 420
	if o.text then
		local th = K.text_h(o.text, 40, w - 80)
		local n = K.box(V.w / 2, y, w, th + 62, "bubble")
		K.text(V.w / 2, y + 2, o.text, 40, K.hex("3a2290"), { w = w - 80, wrap = true, flat = true })
	end
	if o.x then
		local n = K.box(o.x, o.y, 128, 150, "hand", nil, { l = "t", pivot = "nw" })
		local a, b = v3(o.x - 40, o.y + 6, 0), v3(o.x - 40 + (o.dx or 0), o.y + 6 + (o.dy or 0), 0)
		if o.dx then
			local function go()
				gui.set_position(n, a) gui.set_alpha(n, 1)
				gui.animate(n, "position", b, gui.EASING_INOUTQUAD, 0.9, 0.3, function()
					gui.animate(n, "color.w", 0, gui.EASING_LINEAR, 0.25, 0.25, go)
				end)
			end
			go()
		else
			gui.set_position(n, a)
			gui.animate(n, "scale", v3(0.86, 0.86, 1), gui.EASING_INOUTSINE, 0.4, 0, nil, gui.PLAYBACK_LOOP_PINGPONG)
		end
	end
end
return M
