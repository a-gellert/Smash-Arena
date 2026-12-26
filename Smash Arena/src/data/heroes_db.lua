-- Heroes. id 1-10 are the ids of the first version of the game: old saves keep their cards.
-- rarity: 1 common, 2 rare, 3 epic, 4 legendary
-- role: T tank, F fighter, S shooter, H healer, C controller, R trickster. The role decides how the hero helps when an ally touches it.
-- r: radius, m: mass, hp / atk: level 1, spd: launch speed
-- a, b: numbers of the ability; of: what `a` is a share of ("hp", "atk"), "pct" a percent, "n" a plain number
-- arena: from which arena on the cards of the hero come out of chests; color: its trail and light
local M = {}

M.list = {
	{ id = 1, key = "paladin", rarity = 1, role = "T", r = 1.00, m = 1.6, hp = 1380, atk = 185, spd = 0.98, a = 0.13, of = "hp", arena = 1, color = "ffd45a" },
	{ id = 2, key = "berserker", rarity = 1, role = "F", r = 0.98, m = 1.1, hp = 1140, atk = 224, spd = 1.06, a = 1.0, of = "pct", arena = 1, color = "ff5a3c" },
	{ id = 3, key = "tank", rarity = 1, role = "T", r = 1.12, m = 2.4, hp = 1560, atk = 165, spd = 0.94, a = 1.0, of = "atk", arena = 1, color = "6fa8ff" },
	{ id = 4, key = "reaper", rarity = 2, role = "F", r = 0.94, m = 0.9, hp = 1080, atk = 235, spd = 1.10, a = 0.28, b = 0.18, of = "hp", arena = 3, color = "9affd8" },
	{ id = 5, key = "ice_mage", rarity = 2, role = "C", r = 0.94, m = 0.9, hp = 1080, atk = 205, spd = 1.00, a = 0.45, of = "pct", arena = 5, color = "7fe4ff" },
	{ id = 6, key = "bomber", rarity = 2, role = "R", r = 0.96, m = 1.0, hp = 1060, atk = 220, spd = 1.02, a = 1.7, of = "atk", arena = 2, color = "ff9a2e" },
	{ id = 7, key = "monk", rarity = 1, role = "H", r = 0.98, m = 1.1, hp = 1180, atk = 180, spd = 1.04, a = 0.95, of = "atk", arena = 1, color = "ffb84a" },
	{ id = 8, key = "vampire", rarity = 3, role = "F", r = 0.96, m = 1.0, hp = 1180, atk = 230, spd = 1.06, a = 0.40, of = "pct", arena = 4, color = "e03a6a" },
	{ id = 9, key = "golem", rarity = 3, role = "T", r = 1.22, m = 4.5, hp = 1680, atk = 190, spd = 0.92, a = 0.25, of = "pct", arena = 3, color = "b8a890" },
	{ id = 10, key = "wraith", rarity = 3, role = "R", r = 0.92, m = 0.7, hp = 980, atk = 225, spd = 1.12, a = 0.9, of = "atk", arena = 6, color = "b99aff" },

	{ id = 11, key = "archer", rarity = 1, role = "S", r = 0.92, m = 0.9, hp = 980, atk = 200, spd = 1.05, a = 0.85, of = "atk", arena = 1, color = "8fe04a" },
	{ id = 12, key = "thief", rarity = 1, role = "R", r = 0.90, m = 0.8, hp = 1020, atk = 222, spd = 1.14, a = 2, of = "n", arena = 1, color = "ffe04a" },
	{ id = 13, key = "boxer", rarity = 1, role = "F", r = 1.00, m = 1.2, hp = 1180, atk = 210, spd = 1.02, a = 0.65, of = "pct", arena = 2, color = "ff4a5e" },
	{ id = 14, key = "cactus", rarity = 1, role = "T", r = 1.04, m = 1.5, hp = 1340, atk = 170, spd = 0.96, a = 0.45, of = "atk", arena = 3, color = "5fd06a" },
	{ id = 15, key = "cook", rarity = 1, role = "H", r = 1.02, m = 1.2, hp = 1200, atk = 180, spd = 0.98, a = 1.5, of = "atk", arena = 2, color = "ffb8c8" },
	{ id = 16, key = "beekeeper", rarity = 1, role = "C", r = 0.96, m = 1.0, hp = 1120, atk = 185, spd = 1.00, a = 0.4, b = 2, of = "atk", arena = 2, color = "ffc61a" },

	{ id = 17, key = "ninja", rarity = 2, role = "F", r = 0.90, m = 0.8, hp = 1010, atk = 215, spd = 1.18, a = 0.22, of = "pct", arena = 4, color = "8a8cff" },
	{ id = 18, key = "engineer", rarity = 2, role = "S", r = 0.96, m = 1.0, hp = 1100, atk = 190, spd = 0.98, a = 0.44, b = 3, of = "atk", arena = 7, color = "ffa83a" },
	{ id = 19, key = "pirate", rarity = 2, role = "S", r = 1.00, m = 1.2, hp = 1150, atk = 200, spd = 1.02, a = 0.7, of = "atk", arena = 6, color = "ff6a4a" },
	{ id = 20, key = "viking", rarity = 2, role = "C", r = 1.06, m = 1.5, hp = 1300, atk = 225, spd = 1.00, a = 2, of = "n", arena = 5, color = "7fb8ff" },
	{ id = 21, key = "hunter", rarity = 2, role = "C", r = 0.96, m = 1.0, hp = 1100, atk = 205, spd = 1.04, a = 0.9, of = "atk", arena = 4, color = "b8864a" },
	{ id = 22, key = "slime", rarity = 2, role = "T", r = 1.04, m = 1.2, hp = 1220, atk = 180, spd = 1.00, a = 0.4, of = "hp", arena = 8, color = "6fe85a" },
	{ id = 23, key = "jester", rarity = 2, role = "R", r = 0.94, m = 0.9, hp = 1080, atk = 210, spd = 1.08, a = 0.5, of = "pct", arena = 8, color = "ff7ae0" },

	{ id = 24, key = "shaman", rarity = 3, role = "S", r = 0.98, m = 1.0, hp = 1130, atk = 215, spd = 1.02, a = 0.42, b = 2, of = "atk", arena = 10, color = "5ac8ff" },
	{ id = 25, key = "witch", rarity = 3, role = "C", r = 0.94, m = 0.9, hp = 1120, atk = 210, spd = 1.04, a = 0.5, of = "pct", arena = 7, color = "a86af0" },
	{ id = 26, key = "druid", rarity = 3, role = "H", r = 1.02, m = 1.3, hp = 1300, atk = 190, spd = 0.98, a = 0.85, b = 5.5, of = "atk", arena = 5, color = "7fd84a" },
	{ id = 27, key = "samurai", rarity = 3, role = "F", r = 0.96, m = 1.0, hp = 1130, atk = 225, spd = 1.10, a = 1.0, of = "pct", arena = 9, color = "ff3a4a" },
	{ id = 28, key = "robot", rarity = 3, role = "T", r = 1.06, m = 1.8, hp = 1340, atk = 195, spd = 0.98, a = 0.16, of = "hp", arena = 7, color = "63f5ff" },
	{ id = 29, key = "pyro", rarity = 3, role = "S", r = 0.94, m = 0.9, hp = 1080, atk = 215, spd = 1.06, a = 0.38, b = 2, of = "atk", arena = 9, color = "ff7a1a" },
	{ id = 30, key = "minotaur", rarity = 3, role = "F", r = 1.12, m = 2.0, hp = 1380, atk = 210, spd = 1.04, a = 0.7, of = "atk", arena = 10, color = "c8643a" },

	{ id = 31, key = "phoenix", rarity = 4, role = "F", r = 0.98, m = 1.0, hp = 1150, atk = 235, spd = 1.12, a = 0.4, of = "hp", arena = 9, color = "ff9a1f" },
	{ id = 32, key = "chrono", rarity = 4, role = "C", r = 0.96, m = 1.0, hp = 1180, atk = 220, spd = 1.06, a = 3, of = "n", arena = 11, color = "ffd86a" },
	{ id = 33, key = "necromancer", rarity = 4, role = "H", r = 0.96, m = 1.0, hp = 1190, atk = 215, spd = 1.00, a = 0.45, of = "hp", arena = 8, color = "7affb0" },
	{ id = 34, key = "magnet", rarity = 4, role = "C", r = 1.00, m = 1.3, hp = 1270, atk = 215, spd = 1.02, a = 0.55, b = 9, of = "atk", arena = 11, color = "c86aff" },
	{ id = 35, key = "king", rarity = 4, role = "H", r = 1.08, m = 1.8, hp = 1440, atk = 205, spd = 0.98, a = 0.22, of = "pct", arena = 6, color = "ffcf3a" },
	{ id = 36, key = "dragon", rarity = 4, role = "S", r = 1.10, m = 1.7, hp = 1370, atk = 225, spd = 1.02, a = 0.8, b = 6.5, of = "atk", arena = 12, color = "ff5a2a" },
}

