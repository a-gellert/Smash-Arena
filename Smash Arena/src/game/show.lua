-- Turns what has happened in the battle into light, sound and shaking. One place decides how strong everything feels.
local F = require("src.view.field")
local cam = require("src.view.cam")
local fx = require("src.view.fx")
local world = require("src.view.world")
local units = require("src.view.units")
local models = require("src.view.models")
local themes = require("src.data.themes_db")
local audio = require("src.platform.audio")
local app = require("src.app")
local M = {}
local v3, v4 = vmath.vector3, vmath.vector4
local min, max, sqrt, abs, sin, pi = math.min, math.max, math.sqrt, math.abs, math.sin, math.pi

local WHITE, GOLD, RED, GREEN, BLUE, FIRE = v4(1, 1, 1, 1), v4(1, 0.82, 0.25, 1), v4(1, 0.30, 0.25, 1), v4(0.45, 1, 0.50, 1), v4(0.45, 0.80, 1, 1), v4(1, 0.52, 0.12, 1)
local VIOLET, LIME = v4(0.75, 0.45, 1, 1), v4(0.75, 1, 0.35, 1)
local drops, G, B, tempo = {}, nil, nil, 0
local DROP = { cake = "cake", trap = "trap", turret = "turret" }

function M.start(fight)
	M.stop()
	G, B = fight, fight.B
		tempo = 0
	M.dust = nil
end

local function U(n) return units.list[n] end
local function snd(name, speed, gain) audio.play(name, speed, gain) end
local function num(n, v, kind) app.tell("num", n, v, kind) end

local E = {}
function E.launch(e)
	local u = U(e.u)
	u:kick(e.dx, e.dy, 1.4)
	u:attack()
	fx.play("dust", u.x - e.dx * 0.6, u.y - e.dy * 0.6, 0.3, 1.1, themes[world.id] and M.dust_color())
	fx.wave(u.x, u.y, 2.0, e.smash and FIRE or WHITE, 0.35, 0.5)
	if e.smash then
		fx.play("boom", u.x, u.y, 0.6, 0.55)
		cam.shake(0.55) cam.punch(1)
		snd("smash", 1, 1)
		app.tell("smash", e.u)
	else snd("launch", 0.85 + e.v / 90, 0.35 + e.v / 60) end
	tempo = 0
end
function M.dust_color()
	if not M.dust then local d = themes[world.id].dust M.dust = v4(d[1], d[2], d[3], 1) end
	return M.dust
end

function E.hit(e)
	local a, b = U(e.u), U(e.v)
	local k = min(1, e.s / 24)
	local c = units.color[B.units[e.u].key]
	a:attack()
	b:hit(e.nx, e.ny, 0.5 + 0.8 * k)
	b:hop(1.5 + 4 * k)
	tempo = tempo + 1
	local h = 0.95
	if e.big then
		fx.play("hit_big", e.x, e.y, h, 0.75 + 0.45 * k)
		fx.crack(b.x, b.y, 1.7 + k)
		fx.wave(e.x, e.y, 2.6 + 2.2 * k, e.smash and FIRE or c, 0.42, 0.35)
	else
		fx.play("hit", e.x, e.y, h, 0.8 + 0.6 * k)
		fx.wave(e.x, e.y, 1.6 + 1.6 * k, c, 0.32, 0.4)
	end
	fx.play("slash", e.x, e.y, h + 0.1, 0.55 + 0.4 * k, v4(c.x * 0.5 + 0.5, c.y * 0.5 + 0.5, c.z * 0.5 + 0.5, 0.9))
	fx.glow(e.x, e.y, 2.4 + 2 * k, c, 0.22)
	-- the first blows of a shot are heavy, a long row of them must not hold the time
	G.stop_time((e.smash and 0.13 or e.big and 0.085 or 0.03 + 0.03 * k) * max(0.15, min(1, 1.45 - 0.15 * e.combo)))
	cam.shake(0.22 + 0.40 * k + (e.smash and 0.3 or 0))
	cam.punch(0.35 + 0.65 * k)
	snd(e.big and "hit_big" or "hit", 0.92 + 0.05 * min(8, e.combo), 0.55 + 0.45 * k)
	if e.combo >= 2 then app.tell("combo", e.combo, B.units[e.u].team) if e.combo >= 2 then snd("combo", 0.85 + 0.09 * min(9, e.combo), 0.5) end end
	if B.units[e.u].team == 1 then G.S.stats.combo = max(G.S.stats.combo, e.combo) end
	app.tell("buzz", e.big and 30 or 12)
