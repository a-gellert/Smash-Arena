-- The first three battles teach by doing: a shot, a friend who helps, the SMASH. A line of text and a hand, nothing is locked.
local H = require("src.data.heroes_db")
local P = require("src.meta.profile")
local app = require("src.app")
local fight = require("src.game.fight")
local i18n = require("src.platform.i18n")
local M = { step = 0 }
local id = function(k, lv, hp) return { id = H.by_key[k].id, level = lv or 1, k = hp } end

function M.battle(n)
	local q = ({
		{ teams = { { id("berserker", 3) }, { id("boxer", 1, 0.12), id("thief", 1, 0.12) } } },
		{ teams = { { id("paladin", 2), id("archer", 3) }, { id("tank", 1, 0.2), id("boxer", 1, 0.3) } } },
		{ teams = { { id("paladin", 4), id("berserker", 4), id("archer", 4) }, { id("tank", 1, 0.25), id("boxer", 1, 0.3), id("thief", 1, 0.3) } }, rage = 100 },
	})[n]
	q.mode, q.tutorial, q.arena, q.seed, q.first, q.skill, q.far = "lesson", n, "training", 3 + n, 1, 0.05, 1.8
	return q
end

function M.start(cfg)
	M.stop()
	if not cfg.tutorial then return end
	M.on, M.n, M.step, M.t = true, cfg.tutorial, 1, 0
	M.seen = {}
end
function M.stop() M.on, M.step, app.lesson, app.lesson_rev = nil, 0, nil, (app.lesson_rev or 0) + 1 end

local function say(q)
	app.lesson = q
	app.lesson_rev = (app.lesson_rev or 0) + 1
end

--- Which lesson is on the screen now: decided anew at every turn of the player.
function M.update(dt)
	if not M.on or not fight.on then return end
	M.t = M.t + dt
	local B, S = fight.B, fight.S
	local want
	if fight.mine() and not S.dragging and not app.popup then
		if M.n == 1 then want = S.n == 0 and "pull" or S.n >= 2 and "wall" or "more"
		elseif M.n == 2 then want = S.n < 3 and "friend" or nil
		elseif S.n == 0 then want = S.smash and "shoot" or "smash" end
	elseif S.dragging then want = M.shown == "pull" and "let" or nil end
	if want ~= M.shown then
		M.shown = want
		if not want then say(nil)
		else say({ key = want, text = i18n.t("lesson_" .. want) }) end
	end
end

--- The end of a lesson: the next one, or the menu with a present.
function M.over(winner, cmd)
	if winner ~= 1 then fight.revive() fight.B.units[1].hp = fight.B.units[1].max app.tell("units") return end
	P.data.tutorial = math.max(P.data.tutorial, M.n)
	cmd.lesson_done(M.n)
end
return M
