-- Battles: whom the player meets, how strong they are, what is won. Battle settings for src/game/fight.lua.
local H = require("src.data.heroes_db")
local E = require("src.data.economy_db")
local A = require("src.data.arenas_db")
local R = require("src.sim.rng")
local P = require("src.meta.profile")
local heroes = require("src.meta.heroes")
local chests = require("src.meta.chests")
local progress = require("src.meta.progress")
local rewards = require("src.meta.rewards")
local M = {}

M.NAMES = 40 -- names of opponents: texts name_1..name_40

local function mine()
	local t = {}
	for i, k in ipairs(P.data.deck) do t[i] = { id = H.by_key[k].id, level = P.data.lv[k] } end
	return t
end
local function power(t) local n = 0 for _, h in ipairs(t) do n = n + H.power(h.id, h.level) * (h.k or 1) end return n end

--- A squad of about this power from the heroes of the arenas up to `arena`.
local function squad(rng, n, want, arena, roles)
	local l, w = {}, {}
	for _, h in ipairs(H.list) do if h.arena <= arena then l[#l + 1] = h w[#w + 1] = ({ 1, 1, 0.8, 0.5 })[h.rarity] end end
	local t, used, kinds = {}, {}, {}
	while #t < n do
		local h = l[rng:weighted(w)]
		if not used[h.id] and (not roles or (kinds[h.role] or 0) < 2) then used[h.id] = true kinds[h.role] = (kinds[h.role] or 0) + 1 t[#t + 1] = { id = h.id, level = 1 } end
	end
	-- levels grow in turn while the squad is weaker than needed
	local i = rng:int(0, n - 1)
	for _ = 1, n * (H.MAX_LEVEL - 1) do
		if power(t) >= want then break end
		i = i % n + 1
		if t[i].level < H.MAX_LEVEL then t[i].level = t[i].level + 1 end
	end
	-- the rest of the difference: a little more or less health
	local k = math.max(0.72, math.min(1.3, want / power(t)))
	return t, k
end

--- 0.12 .. 0.95: how well the opponent aims. After two defeats in a row it gets easier, after victories harder.
function M.skill()
	local d = P.data
	local s = 0.10 + 0.72 * math.min(1, d.trophies / 2300) ^ 0.85
	s = s + math.min(4, d.streak) * 0.03 - math.min(3, d.bad) * 0.10
	if d.battles < 5 then s = math.min(s, 0.10 + 0.02 * d.battles) end
	return math.max(0.04, math.min(0.95, s))
end

--- Arena of the next battle: one of the open ones, the new ones more often, never the same twice.
function M.next_arena(rng)
	local open = A.open_count(P.data.best)
	local l, w = {}, {}
	for i = 1, open do
		local a = A.list[i]
		if a.id ~= P.data.last_arena or open == 1 then l[#l + 1] = a.id w[#w + 1] = i == open and 3 or i >= open - 3 and 1.5 or 0.6 end
	end
	return l[rng:weighted(w)]
end

function M.battle(seed)
	local d = P.data
	local rng = R.new(seed)
	local arena = M.next_arena(rng)
	local me = mine()
	local k = 0.90 + 0.10 * math.min(1, d.trophies / 1500) + math.min(4, d.streak) * 0.02 - math.min(3, d.bad) * 0.05
	if d.battles < 5 then k = 0.78 + 0.02 * d.battles end
	local foe, hp = squad(rng, 4, power(me) * (k + rng:range(-0.04, 0.04)), math.max(1, P.arena()), true)
	return { mode = "ladder", arena = arena, seed = seed, teams = { me, foe }, first = 1, skill = M.skill(), name = rng:int(1, M.NAMES), bonus = { {}, { hp = hp, atk = math.min(1.1, math.max(0.85, hp)) } }, cups = math.max(0, d.trophies + rng:int(-25, 25)) }
end

--- A floor of the tower: always the same squad. Every fifth one: a giant with helpers.
function M.floor(f)
	local rng = R.new(f * 7717 + 13)
	local arena = A.list[math.min(#A.list, 1 + math.floor((f - 1) / 5))]
	if f > 1 and f % 5 ~= 0 then arena = A.list[rng:int(1, math.min(#A.list, 2 + math.floor(f / 5)))] end
	local want = 335 * 1.0228 ^ (f - 1)
	local t, hp
	local boss = f % 5 == 0
	local reach = math.min(12, 2 + math.floor(f / 4))
	if boss then
		local l = {}
		for _, h in ipairs(H.list) do if h.rarity >= math.min(4, 2 + math.floor(f / 15)) and h.arena <= math.max(4, reach) then l[#l + 1] = h end end
		if #l == 0 then for _, h in ipairs(H.list) do if h.rarity >= 2 and h.arena <= 4 then l[#l + 1] = h end end end
		local h = l[rng:int(1, #l)]
		local helpers, k = squad(rng, 2, want * 0.42, reach, true)
		for _, q in ipairs(helpers) do if q.id == h.id then q.id = 2 end end
		local lv = 1
		while lv < H.MAX_LEVEL and H.power(h.id, lv) * 2.2 < want * 0.58 do lv = lv + 1 end
		local kk = math.max(1.6, want * 0.62 / H.power(h.id, lv))
		t, hp = { { id = h.id, level = lv, k = kk, katk = 1.15, size = 1.42, boss = true }, helpers[1], helpers[2] }, k
	else t, hp = squad(rng, 4, want, reach, true) end
	return { mode = "tower", floor = f, boss = boss, arena = arena.id, seed = f * 31 + 7, teams = { mine(), t }, first = 1, skill = math.min(0.92, 0.10 + 0.016 * f), bonus = { {}, { hp = hp, atk = math.min(1.1, math.max(0.85, hp)) } } }
end

function M.training(arena, seed)
	local rng = R.new(seed)
	local me = mine()
	local foe, hp = squad(rng, 4, power(me) * 0.9, 12, true)
	return { mode = "training", arena = arena, seed = seed, teams = { me, foe }, first = 1, skill = 0.35, far = 1.6, bonus = { {}, { hp = hp } } }
end

--- Two people at one screen: equal random heroes, or the squad against a copy of itself.
function M.duel(arena, seed)
	local rng = R.new(seed)
	local ids = {}
	for i, h in ipairs(H.list) do ids[i] = h.id end
	rng:shuffle(ids)
	local t = { {}, {} }
	for i = 1, 4 do t[1][i] = { id = ids[i], level = 6 } t[2][i] = { id = ids[i + 4], level = 6 } end
	return { mode = "duel", arena = arena, seed = seed, teams = t, first = rng:int(1, 2), two = true }
end

-- =================================================================== the end
--- s: { smash, combo, kos, assist, trap, damage, coins, alive, lost } from the battle. Returns what to show.
function M.finish(cfg, won, s)
	local d = P.data
	local out = { won = won, mode = cfg.mode, gold = 0, stats = s }
	if cfg.mode == "duel" or cfg.mode == "training" or cfg.mode == "net" then return out end
	d.battles = d.battles + 1
	progress.did("battle")
	progress.did("ko", s.kos)
	progress.did("smash", s.smash)
	progress.did("assist", s.assist or 0)
	progress.did("trap", s.trap or 0)
	progress.did("damage", s.damage or 0)
	if s.combo >= 4 then progress.did("combo", 1) end
	P.top("best_combo", s.combo)
	local arena = A.by_id[cfg.arena].n
	if won then
		d.wins = d.wins + 1
		progress.did("win")
		if (s.lost or 0) == 0 then P.count("clean") end
		if s.alive == 1 then P.count("comeback") end
	end
	out.gold = E.battle_gold(arena, won) + math.floor((s.coins or 0) * (2 + 0.5 * arena))
	if cfg.mode == "ladder" then
		d.last_arena = cfg.arena
		local gate = A.list[A.open_count(d.trophies)].trophies
		local was, open = d.trophies, P.arena()
		if won then
			d.streak, d.bad = d.streak + 1, 0
			d.trophies = d.trophies + E.WIN + math.min(3, d.streak - 1)
			out.chest, out.slot = chests.win()
			out.full = not out.chest
		else
			d.streak, d.bad = 0, d.bad + 1
			d.trophies = math.max(gate, d.trophies + E.lose(P.arena()))
		end
		d.best = math.max(d.best, d.trophies)
		out.cups, out.was = d.trophies - was, was
		if P.arena() > open then out.arena = P.arena() end
		out.league = progress.league_add(won, s.kos)
		out.streak = d.streak
	elseif cfg.mode == "tower" and won then
		progress.did("tower")
		if cfg.floor == d.tower + 1 then
			d.tower = cfg.floor
			out.prize = E.floor_prize(cfg.floor)
		end
	end
	out.xp = won and E.PASS_WIN or E.PASS_LOSE
	progress.pass_add(out.xp)
	d.gold = d.gold + out.gold
	return out
end
--- The gold of the battle once more: for a video.
function M.double(out)
	if out.doubled then return 0 end
	out.doubled = true
	P.data.gold = P.data.gold + out.gold * 2
	return out.gold * 2
end
return M