end

local TRAP = { spikes = true, lava = true, jet = true, cannon = true, saw = true, thunder = true, blast = true, boom = true }
local DMG = { burn = FIRE, fire = FIRE, lava = FIRE, jet = FIRE, pois = LIME, zap = BLUE, thunder = BLUE, blast = FIRE, boom = FIRE, gloom = VIOLET }
function E.dmg(e)
	local u = U(e.u)
	local q = B.units[e.u]
	num(e.u, e.v, e.k == "hit" and (e.v >= q.max * 0.28 and "big" or "hit") or (e.k == "pois" and "pois" or (DMG[e.k] == FIRE and "fire") or "chip"))
	if e.k ~= "hit" then
		u:hit(e.nx or 0, e.ny or 0, 0.45)
		if e.k == "burn" then fx.play("flame", u.x, u.y, 0.8, 0.8) snd("burn", 1, 0.5)
		elseif e.k == "pois" then fx.play("poison", u.x, u.y, 1.0, 0.8) snd("poison", 1, 0.5)
		elseif e.k == "zap" then fx.play("zap", u.x, u.y, 1.0, 0.9)
		elseif e.k == "spikes" then fx.play("hit", u.x, u.y, 0.7, 0.9) snd("spikes", 1, 0.8) cam.shake(0.25)
		elseif e.k == "lava" then fx.play("lava", u.x, u.y, 0.5, 1) snd("burn", 0.9, 0.8) cam.shake(0.2)
		elseif e.k == "jet" then fx.play("flame", u.x, u.y, 0.8, 1.2)
		elseif e.k == "cannon" then fx.play("boom", u.x, u.y, 0.6, 0.6) snd("boom", 1.15, 0.7) cam.shake(0.45)
		elseif e.k == "saw" then fx.play("wall", u.x, u.y, 0.6, 2) snd("saw", 1, 0.8) cam.shake(0.25)
		elseif e.k == "thunder" then fx.play("zap", u.x, u.y, 1.0, 1.3)
		elseif e.k == "slam" then fx.play("hit_big", u.x, u.y, 0.8, 0.8) cam.shake(0.45)
		elseif e.k == "domino" then fx.play("hit", u.x, u.y, 0.8, 0.7)
		elseif e.k == "thorn" then fx.play("burst", u.x, u.y, 0.8, 0.8, units.color.cactus)
		elseif e.k == "arrow" or e.k == "ball" or e.k == "turret" or e.k == "shot" then fx.play("hit", u.x, u.y, 0.9, 0.8) snd("hit", 1.2, 0.5) cam.shake(0.15) end
	end
	if e.src and B.units[e.src].team == 1 and q.team == 2 then G.S.stats.best = max(G.S.stats.best, e.v) end
	if q.team == 2 and TRAP[e.k] then G.S.stats.trap = G.S.stats.trap + 1 end
end

function E.block(e)
	local u = U(e.u)
	fx.play("block", u.x, u.y, 1.0, e.gone and 1.5 or 1)
	num(e.u, e.v, "block")
	snd(e.gone and "shield_break" or "block", 1, 0.7)
end
function E.heal(e)
	local u = U(e.u)
	num(e.u, e.v, "heal")
	fx.play(e.why == "leech" and "leech" or "heal", u.x, u.y, 0.8, 1)
	u:squeeze(-3)
	snd("heal", 1, 0.55)
end
function E.shield(e)
	local u = U(e.u)
	fx.play("shield", u.x, u.y, 1.0, 1)
	u:squeeze(-2)
	snd("shield", 1, 0.6)
	num(e.u, e.v, "shield")
end

