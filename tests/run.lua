-- tests/run.lua
-- Мини-набор регрессионных тестов для логики Smash Arena.
-- Запуск из корня репозитория:
--   luajit tests/run.lua
-- (подойдёт любой Lua 5.1/LuaJIT; Defold использует LuaJIT)

local script_dir = (arg and arg[0] or "tests/run.lua"):match("^(.*)[/\\][^/\\]+$") or "."
local project_root = script_dir .. "/../Smash Arena"
package.path = project_root .. "/?.lua;" .. project_root .. "/?/init.lua;" .. package.path

------------------------------------------------------------
-- Defold API stubs
------------------------------------------------------------
local function deep_copy(value, seen)
	if type(value) ~= "table" then return value end
	seen = seen or {}
	if seen[value] then return seen[value] end
	local copy = {}
	seen[value] = copy
	for k, v in pairs(value) do
		copy[deep_copy(k, seen)] = deep_copy(v, seen)
	end
	return copy
end

local sys_stub = { _saves = {} }
function sys_stub.get_save_file(app, file)
	return app .. "/" .. file
end
function sys_stub.save(path, data)
	sys_stub._saves[path] = deep_copy(data)
	return true
end
function sys_stub.load(path)
	return deep_copy(sys_stub._saves[path] or {})
end
function sys_stub.get_sys_info()
	return { device_language = "en" }
end
function sys_stub.get_config_int(_, default_value)
	return default_value
end

local sdk_stub = {}
function sdk_stub.get_language()
	return "en"
end
function sdk_stub.storage_get(_, on_success)
	if on_success then on_success(nil, nil) end
end
sdk_stub.storage_set_calls = 0
function sdk_stub.storage_set(_, on_success)
	sdk_stub.storage_set_calls = sdk_stub.storage_set_calls + 1
	if type(on_success) == "function" then on_success() end
end
function sdk_stub.tutorial_completed() end

local sound_stub = {
	set_sfx_volume = function() end,
	set_music_volume = function() end,
	current_sfx_volume = 1,
	current_music_volume = 1,
}

local function vector(x, y, z, w)
	return { x = x or 0, y = y or 0, z = z or 0, w = w or 0 }
end

_G.sys = sys_stub
_G.vmath = {
	vector3 = function(x, y, z) return vector(x, y, z, 1) end,
	vector4 = function(x, y, z, w) return vector(x, y, z, w) end,
	length = function(v)
		return math.sqrt((v.x or 0) ^ 2 + (v.y or 0) ^ 2 + (v.z or 0) ^ 2)
	end,
	normalize = function(v)
		local len = math.sqrt((v.x or 0) ^ 2 + (v.y or 0) ^ 2 + (v.z or 0) ^ 2)
		if len <= 0 then return vector(0, 0, 0, 0) end
		return vector((v.x or 0) / len, (v.y or 0) / len, (v.z or 0) / len, 0)
	end,
}
_G.hash = function(value) return value end

package.preload["main.sdk"] = function() return sdk_stub end
package.preload["main.sound"] = function() return sound_stub end

------------------------------------------------------------
-- Mini test framework
------------------------------------------------------------
local total, failed = 0, 0

local function test(name, fn)
	total = total + 1
	local ok, err = xpcall(fn, debug.traceback)
	if ok then
		print("ok   - " .. name)
	else
		failed = failed + 1
		print("FAIL - " .. name)
		print(err)
	end
end

local function assert_equal(actual, expected, message)
	if actual ~= expected then
		error(string.format("%s: ожидалось %s, получено %s",
			message or "assert_equal", tostring(expected), tostring(actual)), 2)
	end
end

local function assert_true(value, message)
	if not value then
		error(message or "ожидалось true", 2)
	end
end

local function assert_range(value, min_value, max_value, message)
	if value < min_value or value > max_value then
		error(string.format("%s: %s вне диапазона [%s, %s]",
			message or "assert_range", tostring(value), tostring(min_value), tostring(max_value)), 2)
	end
end

local function reset_modules()
	for name in pairs(package.loaded) do
		if type(name) == "string" and name:match("^main%.") then
			package.loaded[name] = nil
		end
	end
end

local SAVE_PATH = "my_cool_game/player_profile"

