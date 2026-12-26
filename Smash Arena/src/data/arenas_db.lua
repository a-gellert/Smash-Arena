-- Arenas: the shape of the walls and what stands inside. The player is at the bottom (y < 0), the enemy at the top.
-- x: -6..6, y: -9.2..9.2, a hero is a disc of radius about 1. Every arena is symmetrical for the two teams.
--
-- walls: { x1, y1, x2, y2, ... }; edges[i] is about the side from point i to point i + 1:
--   jelly / kicker: throws back faster, spikes: hurts, gap: no wall, whoever leaves falls out
-- things (damage is a share of the full health of the victim, so arenas are equally dangerous at all levels):
--   bumper  round, kicks everybody away          pillar  round, stands still
--   block   breaks after `hp` hits, comes back   barrel  explodes when touched, comes back
--   spikes  come out of the floor every other turn (group 0 / 1)
--   zone    mud: slows, lava: burns, heal: heals whoever stops there, ice is `drag` of the whole arena
--   belt    carries    saw  runs along a line    spinner  turning bar    orbit  pillars that go round
--   well    pulls to the middle (core: swallows)  portals  pairs
--   lane    fires across the arena every `every` turns: jet (flame) or cannon
-- wind, bolts: the storm. Moving things move only while somebody is moving: what you see when you aim is what you get.
local G = require("src.sim.geom")
local M = {}

local function box(w, h, c) return { -w, -h + c, -w + c, -h, w - c, -h, w, -h + c, w, h - c, w - c, h, -w + c, h, -w, h - c } end

