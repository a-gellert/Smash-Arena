-- What makes every hero different. Hooks are called by src/sim/battle.lua:
--   turn(B, u) its shot begins       roll(B, u) every step of its shot      wall(B, u, nx, ny, v, bumper)
--   hit(B, u, v, dmg, nx, ny, n) it has struck v for the n-th time          power(B, u, v, n) share of the damage
--   ally(B, u, v) touched an ally    touched(B, v, u) was touched by one    stop(B, u) the shot is over
--   struck(B, v, u) was struck       hurt(B, u, src, dmg, kind)             guard(B, u, dmg, src, kind) -> dmg
--   kill(B, u, v)  death(B, u, src)  ally_died(B, u, v)  revive(B, u) -> true when it lives on
-- Flags: pierce goes through enemies, steady is not moved by the arena, immune to burn, ice and the like,
--   aura makes the allies stronger, shove: how hard the target flies.
local A = {}
local sqrt, max, min, floor = math.sqrt, math.max, math.min, math.floor

local function cast(B, u, k) B:emit({ e = "cast", u = u.n, k = k or u.key }) end
local function hurt_n(u) return u.atk * u.a end

-- ================================================================== COMMON
A.paladin = { stop = function(B, u) if u.hp < u.max then cast(B, u) B:heal(u, u.max * u.a) end end }

A.berserker = { power = function(_, u) return 1 + u.a * (1 - u.hp / u.max) end }

A.tank = { stop = function(B, u) cast(B, u) B:wave(u.x, u.y, 3.6, u.team, hurt_n(u), 15, u, "quake") end }

A.monk = { ally = function(B, u, v) cast(B, u) B:heal(v, hurt_n(u)) end }

A.archer = { stop = function(B, u)
	local t = B:nearest(u.x, u.y, 3 - u.team)
	if t then cast(B, u) B:bolt(u, t, hurt_n(u), "arrow") end
end }

-- coins for the player, and the shield of the enemy goes to the thief
A.thief = { hit = function(B, u, v)
	if u.team == 1 then B.coins = B.coins + u.a B:emit({ e = "coin", u = v.n, v = u.a }) end
	u.dodge = 1
	if v.shield > 0 then local s = v.shield v.shield = 0 B:shield(u, s) end
end }

A.boxer = { power = function(_, u, _, n) return n == 2 and (1 + u.a) / 0.6 or n > 2 and 1.5 or 1 end }

A.cactus = { struck = function(B, u, by) cast(B, u) B:damage(by, hurt_n(u), u, "thorn") end }

A.cook = { stop = function(B, u) cast(B, u) B:drop({ k = "cake", x = u.x, y = u.y, r = 0.75, team = u.team, v = hurt_n(u), by = u.n, life = 3, wait = B.turn }) end }

A.beekeeper = { hit = function(B, u, v) B:status(v, "pois", u.b, hurt_n(u)) end }

-- ==================================================================== RARE
A.reaper = { execute = function(u) return u.b end, kill = function(B, u) cast(B, u) B:heal(u, u.max * u.a) end }

A.ice_mage = { hit = function(B, u, v) B:status(v, "slow", u.a) end }

A.bomber = { death = function(B, u) B:after(0.12, function(C, n)
	local w = C.units[n]
	C:emit({ e = "boom", x = w.x, y = w.y, r = 3.8 })
	C:wave(w.x, w.y, 3.8, w.team, hurt_n(w), 18, w, "blast")
end, u.n) end }

A.ninja = {
	turn = function(_, u) u.boost = 1 end,
	wall = function(B, u) if u.boost < 2.4 then u.boost = u.boost + u.a B:emit({ e = "charge", u = u.n, v = u.boost }) end end,
}

A.engineer = { stop = function(B, u)
	for i = #B.drops, 1, -1 do local o = B.drops[i] if o.k == "turret" and o.by == u.n then B:undrop(o, "old") end end
	cast(B, u)
	local s = u.team == 1 and -1 or 1
	B:drop({ k = "turret", x = u.x, y = u.y + s * 0.2, r = 0, team = u.team, v = hurt_n(u), by = u.n, life = u.b })
end }
function A.turret(B, o)
	local t = B:nearest(o.x, o.y, 3 - o.team)
	if t then B:bolt(B.units[o.by], t, o.v, "turret", o.x, o.y) end
