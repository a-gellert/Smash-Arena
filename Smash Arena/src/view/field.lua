-- Where the arena stands on the screen. The battle counts in x (-6..6) and y (-9..9, the player at the bottom).
-- On a tall screen the player is below; on a wide one the field lies on its side and the player is on the left.
local M = { wide = false, turn = 0 }
local v3 = vmath.vector3
local cos, sin = math.cos, math.sin

function M.set(wide)
	M.wide = wide and true or false
	M.turn = M.wide and -math.pi / 2 or 0
	M.quat = vmath.quat_rotation_y(M.turn)
end
M.set(false)

--- A point of the battle -> the world.
function M.at(x, y, h)
	if M.wide then return v3(y, h or 0, x) end
	return v3(x, h or 0, -y)
end
function M.xz(x, y) if M.wide then return y, x end return x, -y end
--- A point of the world -> the battle.
function M.back(wx, wz) if M.wide then return wz, wx end return wx, -wz end
--- The turn about the vertical for something that looks along the direction (dx, dy) with its +X side.
function M.along(dx, dy)
	local x, z = M.xz(dx, dy)
	return vmath.quat_rotation_y(math.atan2(-z, x))
end
return M
