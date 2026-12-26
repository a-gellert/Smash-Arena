-- Numbers of the economy in one place: cards, chests, the trophy road, the league, the season, the shop.
-- tools/test_meta.lua plays a month with these numbers and checks that nobody gets stuck.
local M = {}

-- cards ---------------------------------------------------------------------------------------------------------------
M.UNLOCK = { 5, 8, 10, 12 }                                  -- cards to open a hero, by rarity
M.COPIES = { 2, 5, 12, 28, 55, 95, 150, 220, 300 }             -- cards from level n to n + 1
M.COPY_K = { 1, 0.6, 0.35, 0.15 }
M.GOLD = { 50, 150, 400, 900, 1800, 3500, 6500, 11000, 18000 }
M.GOLD_K = { 1, 1.4, 2, 3 }
function M.copies(rarity, level) local n = M.COPIES[level] return n and math.max(1, math.floor(n * M.COPY_K[rarity] + 0.5)) end
function M.price(rarity, level) local n = M.GOLD[level] return n and math.floor(n * M.GOLD_K[rarity] / 10 + 0.5) * 10 end
M.CARD_GOLD = { 15, 45, 160, 700 }                          -- a card of a hero with the last level turns into gold; the shop sells for more

-- battle --------------------------------------------------------------------------------------------------------------
M.WIN = 30
function M.lose(arena) return -math.floor(8 + 1.8 * arena) end    -- never below the last open arena
function M.battle_gold(arena, won) return won and 24 + 7 * arena or 8 + 2 * arena end
M.STARTERS = { "paladin", "berserker", "archer", "monk" }

-- chests --------------------------------------------------------------------------------------------------------------
-- stacks: how many different heroes; cards: of a common one in a stack; odds of the rarities in per cent; sure: at least one stack of this rarity
M.CHESTS = {
	{ id = "wood", n = 1, time = 180, gold = { 40, 60 }, gold_a = 9, stacks = 2, cards = 3, cards_a = 0.30, odds = { 78, 20, 2, 0 } },
	{ id = "silver", n = 2, time = 1800, gold = { 90, 130 }, gold_a = 20, stacks = 3, cards = 5, cards_a = 0.50, odds = { 65, 29, 5.5, 0.5 }, sure = 2 },
	{ id = "gold", n = 3, time = 10800, gold = { 220, 300 }, gold_a = 45, stacks = 4, cards = 10, cards_a = 0.95, odds = { 52, 33, 13, 2 }, sure = 2, gems = { 3, 6 } },
	{ id = "mythic", n = 4, time = 28800, gold = { 600, 800 }, gold_a = 110, stacks = 5, cards = 20, cards_a = 1.9, odds = { 36, 34, 24, 6 }, sure = 3, gems = { 10, 20 } },
}
M.CARD_K = { 1, 0.5, 0.22, 0.09 }                           -- how many cards of a rarity come instead of a common one
M.PITY = 9                                                  -- a legendary card at least in every tenth gold or mythic chest (from arena 5)
M.CYCLE = { 1, 1, 2, 1, 1, 2, 1, 3, 1, 1, 2, 1, 1, 2, 1, 3, 1, 2, 1, 4 }
M.SLOTS = 4
M.FREE_EVERY = 4 * 3600
M.AD_SKIP = 1800                                            -- a video opens a chest this much sooner
M.AD_SKIPS_DAY = 8
function M.skip_gems(sec) return math.max(1, math.ceil(sec / 600)) end -- 10 minutes for a gem
M.by_chest = {}
for i, c in ipairs(M.CHESTS) do M.by_chest[c.id] = i end

