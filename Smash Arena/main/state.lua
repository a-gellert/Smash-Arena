--state.lua
local i18n = require "main.i18n"
local hero_data = require "main.heroes_data"

local M = {}

local SAVE_VERSION = 2
M.SAVE_VERSION = SAVE_VERSION

M.tutorial_step = 0
-- 0: Не начат, 1: Показ колод, 2: Бой начат, 3: Бой окончен, 4: Меню (сундук), 5: Инвентарь, 10: не показываем

M.has_unopened_chest = false
M.STRINGS = i18n.DICTIONARY

-- Константы экранов
M.SCREEN_MENU      = hash("main_menu")
M.SCREEN_LOBBY     = hash("lobby_screen")
M.SCREEN_BATTLE    = hash("main_game")
M.SCREEN_INVENTORY = hash("tab_inventory")

M.current_screen = M.SCREEN_MENU

local SAVE_PATH = sys.get_save_file("my_cool_game", "player_profile")

M.TEAM_PLAYER = 1
M.TEAM_ENEMY  = 2

-- ─────────────────────────────────────────────────────────────
--  ПЕРСИСТЕНТНЫЕ ДАННЫЕ
-- ─────────────────────────────────────────────────────────────
M.active_deck       = { 3, 1, 2, 4 }
M.enemy_deck        = { 1, 5, 7, 10 }
M.gold              = 100
M.almaz             = 10
M.prestige          = 0
M.available_heroes  = { 1, 2, 3, 4, 5 }

-- Метрики прогрессии и бесшовного цикла.
M.battles_played    = 0
M.battles_won       = 0
M.first_pack_claimed = false

-- Гарантированные герои на 3-м, 6-м и 10-м бою.
-- Это заменяет случайный «дроп из сундука» на понятный длинный крючок.
M.HERO_UNLOCKS = {
	{ hero_id = 6,  battle = 3  },
	{ hero_id = 8,  battle = 6  },
	{ hero_id = 10, battle = 10 },
}

-- hero_cards[id] = сколько карточек у игрока
M.hero_cards  = { [1]=10, [2]=7, [3]=15, [4]=3,  [5]=1  }
-- hero_levels[id] = текущий уровень героя (минимум 1)
M.hero_levels = { [1]=1,  [2]=1,  [3]=1,  [4]=1,  [5]=1  }

M.selected_world = 1

M.WORLDS = {
	{
		id = 1,
		name_en = "Training Arena",
		name_ru = "Тренировочная арена",
		required_prestige = 0,
		description_en = "Training grounds of champions.",
		description_ru = "Тренировочная арена чемпионов.",
		border_color = vmath.vector4(0.85, 0.75, 0.45, 1.0)
	},
	{
		id = 2,
		name_en = "Forest Grove",
		name_ru = "Лесная арена",
		required_prestige = 100,
		description_en = "Enchanted grove with ancient runes.",
		description_ru = "Древняя роща, полная магии и рун.",
		border_color = vmath.vector4(0.3, 0.8, 0.4, 1.0)
	},
	{
		id = 3,
		name_en = "Dungeon Crypt",
		name_ru = "Подземелье",
		required_prestige = 300,
		description_en = "Dark crypt with iron grates and skulls.",
		description_ru = "Мрачные катакомбы с цепями и факелами.",
		border_color = vmath.vector4(0.45, 0.5, 0.85, 1.0)
	},
	{
		id = 4,
		name_en = "Dragon's Lair",
		name_ru = "Драконье логово",
		required_prestige = 600,
		description_en = "Molten caldera with dragon bones.",
		description_ru = "Лавовая кальдера с костями драконов.",
		border_color = vmath.vector4(0.95, 0.35, 0.2, 1.0)
	},
	{
		id = 5,
		name_en = "Frost Citadel",
		name_ru = "Ледяная цитадель",
		required_prestige = 1000,
		description_en = "Frozen peaks crowned with crystal ice.",
		description_ru = "Ледяные вершины и острые кристаллы.",
		border_color = vmath.vector4(0.35, 0.78, 0.98, 1.0)
	}
}

