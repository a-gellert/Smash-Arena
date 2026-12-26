-- The size of the screen in units of the interface. A tall screen is 1080 wide (at least 1500 high), a wide one 1080 high (at least 1440 wide).
local M = { w = 1080, h = 1920, s = 1, win_w = 0, win_h = 0, rev = 0, wide = false }

function M.fit(win_w, win_h)
	if win_w <= 0 or win_h <= 0 then return 1080, 1920, 1, false end
	local wide = win_w > win_h * 0.95
	local s = wide and math.min(win_h / 1080, win_w / 1440) or math.min(win_w / 1080, win_h / 1500)
	return win_w / s, win_h / s, s, wide
end

function M.update(win_w, win_h)
	if win_w == M.win_w and win_h == M.win_h then return false end
	M.win_w, M.win_h = win_w, win_h
	M.w, M.h, M.s, M.wide = M.fit(win_w, win_h)
	M.rev = M.rev + 1
	return true
end

--- Input (the engine stretches it to the size in game.project) -> units.
function M.point(ax, ay) return ax / 780 * M.w, ay / 1560 * M.h end
--- Pixels of the window -> units.
function M.px(x, y) return x / M.s, y / M.s end
return M
