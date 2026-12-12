-- Automatic station and line names (res/scripts/indonesia_fever_naming.lua and
-- res/config/game_script/indonesia_fever_naming.lua) on a stand-in map, run by tools/naming/check_naming.py.
dofile("tests/lib.lua")
local naming = require 'indonesia_fever_naming'
local strings = readData('strings.lua')
local function translator(language)
	return function(key) return strings[language][key] or key end
end

check('every name pattern is localized in en and id', function()
	for key in pairs(naming.DEFAULT_PATTERNS) do
		assert(strings.en[key] == naming.DEFAULT_PATTERNS[key], 'en differs from the fallback: ' .. key)
		assert(strings.id[key], 'missing id pattern: ' .. key)
	end
	local mod = readData('mod.lua')
	for _, key in ipairs({ 'auto_station_name', 'auto_line_name', 'auto_vehicle_name', 'auto_name_existing' }) do
		local found
		for _, param in ipairs(mod.info.params) do
			if param.key == key then found = param end
		end
		assert(found, 'missing mod param ' .. key)
		for _, language in ipairs({ 'en', 'id' }) do
			assert(strings[language][found.name] and strings[language][found.tooltip], key .. ' label not localized in ' .. language)
		end
	end
end)

check('station names follow the language pattern, direction and duplicates', function()
	local id, en = naming.resolvePatterns(translator('id')), naming.resolvePatterns(translator('en'))
	local fallback = naming.resolvePatterns(function(key) return key end)
	assert(fallback.autoname_station_rail == '%1 Station', 'untranslated keys must keep the English fallback')
	assert(naming.stationName(id, { kind = 'rail', town = 'Bandung', dx = 0, dy = 0 }, {}) == 'Stasiun Bandung')
	assert(naming.stationName(en, { kind = 'rail', town = 'Bandung', dx = 0, dy = 0 }, {}) == 'Bandung Station')
	local taken = { ['Stasiun Bandung'] = true }
	local name, place = naming.stationName(id, { kind = 'rail', town = 'Bandung', dx = 900, dy = 100 }, taken)
	assert(name == 'Stasiun Bandung Timur' and place == 'Bandung Timur', name)
	assert(naming.stationName(id, { kind = 'rail', town = 'Bandung', dx = 10, dy = 10 }, taken) == 'Stasiun Bandung Kota')
	taken['Stasiun Bandung Timur'] = true
	assert(naming.stationName(id, { kind = 'rail', town = 'Bandung', dx = 900, dy = 0 }, taken) == 'Stasiun Bandung Timur 2')
	assert(naming.stationName(id, { kind = 'truck', town = 'Cirebon', industry = 'Pabrik Gula' }, {}) == 'Bongkar Muat Pabrik Gula')
	assert(naming.stationName(id, { kind = 'stop', town = 'Bandung', street = 'Jalan Braga' }, {}) == 'Halte Jalan Braga')
	assert(naming.stationName(id, { kind = 'bus', town = nil }, {}) == nil, 'no place, no name')
	assert(naming.stationKind('station/rail/modular_station/x.con', false) == 'rail')
	assert(naming.stationKind('station/rail/cargo.con', true) == 'rail_cargo')
	assert(naming.stationKind('station/street/modular_terminal.con', false) == 'bus')
	assert(naming.stationKind('station/water/harbor.con', true) == 'harbor')
	assert(naming.stationKind('station/air/airport.con', false) == 'airport')
	assert(naming.stationKind(nil, false, true) == 'stop')
	assert(naming.stationKind('other/thing.con', false) == nil)
end)

check('line names use mode, number, first and farthest stop', function()
	local id = naming.resolvePatterns(translator('id'))
	local stops = { { label = 'Bandung', x = 0, y = 0 }, { label = 'Cimahi', x = 100, y = 0 }, { label = 'Jakarta', x = 9000, y = 0 }, { label = 'Bekasi', x = 8000, y = 0 } }
	assert(naming.lineName(id, 'rail', 1, stops) == 'KA 1: Bandung – Jakarta')
	assert(naming.lineName(id, 'bus', 3, { { label = 'Bogor' }, { label = 'Bogor' } }) == 'Bus 3: Bogor')
	assert(naming.lineMode('ROAD', true) == 'truck' and naming.lineMode('road', false) == 'bus')
	assert(naming.lineMode('RAIL', true) == 'rail_cargo' and naming.lineMode('TRAM') == 'tram')
	assert(naming.lineName(id, nil, 1, stops) == nil)
	assert(naming.format('%1 50%', 'A%2') == 'A%2 50%', 'names containing % stay intact')
end)