function M.is_world_unlocked(world_id)
	local w = M.WORLDS[world_id]
	if not w then return false end
	return (M.prestige or 0) >= w.required_prestige
end

function M.select_world(world_id)
	if world_id < 1 or world_id > #M.WORLDS then return false end
	if not M.is_world_unlocked(world_id) then return false end
	M.selected_world = world_id
	M.save()
	return true
end

M.award = {
	gold_win    = 20,
	prestige_win = 30,
}

M.sfx_volume   = 1.0
M.music_volume = 0.8

-- state.lua
M.chests = {
	{ id = nil, unlock_start_time = 0, is_opening = false },
	{ id = nil, unlock_start_time = 0, is_opening = false },
	{ id = nil, unlock_start_time = 0, is_opening = false },
	{ id = nil, unlock_start_time = 0, is_opening = false },
}

-- Проверка, открывается ли сейчас какой-нибудь сундук
function M.is_any_chest_opening()
	for _, ch in ipairs(M.chests) do
		if ch and ch.is_opening then return true end
	end
	return false
end
-- ─────────────────────────────────────────────────────────────
--  СОСТОЯНИЕ СЕССИИ (не сохраняется)
-- ─────────────────────────────────────────────────────────────
M.current_team  = M.TEAM_PLAYER
M.is_simulation = false

-- ─────────────────────────────────────────────────────────────
--  ТРАНЗАКЦИИ
-- ─────────────────────────────────────────────────────────────
function M.add(prestige, gold, almaz)
	prestige = prestige or 0
	gold     = gold     or 0
	almaz    = almaz    or 0
	if prestige < 0 or gold < 0 or almaz < 0 then
		print("M.add: отрицательные значения запрещены")
		return
	end
	M.prestige = M.prestige + prestige
	M.gold     = M.gold     + gold
	M.almaz    = M.almaz    + almaz
	M.save()
end

function M.take(prestige, gold, almaz)
	prestige = prestige or 0
	gold     = gold     or 0
	almaz    = almaz    or 0

	if M.prestige >= prestige and M.gold >= gold and M.almaz >= almaz then
		M.prestige = M.prestige - prestige
		M.gold     = M.gold     - gold
		M.almaz    = M.almaz    - almaz
		M.save()
		return true
	end
	print("M.take: недостаточно ресурсов")
	return false
end

-- Награда/штраф за бой. В отличие от M.add, допускает отрицательную
-- дельту престижа (поражение), но не опускает ресурсы ниже нуля.
function M.apply_battle_rewards(prestige_delta, gold)
	prestige_delta = math.floor(tonumber(prestige_delta) or 0)
	gold = math.floor(tonumber(gold) or 0)

	M.prestige = math.max(0, (M.prestige or 0) + prestige_delta)
	M.gold = math.max(0, (M.gold or 0) + gold)

	-- Потеря престижа могла закрыть выбранную арену.
	if not M.is_world_unlocked(M.selected_world) then
		M.selected_world = 1
	end

	M.save()
	return prestige_delta, gold
end

-- ─────────────────────────────────────────────────────────────
--  СОХРАНЕНИЕ / ЗАГРУЗКА
-- ─────────────────────────────────────────────────────────────
local function clamp_number(value, min_value, max_value)
	local n = tonumber(value)
	if not n or n ~= n then return nil end
	if min_value and n < min_value then n = min_value end
	if max_value and n > max_value then n = max_value end
	return n
end

local function normalize_bool(value, default_value)
	if type(value) == "boolean" then return value end
	if value == 1 or value == "1" or value == "true" then return true end
	if value == 0 or value == "0" or value == "false" then return false end
	return default_value
end

local function is_valid_hero_id(hero_id)
	local id = tonumber(hero_id)
	return id ~= nil and id >= 1 and id % 1 == 0 and hero_data.heroes[id] ~= nil
end