end

A.pirate = {
	turn = function(_, u) u.used = 0 end,
	wall = function(B, u, _, _, _, bumper)
		if u.used > 0 or bumper then return end
		local t = B:nearest(u.x, u.y, 3 - u.team)
		if t then u.used = 1 cast(B, u) B:bolt(u, t, hurt_n(u), "ball") end
	end,
}

A.viking = { hit = function(B, u, v, _, _, _, n)
	if u.cd > 0 or n > 1 or not v.alive then return end
	u.cd = u.a
	cast(B, u)
	B:status(v, "stun", 1)
end }

A.hunter = { stop = function(B, u) cast(B, u) B:drop({ k = "trap", x = u.x, y = u.y, r = 0.55, team = u.team, v = hurt_n(u), by = u.n, life = 4 }) end }

A.slime = { death = function(B, u)
	if u.mini then return end
	-- whoever has died in a fall comes apart at home, and home is where the little ones come back to
	local x, y = u.x, u.y
	if u.away then x, y = u.hx, u.hy end
	for s = -1, 1, 2 do
		local v = B:add_unit(u.team, { id = u.id, level = u.level, k = u.a, katk = 0.6, size = 0.72, mini = true }, x + s * 0.75, y, u.slot)
		v.hx, v.hy = u.hx + s * 0.75, u.hy
		v.vx, v.vy, v.move = s * 7, u.team == 1 and -3 or 3, true
		B:emit({ e = "spawn", u = v.n, by = u.n })
	end
end }

local LUCK = { "power", "shield", "heal", "speed" }
A.jester = { turn = function(B, u)
	local k = B.rng:pick(LUCK)
	u.spd = u.d.spd
	if k == "power" then u.boost = 1 + u.a
	elseif k == "shield" then B:shield(u, u.max * 0.22)
	elseif k == "heal" then B:heal(u, u.max * 0.22)
	else u.spd = u.d.spd * 1.3 end
	B:emit({ e = "luck", u = u.n, k = k })
end }

-- ==================================================================== EPIC
A.vampire = { hit = function(B, u, _, dmg) B:heal(u, dmg * u.a, "leech") end }

A.golem = { steady = true, immune = true, guard = function(_, u, v) return v * (1 - u.a) end }

A.wraith = { pierce = true, power = function(_, u) return u.a + 0.2 end }

A.shaman = { hit = function(B, u, v)
	local done, from = { [v.n] = true }, v
	for _ = 1, u.b do
		local best, bd
		for i = 1, #B.units do
			local w = B.units[i]
			if w.alive and w.team ~= u.team and not done[w.n] then
				local d = (w.x - from.x) ^ 2 + (w.y - from.y) ^ 2
				if not bd or d < bd then best, bd = w, d end
			end
		end
		if not best then break end
		done[best.n] = true
		B:emit({ e = "zap", a = from.n, b = best.n })
		B:damage(best, hurt_n(u), u, "zap")
		from = best
	end
end }

A.witch = { hit = function(B, u, v, _, _, _, n) if n == 1 and v.frog == 0 and v.alive and not v.boss then cast(B, u) B:status(v, "frog", 1) end end }

A.druid = { stop = function(B, u)
	cast(B, u)
	B:emit({ e = "wave", x = u.x, y = u.y, r = u.b, k = "bloom", team = u.team })
	B:each(u.team, function(v) if (v.x - u.x) ^ 2 + (v.y - u.y) ^ 2 < (u.b + v.r) ^ 2 then B:heal(v, hurt_n(u)) end end)
end }

A.samurai = { power = function(B, u) return B.hits_before == B.turn and 1 or 1 + u.a * min(1, B.path / 16) end, hit = function(B) B.hits_before = B.turn end }

A.robot = { turn = function(B, u) if u.shield < u.max * u.a then cast(B, u) B:shield(u, u.max * u.a) end end }

