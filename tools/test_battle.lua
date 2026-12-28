-- Rules of the battle: every hero on every arena, nobody flies out, the copy plays like the original.
--   luajit tools/test_battle.lua            from the root of the repository
package.path = "Smash Arena/?.lua;" .. package.path
local Battle = require("src.sim.battle")
local AI = require("src.sim.ai")
local H = require("src.data.heroes_db")
local A = require("src.data.arenas_db")
local G = require("src.sim.geom")
local R = require("src.sim.rng")
local bad, n = 0, 0
local function ok(v, name) n = n + 1 if not v then bad = bad + 1 print("FAIL " .. name) end end

local function deck(rng, k, level)
	local ids, out = {}, {}
	for i = 1, #H.list do ids[i] = i end
	rng:shuffle(ids)
	for i = 1, k do out[i] = { id = ids[i], level = level } end
	return out
end

local function play(arena, seed, teams, skill, check)
	local B = Battle.new({ arena = arena, seed = seed, teams = teams, first = seed % 2 + 1 })
	B:begin()
	local shots = 0
	while B.phase ~= "over" and shots < 200 do
		local ai = AI.new(B, skill or 0.5, seed)
		while not ai:think() do end
		local a, p, s = ai:choice()
		B:shoot(math.cos(a), math.sin(a), p, s)
		if check then
			local n = 0
			while B.phase == "roll" and n < 6000 do n = n + 1 B:frame() check(B) end
			if n >= 6000 then break end
		else B:finish() end
		B:drain()
		shots = shots + 1
	end
	return B, shots
end
_G.play, _G.deck = play, deck

