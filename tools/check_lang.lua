-- The languages: same keys, same %s, every key used in the code exists.   luajit tools/check_lang.lua
package.path = "./Smash Arena/?.lua;" .. package.path
local P = "Smash Arena/"
local ru = dofile(P .. "src/data/lang/ru.lua")
local bad = 0
local function err(s) bad = bad + 1 print(s) end
-- the order is free: "10%%" is "%%10" in Turkish
local function marks(s) local t = {} for m in s:gmatch("%%.") do t[#t + 1] = m end table.sort(t) return table.concat(t) end
for _, c in ipairs({ "en", "tr", "es", "pt", "de" }) do
	local d = dofile(P .. "src/data/lang/" .. c .. ".lua")
	local miss = 0
	for k, v in pairs(ru) do
		if not d[k] then miss = miss + 1 if miss <= 5 then err(c .. ": no " .. k) end else
			local a, b = marks(v), marks(d[k])
			-- "10% " with a space is a percent sign in a text without numbers
			if a:gsub("%%[^s%%]", "") ~= b:gsub("%%[^s%%]", "") then err(c .. ": marks of " .. k) end
		end
	end
	if miss > 5 then err(c .. ": " .. miss .. " keys are missing") end
	for k in pairs(d) do if not ru[k] then err(c .. ": extra " .. k) end end
end
local need = {}
local function use(k, f) need[k] = f end
for _, f in ipairs({ "app/main.script", "src/ui/hud.lua", "src/ui/pages.lua", "src/ui/popups.lua", "src/ui/parts.lua", "src/game/lessons.lua" }) do
	local s = io.open(P .. f):read("*a")
	for k in s:gmatch('[^%w_]t%("([%w_]+)"[%),]') do use(k, f) end
end
for _, h in ipairs(require("src.data.heroes_db").list) do use("h_" .. h.key, "hero") use("a_" .. h.key, "hero") end
for _, r in ipairs({ "T", "F", "S", "H", "C", "R" }) do use("role_" .. r, "role") use("help_" .. r, "role") end
for _, a in ipairs(require("src.data.arenas_db").list) do use("ar_" .. a.id, "arena") use("ard_" .. a.id, "arena") end
local L, E = require("src.data.looks_db"), require("src.data.economy_db")
for k in pairs(L.by_id) do use(k, "look") end
for _, p in ipairs(E.PRODUCTS) do use("p_" .. p.id, "product") end
for _, c in ipairs(E.CHESTS) do use("chest_" .. c.id, "chest") end
for i = 1, 6 do use("league_" .. i, "league") end
for i = 1, 40 do use("name_" .. i, "name") end
for i = 1, 8 do use("hint_" .. i, "hint") end
for _, l in ipairs({ E.DAILY, E.WEEKLY }) do for _, q in ipairs(l) do use("q_" .. q.key, "task") end end
for _, a in ipairs(E.ACHIEVEMENTS) do use("ach_" .. a.id, "achievement") end
for _, k in ipairs({ "pull", "let", "more", "wall", "friend", "smash", "shoot" }) do use("lesson_" .. k, "lesson") end
for _, k in ipairs({ "execute", "dodge", "immune", "burn", "pois", "slow", "stun", "frog", "fall", "skip", "again", "reborn", "trap", "slam", "luck_power", "luck_shield", "luck_heal", "luck_speed" }) do use("w_" .. k, "word") end
for k, f in pairs(need) do if not ru[k] then err(f .. ": unknown key " .. k) end end
local n = 0 for _ in pairs(ru) do n = n + 1 end
print(n .. " keys, " .. bad .. " errors")
os.exit(bad == 0 and 0 or 1)