local function fresh_state(local_save, cloud_data)
	reset_modules()
	sys_stub._saves = {}
	if local_save ~= nil then
		sys_stub._saves[SAVE_PATH] = deep_copy(local_save)
	end
	sdk_stub.storage_set_calls = 0
	sdk_stub.storage_get = function(_, on_success)
		if on_success then on_success(nil, cloud_data) end
	end
	return require "main.state"
end

local function valid_hero_ids()
	local heroes = require "main.heroes_data"
	local ids = {}
	for id in pairs(heroes.heroes) do table.insert(ids, id) end
	table.sort(ids)
	return ids
end

------------------------------------------------------------
-- unit_manager: очередь ходов
------------------------------------------------------------
test("unit_manager: сдвиг индекса при смерти следующего юнита", function()
	local um = require "main.unit_manager"
	um.reset()
	for id = 1, 4 do
		um.register_unit(id, 1, id, 1, 100)
	end
	-- Индекс указывает на следующего юнита (id=2).
	um.team_indices[1] = 2
	um.remove_unit(2, 1)

	assert_equal(um.team_indices[1], 2, "индекс не должен сдвигаться")
	assert_equal(um.teams[1][2], 3, "следующим должен стать третий юнит")
end)

test("unit_manager: сдвиг индекса при смерти уже сходившего юнита", function()
	local um = require "main.unit_manager"
	um.reset()
	for id = 1, 4 do
		um.register_unit(id, 1, id, 1, 100)
	end
	um.team_indices[1] = 2
	um.remove_unit(1, 1)

	assert_equal(um.team_indices[1], 1, "индекс должен уменьшиться")
	assert_equal(um.teams[1][1], 2, "следующим остаётся второй юнит")
end)

