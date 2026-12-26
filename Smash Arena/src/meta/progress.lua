-- What a player goes for: the trophy road, the weekly league, the season, the tasks, presents for coming, achievements.
local E = require("src.data.economy_db")
local A = require("src.data.arenas_db")
local P = require("src.meta.profile")
local R = require("src.sim.rng")
local clock = require("src.meta.clock")
local rewards = require("src.meta.rewards")
local heroes = require("src.meta.heroes")
local M = {}

-- ============================================================ the trophy road
--- { { at, what = { "gold", 100 }, state = "taken" | "ready" | "far" } , ... } and the arenas between them
function M.road()
	local d, out = P.data, {}
	for _, q in ipairs(E.ROAD) do
		out[#out + 1] = { at = q[1], what = { q[2], q[3], q[4] }, state = d.road[tostring(q[1])] and "taken" or d.best >= q[1] and "ready" or "far" }
	end
	local last = E.ROAD[#E.ROAD][1]
	local at = last + E.ROAD_AFTER * (d.after + 1)
	out[#out + 1] = { at = at, what = { "chest", 3 }, state = d.best >= at and "ready" or "far", after = true }
	return out
end
function M.road_ready() local n = 0 for _, q in ipairs(M.road()) do if q.state == "ready" then n = n + 1 end end return n end
function M.road_next() for _, q in ipairs(M.road()) do if q.state == "far" then return q end end end
function M.road_take(at)
	for _, q in ipairs(M.road()) do
		if q.at == at and q.state == "ready" then
			if q.after then P.data.after = P.data.after + 1 else P.data.road[tostring(at)] = true end
			return rewards.give({ q.what })
		end
	end
end

-- ================================================================ the league
--- A new week: up, down or the same, and the prize of the league. Returns { from, to, prize } once.
function M.league_turn()
	local l = P.data.league
	local w = clock.league()
	if l.week == w then return nil end
	local was, first = l.rank, l.week == 0
	local res
	if not first and l.points > 0 then
		local q = E.LEAGUES[was]
		local to = was
		if q.up and l.points >= q.up then to = was + 1 elseif l.points < q.down then to = was - 1 end
		if w - l.week > 1 and to < was then to = was end -- was away: nobody is punished for a rest
		l.rank = math.max(1, math.min(#E.LEAGUES, to))
		res = { from = was, to = l.rank, points = l.points, prize = { { "gold", q.gold }, { "gems", q.gems } } }
		l.top = math.max(l.top, l.rank)
		P.top("league", l.rank)
		for r, id in pairs(E.LEAGUE_LOOKS) do if l.rank >= r and not P.data.looks[id] then res.prize[#res.prize + 1] = { "look", id } end end
	end
	l.week, l.points, l.steps = w, 0, {}
	l.news = res -- app/main.script gives the prize and shows it
	return res
end
function M.league_add(won, kos)
	M.league_turn()
	local l = P.data.league
	local n = (won and E.LEAGUE_WIN + l.rank - 1 or E.LEAGUE_LOSE) + kos * E.LEAGUE_KO
	l.points = l.points + n
	return n
end
function M.league_steps()
	local l, out = P.data.league, {}
	for i, q in ipairs(E.LEAGUE_STEPS) do out[i] = { at = q[1], what = { q[2], q[3], q[4] }, state = l.steps[tostring(i)] and "taken" or l.points >= q[1] and "ready" or "far" } end
	return out
end
function M.league_ready() local n = 0 for _, q in ipairs(M.league_steps()) do if q.state == "ready" then n = n + 1 end end return n end
function M.league_take(i)
	local q = M.league_steps()[i]
	if not q or q.state ~= "ready" then return end
	P.data.league.steps[tostring(i)] = true
	return rewards.give({ q.what })
end
--- The number for the table of the portal: it only grows, the week is in front.
function M.league_score() return P.data.league.week * 100000 + math.min(99999, P.data.league.points) end
function M.league_points(score)
	local w = math.floor(score / 100000)
	return w == clock.league() and score % 100000 or nil
end

-- ================================================================ the season
function M.pass_turn()
	local p = P.data.pass
	local m = clock.month()
	if p.month == m then return false end
	-- what was reached and not taken comes by itself
	local left = {}
	if p.month ~= 0 then
		for _, side in ipairs({ "free", "paid" }) do
			for i = 1, M.pass_level() do if M.pass_state(side, i) == "ready" then left[#left + 1] = E.PASS[side][i] end end
		end
	end
	p.month, p.xp, p.paid, p.free, p.prem = m, 0, false, {}, {}
	p.left = #left > 0 and left or nil
	return true, #left > 0 and left or nil
end
function M.pass_level() return math.min(#E.PASS.free, math.floor(P.data.pass.xp / E.PASS_XP)) end
function M.pass_state(side, i)
	local p = P.data.pass
	if (side == "free" and p.free or p.prem)[tostring(i)] then return "taken" end
	if i > M.pass_level() then return "far" end
	return (side == "free" or p.paid) and "ready" or "locked"
end
function M.pass_ready()
	local n = 0
	for i = 1, M.pass_level() do
		if M.pass_state("free", i) == "ready" then n = n + 1 end
		if M.pass_state("paid", i) == "ready" then n = n + 1 end
	end
	return n
end
function M.pass_take(side, i)
	if M.pass_state(side, i) ~= "ready" then return end
	(side == "free" and P.data.pass.free or P.data.pass.prem)[tostring(i)] = true
	return rewards.give({ E.PASS[side][i] })
end
function M.pass_add(n) M.pass_turn() P.data.pass.xp = P.data.pass.xp + n end

-- ================================================================= the tasks
local function choose(from, n, seed)
	local rng = R.new(seed)
	local l = {}
	for i = 1, #from do l[i] = i end
	rng:shuffle(l)
	local out = {}
	for i = 1, n do local q = from[l[i]] out[i] = { key = q.key, n = q.n, have = 0, done = false } end
	return out
end
function M.tasks_turn()
	local t = P.data.tasks
	local day, week = clock.day(), clock.week()
	if t.day ~= day then t.day, t.daily, t.all = day, choose(E.DAILY, 3, P.data.born % 9973 + day * 131), false end
	if t.week ~= week then t.week, t.weekly = week, choose(E.WEEKLY, 3, P.data.born % 9973 + week * 717) end
end
--- Something happened: battle, win, ko, smash, assist, combo, chest, upgrade, tower, trap, damage
function M.did(key, n)
	n = n or 1
	if n <= 0 then return end
	M.tasks_turn()
	P.count(key, n)
	for _, l in ipairs({ P.data.tasks.daily, P.data.tasks.weekly }) do
		for _, q in ipairs(l) do if q.key == key then q.have = math.min(q.n, q.have + n) end end
	end
end
function M.task_state(q) return q.done and "taken" or q.have >= q.n and "ready" or "far" end
function M.tasks_ready()
	M.tasks_turn()
	local t, n, all = P.data.tasks, 0, true
	for _, l in ipairs({ t.daily, t.weekly }) do for _, q in ipairs(l) do if M.task_state(q) == "ready" then n = n + 1 end end end
	for _, q in ipairs(t.daily) do if not q.done then all = false end end
	if all and not t.all then n = n + 1 end
	return n
end
function M.task_take(week, i)
	local q = P.data.tasks[week and "weekly" or "daily"][i]
	if not q or M.task_state(q) ~= "ready" then return end
	q.done = true
	M.pass_add(week and E.WEEKLY_XP or E.DAILY_XP)
	return rewards.give({ { "gems", week and E.WEEKLY_GEMS or E.DAILY_GEMS } })
end
function M.day_all()
	local n = 0
	for _, q in ipairs(P.data.tasks.daily) do if q.done then n = n + 1 end end
	return P.data.tasks.all and "taken" or n == 3 and "ready" or "far", n
end
function M.day_take()
	if M.day_all() ~= "ready" then return end
	P.data.tasks.all = true
	return rewards.give({ E.DAILY_ALL })
end

-- ====================================================== presents for coming
function M.login_ready() return P.data.login.day ~= clock.day() end
--- The present of a day of the week 1..7: a quarter more every full week, up to twice as much.
function M.login_prize(i, n)
	local q = E.LOGIN[i]
	local k = math.min(2, 1 + 0.25 * math.floor((n or P.data.login.n) / 7))
	if q[1] == "gold" or q[1] == "gems" then return { q[1], math.floor(q[2] * k) } elseif q[1] == "wild" then return { q[1], q[2], math.floor(q[3] * k) } end
	return q
end
function M.login_day() return P.data.login.n % 7 + 1 end
function M.login_take()
	if not M.login_ready() then return end
	local l = P.data.login
	local q = M.login_prize(M.login_day())
	l.day, l.n = clock.day(), l.n + 1
	return rewards.give({ q })
end

-- ============================================================== achievements
function M.achievements()
	P.top("arena", P.arena())
	P.top("heroes", heroes.total())
	P.top("floor", P.data.tower)
	P.top("league", P.data.league.top)
	local out = {}
	for i, a in ipairs(E.ACHIEVEMENTS) do
		local have = P.data.count[a.key] or 0
		out[i] = { id = a.id, key = a.key, n = a.n, have = math.min(have, a.n), gems = a.gems, state = P.data.ach[a.id] and "taken" or have >= a.n and "ready" or "far" }
	end
	return out
end
function M.ach_ready() local n = 0 for _, a in ipairs(M.achievements()) do if a.state == "ready" then n = n + 1 end end return n end
function M.ach_take(id)
	for _, a in ipairs(M.achievements()) do
		if a.id == id and a.state == "ready" then
			P.data.ach[id] = true
			return rewards.give({ { "gems", a.gems } })
		end
	end
end
--- What was reached since the last call: for the portal and a note on the screen.
function M.ach_new()
	M.told = M.told or {}
	local out = {}
	for _, a in ipairs(M.achievements()) do
		if a.state ~= "far" and not M.told[a.id] then
			M.told[a.id] = true
			if a.state == "ready" then out[#out + 1] = a end
		end
	end
	return out
end
return M
