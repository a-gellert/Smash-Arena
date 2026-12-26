-- Shapes of the arenas for the Blender scripts: luajit tools/arenas.lua -> tools/blender/arenas.json
package.path = "Smash Arena/?.lua;" .. package.path
local A = require("src.data.arenas_db")
local function js(v)
	local t = type(v)
	if t == "table" then
		local o = {}
		if #v > 0 then for i, x in ipairs(v) do o[i] = js(x) end return "[" .. table.concat(o, ",") .. "]" end
		for k, x in pairs(v) do o[#o + 1] = ('"%s":%s'):format(tostring(k), js(x)) end
		table.sort(o)
		return "{" .. table.concat(o, ",") .. "}"
	elseif t == "string" then return '"' .. v .. '"'
	elseif t == "number" then return ("%.5g"):format(v) end
	return tostring(v)
end
local out = {}
for _, a in ipairs(A.list) do
	local e = {}
	for k, v in pairs(a.edges or {}) do e[tostring(k)] = v end
	out[a.id] = { walls = a.walls, edges = e, wall = a.wall, things = a.things }
end
local f = io.open("tools/blender/arenas.json", "w")
f:write(js(out), "\n")
f:close()
