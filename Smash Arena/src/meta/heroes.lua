-- Cards and levels of the heroes, the squad.
local H = require("src.data.heroes_db")
local E = require("src.data.economy_db")
local P = require("src.meta.profile")
local M = {}

function M.level(key) return P.data.lv[key] end
function M.has(key) return P.data.lv[key] ~= nil end
function M.cards(key) return P.data.cards[key] or 0 end
function M.total() local n = 0 for _ in pairs(P.data.lv) do n = n + 1 end return n end

--- Cards for the next step (to open the hero or to raise its level) and its price in gold; nil at the last level.
function M.need(key)
	local h = H.by_key[key]
	local lv = P.data.lv[key]
	if not lv then return E.UNLOCK[h.rarity], 0 end
	return E.copies(h.rarity, lv), E.price(h.rarity, lv)
end

--- wild: how many cards of any hero would be used.
function M.can(key)
	local h = H.by_key[key]
	local need, gold = M.need(key)
	if not need then return false, "max" end
	local have = M.cards(key)
	local wild = math.max(0, need - have)
	if have < need and P.data.wild[h.rarity] < wild then return false, "cards", need, gold, 0 end
	if P.data.gold < gold then return false, "gold", need, gold, wild end
	return true, nil, need, gold, wild
end

--- Opens the hero when there are enough cards: true when it is new.
function M.try_unlock(key)
	if P.data.lv[key] then return false end
	local need = E.UNLOCK[H.by_key[key].rarity]
	if M.cards(key) < need then return false end
	P.data.cards[key] = M.cards(key) - need
	P.data.lv[key] = 1
	P.top("heroes", M.total())
	return true
end

--- Cards of a hero: the ones over the last level turn into gold. Returns { new = opened now, gold = instead of cards }.
function M.give(key, n)
	local h = H.by_key[key]
	if P.data.lv[key] == H.MAX_LEVEL then
		local g = n * E.CARD_GOLD[h.rarity]
		P.data.gold = P.data.gold + g
		return { gold = g }
	end
	P.data.cards[key] = M.cards(key) + n
	return { new = M.try_unlock(key) }
end

--- The hero at once; a second time: cards for two such heroes.
function M.give_hero(key)
	if P.data.lv[key] then
		local n = E.UNLOCK[H.by_key[key].rarity] * 2
		local r = M.give(key, n)
		return { cards = n, gold = r.gold }
	end
	P.data.lv[key] = 1
	P.top("heroes", M.total())
	return { new = true }
end

--- Raises the level (or opens the hero with the help of wild cards).
function M.upgrade(key)
	local ok, why, need, gold, wild = M.can(key)
	if not ok then return false, why end
	local h = H.by_key[key]
	P.data.gold = P.data.gold - gold
	P.data.wild[h.rarity] = P.data.wild[h.rarity] - wild
	P.data.cards[key] = M.cards(key) - (need - wild)
	if P.data.lv[key] then
		P.data.lv[key] = P.data.lv[key] + 1
		P.top("top_level", P.data.lv[key])
	else
		P.data.lv[key] = 1
		P.top("heroes", M.total())
	end
	return true, P.data.lv[key]
end

function M.power(key) return H.power(H.by_key[key].id, P.data.lv[key] or 1) end
function M.squad_power() local n = 0 for _, k in ipairs(P.data.deck) do n = n + M.power(k) end return n end
function M.in_deck(key) for i, k in ipairs(P.data.deck) do if k == key then return i end end end
--- Puts the hero into a place of the squad; if it is there already, the two change places.
function M.set(slot, key)
	if not P.data.lv[key] then return false end
	local was = M.in_deck(key)
	if was then P.data.deck[was] = P.data.deck[slot] end
	P.data.deck[slot] = key
	return true
end
--- The four strongest.
function M.best()
	local l = {}
	for k in pairs(P.data.lv) do l[#l + 1] = k end
	table.sort(l, function(a, b) local x, y = M.power(a), M.power(b) if x ~= y then return x > y end return a < b end)
	for i = 1, 4 do P.data.deck[i] = l[i] end
end
--- Something can be raised or opened now.
function M.ready(key) return (M.can(key)) end
function M.ready_count()
	local n = 0
	for _, h in ipairs(H.list) do if M.ready(h.key) then n = n + 1 end end
	return n
end
return M