A.pyro = {
	turn = function(_, u) u.left = nil end,
	roll = function(B, u)
		if u.left and (u.x - u.left[1]) ^ 2 + (u.y - u.left[2]) ^ 2 < 5.3 then return end
		if B.path < 1.2 or (u.fires_turn == B.turn and u.fires >= 8) then return end
		if u.fires_turn ~= B.turn then u.fires_turn, u.fires = B.turn, 0 end
		u.fires = u.fires + 1
		u.left = { u.x, u.y }
		B:drop({ k = "fire", x = u.x, y = u.y, r = 0.7, team = u.team, v = hurt_n(u), n_burn = u.b, by = u.n, life = 2 })
	end,
}

A.minotaur = { shove = 1.45, hit = function(_, u, v) v.slam = u.n end }

-- =============================================================== LEGENDARY
A.phoenix = { revive = function(B, u)
	if u.reborn then return false end
	u.reborn = true
	u.hp = floor(u.max * u.a)
	u.burn, u.pois, u.stun, u.slow, u.frog = 0, 0, 0, 0, 0
	B:emit({ e = "reborn", u = u.n })
	B:wave(u.x, u.y, 3.4, u.team, u.atk * 0.8, 16, u, "blast")
	return true
end }

A.chrono = { turn = function(B, u) if u.turns % u.a == 0 then u.again = true cast(B, u) end end }

A.necromancer = { ally_died = function(B, u, v)
	if v.mini or v == u then return end
	cast(B, u)
	B:after(0.5, function(C, n, m)
		local a, d = C.units[n], C.units[m]
		if not a.alive then return end
		local s = C:add_unit(d.team, { id = d.id, level = d.level, k = a.a, katk = 0.7, size = 0.85, mini = true, skin = "bones" }, d.fell and d.hx or d.x, d.fell and d.hy or d.y, d.slot)
		s.hx, s.hy = d.hx, d.hy
		C:walls_of(s)
		C:emit({ e = "spawn", u = s.n, by = a.n, k = "bones" })
	end, u.n, v.n)
end }

A.magnet = { stop = function(B, u)
	cast(B, u)
	B:emit({ e = "wave", x = u.x, y = u.y, r = u.b, k = "pull", team = u.team })
	B:each(3 - u.team, function(v)
		local dx, dy = u.x - v.x, u.y - v.y
		local d = sqrt(dx * dx + dy * dy)
		if d < u.b and d > 0.1 then
			B:push(v, dx / d, dy / d, 5 + d * 0.8)
			B:damage(v, hurt_n(u), u, "pull")
		end
	end)
end }

A.king = { aura = true, touched = function(B, u, by) B:shield(by, u.atk * 0.8) end }

A.dragon = { stop = function(B, u)
	local t = B:nearest(u.x, u.y, 3 - u.team)
	if not t then return end
	local dx, dy = t.x - u.x, t.y - u.y
	local d = sqrt(dx * dx + dy * dy) + 1e-9
	dx, dy = dx / d, dy / d
	cast(B, u)
	B:emit({ e = "breath", u = u.n, dx = dx, dy = dy, r = u.b })
	B:each(3 - u.team, function(v)
		local ex, ey = v.x - u.x, v.y - u.y
		local q = sqrt(ex * ex + ey * ey) + 1e-9
		if q < u.b + v.r and (ex * dx + ey * dy) / q > 0.80 then
			B:after(0.15 + q * 0.03, function(C, n, m)
				C:damage(C.units[m], hurt_n(C.units[n]), C.units[n], "fire", dx, dy)
				C:status(C.units[m], "burn", 1, C.units[n].atk * 0.25)
			end, u.n, v.n)
		end
	end)
end }

-- ========================================================= THINGS ON THE FLOOR
A.drops = {
	cake = function(B, o, u)
		if u.team ~= o.team or u.hp >= u.max or o.wait == B.turn then return false end
		B:heal(u, o.v, "cake")
		return true
	end,
	trap = function(B, o, u)
		if u.team == o.team then return false end
		B:emit({ e = "snap", u = u.n, x = o.x, y = o.y })
		u.vx, u.vy = u.vx * 0.12, u.vy * 0.12
		B:damage(u, o.v, B.units[o.by], "trap")
		return true
	end,
	fire = function(B, o, u)
		if u.team == o.team or u.burn > 0 then return false end
		B:status(u, "burn", o.n_burn, o.v)
		return true
	end,
}

return A