M.by_id, M.by_key = {}, {}
for _, h in ipairs(M.list) do M.by_id[h.id] = h M.by_key[h.key] = h end

M.MAX_LEVEL = 10
M.GROWTH = 1.10

-- What a hero learns on the way up: src/sim/battle.lua reads the level itself.
M.PERKS = { { level = 3, key = "perk_assist" }, { level = 6, key = "perk_ability" }, { level = 9, key = "perk_shield" } }

function M.stats(id, level)
	local h = M.by_id[id]
	local k = M.GROWTH ^ ((level or 1) - 1)
	return { hp = math.floor(h.hp * k + 0.5), atk = math.floor(h.atk * k + 0.5), spd = h.spd, m = h.m, r = h.r }
end

--- The number of the ability as the player sees it.
function M.ability_value(id, level)
	local h = M.by_id[id]
	local s = M.stats(id, level)
	local a = h.a * (((level or 1) >= 6 and h.of ~= "n") and 1.25 or 1)
	if h.of == "hp" then return math.floor(s.hp * a + 0.5)
	elseif h.of == "atk" then return math.floor(s.atk * a + 0.5)
	elseif h.of == "pct" then return math.floor(a * 100 + 0.5) end
	return h.a
end

--- Strength of a hero as one number for the interface.
function M.power(id, level)
	local h = M.by_id[id]
	local s = M.stats(id, level)
	return math.floor((s.hp * 0.45 + s.atk * 2.2) * (1 + 0.06 * (h.rarity - 1)) * 0.1 + 0.5)
end

return M