test("unit_manager: смерть юнита в конце очереди не сдвигает индекс", function()
	local um = require "main.unit_manager"
	um.reset()
	for id = 1, 4 do
		um.register_unit(id, 1, id, 1, 100)
	end
	um.team_indices[1] = 2
	um.remove_unit(4, 1)

	assert_equal(um.team_indices[1], 2, "индекс не меняется")
	assert_equal(#um.teams[1], 3, "в очереди осталось три юнита")
end)

------------------------------------------------------------
-- state: валидация сейва
------------------------------------------------------------
test("state: битые значения сейва нормализуются", function()
	local state = fresh_state({
		gold = -50,
		almaz = "7",
		prestige = -3,
		available_heroes = { 1, "bad", 2, 2, 99 },
		active_deck = { 1, nil, 99, 2 },
		hero_cards = { ["1"] = 2, ["2"] = -5, ["77"] = 10 },
		hero_levels = { ["1"] = 999, ["2"] = "3", ["77"] = 5 },
		chests = {
			{ id = 99, is_opening = "true" },
			{ id = 2, unlock_start_time = "bad" },
			{ id = 3, is_opening = 1 },
			{ id = 3, unlock_start_time = os.time() + 99999 },
		},
		selected_world = 99,
		sfx_volume = 5,
		music_volume = -1,
		tutorial_completed = "true",
	})

	assert_equal(state.gold, 0, "gold")
	assert_equal(state.almaz, 7, "almaz")
	assert_equal(state.prestige, 0, "prestige")
	assert_equal(#state.available_heroes, 2, "available_heroes")
	assert_equal(state.hero_cards[1], 2, "hero_cards[1]")
	assert_equal(state.hero_cards[2], 0, "hero_cards[2]")
	assert_equal(state.hero_cards[77], nil, "невалидный герой удалён")
	assert_equal(state.hero_levels[1], 13, "уровень ограничен MAX_LEVEL")
	assert_equal(state.hero_levels[2], 3, "строковый уровень")
	assert_equal(state.sfx_volume, 1, "sfx_volume")
	assert_equal(state.music_volume, 0, "music_volume")
	assert_equal(state.selected_world, 1, "selected_world")
	assert_equal(state.tutorial_completed, true, "tutorial_completed")

	assert_equal(#state.active_deck, 4, "в колоде всегда 4 слота")
	local seen = {}
	for _, id in ipairs(state.active_deck) do
		assert_true(state.hero_cards[id] ~= nil or require("main.heroes_data").heroes[id] ~= nil, "валидный id в колоде")
		assert_true(not seen[id], "дубликаты в колоде")
		seen[id] = true
	end

	assert_equal(state.chests[1].id, nil, "неизвестный сундук удалён")
	assert_equal(state.chests[2].id, 2, "валидный сундук сохранён")
	assert_equal(state.chests[2].unlock_start_time, 0, "битое время сброшено")
	assert_equal(state.chests[3].is_opening, true, "is_opening приводится к boolean")
	assert_true(state.chests[4].unlock_start_time <= os.time(), "время из будущего ограничено")

	-- Сохранение должно проставить версию и метку времени.
	state.save()
	local saved = sys_stub._saves[SAVE_PATH]
	assert_equal(saved.save_version, state.SAVE_VERSION, "save_version")
	assert_true(type(saved.saved_at) == "number", "saved_at")
end)

test("state: сейв с ключами-строками читается корректно", function()
	local state = fresh_state({ saved_at = 100 }, nil)
	state.apply_profile_data({
		available_heroes = { ["1"] = 2, ["2"] = 1 },
		active_deck = { ["1"] = 2, ["2"] = 1, ["3"] = 3, ["4"] = 4 },
		hero_cards = { ["1"] = 5 },
		hero_levels = { ["1"] = 2 },
	})

	assert_equal(#state.available_heroes, 2, "available_heroes")
	assert_equal(state.active_deck[1], 2, "первый слот колоды")
	assert_equal(state.active_deck[2], 1, "второй слот колоды")
	assert_equal(state.hero_cards[1], 5, "карты героя")
	assert_equal(state.hero_levels[1], 2, "уровень героя")
end)

------------------------------------------------------------
-- state: слияние локального и облачного сейвов
------------------------------------------------------------
local function base_profile(overrides)
	local profile = {
		saved_at = 100,
		active_deck = { 1, 2, 3, 4 },
		gold = 10,
		almaz = 0,
		prestige = 10,
		available_heroes = { 1, 2, 3, 4 },
		hero_cards = { [1] = 0, [2] = 0, [3] = 0, [4] = 0 },
		hero_levels = { [1] = 1, [2] = 1, [3] = 1, [4] = 1 },
		chests = {},
		tutorial_completed = true,
		selected_world = 1,
	}
	for key, value in pairs(overrides or {}) do
		profile[key] = value
	end
	return profile
end

test("state: более новый локальный сейв не затирается облаком", function()
	local local_save = base_profile({ saved_at = 200, prestige = 50, gold = 5000 })
	local cloud = { player_profile = base_profile({ saved_at = 100, prestige = 999, gold = 1 }) }
	local state = fresh_state(local_save, cloud)

	local callbacks = 0
	state.load(function() callbacks = callbacks + 1 end)

	assert_equal(callbacks, 1, "callback вызван один раз")
	assert_equal(state.prestige, 50, "локальный prestige сохранён")
	assert_equal(state.gold, 5000, "локальное золото сохранено")
	assert_true(sdk_stub.storage_set_calls > 0, "локальный сейв отправлен в облако")
end)

test("state: более новый облачный сейв применяется", function()
	local local_save = base_profile({ saved_at = 100, prestige = 10, gold = 10 })
	local cloud = { player_profile = base_profile({ saved_at = 200, prestige = 99, gold = 999 }) }
	local state = fresh_state(local_save, cloud)

	state.load(function() end)

	assert_equal(state.prestige, 99, "облачный prestige")
	assert_equal(state.gold, 999, "облачное золото")
end)

test("state: старые сейвы без saved_at сравниваются по прогрессу", function()
	local local_save = base_profile({ prestige = 10, gold = 100 })
	local cloud_profile = base_profile({ prestige = 20, gold = 200 })
	local_save.saved_at = nil
	cloud_profile.saved_at = nil
	local cloud = { player_profile = cloud_profile }
	local state = fresh_state(local_save, cloud)

	state.load(function() end)
	assert_equal(state.prestige, 20, "более прокачанный облачный профиль применяется")
end)

test("state: повторные вызовы load не дублируют облачный запрос", function()
	local local_save = base_profile({ saved_at = 100 })
	local state = fresh_state(local_save, nil)

	local pending_success = nil
	sdk_stub.storage_get = function(_, on_success)
		pending_success = on_success
	end
	sdk_stub.storage_set_calls = 0

	local callbacks = 0
	state.load(function() callbacks = callbacks + 1 end)
	state.load(function() callbacks = callbacks + 1 end)

	assert_true(pending_success ~= nil, "запрос к облаку начат")
	pending_success(nil, nil)

	assert_equal(callbacks, 2, "оба callback вызваны после завершения загрузки")
end)

test("state: пустое облако не перезаписывается локальным сейвом", function()
	local state = fresh_state(base_profile({ saved_at = 100, prestige = 77 }), nil)
	sdk_stub.storage_set_calls = 0

	state.load(function() end)
	assert_equal(sdk_stub.storage_set_calls, 0, "без подтверждённого облачного сейва не пишем в облако")
end)

test("state: облачная обёртка player_profile разворачивается", function()
	_G.json = {
		decode = function()
			return {
				saved_at = 200,
				prestige = 42,
				gold = 420,
				available_heroes = { 1 },
				active_deck = { 1, 2, 3, 4 },
			}
		end,
	}
	local state = fresh_state(base_profile({ saved_at = 100, prestige = 10 }), { player_profile = "serialized" })
	state.load(function() end)
	assert_equal(state.prestige, 42, "профиль из JSON-обёртки применён")
	assert_equal(state.gold, 420, "золото из JSON-обёртки применено")
	_G.json = nil
end)

test("state: сохранение во время загрузки не пишет в облако", function()
	local local_save = base_profile({ saved_at = 100 })
	local state = fresh_state(local_save, nil)

	local pending_success = nil
	sdk_stub.storage_get = function(_, on_success)
		pending_success = on_success
	end
	sdk_stub.storage_set_calls = 0

	state.load(function() end)
	state.save() -- игрок что-то сделал, пока облако ещё читается

	assert_equal(sdk_stub.storage_set_calls, 0, "во время загрузки облако не трогаем")
	assert_equal(state._pending_cloud_sync, true, "синхронизация отложена")

	pending_success(nil, nil)
	assert_equal(sdk_stub.storage_set_calls, 1, "после загрузки отложенный сейв отправлен")
end)

test("state: регистрация боя, герои и сундуки", function()
	local state = fresh_state(base_profile({
		saved_at = 100,
		battles_played = 0,
		battles_won = 0,
		first_pack_claimed = false,
	}), nil)
	state.chests[1] = { id = 1, is_opening = true, unlock_start_time = os.time() }

	local result = state.register_battle(true)
	assert_equal(result.battles_played, 1, "первый бой")
	assert_equal(result.battles_won, 1, "первая победа")
	assert_equal(#result.new_heroes, 0, "на первом бою герой не открывается")
	assert_true(result.chest_seconds > 0, "победа ускоряет сундук")
	assert_true(os.time() - state.chests[1].unlock_start_time >= 10, "таймер сундука сокращён")

	state.battles_played = 2
	local third = state.register_battle(true)
	assert_equal(third.battles_played, 3, "третий бой")
	assert_true(#third.new_heroes > 0, "на третьем бою открывается герой")
	assert_true(state.has_hero(third.new_heroes[1]), "герой добавлен в доступные")
end)

test("state: стартовый пак, апгрейд и экипировка", function()
	local state = fresh_state(base_profile({ saved_at = 100, gold = 100, active_deck = { 3, 1, 2, 4 } }), nil)
	state.first_pack_claimed = false
	assert_equal(state.grant_starter_pack(), true, "пак выдан")
	assert_equal(state.gold, 200, "пак добавляет золото")
	assert_equal(state.grant_starter_pack(), false, "пак нельзя получить дважды")

	state.hero_cards[3] = 2
	state.hero_levels[3] = 1
	assert_equal(state.find_upgradeable_hero(), 3, "находится самый дешёвый апгрейд")
	local ok, new_level = state.upgrade_hero(3)
	assert_equal(ok, true, "апгрейд выполнен")
	assert_equal(new_level, 2, "новый уровень")
	assert_equal(state.hero_levels[3], 2, "уровень сохранён")

	state.unlock_hero(6)
	assert_equal(state.equip_hero(6), true, "новый герой ставится в колоду")
	assert_true(state.has_hero(6), "герой доступен")
end)

test("state: размер команды растёт от 2v2 к 4v4", function()
	local state = fresh_state(base_profile({ saved_at = 100 }), nil)
	state.battles_played = 0
	assert_equal(state.get_battle_team_size(), 2, "первый бой 2v2")
	state.battles_played = 2
	assert_equal(state.get_battle_team_size(), 3, "третий бой 3v3")
	state.battles_played = 4
	assert_equal(state.get_battle_team_size(), 4, "пятый бой 4v4")
end)

test("state: награда и штраф за бой", function()
	local state = fresh_state(base_profile({ saved_at = 100, prestige = 100, gold = 10 }), nil)

	state.apply_battle_rewards(30, 20)
	assert_equal(state.prestige, 130, "победа добавляет престиж")
	assert_equal(state.gold, 30, "победа добавляет золото")

	state.apply_battle_rewards(-500, 5)
	assert_equal(state.prestige, 0, "престиж не уходит в минус")
	assert_equal(state.gold, 35, "утешительное золото начислено")

	state.prestige = 350
	state.selected_world = 3
	state.apply_battle_rewards(-100, 0)
	assert_equal(state.prestige, 250, "потеря престижа применена")
	assert_equal(state.selected_world, 1, "закрытая арена сбрасывается")
end)

test("state: награда колеса корректно начисляется", function()
	local state = fresh_state(base_profile({ gold = 100, almaz = 10, saved_at = 100 }), nil)
	local gold_sector = nil
	for index, sector in ipairs(state.WHEEL_SECTORS) do
		if sector.type == "gold" then
			gold_sector = index
			break
		end
	end
	assert_true(gold_sector ~= nil, "есть сектор с золотом")

	local before = state.gold
	local reward = state.grant_wheel_reward(gold_sector)
	assert_equal(reward.type, "gold", "тип награды")
	assert_equal(state.gold, before + reward.amount, "золото начислено")
end)

------------------------------------------------------------
-- chest_loot
------------------------------------------------------------
test("chest_loot: стоимость ускорения", function()
	local chest_loot = require "main.chest_loot"
	assert_equal(chest_loot.get_speedup_cost(0), 0, "0 секунд")
	assert_equal(chest_loot.get_speedup_cost(1), 1, "минимум 1")
	assert_equal(chest_loot.get_speedup_cost(600), 1, "ровно 10 минут")
	assert_equal(chest_loot.get_speedup_cost(601), 2, "округление вверх")
end)

test("chest_loot: награды обычного и легендарного сундука", function()
	local chest_loot = require "main.chest_loot"
	math.randomseed(12345)

	local common = chest_loot.generate_chest_rewards(1, "en")
	assert_range(common.gold, 20, 50, "золото обычного сундука")
	assert_equal(common.diamonds, 0, "в обычном сундуке нет алмазов")
	local total_cards = 0
	for _, card in ipairs(common.cards) do
		total_cards = total_cards + card.amount
	end
	assert_equal(total_cards, 6, "сумма карт обычного сундука")

	local legendary = chest_loot.generate_chest_rewards(4, "en")
	assert_range(legendary.diamonds, 20, 50, "алмазы легендарного сундука")
	local legendary_cards = 0
	for _, card in ipairs(legendary.cards) do
		legendary_cards = legendary_cards + card.amount
	end
	assert_equal(legendary_cards, 60, "сумма карт легендарного сундука")
end)

test("chest_loot: drop всегда валидный id", function()
	local chest_loot = require "main.chest_loot"
	for _ = 1, 200 do
		local id = chest_loot.get_random_chest_drop()
		assert_range(id, 1, 4, "id сундука")
	end
end)

------------------------------------------------------------
-- heroes_data
------------------------------------------------------------
test("heroes_data: уровни и апгрейды", function()
	local data = require "main.heroes_data"
	local ids = valid_hero_ids()
	assert_true(#ids >= 10, "в игре есть герои")

	local level_one = data.get_stats(1, 0)
	local level_max = data.get_stats(1, 999)
	assert_equal(level_one.hp, data.heroes[1].hp, "уровень 0 приводится к 1")
	assert_equal(level_max.hp, math.floor(data.heroes[1].hp * data.level_multipliers[data.MAX_LEVEL].hp), "уровень ограничен максимумом")

	local can_up, cost, cards = data.can_upgrade(1, data.MAX_LEVEL, 999999, 999999)
	assert_equal(can_up, false, "на максимуме апгрейд недоступен")
	assert_equal(cost, 0, "стоимость на максимуме")
	assert_equal(cards, 0, "карты на максимуме")

	local description = data.get_description(1, "en")
	assert_true(not description:find("ability_value"), "placeholder заменён")
end)

------------------------------------------------------------
-- Итоги
------------------------------------------------------------
print(string.format("\n%d tests, %d failed", total, failed))
if failed > 0 then
	os.exit(1)
end