-- the trophy road ----------------------------------------------------------------------------------------------------
-- { trophies, what, how much }: hero, gold, gems, chest, wild (cards of any hero of the rarity)
M.ROAD = {
	{ 20, "gold", 100 }, { 45, "hero", "tank" }, { 75, "chest", 2 }, { 100, "hero", "thief" }, { 130, "gems", 20 }, { 165, "hero", "bomber" }, { 195, "gold", 300 },
	{ 220, "hero", "cook" }, { 255, "chest", 2 }, { 290, "hero", "cactus" }, { 325, "gems", 25 }, { 360, "hero", "reaper" }, { 400, "gold", 500 }, { 440, "chest", 3 }, { 480, "hero", "ninja" },
	{ 520, "hero", "ice_mage" }, { 565, "wild", 1, 15 }, { 610, "gems", 30 }, { 655, "hero", "vampire" }, { 700, "hero", "pirate" }, { 750, "chest", 3 }, { 800, "gold", 900 }, { 850, "wild", 2, 10 },
	{ 900, "hero", "robot" }, { 955, "gems", 40 }, { 1010, "hero", "engineer" }, { 1065, "chest", 3 }, { 1120, "hero", "jester" }, { 1180, "gold", 1500 }, { 1240, "hero", "druid" }, { 1300, "wild", 2, 16 },
	{ 1360, "hero", "samurai" }, { 1425, "gems", 50 }, { 1490, "chest", 4 }, { 1555, "gold", 2500 }, { 1620, "hero", "shaman" }, { 1690, "wild", 3, 8 }, { 1760, "hero", "phoenix" }, { 1830, "gems", 60 },
	{ 1900, "chest", 4 }, { 1975, "gold", 4000 }, { 2050, "wild", 3, 12 }, { 2125, "gems", 80 }, { 2200, "hero", "dragon" }, { 2300, "wild", 4, 4 }, { 2400, "chest", 4 }, { 2500, "gems", 150 }, { 2600, "wild", 4, 6 },
}
M.ROAD_AFTER = 100                                          -- after the end: a golden chest for every hundred trophies

-- the league: a week, points for battles --------------------------------------------------------------------------------
M.LEAGUES = {
	{ id = "lg1", up = 60, down = 0, gems = 5, gold = 200 }, { id = "lg2", up = 110, down = 20, gems = 10, gold = 400 }, { id = "lg3", up = 170, down = 45, gems = 18, gold = 800 },
	{ id = "lg4", up = 240, down = 80, gems = 28, gold = 1400 }, { id = "lg5", up = 330, down = 120, gems = 40, gold = 2200 }, { id = "lg6", down = 170, gems = 60, gold = 3500 },
}
M.LEAGUE_WIN, M.LEAGUE_LOSE, M.LEAGUE_KO = 10, 2, 1          -- plus one for every enemy knocked out, plus the number of the league for a win
M.LEAGUE_STEPS = { { 20, "gold", 100 }, { 50, "chest", 2 }, { 90, "gems", 10 }, { 140, "chest", 3 }, { 200, "gems", 15 }, { 280, "chest", 3 }, { 380, "wild", 3, 3 } }
M.LEAGUE_LOOKS = { [3] = "s_ruby", [5] = "t_star" }          -- for reaching this league

-- the season: a month --------------------------------------------------------------------------------------------------
M.PASS_XP = 100
M.PASS_WIN, M.PASS_LOSE = 20, 8
M.PASS = {
	free = { { "gold", 150 }, { "chest", 1 }, { "gems", 5 }, { "gold", 250 }, { "chest", 2 }, { "wild", 1, 8 }, { "gold", 350 }, { "gems", 8 }, { "chest", 2 }, { "wild", 2, 5 }, { "gold", 500 }, { "gems", 8 }, { "chest", 2 }, { "wild", 1, 14 }, { "chest", 3 },
		{ "gold", 700 }, { "gems", 10 }, { "chest", 2 }, { "wild", 2, 8 }, { "chest", 3 }, { "gold", 900 }, { "gems", 10 }, { "chest", 2 }, { "wild", 3, 3 }, { "chest", 3 }, { "gold", 1200 }, { "gems", 15 }, { "chest", 3 }, { "wild", 3, 5 }, { "chest", 4 } },
	paid = { { "look", "s_night" }, { "gold", 500 }, { "wild", 2, 8 }, { "gems", 20 }, { "chest", 3 }, { "gold", 700 }, { "wild", 3, 3 }, { "gems", 20 }, { "chest", 3 }, { "wild", 4, 1 }, { "gold", 1000 }, { "wild", 2, 14 }, { "gems", 25 }, { "chest", 3 }, { "look", "t_rainbow" },
		{ "gold", 1300 }, { "wild", 3, 5 }, { "gems", 25 }, { "chest", 3 }, { "wild", 4, 2 }, { "gold", 1600 }, { "wild", 3, 7 }, { "gems", 30 }, { "chest", 4 }, { "wild", 4, 2 }, { "gold", 2000 }, { "gems", 40 }, { "chest", 4 }, { "wild", 4, 3 }, { "chest", 4 } },
}