if not ... then
	local t0 = os.clock()
	for i, a in ipairs(A.list) do
		local out, nan = 0, 0
		for s = 1, 6 do
			local rng = R.new(s * 100 + i)
			local B, shots = play(a.id, s, { deck(rng, 4, s), deck(rng, 4, s) }, 0.25, function(B)
				for _, u in ipairs(B.units) do
					if u.x ~= u.x or u.hp ~= u.hp then nan = nan + 1 end
					if u.alive and not u.away and not G.inside(u.x, u.y, a.walls) and not B.has_gap then out = out + 1 end
				end
			end)
			ok(B.phase == "over", a.id .. " seed " .. s .. ": no end after " .. shots .. " shots")
		end
		ok(out == 0, a.id .. ": heroes outside the walls, steps " .. out)
		ok(nan == 0, a.id .. ": broken numbers " .. nan)
	end
	-- the same battle twice, and a copy from the middle of it
	for s = 1, 12 do
		local a = A.list[s].id
		local r1, r2 = R.new(s), R.new(s)
		local x = play(a, s, { deck(r1, 4, 3), deck(r1, 4, 3) }, 0.2)
		local y = play(a, s, { deck(r2, 4, 3), deck(r2, 4, 3) }, 0.2)
		local same = #x.units == #y.units and x.turn == y.turn
		for i, u in ipairs(x.units) do if u.hp ~= y.units[i].hp or u.x ~= y.units[i].x then same = false end end
		ok(same, a .. ": two runs differ")
		local r = R.new(s + 50)
		local B = Battle.new({ arena = a, seed = s, teams = { deck(r, 4, 6), deck(r, 4, 6) } })
		B:begin()
		for q = 1, 10 do
			if B.phase ~= "aim" then break end
			local c = B:clone()
			local an, p = r:range(-3, 3), r:range(0.4, 1)
			c:shoot(math.cos(an), math.sin(an), p) c:finish()
			B:shoot(math.cos(an), math.sin(an), p) B:finish()
			local eq = #c.units == #B.units
			for i, u in ipairs(B.units) do if eq and (math.abs(u.hp - c.units[i].hp) > 0.01 or math.abs(u.x - c.units[i].x) > 1e-6) then eq = false end end
			ok(eq, a .. ": a copy plays differently, shot " .. q)
			if not eq then break end
		end
	end
	-- a second chance: two heroes are back, the battle goes on to its end
	for i, a in ipairs(A.list) do
		local r = R.new(i * 9)
		local B = play(a.id, i, { deck(r, 4, 1), deck(r, 4, 9) }, 0.4)
		ok(B.winner == 2, a.id .. ": the strong team has not won")
		B:revive(1) B:drain()
		ok(B:alive(1) == 2 and B.phase == "aim" and B.winner == nil, a.id .. ": no second chance, alive " .. B:alive(1) .. ", " .. B.phase)
		local shots = 0
		while B.phase ~= "over" and shots < 200 do
			local g = r:range(-3, 3)
			B:shoot(math.cos(g), math.sin(g), 0.9, false) B:finish() B:drain()
			shots = shots + 1
		end
		ok(B.phase == "over", a.id .. ": no end after the second chance")
	end
	-- a shot comes to rest: no endless knocks between two heroes, bumpers or spinners, nobody falls off again and again
	for i, a in ipairs(A.list) do
		local r, long, fell, blows = R.new(i * 77), 0, 0, 0
		for g = 1, 14 do
			local B = Battle.new({ arena = a.id, seed = g, teams = { deck(r, 4, 5), deck(r, 4, 5) }, first = g % 2 + 1 })
			B:begin()
			for _ = 1, 14 do
				if B.phase ~= "aim" then break end
				local an = r:range(-3.1416, 3.1416)
				B:drain()
				B:shoot(math.cos(an), math.sin(an), r:range(0.7, 1), r:chance(0.5))
				local steps, falls, pairs_ = 0, {}, {}
				while B.phase == "roll" and steps < 6000 do steps = steps + 1 B:frame() end
				for _, e in ipairs(B:drain()) do
					if e.e == "fall" then falls[e.u] = (falls[e.u] or 0) + 1 fell = math.max(fell, falls[e.u])
					elseif e.e == "hit" then local k = e.u .. ":" .. e.v pairs_[k] = (pairs_[k] or 0) + 1 blows = math.max(blows, pairs_[k]) end
				end
				long = math.max(long, steps / 120)
			end
		end
		ok(long <= 9.5, ("%s: a shot rolls for %.1f s"):format(a.id, long))
		ok(fell <= 3, a.id .. ": a hero fell off " .. fell .. " times in one shot")
		ok(blows <= 8, a.id .. ": one hero hit another " .. blows .. " times in one shot")
		if os.getenv("SHOTS") then print(("  %-9s longest shot %.1f s, falls %d, blows %d"):format(a.id, long, fell, blows)) end
	end
	-- both sides are equal: the same squads, random shots; a blow does not depend on whose number is smaller
	local hits, wins, all = { 0, 0 }, 0, 0
	for i, a in ipairs(A.list) do
		local r = R.new(i * 131)
		for g = 1, 24 do
			local d1 = deck(r, 4, 3)
			local d2 = {}
			for k, h in ipairs(d1) do d2[k] = { id = h.id, level = h.level } end
			local B = Battle.new({ arena = a.id, seed = r:int(1, 1e6), teams = { d1, d2 }, first = g % 2 + 1 })
			B:begin()
			while B.phase == "aim" do
				local an, t = r:range(-3.1416, 3.1416), B.team
				B:shoot(math.cos(an), math.sin(an), r:range(0.6, 1), false) B:finish()
				for _, e in ipairs(B:drain()) do if e.e == "hit" then hits[t] = hits[t] + 1 end end
			end
			all, wins = all + 1, wins + (B.winner == 1 and 1 or 0)
		end
	end
	ok(math.abs(wins / all - 0.5) < 0.12, ("the first side wins %.0f%% of equal battles"):format(wins / all * 100))
	ok(math.abs(hits[1] / hits[2] - 1) < 0.12, ("blows of the sides: %d and %d"):format(hits[1], hits[2]))
	if os.getenv("SHOTS") then print(("  sides: the first wins %.0f%%, blows %d and %d"):format(wins / all * 100, hits[1], hits[2])) end
	print(("%d checks, %d failed, %.1f s"):format(n, bad, os.clock() - t0))
	os.exit(bad == 0 and 0 or 1)
end