local WALL = { jelly = "jelly", kicker = "bump", saw = "saw", bar = "bump", spikes = "spikes" }
function E.wall(e)
	local u = U(e.u)
	local k = min(1, e.s / 26)
	local wx, wy = -e.nx, -e.ny
	u:kick(wx, wy, 0.35 + 0.5 * k)
	u:squeeze(2 + 4 * k)
	local x, y = e.x, e.y
	if e.k == "jelly" then fx.play("burst", x, y, 0.6, 0.7 + 0.5 * k, v4(1, 0.65, 0.88, 1)) fx.wave(x, y, 1.8, v4(1, 0.75, 0.92, 1), 0.4)
	elseif e.k == "kicker" or e.k == "bar" then fx.play("bump", x, y, 0.7, 0.8) fx.wave(x, y, 2.6, GOLD, 0.35) cam.punch(0.5)
	else fx.play("wall", x, y, 0.5, 0.8 + 0.9 * k) if k > 0.45 then fx.wave(x, y, 1.0 + 1.2 * k, M.dust_color(), 0.25) end end
	if e.i then world.bump(e.i, 0.6 + 0.4 * k) end
	cam.shake(0.08 + 0.26 * k * k)
	snd(WALL[e.k] or "wall", 0.88 + 0.35 * k, 0.25 + 0.6 * k)
	if k > 0.6 then app.tell("buzz", 8) end
end
function E.bump(e)
	local u = U(e.u)
	world.bump(e.i, 1)
	local dx, dy = u.x - e.x, u.y - e.y
	local d = sqrt(dx * dx + dy * dy) + 1e-6
	u:kick(dx / d, dy / d, 0.8)
	u:hop(3)
	fx.play("bump", e.x + dx / d * 1.1, e.y + dy / d * 1.1, 0.7, 0.85)
	fx.wave(e.x, e.y, 3.2, GOLD, 0.40)
	cam.shake(0.26) cam.punch(0.4)
	tempo = tempo + 1
	snd("bump", 0.9 + 0.07 * min(8, tempo), 0.8)
end

local ROLE = { T = BLUE, F = FIRE, S = GOLD, H = GREEN, C = v4(0.5, 0.9, 1, 1), R = LIME }
function E.assist(e)
	local a, b = U(e.u), U(e.v)
	local c = ROLE[e.k]
	b:squeeze(-5) b:hop(4) b:attack()
	fx.play("burst", b.x, b.y, 0.9, 1.1, c)
	fx.wave(b.x, b.y, 2.4, c, 0.4)
	fx.beam(b.x, b.y, a.x, a.y, c, 0.3, 0.4, 0.4)
	app.tell("assist", e.v, e.k)
	if B.units[e.v].team == 1 then G.S.stats.assist = G.S.stats.assist + 1 end
	snd("assist", 0.95 + 0.05 * e.v, 0.6)
end

function E.die(e)
	local u = U(e.u)
	local q = B.units[e.u]
	local c = units.color[q.key]
	fx.play("die", u.x, u.y, 0.9, 1.05, c)
	fx.wave(u.x, u.y, 4.5, c, 0.5, 0.3)
	fx.glow(u.x, u.y, 5, c, 0.4)
	fx.scorch(u.x, u.y, 1.7)
	u:die(e.nx, e.ny, e.last)
	cam.shake(e.last and 0.9 or 0.6) cam.punch(1)
	snd("ko", 1, 1)
	if q.team == 2 then G.S.stats.kos = G.S.stats.kos + 1 end
	app.tell("die", e.u)
	app.tell("buzz", 45)
	if e.last then
		local wx, wz = F.xz(u.x, u.y)
		cam.focus(wx, wz, 0.85)
		G.slow(0.22, 0.95)
		snd("final", 1, 1)
		app.tell("last", q.team)
	else G.stop_time(0.10) end
end

function E.text(e)
	app.tell("word", e.u, e.k)
	if e.k == "execute" then local u = U(e.u) fx.play("slash", u.x, u.y, 1.2, 1.4, units.color.reaper) snd("slash", 0.8, 0.8) end
end
local ST = { burn = "flame", pois = "poison", slow = "ice", stun = "sparkle", frog = "magic" }
function E.status(e)
	local u = U(e.u)
	fx.play(ST[e.k], u.x, u.y, 0.9, 0.9)
	app.tell("word", e.u, e.k)
	snd(({ burn = "burn", pois = "poison", slow = "freeze", stun = "stun", frog = "magic" })[e.k], 1, 0.6)
end