local function sanitize_hero_list(list)
	local result, seen = {}, {}
	if type(list) == "table" then
		-- Массив из JSON обычно приходит с числовыми ключами, но некоторые
		-- платформы сериализуют его как объект {"1": ..., "2": ...}.
		local values = (#list > 0) and list or nil
		local function add(raw_id)
			local id = tonumber(raw_id)
			if is_valid_hero_id(id) and not seen[id] then
				seen[id] = true
				table.insert(result, id)
			end
		end
		if values then
			for _, raw_id in ipairs(values) do add(raw_id) end
		else
			for _, raw_id in pairs(list) do add(raw_id) end
		end
	end
	return result
end

local function sanitize_hero_cards(cards, valid_ids)
	local result = {}
	if type(cards) == "table" then
		for key, value in pairs(cards) do
			local id = tonumber(key)
			if valid_ids[id] then
				result[id] = math.max(0, math.min(1e9, math.floor(tonumber(value) or 0)))
			end
		end
	end
	return result
end

local function sanitize_hero_levels(levels, valid_ids)
	local result = {}
	if type(levels) == "table" then
		for key, value in pairs(levels) do
			local id = tonumber(key)
			if valid_ids[id] then
				result[id] = clamp_number(math.floor(tonumber(value) or 1), 1, hero_data.MAX_LEVEL)
			end
		end
	end
	return result
end

local function sanitize_chests(source, now)
	local result = {}
	for i = 1, 4 do
		local saved = (type(source) == "table") and (source[i] or source[tostring(i)]) or nil
		local slot = { id = nil, unlock_start_time = 0, is_opening = false }
		if type(saved) == "table" then
			local chest_id = tonumber(saved.id)
			if chest_id and hero_data.chest_config[chest_id] then
				slot.id = chest_id
				slot.unlock_start_time = clamp_number(saved.unlock_start_time, 0, now) or 0
				slot.is_opening = normalize_bool(saved.is_opening, false)
			end
		end
		result[i] = slot
	end
	return result
end

function M.apply_profile_data(d)
	if not d or type(d) ~= "table" then return end

	local now = os.time()

	-- Валюта: не доверяем отрицательным и нечисловым значениям из старых/битых сейвов.
	if d.gold ~= nil then M.gold = math.floor(clamp_number(d.gold, 0, 1e12) or M.gold) end
	if d.almaz ~= nil then M.almaz = math.floor(clamp_number(d.almaz, 0, 1e12) or M.almaz) end
	if d.prestige ~= nil then M.prestige = math.floor(clamp_number(d.prestige, 0, 1e12) or M.prestige) end

	if d.battles_played ~= nil then
		M.battles_played = math.max(0, math.floor(clamp_number(d.battles_played, 0, 1e9) or 0))
	end
	if d.battles_won ~= nil then
		M.battles_won = math.max(0, math.floor(clamp_number(d.battles_won, 0, 1e9) or 0))
	end
	M.battles_won = math.min(M.battles_won or 0, M.battles_played or 0)
	if d.first_pack_claimed ~= nil then
		M.first_pack_claimed = normalize_bool(d.first_pack_claimed, false)
	end

	-- Миграция старых профилей: не запираем вкладки и героев у тех,
	-- кто уже играл до появления прогрессии.
	if d.battles_played == nil and ((M.prestige or 0) > 0 or (M.gold or 0) > 100) then
		M.battles_played = 10
		M.battles_won = math.max(M.battles_won or 0, 5)
		M.first_pack_claimed = true
	end

	-- Доступные герои и колода
	if type(d.available_heroes) == "table" then
		local heroes = sanitize_hero_list(d.available_heroes)
		if #heroes > 0 then M.available_heroes = heroes end
	end
	if #M.available_heroes == 0 then
		M.available_heroes = { 1 }
	end

	local valid_ids = {}
	for _, id in ipairs(M.available_heroes) do valid_ids[id] = true end
	-- Сохраняем карты/уровни и для ещё не открытых героев, чтобы старые сейвы не теряли прогресс.
	for id in pairs(hero_data.heroes) do valid_ids[id] = true end

	if type(d.hero_cards) == "table" and next(d.hero_cards) ~= nil then
		M.hero_cards = sanitize_hero_cards(d.hero_cards, valid_ids)
	end
	if type(d.hero_levels) == "table" and next(d.hero_levels) ~= nil then
		M.hero_levels = sanitize_hero_levels(d.hero_levels, valid_ids)
	end

	-- Ensure every available hero has an entry in levels and cards
	for _, hid in ipairs(M.available_heroes) do
		if not M.hero_levels[hid] then M.hero_levels[hid] = 1 end
		if not M.hero_cards[hid] then M.hero_cards[hid] = 0 end
	end

	-- Миграция: если бои уже пройдены, гарантированные герои должны быть открыты.
	for _, unlock in ipairs(M.HERO_UNLOCKS) do
		if (M.battles_played or 0) >= unlock.battle then
			M.unlock_hero(unlock.hero_id)
		end
	end

	if type(d.active_deck) == "table" and next(d.active_deck) ~= nil then
		local deck, used = {}, {}
		for i = 1, 4 do
			local raw_id = d.active_deck[i] or d.active_deck[tostring(i)]
			local id = tonumber(raw_id)
			if is_valid_hero_id(id) and not used[id] then
				used[id] = true
				table.insert(deck, id)
			end
		end
		-- Добиваем пустые слоты доступными героями.
		for _, id in ipairs(M.available_heroes) do
			if #deck >= 4 then break end
			if not used[id] then
				used[id] = true
				table.insert(deck, id)
			end
		end
		-- Крайний случай: в сейве вообще нет валидных героев.
		if #deck < 4 then
			for id in pairs(hero_data.heroes) do
				if #deck >= 4 then break end
				if not used[id] then
					used[id] = true
					table.insert(deck, id)
				end
			end
		end
		if #deck > 0 then M.active_deck = deck end
	end

	if type(d.chests) == "table" and next(d.chests) ~= nil then
		M.chests = sanitize_chests(d.chests, now)
	end

	if d.sfx_volume ~= nil then M.sfx_volume = clamp_number(d.sfx_volume, 0, 1) or M.sfx_volume end
	if d.music_volume ~= nil then M.music_volume = clamp_number(d.music_volume, 0, 1) or M.music_volume end
	if d.last_free_spin_date ~= nil then M.last_free_spin_date = tostring(d.last_free_spin_date) end

	local sel_w = math.floor(tonumber(d.selected_world) or 1)
	if sel_w < 1 or sel_w > #M.WORLDS then sel_w = 1 end
	if M.is_world_unlocked(sel_w) then
		M.selected_world = sel_w
	else
		M.selected_world = 1
	end

	local sound = require "main.sound"
	sound.set_sfx_volume(M.sfx_volume)
	sound.set_music_volume(M.music_volume)

	if d.tutorial_completed ~= nil then
		M.tutorial_completed = normalize_bool(d.tutorial_completed, false)
	elseif (M.prestige and M.prestige > 0) or (M.gold and M.gold > 100) then
		M.tutorial_completed = true
	else
		M.tutorial_completed = false
	end

	if M.tutorial_completed then
		M.tutorial_step = 10
	end
end

function M.complete_tutorial()
	M.tutorial_completed = true
	M.tutorial_step = 10
	local sdk_ok, sdk = pcall(require, "main.sdk")
	if sdk_ok and sdk and sdk.tutorial_completed then
		sdk.tutorial_completed()
	end
	M.save()
end

function M.save()
	local data_to_save = {
		save_version        = SAVE_VERSION,
		saved_at            = os.time(),
		active_deck         = M.active_deck,
		gold                = M.gold,
		almaz               = M.almaz,
		prestige            = M.prestige,
		available_heroes    = M.available_heroes,
		hero_levels         = M.hero_levels,
		hero_cards          = M.hero_cards,
		battles_played      = M.battles_played,
		battles_won         = M.battles_won,
		first_pack_claimed  = M.first_pack_claimed,
		chests              = M.chests,
		tutorial_completed  = M.tutorial_completed,
		sfx_volume          = M.sfx_volume,
		music_volume        = M.music_volume,
		selected_world      = M.selected_world,
		last_free_spin_date = M.last_free_spin_date
	}

	local ok = sys.save(SAVE_PATH, data_to_save)
	if not ok then
		print("ERROR: local sys.save failed")
	end

	-- Пока идёт чтение облака, не отправляем туда данные: иначе локальные
	-- значения по умолчанию могли бы затереть ещё не загруженный профиль.
	if M._load_state == "loading" then
		M._pending_cloud_sync = true
		return
	end

	-- Cloud save via Playgama Bridge Storage SDK & CrazyGames Cloud Data
	local sdk_ok, sdk = pcall(require, "main.sdk")
	if sdk_ok and sdk and sdk.storage_set then
		sdk.storage_set({ player_profile = data_to_save }, function()
			print("✅ Cloud profile saved to Playgama Storage")
		end, function(err)
			print("⚠️ Cloud save to Playgama Storage failed:", tostring(err))
		end)
	end
end

local function read_local_profile()
	local ok, data = pcall(sys.load, SAVE_PATH)
	if ok and type(data) == "table" and next(data) ~= nil then
		return data
	end
	return nil
end

local function profile_timestamp(data)
	if type(data) ~= "table" then return nil end
	return tonumber(data.saved_at)
end

-- Сравнительная «ценность» профиля. Нужна только для очень старых сейвов,
-- в которых ещё нет saved_at: так мы не затираем более прокачанный профиль.
local function profile_progress_score(data)
	if type(data) ~= "table" then return 0 end
	local score = (tonumber(data.prestige) or 0) * 1000000000
	score = score + (tonumber(data.battles_played) or 0) * 500000
	score = score + (tonumber(data.almaz) or 0) * 1000000
	score = score + (tonumber(data.gold) or 0) * 1000
	if type(data.hero_levels) == "table" then
		for _, level in pairs(data.hero_levels) do
			score = score + (tonumber(level) or 0) * 100000
		end
	end
	if type(data.hero_cards) == "table" then
		for _, cards in pairs(data.hero_cards) do
			score = score + (tonumber(cards) or 0) * 10
		end
	end
	if type(data.available_heroes) == "table" then
		score = score + #data.available_heroes * 100
	end
	return score
end

M._load_state = "idle"
M._load_callbacks = {}
M._pending_cloud_sync = false

local function flush_load_callbacks()
	local callbacks = M._load_callbacks or {}
	M._load_callbacks = {}
	for _, callback in ipairs(callbacks) do
		pcall(callback)
	end
end

local function finish_load()
	M._load_state = "loaded"
	flush_load_callbacks()
	if M._pending_cloud_sync then
		M._pending_cloud_sync = false
		M.save()
	end
end

function M.load(callback)
	if callback then
		table.insert(M._load_callbacks, callback)
	end

	if M._load_state == "loaded" then
		flush_load_callbacks()
		return
	end
	if M._load_state == "loading" then
		return
	end
	M._load_state = "loading"

	local local_data = read_local_profile()
	if local_data then
		M.apply_profile_data(local_data)
		print("Local profile loaded. Tutorial completed: " .. tostring(M.tutorial_completed))
	else
		print("No local save file found. Using defaults (first launch).")
		M.tutorial_completed = false
	end

	-- Async cloud load from Playgama Bridge Storage SDK & CrazyGames SDK
	local sdk_ok, sdk = pcall(require, "main.sdk")
	if not (sdk_ok and sdk and sdk.storage_get) then
		finish_load()
		return
	end

	sdk.storage_get({ "player_profile" }, function(err, cloud_data)
		-- SDK/портал может прислать ответ повторно — обрабатываем только первый.
		if M._load_state ~= "loading" then return end

		local cd = nil
		if type(cloud_data) == "table" then
			if cloud_data.player_profile ~= nil then
				cd = cloud_data.player_profile
			elseif cloud_data[1] ~= nil then
				cd = cloud_data[1]
				if type(cd) == "table" and cd.player_profile ~= nil then
					cd = cd.player_profile
				end
			end
		elseif type(cloud_data) == "string" then
			cd = cloud_data
		end

		-- If serialized as JSON string, parse safely
		if type(cd) == "string" and cd ~= "" then
			local json_ok, decoded = pcall(json.decode, cd)
			if json_ok and type(decoded) == "table" then
				cd = decoded
			else
				cd = nil
			end
		end

		-- Платформа могла сериализовать обёртку { player_profile = ... }
		-- в строку — разворачиваем её после json.decode.
		if type(cd) == "table" and type(cd.player_profile) == "table" then
			cd = cd.player_profile
		elseif type(cd) == "table" and type(cd.player_profile) == "string" then
			local json_ok, decoded = pcall(json.decode, cd.player_profile)
			cd = (json_ok and type(decoded) == "table") and decoded or nil
		end

		if type(cd) == "table" and next(cd) ~= nil then
			local cloud_ts = profile_timestamp(cd)
			local local_ts = profile_timestamp(local_data)
			local use_cloud

			if not local_data then
				use_cloud = true
			elseif cloud_ts and local_ts then
				use_cloud = cloud_ts > local_ts
			elseif cloud_ts then
				-- Локальный сейв старого формата: облачный точно записан позже.
				use_cloud = true
			elseif local_ts then
				-- В облаке старый сейв без метки времени.
				use_cloud = false
			else
				use_cloud = profile_progress_score(cd) > profile_progress_score(local_data)
			end

			if use_cloud then
				print("☁️ Applying cloud save profile data (newer than local).")
				M.apply_profile_data(cd)
			else
				print("ℹ️ Local profile is ahead of cloud save. Keeping local and syncing to cloud.")
			end
			M.save()
		else
			-- Не отправляем локальный сейв, если облако пустое или недоступно:
			-- при таймауте/ошибке чтения это могло бы затереть более новый
			-- облачный профиль. Синхронизация произойдёт при следующем сохранении.
			print("ℹ️ No cloud profile found in Storage or storage empty.")
		end

		finish_load()
	end, function(err)
		if M._load_state ~= "loading" then return end
		print("⚠️ Storage load error:", tostring(err))
		finish_load()
	end)
end

-- ─────────────────────────────────────────────────────────────
--  КОЛЕСО ФОРТУНЫ (LUCKY WHEEL)
-- ─────────────────────────────────────────────────────────────
M.last_free_spin_date = ""

M.WHEEL_SECTORS = {
	{ type = "gold",  amount = 50,  label = "50 Gold",        weight = 25 },
	{ type = "cards", amount = 5,   label = "x5 Hero Cards",  weight = 25 },
	{ type = "gold",  amount = 150, label = "150 Gold",       weight = 15 },
	{ type = "gems",  amount = 5,   label = "5 Gems",         weight = 8  },
	{ type = "cards", amount = 10,  label = "x10 Hero Cards", weight = 15 },
	{ type = "gold",  amount = 250, label = "250 Gold",       weight = 5  },
	{ type = "cards", amount = 20,  label = "x20 Hero Cards", weight = 5  },
	{ type = "chest", amount = 1,   label = "Mystery Chest",  weight = 2  }
}

function M.is_free_spin_available()
	local today = os.date("%Y-%m-%d")
	return M.last_free_spin_date ~= today
end

function M.consume_free_spin()
	M.last_free_spin_date = os.date("%Y-%m-%d")
	M.save()
end

function M.pick_wheel_sector()
	local total_weight = 0
	for _, s in ipairs(M.WHEEL_SECTORS) do
		total_weight = total_weight + s.weight
	end
	local r = math.random(1, total_weight)
	local cur = 0
	for idx, s in ipairs(M.WHEEL_SECTORS) do
		cur = cur + s.weight
		if r <= cur then
			return idx, s
		end
	end
	return 1, M.WHEEL_SECTORS[1]
end

function M.grant_wheel_reward(sector_idx)
	local s = M.WHEEL_SECTORS[sector_idx]
	if not s then return nil end

	local reward_result = { type = s.type, amount = s.amount, label = s.label }

	if s.type == "gold" then
		M.add(0, s.amount, 0)
	elseif s.type == "gems" then
		M.add(0, 0, s.amount)
	elseif s.type == "cards" then
		local pool = (M.available_heroes and #M.available_heroes > 0) and M.available_heroes or { 1, 2, 3, 4 }
		local h_id = pool[math.random(1, #pool)]
		M.add_cards(h_id, s.amount)
		reward_result.hero_id = h_id
	elseif s.type == "chest" then
		local chest_chances = { 1, 1, 1, 2, 2, 3 }
		local dropped_chest_id = chest_chances[math.random(1, #chest_chances)]
		local placed_slot = nil
		for i = 1, 4 do
			local slot = M.chests[i]
			if slot and not slot.id then
				slot.id = dropped_chest_id
				slot.unlock_start_time = 0
				slot.is_opening = false
				placed_slot = i
				break
			end
		end
		if not placed_slot then
			M.add(0, 0, 10)
			reward_result.chest_id = dropped_chest_id
			reward_result.slots_full = true
			reward_result.compensation_gems = 10
		else
			reward_result.chest_id = dropped_chest_id
			reward_result.placed_slot = placed_slot
		end
	end

	M.save()

	local diag = string.format("[STATE] 🎁 Wheel reward credited — Type: %s, Amount: %d | New Balance -> Gold: %d, Gems: %d", tostring(s.type), s.amount or 0, M.gold, M.almaz)
	print(diag)
	if html5 and html5.run then
		pcall(html5.run, string.format("console.log('%%c%s', 'color: #ffffff; background: #2e7d32; font-weight: bold; padding: 3px 8px; border-radius: 4px;');", diag))
	end

	return reward_result
end

-- ─────────────────────────────────────────────────────────────
--  ПРОГРЕССИЯ БОЁВ И ГАРАНТИРОВАННЫЕ ГЕРОИ
-- ─────────────────────────────────────────────────────────────
function M.has_hero(hero_id)
	for _, id in ipairs(M.available_heroes) do
		if id == hero_id then return true end
	end
	return false
end

function M.unlock_hero(hero_id)
	if not is_valid_hero_id(hero_id) or M.has_hero(hero_id) then
		return false
	end
	table.insert(M.available_heroes, hero_id)
	if not M.hero_levels[hero_id] then M.hero_levels[hero_id] = 1 end
	if not M.hero_cards[hero_id] then M.hero_cards[hero_id] = 0 end
	return true
end

function M.get_next_hero_unlock()
	for _, unlock in ipairs(M.HERO_UNLOCKS) do
		if (M.battles_played or 0) < unlock.battle and not M.has_hero(unlock.hero_id) then
			return unlock
		end
	end
	return nil
end

function M.get_battle_team_size()
	-- 2v2 -> 3v3 -> 4v4: первые бои короткие и понятные.
	return math.min(4, 2 + math.floor((M.battles_played or 0) / 2))
end

-- Ускоряет активный сундук на victory_seconds. Возвращает реально снятое время.
function M.advance_active_chests(victory_seconds)
	local now = os.time()
	local applied_total = 0
	for i = 1, 4 do
		local ch = M.chests[i]
		if ch and ch.id and ch.is_opening then
			local cfg = hero_data.chest_config[ch.id]
			if cfg then
				local elapsed = now - (ch.unlock_start_time or now)
				local remaining = math.max(0, cfg.time - elapsed)
				local applied = math.min(victory_seconds, remaining)
				if applied > 0 then
					ch.unlock_start_time = (ch.unlock_start_time or now) - applied
					applied_total = applied_total + applied
				end
			end
		end
	end
	return applied_total
end

function M.register_battle(victory)
	M.battles_played = (M.battles_played or 0) + 1
	if victory then
		M.battles_won = (M.battles_won or 0) + 1
	end

	local new_heroes = {}
	for _, unlock in ipairs(M.HERO_UNLOCKS) do
		if M.battles_played >= unlock.battle and M.unlock_hero(unlock.hero_id) then
			table.insert(new_heroes, unlock.hero_id)
		end
	end

	local chest_seconds = 0
	if victory then
		chest_seconds = M.advance_active_chests(math.random(30, 60))
	end

	M.save()
	return {
		new_heroes = new_heroes,
		chest_seconds = chest_seconds,
		battles_played = M.battles_played,
		battles_won = M.battles_won,
	}
end

-- Первый «мгновенный пак» после 2-й победы: хватает на 1–2 апгрейда.
function M.grant_starter_pack()
	if M.first_pack_claimed then return false end
	M.first_pack_claimed = true

	for _, hero_id in ipairs(M.active_deck) do
		if hero_id then
			M.hero_cards[hero_id] = (M.hero_cards[hero_id] or 0) + 2
		end
	end
	M.gold = (M.gold or 0) + 100
	M.save()
	return true
end

function M.find_upgradeable_hero()
	local best_id = nil
	local best_cost = nil
	for _, hero_id in ipairs(M.active_deck) do
		local level = M.hero_levels[hero_id] or 1
		local cards = M.hero_cards[hero_id] or 0
		local can, gold_cost = hero_data.can_upgrade(hero_id, level, M.gold or 0, cards)
		if can and (best_cost == nil or gold_cost < best_cost) then
			best_id = hero_id
			best_cost = gold_cost
		end
	end
	return best_id
end

function M.upgrade_hero(hero_id)
	local level = M.hero_levels[hero_id] or 1
	local cards = M.hero_cards[hero_id] or 0
	local can, gold_cost, cards_req = hero_data.can_upgrade(hero_id, level, M.gold or 0, cards)
	if not can then
		return false
	end

	M.gold = (M.gold or 0) - gold_cost
	M.hero_cards[hero_id] = cards - cards_req
	M.hero_levels[hero_id] = level + 1
	M.save()
	return true, level + 1
end

-- Ставим нового героя в самый слабый слот колоды, чтобы не заставлять игрока
-- сравнивать цифры в инвентаре.
function M.equip_hero(hero_id)
	if not is_valid_hero_id(hero_id) then return false end
	for _, id in ipairs(M.active_deck) do
		if id == hero_id then return true end
	end

	local target_slot = 1
	local lowest_level = nil
	for i = 1, 4 do
		local id = M.active_deck[i]
		local level = M.hero_levels[id] or 1
		if lowest_level == nil or level < lowest_level then
			lowest_level = level
			target_slot = i
		end
	end
	M.active_deck[target_slot] = hero_id
	M.save()
	return true
end

-- ─────────────────────────────────────────────────────────────
--  ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ
-- ─────────────────────────────────────────────────────────────
function M.add_cards(hero_id, amount)
	M.hero_cards[hero_id] = (M.hero_cards[hero_id] or 0) + amount
	-- Добавляем героя в available, если его там нет
	local found = false
	for _, id in ipairs(M.available_heroes) do
		if id == hero_id then found = true; break end
	end
	if not found then
		table.insert(M.available_heroes, hero_id)
		-- Инициализируем уровень 1, если его не было
		if not M.hero_levels[hero_id] then
			M.hero_levels[hero_id] = 1
		end
	end
end

function M.is_player_turn()
	return M.current_team == M.TEAM_PLAYER
end

function M.switch_turn()
	M.current_team = (M.current_team == M.TEAM_PLAYER) and M.TEAM_ENEMY or M.TEAM_PLAYER
end

-- Синхронная начальная загрузка локального профиля при подключении модуля
local initial_data = read_local_profile()
if initial_data then
	M.apply_profile_data(initial_data)
end

return M
