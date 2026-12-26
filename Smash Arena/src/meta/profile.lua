-- Everything the player has: saved on the device and in the cloud of the portal. No engine calls outside load and save.
local H = require("src.data.heroes_db")
local E = require("src.data.economy_db")
local A = require("src.data.arenas_db")
local L = require("src.data.looks_db")

local M = {}
local VERSION = 3
local FILE = "smash"
local storage -- the portal, set by M.sync

function M.defaults()
	local d = {
		version = VERSION, saves = 0, born = 0, seed = 1,
		gold = 100, gems = 30, trophies = 0, best = 0,
		lv = {}, cards = {},                 -- lv.paladin = 3; cards.ninja = 2 (also before the hero is open)
		wild = { 0, 0, 0, 0 },               -- cards for any hero of a rarity
		deck = {}, seen = {},                -- seen.ninja = true: the "new" mark is off
		chests = {}, cycle = 0, pity = 0, free_at = 0, skips = { day = 0, n = 0 },
		road = {}, after = 0,                -- road["45"] = true
		tower = 0,                           -- the last floor passed
		league = { week = 0, points = 0, rank = 1, steps = {}, top = 1 },
		pass = { month = 0, xp = 0, paid = false, free = {}, prem = {} },
		tasks = { day = 0, week = 0, daily = {}, weekly = {}, all = false },
		login = { day = 0, n = 0 },
		shop = { day = 0, got = {}, card = 0 },
		ach = {}, count = {},                -- ach.win_25 = true when the gems are taken; count.win = 12
		looks = { s_wood = true, t_own = true }, stand = "s_wood", trail = "t_own",
		battles = 0, wins = 0, streak = 0, bad = 0, last_arena = "",
		tutorial = 0, tips = {}, bought = {}, noads = false,
		settings = { sound = true, music = true, shake = true, fast = false, direct = false },
	}
	for i, k in ipairs(E.STARTERS) do d.lv[k] = 1 d.deck[i] = k d.seen[k] = true end
	return d
end

M.data = M.defaults()

local function merge(dst, src)
	for k, v in pairs(src) do
		if type(v) == "table" and type(dst[k]) == "table" then merge(dst[k], v)
		elseif dst[k] == nil or type(dst[k]) == type(v) then dst[k] = v end
	end
	return dst
end
local function int(v, a, b) v = tonumber(v) or a if v ~= v then v = a end return math.max(a, math.min(b, math.floor(v))) end

