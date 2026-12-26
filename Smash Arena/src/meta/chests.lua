-- Four places for the chests won in battles, one opens at a time; a free chest every four hours.
local E = require("src.data.economy_db")
local P = require("src.meta.profile")
local clock = require("src.meta.clock")
local rewards = require("src.meta.rewards")
local M = {}

function M.list() return P.data.chests end
function M.full() return #P.data.chests >= E.SLOTS end
--- "ready", "opening" (seconds), "closed" (seconds it will take)
function M.state(i)
	local c = P.data.chests[i]
	if not c then return "empty" end
	if c.till then
		local left = c.till - clock.now()
		if left <= 0 then return "ready", 0 end
		return "opening", left
	end
	return "closed", E.CHESTS[c.n].time
end
function M.busy() for i = 1, #P.data.chests do if M.state(i) == "opening" then return i end end end
function M.any_ready()
	local n = 0
	for i = 1, #P.data.chests do if M.state(i) == "ready" then n = n + 1 end end
	return n
end

--- A chest for a won battle, nil when there is no place. The first one opens at once.
function M.win()
	if M.full() then return nil end
	local d = P.data
	d.cycle = d.cycle + 1
	local n = E.CYCLE[(d.cycle - 1) % #E.CYCLE + 1]
	d.chests[#d.chests + 1] = { n = n, arena = P.arena(), till = d.cycle == 1 and clock.now() or nil }
	if not d.chests[#d.chests].till and not M.busy() and d.cycle <= 3 then M.start(#d.chests) end
	return n, #d.chests
end
--- What will come after the next win: shown on the page of the battle.
function M.next() return E.CYCLE[P.data.cycle % #E.CYCLE + 1] end

function M.start(i)
	local c = P.data.chests[i]
	if not c or c.till or M.busy() then return false end
	c.till = clock.now() + E.CHESTS[c.n].time
	return true
end
function M.skip_price(i)
	local st, left = M.state(i)
	return (st == "opening" or st == "closed") and E.skip_gems(left) or 0
end
function M.skip(i)
	if not P.pay("gems", M.skip_price(i)) then return false end
	P.data.chests[i].till = clock.now()
	return true
end
function M.ads_left()
	local s = P.data.skips
	if s.day ~= clock.day() then s.day, s.n = clock.day(), 0 end
	return math.max(0, E.AD_SKIPS_DAY - s.n)
end
--- A video was watched to the end.
function M.ad_skip(i)
	local c = P.data.chests[i]
	if not c then return false end
	if not c.till then
		if M.busy() then return false end
		M.start(i)
	end
	M.ads_left()
	P.data.skips.n = P.data.skips.n + 1
	c.till = c.till - E.AD_SKIP
	return true
end
function M.open(i)
	if M.state(i) ~= "ready" then return nil end
	local c = table.remove(P.data.chests, i)
	return rewards.chest(c.n, c.arena), c.n
end

function M.free_left() return math.max(0, P.data.free_at - clock.now()) end
function M.open_free()
	if M.free_left() > 0 then return nil end
	P.data.free_at = clock.now() + E.FREE_EVERY
	return rewards.chest(1, P.arena()), 1
end
return M
