-- Economy: rules of the cards, chests, league, season, tasks; then a month of three kinds of players.
--   luajit tools/test_meta.lua [verbose]
package.path = "Smash Arena/?.lua;" .. package.path
local H = require("src.data.heroes_db")
local E = require("src.data.economy_db")
local A = require("src.data.arenas_db")
local L = require("src.data.looks_db")
local P = require("src.meta.profile")
local clock = require("src.meta.clock")
local heroes = require("src.meta.heroes")
local rewards = require("src.meta.rewards")
local chests = require("src.meta.chests")
local pr = require("src.meta.progress")
local shop = require("src.meta.shop")
local ladder = require("src.meta.ladder")
local R = require("src.sim.rng")
local bad, n = 0, 0
local function ok(v, name) n = n + 1 if not v then bad = bad + 1 print("FAIL " .. name) end end
local T = 1798000000 -- December 2026
clock.source = function() return T end
local function fresh(seed) P.data = P.defaults() P.data.born = T P.data.seed = seed or 77 pr.told = nil pr.tasks_turn() pr.pass_turn() pr.league_turn() return P.data end

-- data
for _, h in ipairs(H.list) do ok(h.arena <= #A.list, h.key) end
local seen = {}
for i, q in ipairs(E.ROAD) do
	ok(i == 1 or q[1] > E.ROAD[i - 1][1], "road goes up at " .. q[1])
	if q[2] == "hero" then ok(H.by_key[q[3]] and not seen[q[3]], "road hero " .. tostring(q[3])) seen[q[3]] = true end
end
ok(#E.PASS.free == 30 and #E.PASS.paid == 30, "season has 30 steps")
for _, q in ipairs(E.PASS.paid) do if q[1] == "look" then ok(L.by_id[q[2]] ~= nil, "look " .. q[2]) end end
for _, p in ipairs(E.PRODUCTS) do for _, q in ipairs(p.items) do if q[1] == "hero" then ok(H.by_key[q[2]] and not seen[q[2]], p.id .. ": hero is not on the road") end end end
for _, c in ipairs(E.CHESTS) do local s = 0 for _, o in ipairs(c.odds) do s = s + o end ok(math.abs(s - 100) < 1e-6, c.id .. " odds") end

-- cards
local d = fresh()
ok(#d.deck == 4 and heroes.total() == 4, "four heroes at the start")
d.cards.ninja = 7
ok(not heroes.try_unlock("ninja"), "7 of 8 cards: closed")
ok(heroes.give("ninja", 3).new and heroes.level("ninja") == 1 and heroes.cards("ninja") == 2, "opened, 2 cards left")
d.gold = 100000 d.wild[2] = 1
local need = heroes.need("ninja")
d.cards.ninja = need - 1
ok(heroes.upgrade("ninja") and heroes.level("ninja") == 2 and d.wild[2] == 0 and heroes.cards("ninja") == 0, "a wild card helps")
d.gold = 0 d.cards.ninja = 100
local r, why = heroes.upgrade("ninja") ok(not r and why == "gold", "no gold")
d.lv.ninja = 10 ok(heroes.give("ninja", 2).gold == 90 and d.gold == 90, "cards over the last level are gold")
heroes.set(1, "ninja") ok(heroes.in_deck("ninja") == 1 and not heroes.in_deck("paladin"), "into the squad")
heroes.set(3, "ninja") ok(heroes.in_deck("ninja") == 3 and #d.deck == 4, "places change")

-- chests
d = fresh()
local k = chests.win() ok(k == 1 and chests.state(1) == "ready", "the first chest is ready at once")
local got = chests.open(1) ok(got and #got == 3 and d.gold > 100, "gold and two stacks")
chests.win() ok(chests.state(1) == "opening", "the second starts by itself")
chests.win() chests.win() chests.win() ok(chests.full() and chests.win() == nil, "four places")
ok(not chests.start(2), "only one opens at a time")
d.gems = 0 ok(not chests.skip(1), "no gems, no skip") d.gems = 5 ok(chests.skip(1) and d.gems == 4 and chests.state(1) == "ready", "three minutes for one gem")
ok(chests.ad_skip(2) and chests.state(2) == "ready" or chests.state(2) == "opening", "a video helps")
ok(chests.open_free() and not chests.open_free(), "the free chest once in four hours") T = T + 4 * 3600 ok(chests.open_free() ~= nil, "and again")
-- what is promised about a chest is true
for n = 1, 4 do for _, ar in ipairs({ 1, 6, 12 }) do
	fresh(n * 100 + ar)
	local ab = rewards.about(n, ar)
	local cnt, all = { 0, 0, 0, 0 }, 0
	for i = 1, 400 do
		local best = 0
		local x = rewards.chest(n, ar)
		for _, q in ipairs(x) do
			if q[1] == "gold" then ok(q[2] >= ab.gold[1] and q[2] <= ab.gold[2] + 1, "gold of a chest " .. n .. ": " .. q[2]) end
			if q[1] == "cards" then local h = H.by_key[q[2]] best = math.max(best, h.rarity) cnt[h.rarity] = cnt[h.rarity] + 1 all = all + 1 ok(h.arena <= ar, "hero of a later arena") end
		end
		if ab.sure then ok(best >= ab.sure, "sure rarity of chest " .. n .. " arena " .. ar) end
	end
	for r = 1, 4 do ok(cnt[r] / all * 100 >= ab.odds[r] * 0.6 - 1, ("chest %d arena %d rarity %d: %.1f%% instead of %.1f%%"):format(n, ar, r, cnt[r] / all * 100, ab.odds[r])) end
end end

-- the road
d = fresh() d.trophies, d.best = 100, 100
ok(pr.road_ready() == 4, "four prizes at 100: " .. pr.road_ready())
ok(pr.road_take(45)[1].new and heroes.has("tank") and not pr.road_take(45), "a hero from the road once")
ok(not pr.road_take(2200), "not reached")
d.best = 2800 local w = 0 for _, q in ipairs(pr.road()) do if q.state ~= "far" then pr.road_take(q.at) w = w + 1 end end
ok(w >= #E.ROAD and d.after == 1 and pr.road_take(2800) and not pr.road_take(2900), "after the end a chest for every hundred")

-- the league
d = fresh() pr.league_add(true, 4) ok(d.league.points == 14, "points of a win: " .. d.league.points)
d.league.points = 70 T = T + 7 * 86400 local t = pr.league_turn() ok(t and t.from == 1 and t.to == 2 and d.league.points == 0, "one league up")
d.league.points = 5 T = T + 7 * 86400 t = pr.league_turn() ok(t.to == 1, "one down")
d.league.points, d.league.rank = 5, 4 T = T + 21 * 86400 t = pr.league_turn() ok(t.to == 4, "a rest is not punished")
d.league.points = 33 ok(pr.league_points(pr.league_score()) == 33 and pr.league_points(pr.league_score() - 100000) == nil, "score of the week")

-- the season and the tasks
d = fresh() pr.pass_add(250) ok(pr.pass_level() == 2 and pr.pass_ready() == 2 and pr.pass_state("paid", 1) == "locked", "two steps")
d.pass.paid = true ok(pr.pass_ready() == 4 and pr.pass_take("paid", 1) and d.looks.s_night, "the paid side")
T = T + 40 * 86400 local new, left = pr.pass_turn() ok(new and #left == 3 and not d.pass.paid, "a new month gives what was left")
pr.tasks_turn() ok(#d.tasks.daily == 3 and #d.tasks.weekly == 3, "three and three")
for i, q in ipairs(d.tasks.daily) do pr.did(q.key, q.n) ok(pr.task_take(false, i) and not pr.task_take(false, i), "task " .. q.key) end
ok(pr.day_all() == "ready" and pr.day_take() and not pr.day_take(), "all three")
local before = d.tasks.daily[1].key .. d.tasks.daily[2].key T = T + 86400 pr.tasks_turn() ok(not d.tasks.daily[1].done, "new day, new tasks")
ok(pr.login_ready() and pr.login_take() and not pr.login_take(), "a present once a day")

-- the shop
d = fresh() d.best = 800 local of = shop.offers() ok(#of == 4 and of[1].price == 0, "offers of the day")
ok(shop.buy_offer(1) and shop.offers()[1].video and shop.buy_offer(1) and not shop.buy_offer(1), "a free card and one for a video")
d.gold = 1e6 ok(shop.buy_offer(2) and not shop.buy_offer(2), "an offer once")
d.gems = 100 ok(shop.buy_look("s_silver") and d.stand == "s_silver" and d.gems == 40 and not shop.buy_look("s_night"), "looks")
ok(shop.deliver(E.iap_by.starter) and heroes.has("wraith") and not shop.deliver(E.iap_by.starter), "a pack once")

-- saves
d = fresh() d.lv.ninja = 3 d.chests = { { n = 2, arena = 3 }, { n = 9 }, "x" } d.trophies = -5 d.lv.nobody = 4 d.deck = { "ninja", "ninja", "ghost" }
local s = P.sane(d) ok(s and s.lv.nobody == nil and #s.chests == 1 and s.trophies == 0 and #s.deck == 4 and s.deck[1] == "ninja", "a broken save is put right")
ok(P.sane({ version = 1 }) == nil and P.sane("x") == nil, "someone else's save")
local old = P.from_old({ gold = 500, almaz = 40, prestige = 430, available_heroes = { 1, 2, 3, 4 }, hero_levels = { ["4"] = 5, [2] = 3 }, hero_cards = { ["4"] = 12 }, active_deck = { 4, 3, 2, 1 }, battles_played = 50, battles_won = 30, tutorial_completed = true })
ok(old and old.lv.reaper == 5 and old.lv.berserker == 3 and old.cards.reaper == 12 and old.deck[1] == "reaper" and old.trophies == 430 and old.gems == 70, "the old game goes on")
ok(P.from_old({ gold = 100, battles_played = 0 }) == nil, "nothing to take")

-- the tower and the opponents
fresh()
local prev = 0
for f = 1, E.FLOORS do
	local c = ladder.floor(f)
	local p = 0 for _, h in ipairs(c.teams[2]) do ok(H.by_id[h.id] ~= nil, "hero of floor " .. f) p = p + H.power(h.id, h.level) * (h.k or 1) * (h.boss and 1 or c.bonus[2].hp) end
	ok(#c.teams[2] == (f % 5 == 0 and 3 or 4), "squad of floor " .. f)
	if f > 3 then ok(p > prev * 0.75, ("floor %d: strength %d after %d"):format(f, p, prev)) end
	prev = p
end
for i = 1, 200 do local d = P.data d.trophies = i * 12 d.best = d.trophies local c = ladder.battle(i * 31) ok(#c.teams[2] == 4 and A.by_id[c.arena].trophies <= d.best and c.skill > 0 and c.skill < 1, "battle " .. i) end

-- ============================================================ a month
-- wins: share of victories; a day: battles; ads: videos watched
local function month(name, a_day, wins, ads, pass)
	local d = fresh(#name * 991)
	local rng = R.new(#name * 13)
	local tower_ok = 0
	local log = {}
	for day = 1, 30 do
		if day == 2 and pass then d.pass.paid = true end
		if pr.login_ready() then pr.login_take() end
		shop.buy_offer(1) if ads > 0 then shop.buy_offer(1) end
		for i = 1, a_day do
			-- twice a day at the game
			if i == math.ceil(a_day / 2) then T = T + 8 * 3600 end
			local won = rng:chance(wins + (d.bad >= 2 and 0.15 or 0))
			local c = ladder.battle(rng:int(1, 1e6))
			local out = ladder.finish(c, won, { smash = rng:int(0, 2), combo = rng:int(1, 5), kos = won and 4 or rng:int(0, 3), assist = rng:int(2, 6), trap = rng:int(0, 3), damage = 4000, coins = rng:int(0, 4), alive = rng:int(1, 4), lost = rng:int(0, 3) })
			if ads > 0 and i <= ads then ladder.double(out) end
			if chests.free_left() == 0 then chests.open_free() end
			local j = 1
			while j <= #d.chests do
				if chests.state(j) == "ready" then chests.open(j) else j = j + 1 end
			end
			if not chests.busy() and #d.chests > 0 then chests.start(1) end
			if ads > 1 and chests.ads_left() > 6 and chests.busy() then chests.ad_skip(chests.busy()) end
			if d.gems > 150 and chests.busy() then chests.skip(chests.busy()) end
			for _, q in ipairs(pr.road()) do if q.state == "ready" then pr.road_take(q.at) end end
			for q = 1, 3 do pr.task_take(false, q) pr.task_take(true, q) end pr.day_take()
			for q = 1, #E.LEAGUE_STEPS do pr.league_take(q) end
			for q = 1, 30 do pr.pass_take("free", q) pr.pass_take("paid", q) end
			for _, q in ipairs(pr.achievements()) do if q.state == "ready" then pr.ach_take(q.id) end end
			-- raises the squad first, then what is cheap
			local up = true
			while up do
				up = false
				for _, h in ipairs(H.list) do if heroes.can(h.key) and (heroes.in_deck(h.key) or select(4, heroes.can(h.key)) < d.gold / 4) then heroes.upgrade(h.key) pr.did("upgrade") up = true end end
			end
			heroes.best()
			T = T + 240
		end
		-- a floor of the tower while the squad is as strong
		for _ = 1, 2 do
			local c = ladder.floor(math.min(E.FLOORS, d.tower + 1))
			local p = 0 for _, h in ipairs(c.teams[2]) do p = p + H.power(h.id, h.level) * (h.k or 1) end
			if d.tower < E.FLOORS and heroes.squad_power() > p * 1.02 then
				local o = ladder.finish(c, true, { smash = 1, combo = 3, kos = 4, assist = 2, coins = 1, alive = 2, lost = 2 }) rewards.give(o.prize)
			end
		end
		T = T + 86400 - T % 86400 + 3600
		pr.league_turn() pr.tasks_turn() local _, l = pr.pass_turn() if l then rewards.give(l) end
		if day == 1 or day == 3 or day == 7 or day == 14 or day == 30 then
			local lv = 0 for _, k in ipairs(d.deck) do lv = lv + d.lv[k] end
			log[day] = { cups = d.best, heroes = heroes.total(), lv = lv / 4, gold = d.gold, gems = d.gems, tower = d.tower, arena = P.arena(), league = d.league.top }
			print(("%-8s day %2d  cups %4d  arena %2d  heroes %2d  squad lv %.1f  tower %2d  league %d  gold %6d  gems %4d"):format(name, day, d.best, P.arena(), heroes.total(), lv / 4, d.tower, d.league.top, d.gold, d.gems))
		end
	end
	return log
end
local a = month("casual", 5, 0.56, 1)
local b = month("regular", 12, 0.57, 2)
local c = month("devoted", 25, 0.58, 4, true)
ok(a[1].heroes >= 5, "the first new hero on the first day: " .. a[1].heroes)
ok(a[7].heroes >= 9 and a[7].arena >= 3, "a week: 9 heroes, the third arena")
ok(a[30].heroes < 36 and b[30].heroes < 36, "a month is not enough for everything")
ok(b[30].heroes >= 22, "a month: more than 22 heroes")
ok(c[7].lv < 9 and c[30].heroes >= 28, "the devoted one still has where to grow")
ok(a[30].lv >= 3.5, "levels grow for everybody")
print(("%d checks, %d failed"):format(n, bad))
os.exit(bad == 0 and 0 or 1)