--- A save from a file or the cloud: missing things are taken from the defaults, broken and unknown ones are dropped.
function M.sane(raw)
	if type(raw) ~= "table" or raw.version ~= VERSION then return nil end
	local base = M.defaults()
	base.deck = type(raw.deck) == "table" and {} or base.deck
	local d = merge(base, raw)
	d.gold, d.gems = int(d.gold, 0, 99999999), int(d.gems, 0, 9999999)
	d.trophies = int(d.trophies, 0, 99999)
	d.best = math.max(int(d.best, 0, 99999), d.trophies)
	for k, v in pairs(d.lv) do d.lv[k] = H.by_key[k] and int(v, 1, H.MAX_LEVEL) or nil end
	for k, v in pairs(d.cards) do d.cards[k] = H.by_key[k] and int(v, 0, 99999) or nil end
	for i = 1, 4 do d.wild[i] = int(d.wild[i], 0, 99999) end
	local seen, deck = {}, {}
	for i = 1, 4 do local k = d.deck[i] if k and d.lv[k] and not seen[k] then seen[k] = true deck[#deck + 1] = k end end
	for _, h in ipairs(H.list) do if #deck < 4 and d.lv[h.key] and not seen[h.key] then seen[h.key] = true deck[#deck + 1] = h.key end end
	d.deck = deck
	local list = {}
	for i = 1, E.SLOTS do
		local c = d.chests[i]
		if type(c) == "table" and E.CHESTS[c.n] then list[#list + 1] = { n = c.n, arena = int(c.arena, 1, #A.list), till = tonumber(c.till) } end
	end
	d.chests = list
	d.tower = int(d.tower, 0, E.FLOORS)
	d.league.rank = int(d.league.rank, 1, #E.LEAGUES)
	d.league.points = int(d.league.points, 0, 99999)
	if not (L.by_id[d.stand] and d.looks[d.stand]) then d.stand = "s_wood" end
	if not (L.by_id[d.trail] and d.looks[d.trail]) then d.trail = "t_own" end
	return d
end

--- The save of the first version of the game (2024): its cards, levels and gold go on.
function M.from_old(o)
	if type(o) ~= "table" then return nil end
	if (tonumber(o.battles_played) or 0) == 0 and (tonumber(o.prestige) or 0) == 0 and not o.tutorial_completed then return nil end
	local d = M.defaults()
	d.gold = d.gold + int(o.gold, 0, 60000)
	d.gems = d.gems + int(o.almaz, 0, 3000)
	d.trophies = int(o.prestige, 0, 1100)
	d.best = d.trophies
	d.battles, d.wins = int(o.battles_played, 0, 99999), int(o.battles_won, 0, 99999)
	d.count.win, d.count.battle = d.wins, d.battles
	local function each(t, fn)
		for k, v in pairs(type(t) == "table" and t or {}) do local h = H.by_id[tonumber(k) or -1] if h then fn(h.key, v) end end
	end
	for _, id in pairs(type(o.available_heroes) == "table" and o.available_heroes or {}) do
		local h = H.by_id[tonumber(type(id) == "table" and id.id or id) or -1]
		if h then d.lv[h.key] = 1 end
	end
	each(o.hero_levels, function(k, v) if d.lv[k] then d.lv[k] = int(v, 1, H.MAX_LEVEL) end end)
	each(o.hero_cards, function(k, v) d.cards[k] = int(v, 0, 2000) end)
	local deck, seen = {}, {}
	for _, id in ipairs(type(o.active_deck) == "table" and o.active_deck or {}) do
		local h = H.by_id[tonumber(id) or -1]
		if h and d.lv[h.key] and not seen[h.key] and #deck < 4 then deck[#deck + 1] = h.key seen[h.key] = true end
	end
	for _, k in ipairs(E.STARTERS) do if #deck < 4 and not seen[k] then deck[#deck + 1] = k seen[k] = true end end
	d.deck = deck
	for k in pairs(d.lv) do d.seen[k] = true end
	d.tutorial = 0 -- the way to shoot is new
	d.settings.sound = (tonumber(o.sfx_volume) or 1) > 0.01
	d.settings.music = (tonumber(o.music_volume) or 1) > 0.01
	d.migrated = true
	return d
end

local function path() return sys.get_save_file("smash_arena", FILE) end

function M.load(now)
	local ok, raw = pcall(function() return sys.load(path()) end)
	local d = ok and M.sane(raw)
	if not d then
		local ok2, old = pcall(function() return sys.load(sys.get_save_file("my_cool_game", "player_profile")) end)
		d = ok2 and M.from_old(old) or M.defaults()
	end
	if d.born == 0 then d.born = now or os.time() d.seed = d.born % 1000003 end
	M.data = d
	return d
end

-- Which save goes on: more trophies ever, then more battles, then the fresher one. Purchases of both are kept.
local function ahead(a, b)
	if a.tower + a.best ~= b.tower + b.best then return a.tower + a.best > b.tower + b.best end
	if a.battles ~= b.battles then return a.battles > b.battles end
	return a.saves > b.saves
end

--- The cloud: the save where more is done wins. Nothing is written there until it has been read.
function M.sync(platform, done)
	storage = platform
	M.cloud_ok = false
	local function decode(text)
		local ok, raw = pcall(function() return type(text) == "string" and json.decode(text) or text end)
		return ok and raw
	end
	platform.load_cloud(FILE, function(text, status)
		local changed = false
		local function take(cloud)
			if cloud and ahead(cloud, M.data) then
				local mine = M.data
				M.data, changed = cloud, true
				if mine.noads then cloud.noads = true end
				for k in pairs(mine.bought) do cloud.bought[k] = true end
			end
		end
		local function fin()
			M.cloud_ok = status == "ok" or status == "empty"
			if done then done(changed) end
		end
		if status == "ok" then take(M.sane(decode(text))) fin()
		elseif status == "empty" and M.data.battles == 0 then
			-- perhaps the player was here with the first version of the game
			platform.load_cloud("player_profile", function(old, st)
				if st == "ok" then take(M.from_old(decode(old))) end
				if st == "error" then status = "error" end
				fin()
			end)
		else fin() end
	end)
end

--- quiet: only on the device (the cloud has a limit of writes).
function M.save(quiet)
	M.data.saves = M.data.saves + 1
	if not sys then return end
	pcall(function() sys.save(path(), M.data) end)
	if storage and M.cloud_ok and not quiet then storage.save_cloud(FILE, json.encode(M.data)) end
end

function M.reset()
	local d = M.data
	local n = M.defaults()
	n.settings, n.saves, n.noads, n.bought, n.born, n.seed = d.settings, d.saves, d.noads, d.bought, d.born, d.seed
	M.data = n
	M.save()
end

-- ============================================================== small things
--- The next number of the player's own dice: chests are the same after a reload, so there is no sense in reloading.
function M.dice()
	local d = M.data
	d.seed = (d.seed * 48271) % 2147483647
	if d.seed <= 0 then d.seed = 12345 end
	return d.seed / 2147483647
end
function M.count(key, n)
	local c = M.data.count
	c[key] = (c[key] or 0) + (n or 1)
end
function M.top(key, n)
	local c = M.data.count
	c[key] = math.max(c[key] or 0, n)
end
function M.arena() return A.open_count(M.data.best) end
function M.pay(kind, n)
	if M.data[kind] < n then return false end
	M.data[kind] = M.data[kind] - n
	return true
end
return M