function E.wave(e)
	local c = e.k == "quake" and M.dust_color() or e.k == "bloom" and GREEN or e.k == "pull" and VIOLET or e.k == "blast" and FIRE or e.team == 1 and BLUE or RED
	if e.k == "quake" then fx.play("quake", e.x, e.y, 0.2, 1.1, c) fx.crack(e.x, e.y, 2.6) cam.shake(0.6) snd("quake", 1, 0.9)
	elseif e.k == "bloom" then fx.play("bloom", e.x, e.y, 0.7, 1.4) snd("bloom", 1, 0.7)
	elseif e.k == "pull" then snd("magnet", 1, 0.8) fx.flat({ kind = 11, x = e.x, y = e.y, h = 0.12, r0 = e.r, r1 = 0.4, life = 0.5, c = c, a = 1, w = 0.5 }) cam.shake(0.3)
	elseif e.k == "blast" then fx.play("boom", e.x, e.y, 0.7, 0.8) fx.scorch(e.x, e.y, 2.2) cam.shake(0.7) snd("boom", 1, 0.9) end
	if e.k ~= "pull" then fx.wave(e.x, e.y, e.r + 0.6, c, 0.5, 0.45) end
end
function E.bolt(e)
	local u, v = U(e.u), U(e.v)
	local c = e.k == "ball" and nil or e.k == "arrow" and units.color.archer or units.TEAM[B.units[e.u].team]
	fx.missile(e.k, e.x, e.y, v.x, v.y, e.time, c, e.k == "arrow" and 1.3 or 0.7)
	if e.k == "arrow" then u:attack() snd("bow", 1, 0.7) elseif e.k == "ball" then fx.play("dust", e.x, e.y, 0.8, 0.8, WHITE) snd("cannon", 1, 0.7) else snd("shot", 1, 0.5) end
end
function E.beam(e) local u, v = U(e.u), U(e.v) fx.beam(u.x, u.y, v.x, v.y, v4(0.45, 0.85, 1, 1), 0.4, 0.55, 0.6) snd("freeze", 1.2, 0.5) end
function E.zap(e) local u, v = U(e.a), U(e.b) fx.beam(u.x, u.y, v.x, v.y, v4(0.55, 0.80, 1, 1), 0.32, 0.9, 1.8, 1.1) snd("zap", 1, 0.7) cam.shake(0.2) end
function E.boom(e)
	if e.i then world.gone(e.i) end
	fx.play("boom", e.x, e.y, 0.7, 1.05)
	fx.wave(e.x, e.y, e.r + 0.8, FIRE, 0.45, 0.5)
	fx.glow(e.x, e.y, e.r * 1.6, FIRE, 0.5)
	fx.scorch(e.x, e.y, e.r * 0.75)
	cam.shake(0.8) cam.punch(1)
	G.stop_time(0.05)
	snd("boom", 1, 1)
	app.tell("buzz", 40)
end
function E.chip(e) world.bump(e.i, 1) local d = world.thing(e.i).d fx.play(d.cake and "crumbs" or "chip", e.x, e.y, 0.7, 1) snd(d.cake and "jelly" or "ice", 1.2, 0.5) end
function E.crack(e) world.gone(e.i) local d = world.thing(e.i).d fx.play(d.cake and "crumbs" or "ice", e.x, e.y, 0.7, 1.2) cam.shake(0.3) snd(d.cake and "crumbs" or "ice_break", 1, 0.9) end
function E.grow(e) world.grow(e.i) local d = world.thing(e.i).d fx.play("spawn", d.x, d.y, 0.5, 0.8, WHITE) end
function E.stab(e) end
function E.port(e)
	local u = U(e.u)
	for i, p in ipairs({ { e.x, e.y }, { e.x2, e.y2 } }) do fx.play("magic", p[1], p[2], 0.7, 1.2) fx.wave(p[1], p[2], 2.4, i == 1 and GOLD or BLUE, 0.4) end
	u:squeeze(-6)
	snd("portal", 1, 0.8)
end
function E.fall(e)
	if B.units[e.u].team == 2 then G.S.stats.trap = G.S.stats.trap + 1 end
	U(e.u):fall(e.k)
	if e.k == "hole" then fx.play("magic", e.x, e.y, 0.5, 1.4) end
	snd("fall", 1, 0.9)
	cam.shake(0.2)
	app.tell("word", e.u, "fall")
