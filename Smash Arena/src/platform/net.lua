-- A duel over the net where the portal has rooms (bridge.multiplayer). The battle counts the same on both devices, so only the shots are sent.
-- The one who opened the room plays below, the guest above.
local portal = require("src.platform.portal")
local M = { state = "off" }
local call = portal.call
local on = {} -- callbacks: start(cfg), shot(q), left(), wait(room)
local b, listening

local function get(fn) local ok, v = call("multiplayer", fn) return ok and v or nil end
local function send(kind, data) call("multiplayer", "send", kind, data, { reliable = true }) end

local function start()
	if M.state ~= "wait" or not M.other then return end
	M.state = "play"
	on.start({ me = M.host and 1 or 2, mine = M.team, other = M.other.team, seed = M.host and M.seed or M.other.seed, arena = M.host and M.arena or M.other.arena, who = M.other.name })
end
local function hello() send("hello", { team = M.team, seed = M.seed, arena = M.arena, name = M.name }) end

local function listen()
	if listening then return end
	listening = true
	b = b or select(2, pcall(function() return require("bridge.bridge") end))
	local ev = type(b) == "table" and b.EVENT_NAME or {}
	local function hear(name, fn) if ev[name] then call("multiplayer", "on", ev[name], function(_, data) if M.state ~= "off" then fn(type(data) == "table" and data or {}) end end) end end
	hear("MULTIPLAYER_PLAYER_JOINED", function() M.host = get("is_host") == true hello() end)
	hear("MULTIPLAYER_PLAYER_LEFT", function() if M.state == "play" then M.state = "over" on.left() end end)
	hear("MULTIPLAYER_MESSAGE_RECEIVED", function(m)
		local kind, data = m.type or m.messageType, m.data or m.payload or m
		if kind == "hello" and type(data.team) == "table" then
			local again = M.other == nil
			M.other = data
			if again then hello() start() end
		elseif kind == "shot" and M.state == "play" then on.shot(data) end
	end)
	hear("MULTIPLAYER_STATE_CHANGED", function(m) if m.state == "disconnected" and M.state == "play" then M.state = "over" on.left() end end)
end

--- q: { team = { { id, level } .. }, arena, seed, name }, handlers as above
function M.open(q, handlers, done)
	on = handlers
	M.team, M.arena, M.seed, M.name, M.other, M.state = q.team, q.arena, q.seed, q.name, nil, "wait"
	listen()
	local fin = portal.once(function(ok)
		if ok then
			M.host = get("is_host") == true
			M.can_invite = get("is_invite_supported") == true
			hello()
		else M.state = "off" end
		done(ok)
	end)
	local yes, no = function() fin(true) end, function() fin(false) end
	local room = get("launch_room_id")
	local ok
	if room and not M.used then M.used = true ok = call("multiplayer", "join_room", room, {}, yes, no)
	else ok = call("multiplayer", "join_or_create_room", { maxPlayers = 2, isVisible = true, isOpen = true }, yes, no) end
	if not ok then fin(false) end
end
function M.invited() return get("launch_room_id") ~= nil and not M.used end
function M.invite() call("multiplayer", "invite_to_room", {}, function() end, function() end) end
function M.shot(q) send("shot", q) end
function M.close()
	if M.state == "off" then return end
	M.state = "off"
	call("multiplayer", "leave_room")
end
return M
