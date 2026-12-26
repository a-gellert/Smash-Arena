-- Strength of the heroes: battles of random teams of equal level played by the computer.
--   luajit tools/balance.lua <seed> <seconds> [level] > part.txt     several copies at once with different seeds
--   luajit tools/balance.lua sum part1.txt part2.txt ...
package.path = "Smash Arena/?.lua;" .. package.path
local H = require("src.data.heroes_db")
local A = require("src.data.arenas_db")
if arg[1] == "sum" then
	local win, all, ar = {}, {}, {}
	for i = 2, #arg do
		for l in io.lines(arg[i]) do
			local k, id, a, b, c, d = l:match("^(%a) (%S+) (%S+) (%S+) ?(%S*) ?(%S*)")
			if k == "h" then id = tonumber(id) win[id] = (win[id] or 0) + a all[id] = (all[id] or 0) + b
			elseif k == "a" then local q = ar[id] or { 0, 0, 0, 0 } ar[id] = q q[1] = q[1] + a q[2] = q[2] + b q[3] = q[3] + c q[4] = q[4] + d end
		end
	end
	local list = {}
	for id, n in pairs(all) do list[#list + 1] = { id, win[id] / n, n } end
	table.sort(list, function(x, y) return x[2] > y[2] end)
	for _, q in ipairs(list) do local h = H.by_id[q[1]] print(("%-12s r%d %s  win %.1f%%  (%d)"):format(h.key, h.rarity, h.role, q[2] * 100, q[3])) end
	for _, a in ipairs(A.list) do local q = ar[a.id] if q then print(("%-9s battles %4d  first team %.0f%%  rounds %.1f  roll s/shot %.1f"):format(a.id, q[1], q[2] / q[1] * 100, q[3] / q[1], q[4] / q[1])) end end
	return
end
local seed, seconds, level = tonumber(arg[1]), tonumber(arg[2]), tonumber(arg[3] or 1)
local Battle = require("src.sim.battle")
local AI = require("src.sim.ai")
local R = require("src.sim.rng")
local rng = R.new(seed)
local win, all, ar = {}, {}, {}
local t0, n = os.clock(), 0
while os.clock() - t0 < seconds do
	n = n + 1
	local a = A.list[(n + seed) % #A.list + 1]
	local ids = {}
	for i = 1, #H.list do ids[i] = H.list[i].id end
	rng:shuffle(ids)
	local t = { {}, {} }
	for i = 1, 4 do t[1][i] = { id = ids[i], level = level } t[2][i] = { id = ids[i + 4], level = level } end
	local B = Battle.new({ arena = a.id, seed = rng:int(1, 1e6), teams = t, first = n % 2 + 1 })
	B:begin()
	local shots = 0
	while B.phase == "aim" do
		local ai = AI.new(B, 0.45, seed)
		ai:think()
		local an, p, s = ai:choice()
		B:shoot(math.cos(an), math.sin(an), p, s)
		B:finish()
		shots = shots + 1
		B.ev = {}
	end
	if B.phase == "over" then
		local q = ar[a.id] or { 0, 0, 0, 0 } ar[a.id] = q
		q[1], q[3], q[4] = q[1] + 1, q[3] + B.round, q[4] + B.time / shots
		if B.winner == (n % 2 + 1) then q[2] = q[2] + 1 end
		for k = 1, 2 do for _, h in ipairs(t[k]) do all[h.id] = (all[h.id] or 0) + 1 if B.winner == k then win[h.id] = (win[h.id] or 0) + 1 end end end
	end
end
for id, v in pairs(all) do print(("h %d %d %d"):format(id, win[id] or 0, v)) end
for id, q in pairs(ar) do print(("a %s %d %d %d %.2f"):format(id, q[1], q[2], q[3], q[4])) end