M.list = {
	{ id = "training", trophies = 0, walls = box(6.0, 9.2, 2.3), things = {
		{ t = "bumper", x = 0, y = 0, r = 1.55, kick = 15, big = true },
	} },
	{ id = "forest", trophies = 100, walls = G.round_poly(6.1, 9.2, 24, 3.2, 0.5), things = {
		{ t = "zone", kind = "heal", x = 0, y = 0, r = 1.9, k = 0.10 },
		{ t = "bumper", x = -2.6, y = 2.9, r = 0.95, kick = 12 }, { t = "bumper", x = 2.6, y = -2.9, r = 0.95, kick = 12 },
		{ t = "bumper", x = 1.9, y = 4.4, r = 0.75, kick = 11 }, { t = "bumper", x = -1.9, y = -4.4, r = 0.75, kick = 11 },
		{ t = "zone", kind = "mud", x = 4.0, y = 1.9, r = 1.5 }, { t = "zone", kind = "mud", x = -4.0, y = -1.9, r = 1.5 },
	} },
	{ id = "crypt", trophies = 220, walls = { -6, -3.2, -6, -7.4, -4.4, -9.2, 4.4, -9.2, 6, -7.4, 6, -3.2, 5.0, -2.2, 5.0, 2.2, 6, 3.2, 6, 7.4, 4.4, 9.2, -4.4, 9.2, -6, 7.4, -6, 3.2, -5.0, 2.2, -5.0, -2.2 },
		edges = { [7] = { kind = "spikes", k = 0.05 }, [15] = { kind = "spikes", k = 0.05 } }, things = {
		{ t = "spikes", group = 0, x = -2.6, y = 0, w = 2.6, h = 2.4, k = 0.08 }, { t = "spikes", group = 0, x = 2.6, y = 0, w = 2.6, h = 2.4, k = 0.08 },
		{ t = "spikes", group = 1, x = 0, y = 3.0, w = 2.6, h = 2.4, k = 0.08 }, { t = "spikes", group = 1, x = 0, y = -3.0, w = 2.6, h = 2.4, k = 0.08 },
		{ t = "pillar", x = 0, y = 0, r = 0.8 },
	} },
	{ id = "dragon", trophies = 360, walls = { -5.4, -4.6, -5.0, -7.6, -2.8, -9.2, 2.8, -9.2, 5.0, -7.6, 5.4, -4.6, 6.2, 0, 5.4, 4.6, 5.0, 7.6, 2.8, 9.2, -2.8, 9.2, -5.0, 7.6, -5.4, 4.6, -6.2, 0 }, things = {
		{ t = "zone", kind = "lava", x = 0, y = 0, r = 2.1, k = 0.07 },
		{ t = "lane", kind = "jet", x = -5.6, y = 3.6, dx = 1, w = 1.9, len = 11.2, every = 4, phase = 1, k = 0.10 },
		{ t = "lane", kind = "jet", x = 5.6, y = -3.6, dx = -1, w = 1.9, len = 11.2, every = 4, phase = 3, k = 0.10 },
	} },
	{ id = "frost", trophies = 520, drag = 0.52, walls = G.round_poly(6.2, 9.2, 20, 2.35, 0.5), things = {
		{ t = "block", x = -4.4, y = 0, r = 0.92, hp = 2 }, { t = "block", x = -2.2, y = 0.5, r = 0.92, hp = 2 }, { t = "block", x = 0, y = 0, r = 1.05, hp = 3 },
		{ t = "block", x = 2.2, y = -0.5, r = 0.92, hp = 2 }, { t = "block", x = 4.4, y = 0, r = 0.92, hp = 2 },
	} },
	{ id = "pirates", trophies = 700, walls = { -5.7, -4.8, -2.4, -9.4, 2.4, -9.4, 5.7, -4.8, 5.7, 4.8, 2.4, 9.4, -2.4, 9.4, -5.7, 4.8 }, things = {
		{ t = "pillar", x = 0, y = 0, r = 0.75, mast = true },
		{ t = "barrel", x = -3.4, y = 0.9, r = 0.72, k = 0.13, boom = 3.0 }, { t = "barrel", x = 3.4, y = -0.9, r = 0.72, k = 0.13, boom = 3.0 },
		{ t = "barrel", x = 0.9, y = 3.1, r = 0.72, k = 0.13, boom = 3.0 }, { t = "barrel", x = -0.9, y = -3.1, r = 0.72, k = 0.13, boom = 3.0 },
		{ t = "lane", kind = "cannon", x = 5.7, y = 4.4, dx = -1, w = 1.5, len = 11.4, every = 6, phase = 2, k = 0.10, push = 13 },
		{ t = "lane", kind = "cannon", x = -5.7, y = -4.4, dx = 1, w = 1.5, len = 11.4, every = 6, phase = 5, k = 0.10, push = 13 },
	} },
	{ id = "factory", trophies = 900, walls = box(6.0, 9.2, 1.5), things = {
		{ t = "belt", x = -4.4, y = 0, w = 2.4, h = 11.0, ay = 1 }, { t = "belt", x = 4.4, y = 0, w = 2.4, h = 11.0, ay = -1 },
		{ t = "saw", x = 0, y = 0, dx = 2.6, dy = 0, r = 0.95, speed = 1.5, k = 0.08 },
		{ t = "pillar", x = 0, y = 4.2, r = 0.7 }, { t = "pillar", x = 0, y = -4.2, r = 0.7 },
	} },
	{ id = "candy", trophies = 1120, wall = { kind = "jelly", e = 1.22 }, walls = { -5.0, 0, -6.0, -3.6, -5.6, -7.2, -3.4, -9.2, 3.4, -9.2, 5.6, -7.2, 6.0, -3.6, 5.0, 0, 6.0, 3.6, 5.6, 7.2, 3.4, 9.2, -3.4, 9.2, -5.6, 7.2, -6.0, 3.6 }, things = {
		{ t = "bumper", x = 0, y = 0, r = 1.15, kick = 9, donut = true },
		{ t = "zone", kind = "mud", x = -2.9, y = 2.7, r = 1.45, caramel = true }, { t = "zone", kind = "mud", x = 2.9, y = -2.7, r = 1.45, caramel = true },
		{ t = "block", x = 2.6, y = 2.6, r = 0.7, hp = 1, cake = 0.10 }, { t = "block", x = -2.6, y = -2.6, r = 0.7, hp = 1, cake = 0.10 },
		{ t = "block", x = -4.35, y = 0, r = 0.7, hp = 1, cake = 0.10 }, { t = "block", x = 4.35, y = 0, r = 0.7, hp = 1, cake = 0.10 },
	} },
	{ id = "desert", trophies = 1360, walls = { -4.6, -2.0, -6.0, -3.4, -6.0, -7.6, -4.2, -9.2, 4.2, -9.2, 6.0, -7.6, 6.0, -3.4, 4.6, -2.0, 4.6, 2.0, 6.0, 3.4, 6.0, 7.6, 4.2, 9.2, -4.2, 9.2, -6.0, 7.6, -6.0, 3.4, -4.6, 2.0 }, things = {
		{ t = "well", x = 0, y = 0, r = 3.9, g = 15, sand = true },
		{ t = "zone", kind = "mud", x = 0, y = 0, r = 1.3, sand = true },
		{ t = "orbit", x = 0, y = 0, R = 3.0, n = 3, r = 0.62, speed = 0.55 },
	} },
	{ id = "storm", trophies = 1620, wind = 7, bolts = 2, bolt_k = 0.11, walls = { -6, -3.0, -6, -7.2, -4.0, -9.2, 4.0, -9.2, 6, -7.2, 6, -3.0, 6, 3.0, 6, 7.2, 4.0, 9.2, -4.0, 9.2, -6, 7.2, -6, 3.0 },
		edges = { [6] = { kind = "gap" }, [12] = { kind = "gap" } }, fall = 0.22, things = {
		{ t = "pillar", x = 0, y = 0, r = 0.95 },
	} },
	{ id = "space", trophies = 1900, walls = G.round_poly(6.2, 9.2, 12, 2.6, 0.5), things = {
		{ t = "well", x = 0, y = 0, r = 4.2, g = 13, core = 0.85, k = 0.11 },
		{ t = "portal", x = -4.1, y = 3.4, x2 = 4.1, y2 = -3.4, r = 0.95, n = 1 }, { t = "portal", x = 4.1, y = 3.4, x2 = -4.1, y2 = -3.4, r = 0.95, n = 2 },
	} },
	{ id = "neon", trophies = 2200, walls = { -6, -5.4, -4.6, -8.2, -2.2, -9.3, 2.2, -9.3, 4.6, -8.2, 6, -5.4, 6, -1.8, 6, 1.8, 6, 5.4, 4.6, 8.2, 2.2, 9.3, -2.2, 9.3, -4.6, 8.2, -6, 5.4, -6, 1.8, -6, -1.8 },
		edges = { [7] = { kind = "kicker", e = 1.6 }, [15] = { kind = "kicker", e = 1.6 } }, things = {
		{ t = "spinner", x = 0, y = 0, len = 4.6, w = 0.5, speed = 1.5, kick = 5 },
		{ t = "bumper", x = -5.7, y = 3.6, r = 0.95, kick = 14 }, { t = "bumper", x = 5.7, y = 3.6, r = 0.95, kick = 14 }, { t = "bumper", x = 0, y = 4.3, r = 0.8, kick = 13 },
		{ t = "bumper", x = -5.7, y = -3.6, r = 0.95, kick = 14 }, { t = "bumper", x = 5.7, y = -3.6, r = 0.95, kick = 14 }, { t = "bumper", x = 0, y = -4.3, r = 0.8, kick = 13 },
	} },
}

M.by_id = {}
for i, a in ipairs(M.list) do a.n = i M.by_id[a.id] = a end

-- where the heroes of a team stand: the player's side, the enemy gets the same turned by 180 degrees
M.spots = {
	[1] = { { 0, -6.8 } },
	[2] = { { -1.9, -6.6 }, { 1.9, -6.6 } },
	[3] = { { 0, -7.6 }, { -3.0, -6.0 }, { 3.0, -6.0 } },
	[4] = { { -1.6, -7.8 }, { 1.6, -7.8 }, { -3.6, -5.9 }, { 3.6, -5.9 } },
}

--- The arena of a player by the best result.
function M.open_count(best)
	local n = 1
	for i, a in ipairs(M.list) do if best >= a.trophies then n = i end end
	return n
end

return M
