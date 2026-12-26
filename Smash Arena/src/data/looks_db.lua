-- What a player can put on the squad: the colour of the stand and the ribbon behind a shot. price in gems; from: where else it comes from.
local M = {}
local function c(h) return { tonumber(h:sub(1, 2), 16) / 255, tonumber(h:sub(3, 4), 16) / 255, tonumber(h:sub(5, 6), 16) / 255 } end
M.stands = {
	{ id = "s_wood", c = c("c98a4a") }, { id = "s_silver", c = c("d8e0ee"), price = 60 }, { id = "s_mint", c = c("5ce0b0"), price = 80 }, { id = "s_coral", c = c("ff7a5a"), price = 80 },
	{ id = "s_violet", c = c("9a5cff"), price = 120 }, { id = "s_gold", c = c("ffc62a"), price = 200 }, { id = "s_night", c = c("2a2f5a"), from = "pass" }, { id = "s_ruby", c = c("e8204a"), from = "league" },
}
M.trails = {
	{ id = "t_own" }, { id = "t_white", c = c("ffffff"), price = 60 }, { id = "t_fire", c = c("ff7a1a"), price = 90 }, { id = "t_ice", c = c("6adcff"), price = 90 },
	{ id = "t_toxic", c = c("9cff3a"), price = 120 }, { id = "t_pink", c = c("ff6ad0"), price = 120 }, { id = "t_rainbow", rainbow = true, from = "pass" }, { id = "t_star", c = c("ffe46a"), stars = true, from = "league" },
}
M.by_id = {}
for k, l in pairs({ stand = M.stands, trail = M.trails }) do for i, q in ipairs(l) do q.n, q.kind = i, k M.by_id[q.id] = q end end
M.enemy_stand = c("8a6a58")
return M