end
function E.back(e) U(e.u):back() end
function E.lane(e)
	local q = world.thing(e.i)
	local d = q.d
	world.bump(e.i, 1)
	local x1 = d.x + d.dx * d.len
	if d.kind == "jet" then
		fx.beam(d.x + d.dx * 0.6, d.y, x1, d.y, v4(1, 0.45, 0.08, 1), 0.75, 1.15, 1.3, 0.9)
		for n = 0, 7 do fx.wait(n * 0.05, function() fx.play("flame", d.x + d.dx * (1 + n * 1.45), d.y, 0.8, 1.35) end) end
		snd("fire", 1, 1)
	else
		fx.play("boom", d.x + d.dx * 0.6, d.y, 0.8, 0.4)
		fx.missile("ball", d.x + d.dx * 0.8, d.y, x1, d.y, d.len * 0.03 + 0.1, nil, 0.15, function() fx.play("boom", x1, d.y, 0.5, 0.5) snd("boom", 1.1, 0.7) cam.shake(0.4) end)
		snd("cannon", 0.9, 1)
	end
	cam.shake(0.5)
end
function E.carry(e) local u = U(e.u) u:squeeze(2) end
function E.strike(e)
	fx.wave(e.x, e.y, e.r + 1, BLUE, 0.4, 0.6)
	fx.play("strike", e.x, e.y, 0.8, 1)
	fx.glow(e.x, e.y, 4, BLUE, 0.4)
	fx.scorch(e.x, e.y, 1.5)
	-- the bolt itself: from the sky to the floor, as it is seen by the camera
	local wx, wz = F.xz(e.x, e.y)
	fx.bolt(wx, wz)
	cam.shake(0.6)
	snd("thunder", 1, 1)
	app.tell("flash", 0.5)
end
function E.spikes(e) if e.on then local d = world.thing(e.i).d fx.play("dust", d.x, d.y, 0.2, 0.9, M.dust_color()) snd("blade", 1, 0.35) end end
function E.weather() world.danger(B) app.tell("wind", B.wind_x, B.wind_y) end
function E.turn(e)
	G.turn()
	world.danger(B)
	local u = U(e.u)
	u:squeeze(-4)
	u:hop(4)
	app.tell("turn", e.team, e.u, e.round)
	if e.team == 1 then snd("turn", 1, 0.45) end
end
function E.skip(e) app.tell("word", e.u, "skip") snd("stun", 1, 0.6) local u = U(e.u) fx.play("sparkle", u.x, u.y, 2, 1) end
function E.again(e) G.turn() local u = U(e.u) fx.play("spawn", u.x, u.y, 0.6, 1.2, units.color.chrono) app.tell("word", e.u, "again") app.tell("turn", B.team, e.u, B.round) snd("again", 1, 0.8) end
function E.over(e) end

local CAST = { chrono = "again", necromancer = "bones", magnet = "magnet", druid = "bloom", witch = "magic", robot = "shield", cook = "pop", hunter = "blade" }
function E.cast(e)
	local u = U(e.u)
	local c = units.color[B.units[e.u].key]
	u:attack() u:hop(4)
	fx.play("burst", u.x, u.y, 0.9, 1.2, c)
	fx.wave(u.x, u.y, 2.2, c, 0.4)
	app.tell("cast", e.u)
	if e.k == "viking" or e.k == "minotaur" then cam.shake(0.3) end
	snd(CAST[e.k] or "cast", 1, 0.5)
end
function E.coin(e) local u = U(e.u) fx.play("coins", u.x, u.y, 1, 1) app.tell("num", e.u, e.v, "coin") snd("coin", 1, 0.6) end
function E.charge(e) local u = U(e.u) fx.play("burst", u.x, u.y, 0.8, 0.8, units.color.ninja) snd("charge", 0.8 + e.v * 0.2, 0.5) end
function E.luck(e) local u = U(e.u) fx.play("confetti", u.x, u.y, 1, 0.45) app.tell("word", e.u, "luck_" .. e.k) snd("luck", 1, 0.7) end

function E.drop(e)
	if e.k == "fire" then
		local f = factory.create("/fx#loop", F.at(e.x, e.y, 0.4), cam.state.rot)
		particlefx.play(msg.url(nil, f, "l_fire"))
		drops[e.n] = { f = f, fx = e.x, fy = e.y }
		drops[e.n].s = world.disc(12, e.x, e.y, 0.06, 1.5, nil, v4(1, 0.4, 0.08, 0.6), 0, 1, 0, true)
		drops[e.n].light = true
		return
	end
	local o = models.new(DROP[e.k])
	go.set_position(F.at(e.x, e.y), o.id)
	go.set_scale(v3(0.01), o.id)
	models.paint(o, units.TEAM[e.team], units.TEAM[e.team])
	drops[e.n] = { o = o, t = 0, k = e.k, x = e.x, y = e.y, s = world.shade(e.x, e.y, e.k == "cake" and 0.9 or 0.75, 0.35) }
