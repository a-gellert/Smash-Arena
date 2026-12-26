-- Light and colours of the places. back: what is behind the edge of the picture, air: src/view/fx.lua, music: a set of the audio.
-- amb_sky[4]: a lamp by the camera, heroes shine in dark places too.
local function c(h, k) k = k or 1 return { tonumber(h:sub(1, 2), 16) / 255 * k, tonumber(h:sub(3, 4), 16) / 255 * k, tonumber(h:sub(5, 6), 16) / 255 * k, 1 } end
local function w(v, q) v[4] = q return v end
local M = {}
local function add(id, t)
	M[id] = { id = id, sun_dir = t.sun or { -0.42, 0.74, 0.52 }, sun_color = t.light or { 1, 0.93, 0.80 }, back = c(t.back), sky_top = c(t.top or "2a62e8"), sky_mid = c(t.mid or "8cc8ff"),
		amb_sky = w(c(t.amb or "a8c4ff"), t.lamp or 0.22), amb_ground = c(t.ground or "a08870"), air = t.air, music = t.music, tint = c(t.tint or "ffffff"), dust = c(t.dust or "e8dcc0") }
end
add("training", { back = "6fae45", air = "air_dust", music = "day", ground = "b09060" })
add("forest", { back = "3f7a34", air = "air_leaf", music = "day", light = { 1, 0.95, 0.72 }, ground = "7a9a58", dust = "b8e08a" })
add("crypt", { back = "232a44", air = "air_soul", music = "night", light = { 0.80, 0.86, 1.0 }, top = "2a3488", mid = "7a88d8", amb = "8a98e8", lamp = 0.30, ground = "4a4a70", dust = "9aa8d8" })
add("dragon", { back = "8a2410", air = "air_ember", music = "battle", light = { 1.0, 0.82, 0.62 }, top = "5a2430", mid = "ff9a5a", amb = "d89a98", lamp = 0.26, ground = "c0602c", dust = "8a6a6a" })
add("frost", { back = "d8e6fa", air = "air_snow", music = "night", light = { 1.0, 0.92, 0.90 }, top = "3a78e8", mid = "bfe4ff", amb = "b8ccff", ground = "8ab8e0", dust = "ffffff" })
add("pirates", { back = "1a86bc", air = "air_sea", music = "day", light = { 1.0, 0.93, 0.76 }, ground = "a87848", dust = "e8d8b8" })
add("factory", { back = "3c4458", air = "air_spark", music = "battle", light = { 1.0, 0.94, 0.82 }, top = "3a5a9a", mid = "a8bcd8", ground = "70748a", dust = "a8b0c0" })
add("candy", { back = "f0a8cc", air = "air_sugar", music = "day", light = { 1.0, 0.95, 0.88 }, top = "6a7af0", mid = "ffc8e8", amb = "d8c4ff", ground = "e0a0b8", dust = "ffe8f4" })
add("desert", { back = "e2bc78", air = "air_sand", music = "battle", light = { 1.0, 0.92, 0.70 }, ground = "d0a060", dust = "f0d8a0" })
add("storm", { back = "3c4a94", air = "air_rain", music = "battle", light = { 0.95, 0.95, 1.0 }, top = "2a3a9a", mid = "9ab0f0", amb = "a0b0f8", lamp = 0.27, ground = "6068a0", dust = "c8d4ff" })
add("space", { back = "0c0a26", air = "air_star", music = "night", light = { 0.95, 0.92, 1.0 }, top = "2a1a80", mid = "8a7af0", amb = "9a8cf8", lamp = 0.30, ground = "4a3c80", dust = "b8a8ff" })
add("neon", { back = "120c32", air = "air_neon", music = "battle", light = { 0.85, 0.85, 1.0 }, top = "2a1070", mid = "d070ff", amb = "9a80ff", lamp = 0.30, ground = "50308a", dust = "c8a0ff" })
add("menu", { back = "2a1f6a", light = { 1, 0.95, 0.86 }, top = "3a4ae8", mid = "b8a8ff", amb = "b8b8ff", lamp = 0.26, ground = "6a5aa8" })
return M