-- Stand-in map for the game script: entities by id, names set through setName.
local function world()
	local w = { entities = {}, names = {} }
	function w.add(e) w.entities[e.id] = e end
	game = {
		config = { _IndonesiaFever_AutoStationName = true, _IndonesiaFever_AutoLineName = true, _IndonesiaFever_AutoVehicleName = true },
		interface = {
			getTowns = function()
				local ids = {}
				for id, e in pairs(w.entities) do if e.type == 'TOWN' then ids[#ids + 1] = id end end
				return ids
			end,
			getEntity = function(id) return w.entities[id] end,
			getEntities = function(_, filter)
				local ids = {}
				for id, e in pairs(w.entities) do if e.type == filter.type then ids[#ids + 1] = id end end
				table.sort(ids)
				return ids
			end,
			setName = function(id, name) w.entities[id].name = name end,
			sendScriptEvent = function() end,
		},
	}
	api = {} -- new API calls fail and fall back to game.interface
	return w
end

local function loadScript()
	local env = setmetatable({}, { __index = _G })
	assert(loadfile('res/config/game_script/indonesia_fever_naming.lua', 't', env))()
	local script = env.data()
	script.load(nil)
	script.handleEvent(0, '__indonesia_fever_naming__', 'patterns', naming.resolvePatterns(translator('id')))
	return script
end

local function scan(script)
	script.handleEvent(0, '__indonesia_fever_naming__', 'scan', {})
	script.update()
end

local function addStation(w, group, station, con, x, fileName)
	w.add({ id = group, type = 'STATION_GROUP', name = 'Default ' .. group, position = { x, 0, 0 }, stations = { station } })
	w.add({ id = station, type = 'STATION', name = 'Default ' .. group, position = { x, 0, 0 }, stationGroup = group, cargo = false })
	if con then w.add({ id = con, type = 'CONSTRUCTION', name = 'Default ' .. group, fileName = fileName, position = { x, 0, 0 }, stations = { station } }) end
end

check('game script names new stations and lines and keeps player names', function()
	local w = world()
	local print0 = print
	print = function() end
	local ok, err = pcall(function()
		w.add({ id = 1, type = 'TOWN', name = 'Bandung', position = { 0, 0, 0 } })
		local script = loadScript()
		scan(script) -- first run on an empty map
		addStation(w, 10, 20, 30, 0, 'station/rail/modular_station/station.con')
		addStation(w, 11, 21, 31, 1000, 'station/rail/modular_station/station.con')
		addStation(w, 12, 22, nil, 60)
		w.add({ id = 40, type = 'LINE', name = 'Line 1', stops = { 10, 11 } })
		scan(script)
		assert(w.entities[10].name == 'Stasiun Bandung', w.entities[10].name)
		assert(w.entities[20].name == 'Stasiun Bandung' and w.entities[30].name == 'Stasiun Bandung', 'station and construction follow the group')
		assert(w.entities[11].name == 'Stasiun Bandung Timur', w.entities[11].name)
		assert(w.entities[12].name == 'Halte Bandung', w.entities[12].name)
		assert(w.entities[40].name == 'KA 1: Bandung – Bandung Timur', w.entities[40].name)
		scan(script) -- confirms the names
		w.entities[10].name = 'Gambir'
		scan(script)
		assert(w.entities[10].name == 'Gambir', 'player station name overwritten')
		assert(w.entities[40].name == 'KA 1: Gambir – Bandung Timur', w.entities[40].name)
		scan(script)
		w.entities[40].name = 'Argo Parahyangan'
		w.entities[40].stops = { 11, 10, 12 }
		scan(script)
		assert(w.entities[40].name == 'Argo Parahyangan', 'player line name overwritten')
		w.add({ id = 41, type = 'LINE', name = 'Line 2', stops = { 12, 10 } })
		scan(script)
		assert(w.entities[41].name == 'Bus 1: Bandung – Gambir', w.entities[41].name)
		local saved = script.save()
		local reloaded = loadScript()
		reloaded.load(saved)
		scan(reloaded)
		assert(w.entities[10].name == 'Gambir' and w.entities[41].name == 'Bus 1: Bandung – Gambir', 'state survives save/load')
	end)
	print = print0
	assert(ok, err)
end)

check('existing stations and lines keep their names unless renaming is enabled', function()
	for _, existing in ipairs({ false, true }) do
		local w = world()
		game.config._IndonesiaFever_AutoNameExisting = existing
		local print0 = print
		print = function() end
		local ok, err = pcall(function()
			w.add({ id = 1, type = 'TOWN', name = 'Bandung', position = { 0, 0, 0 } })
			addStation(w, 10, 20, 30, 0, 'station/rail/modular_station/station.con')
			w.add({ id = 40, type = 'LINE', name = 'Line 1', stops = { 10 } })
			local script = loadScript()
			scan(script)
			if existing then
				assert(w.entities[10].name == 'Stasiun Bandung' and w.entities[40].name == 'KA 1: Bandung', w.entities[40].name)
			else
				assert(w.entities[10].name == 'Default 10' and w.entities[40].name == 'Line 1', 'existing names changed')
			end
			game.config._IndonesiaFever_AutoStationName = false
			addStation(w, 11, 21, 31, 1000, 'station/rail/modular_station/station.con')
			scan(script)
			assert(w.entities[11].name == 'Default 11', 'named while the setting is Off')
			game.config._IndonesiaFever_AutoStationName = true
			scan(script)
			assert(w.entities[11].name == 'Default 11', 'stations built while Off are renamed later')
		end)
		print = print0
		assert(ok, err)
	end
end)

check('vehicle names use mode, line number and a two-digit number', function()
	local en, id = naming.resolvePatterns(translator('en')), naming.resolvePatterns(translator('id'))
	assert(naming.vehicleName(en, 'truck', 1, 3) == 'Truck 1-03', naming.vehicleName(en, 'truck', 1, 3))
	assert(naming.vehicleName(id, 'rail_cargo', 2, 12) == 'KA Barang 2-12', naming.vehicleName(id, 'rail_cargo', 2, 12))
	assert(naming.vehicleName(id, nil, 2, 1) == nil, 'a line without a mode names no vehicles')
end)

check('game script numbers line vehicles and keeps player names', function()
	local w = world()
	local print0 = print
	print = function() end
	local ok, err = pcall(function()
		w.add({ id = 1, type = 'TOWN', name = 'Bandung', position = { 0, 0, 0 } })
		addStation(w, 11, 21, nil, 1500)
		w.add({ id = 40, type = 'LINE', name = 'Old Line', stops = { 11 } })
		w.add({ id = 50, type = 'VEHICLE', name = 'Old Bus', line = 40 })
		local script = loadScript()
		scan(script)
		addStation(w, 12, 22, nil, 60)
		addStation(w, 13, 23, nil, 900)
		w.add({ id = 41, type = 'LINE', name = 'Line 1', stops = { 12, 13 } })
		w.entities[50].line = 41
		w.add({ id = 51, type = 'VEHICLE', name = 'Bus', line = 41 })
		w.add({ id = 52, type = 'VEHICLE', name = 'Bus', line = 41 })
		scan(script)
		assert(w.entities[41].name:find('^Bus 1: '), w.entities[41].name)
		assert(w.entities[50].name == 'Old Bus', 'a vehicle from before the first run was renamed')
		assert(w.entities[51].name == 'Bus 1-01' and w.entities[52].name == 'Bus 1-02', w.entities[51].name .. ', ' .. w.entities[52].name)
		scan(script) -- confirms the names
		w.entities[52].name = 'Si Biru'
		scan(script)
		assert(w.entities[52].name == 'Si Biru', 'player vehicle name overwritten')
		w.entities[51] = nil -- sold
		w.add({ id = 53, type = 'VEHICLE', name = 'Bus', line = 41 })
		scan(script)
		assert(w.entities[53].name == 'Bus 1-03', 'vehicle numbers are reused: ' .. w.entities[53].name)
		w.add({ id = 14, type = 'STATION_GROUP', name = 'Default 14', position = { 3000, 0, 0 }, stations = { 24 } })
		w.add({ id = 24, type = 'STATION', name = 'Default 14', position = { 3000, 0, 0 }, stationGroup = 14, cargo = false })
		w.add({ id = 42, type = 'LINE', name = 'Line 2', stops = { 13, 14 } })
		scan(script)
		w.entities[53].line = 42
		scan(script)
		assert(w.entities[53].name == 'Bus 2-01', 'moved vehicle keeps its old line number: ' .. w.entities[53].name)
		game.config._IndonesiaFever_AutoVehicleName = false
		w.add({ id = 54, type = 'VEHICLE', name = 'Bus', line = 41 })
		scan(script)
		game.config._IndonesiaFever_AutoVehicleName = true
		scan(script)
		assert(w.entities[54].name == 'Bus', 'vehicles bought while Off are renamed later')
		local reloaded = loadScript()
		reloaded.load(script.save())
		w.add({ id = 55, type = 'VEHICLE', name = 'Bus', line = 41 })
		scan(reloaded)
		assert(w.entities[55].name == 'Bus 1-04', 'vehicle counter survives save/load: ' .. w.entities[55].name)
	end)
	print = print0
	assert(ok, err)
end)

finishChecks()