end
function E.undrop(e)
	local d = drops[e.n]
	if not d then return end
	drops[e.n] = nil
	if d.k == "cake" and e.why == "used" then fx.play("crumbs", d.x, d.y, 0.5, 0.9) end
	if d.f then particlefx.stop(msg.url(nil, d.f, "l_fire")) local f = d.f fx.wait(0.9, function() go.delete(f) end) end
	if d.light then models.give(d.s) else models.delete(d.o) models.delete(d.s) end
end
function E.snap(e) fx.play("hit", e.x, e.y, 0.4, 1.1) cam.shake(0.3) snd("blade", 0.8, 0.9) app.tell("word", e.u, "trap") end
function E.slam(e) app.tell("word", e.u, "slam") snd("hit_big", 0.8, 0.8) end
function E.knock(e)
	local k = min(1, e.s / 20)
	fx.play("wall", e.x, e.y, 0.8, 1 + k)
	U(e.a):kick(-e.nx, -e.ny, 0.4 * k) U(e.b):kick(e.nx, e.ny, 0.4 * k)
	snd("knock", 0.9 + 0.3 * k, 0.3 + 0.5 * k)
end
function E.spawn(e)
	local q = B.units[e.u]
	local own = U(e.by)
	local u = units.add(q, own and own.look)
	u:pop()
	fx.play(e.k == "bones" and "bones" or "spawn", q.x, q.y, 0.7, 1, units.color[q.key])
	snd(e.k == "bones" and "bones" or "spawn", 1, 0.8)
	app.tell("units")
end
function E.reborn(e)
	local u = U(e.u)
	if u.dead or u.gone then u:revive() end
	fx.play("flame", u.x, u.y, 0.8, 2)
	fx.play("spawn", u.x, u.y, 0.6, 1.4, GOLD)
	fx.wave(u.x, u.y, 4, GOLD, 0.6)
	cam.shake(0.5)
	snd("reborn", 1, 1)
	app.tell("word", e.u, "reborn")
	app.tell("units")
end
function E.breath(e)
	local u = U(e.u)
	fx.beam(u.x + e.dx * 0.8, u.y + e.dy * 0.8, u.x + e.dx * e.r, u.y + e.dy * e.r, v4(1, 0.42, 0.06, 1), 0.6, 1.5, 1.4, 1.0)
	for n = 1, 5 do fx.wait(n * 0.04, function() fx.play("flame", u.x + e.dx * n * 1.25, u.y + e.dy * n * 1.25, 0.9, 0.7 + n * 0.2) end) end
	u:kick(-e.dx, -e.dy, 0.8)
	cam.shake(0.4)
	snd("fire", 1.1, 0.9)
end
function E.gloom() app.tell("gloom") snd("poison", 0.7, 0.8) app.tell("flash", 0.3) end

function M.events(list, fight)
	for _, e in ipairs(list) do
		local f = E[e.e]
		if f then f(e) elseif not M.warned then M.warned = true print("ERROR: no picture for " .. e.e) end
	end
end

function M.update(dt, q, fight)
	for _, d in pairs(drops) do
		if d.o then
			d.t = d.t + dt * 3
			local f = min(1, d.t)
			local k = 1 + 2.7 * (f - 1) ^ 3 + 1.7 * (f - 1) ^ 2
			go.set_scale(v3(max(0.01, 1.05 * k)), d.o.id)
			if d.k == "turret" then go.set(d.o.url, "anim", v4(0, sin(fight.S.t * 1.3) * 0.7, 0, 0)) end
		end
	end
end
--- The battle is gone: so is what lay on the floor.
function M.stop()
	for _, d in pairs(drops) do if d.o then models.delete(d.o) models.delete(d.s) elseif d.f then go.delete(d.f) models.give(d.s) end end
	drops, G, B = {}, nil, nil
end
--- The field was turned: what lies on it is put anew.
function M.again()
	for _, d in pairs(drops) do
		if d.f then go.set_position(F.at(d.fx, d.fy, 0.4), d.f) go.set_position(F.at(d.fx, d.fy, 0.06), d.s.id)
		elseif d.o then go.set_position(F.at(d.x, d.y), d.o.id) go.set_position(F.at(d.x, d.y, 0.05), d.s.id) end
	end
	if G and G.B then world.danger(G.B) end
end
return M