-- tasks -----------------------------------------------------------------------------------------------------------------
-- key: what is counted in src/meta/tasks.lua
M.DAILY = {
	{ key = "battle", n = 4 }, { key = "win", n = 2 }, { key = "ko", n = 8 }, { key = "smash", n = 2 }, { key = "assist", n = 8 }, { key = "combo", n = 2 },
	{ key = "chest", n = 2 }, { key = "upgrade", n = 1 }, { key = "tower", n = 1 }, { key = "trap", n = 6 }, { key = "damage", n = 6000 },
}
M.WEEKLY = { { key = "win", n = 15 }, { key = "ko", n = 60 }, { key = "chest", n = 12 }, { key = "tower", n = 6 }, { key = "smash", n = 15 }, { key = "assist", n = 60 } }
M.DAILY_GEMS, M.DAILY_XP, M.WEEKLY_GEMS, M.WEEKLY_XP = 5, 30, 20, 120
M.DAILY_ALL = { "chest", 2 }                                -- for all three tasks of a day
M.LOGIN = { { "gold", 100 }, { "gems", 10 }, { "chest", 2 }, { "gold", 300 }, { "gems", 20 }, { "wild", 2, 6 }, { "chest", 3 } } -- grows by a quarter every week, up to twice

M.ACHIEVEMENTS = {
	{ id = "first_win", key = "win", n = 1, gems = 5 }, { id = "win_25", key = "win", n = 25, gems = 15 }, { id = "win_100", key = "win", n = 100, gems = 40 },
	{ id = "ko_50", key = "ko", n = 50, gems = 10 }, { id = "ko_500", key = "ko", n = 500, gems = 40 }, { id = "smash_10", key = "smash", n = 10, gems = 10 }, { id = "smash_100", key = "smash", n = 100, gems = 30 },
	{ id = "combo_5", key = "best_combo", n = 5, gems = 10 }, { id = "combo_9", key = "best_combo", n = 9, gems = 25 }, { id = "clean", key = "clean", n = 1, gems = 15 }, { id = "comeback", key = "comeback", n = 1, gems = 15 },
	{ id = "heroes_10", key = "heroes", n = 10, gems = 15 }, { id = "heroes_20", key = "heroes", n = 20, gems = 30 }, { id = "heroes_36", key = "heroes", n = 36, gems = 100 },
	{ id = "level_5", key = "top_level", n = 5, gems = 15 }, { id = "level_10", key = "top_level", n = 10, gems = 60 }, { id = "tower_10", key = "floor", n = 10, gems = 20 }, { id = "tower_40", key = "floor", n = 40, gems = 60 },
	{ id = "arena_6", key = "arena", n = 6, gems = 20 }, { id = "arena_12", key = "arena", n = 12, gems = 60 }, { id = "league_3", key = "league", n = 3, gems = 25 }, { id = "league_6", key = "league", n = 6, gems = 80 },
}

-- the tower ----------------------------------------------------------------------------------------------------------------
M.FLOORS = 60
function M.floor_prize(f)
	if f % 10 == 0 then return { { "gems", 20 + f }, { "chest", 4 } }
	elseif f % 5 == 0 then return { { "gems", 10 + math.floor(f / 5) }, { "chest", 3 } } end
	return { { "gold", 60 + f * 22 }, f % 2 == 0 and { "chest", 1 } or nil }
end

-- the shop ----------------------------------------------------------------------------------------------------------------
M.OFFER_K = { 1.6, 1.5, 1.5, 1.6 }                          -- a card costs this much more than the gold it turns into
M.OFFER_N = { 10, 6, 3, 1 }
M.GEM_GOLD = { { 30, 600 }, { 100, 2400 }, { 300, 8500 } }
M.GEM_CHEST = { { 2, 25 }, { 3, 70 }, { 4, 190 } }
-- products: once = bought for good. The same ids are in webres/playgama-bridge-config.json and in the console of the portal.
M.PRODUCTS = {
	{ id = "starter", yan = 99, once = true, items = { { "hero", "wraith" }, { "gems", 150 }, { "gold", 2000 } }, till = 700 },
	{ id = "noads", yan = 199, once = true, items = { { "noads" }, { "gems", 100 } } },
	{ id = "pass", yan = 249, items = { { "pass" } } },
	{ id = "legend", yan = 499, once = true, items = { { "hero", "king" }, { "wild", 4, 5 }, { "gems", 400 } } },
	{ id = "gems_s", yan = 79, items = { { "gems", 150 } } },
	{ id = "gems_m", yan = 249, items = { { "gems", 550 } } },
	{ id = "gems_l", yan = 749, items = { { "gems", 2000 } } },
}
M.iap_by = {}
for _, p in ipairs(M.PRODUCTS) do M.iap_by[p.id] = p end
return M
