-- Portraits of the heroes and views of the arenas for the interface: JPEG sheets, ten times lighter than an atlas of the engine.
local M = {}
local SHEETS = { heroes = { file = "/art/photos/heroes.jpg", map = require("src.data.gen.photos"), pre = "h_" }, arenas = { file = "/art/photos/arenas.jpg", map = require("src.data.gen.views"), pre = "a_" } }

--- Gives the pictures to the interface under the names "heroes" and "arenas". Call it from a script of a game object.
function M.load(gui_url)
	for name, q in pairs(SHEETS) do
		local data = sys.load_resource(q.file)
		local img = data and image.load_buffer(data, { flip_vertically = true })
		if not img then print("ERROR: no picture " .. q.file) return end
		local m = q.map
		local tex = resource.create_texture("/" .. name .. ".texturec", { type = graphics.TEXTURE_TYPE_2D, width = img.width, height = img.height, format = img.type == image.TYPE_RGBA and graphics.TEXTURE_FORMAT_RGBA or graphics.TEXTURE_FORMAT_RGB }, img.buffer)
		local anims, geo = {}, {}
		for key, p in pairs(m) do
			if type(p) == "table" then
				local x, y, w, h = p[1], p[2], m.cw, m.ch
				local n = #geo + 1
				geo[n] = { id = q.pre .. key, vertices = { 0, 0, 0, h, w, h, w, 0 }, uvs = { x, y, x, y + h, x + w, y + h, x + w, y }, indices = { 0, 1, 2, 0, 2, 3 } }
				anims[n] = { id = q.pre .. key, width = w, height = h, frame_start = n, frame_end = n + 1, playback = go.PLAYBACK_NONE, fps = 1 }
			end
		end
		local set = resource.create_atlas("/" .. name .. ".texturesetc", { texture = tex, animations = anims, geometries = geo })
		go.set(gui_url, "textures", set, { key = name })
	end
end
return M
