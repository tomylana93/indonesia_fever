dofile("tests/lib.lua")
local util = require "indonesia_fever_util"
-- Native helper used by stock constructionutil; absent from standalone Lua.
string.split = string.split or function(value, separator)
	local result, start = {}, 1
	while true do
		local first, last = value:find(separator, start, true)
		if not first then result[#result + 1] = value:sub(start); return result end
		result[#result + 1] = value:sub(start, first - 1)
		start = last + 1
	end
end
local function loadSource(path)
	local env = setmetatable({}, { __index = _G })
	assert(load(assert(TIMELINE_SOURCES[path], path), '@' .. path, 't', env))()
	return env.data()
end
local function modifiers(options)
	local result = {}
	game = { config = { tramCatenaryYearFrom = 1875, trackCatenaryYearFrom = 1910 } }
	getCurrentModId = function() return 'indonesia_fever_1' end
	addFileFilter = function(kind, fn)
		local key = 'filter:' .. kind
		result[key] = result[key] or {}
		table.insert(result[key], fn)
	end
	addModifier = function(kind, fn)
		result[kind] = result[kind] or {}
		table.insert(result[kind], fn)
	end
	readData('mod.lua').runFn({ vehicles = 'all' }, { indonesia_fever_1 = options })
	return function(kind, path, data)
		for _, fn in ipairs(result[kind] or {}) do data = fn(path, data) end
		return data
	end, function(path, data)
		for _, fn in ipairs(result['filter:model/vehicle'] or {}) do
			if not fn(path, data) then return false end
		end
		return true
	end
end
local function available(data, year)
	local av = data.metadata and data.metadata.availability or data.availability or data
	return year >= (av.yearFrom or 0) and ((av.yearTo or 0) == 0 or year < av.yearTo)
end
check('historical mode hides early vehicles without retiming stock or bundled models', function()
	local apply, allowed = modifiers({ vehicle_set = 1, historical_tram_electrification = 1, historical_track_electrification = 1 })
	for _, case in ipairs({
		{ 'train/borsig_1860_v2.mdl', false },
		{ 'waggon/open_1850.mdl', true },
		{ 'waggon/d1_spanischb_v2.mdl', true },
		{ 'tram/strassenbahn1850_v2.mdl', false },
		{ 'tram/asia/st_petersburg_v2.mdl', false },
		{ 'tram/usa/horse_trolley_car_v2.mdl', true },
		{ 'tram/halle_v2.mdl', false },
		{ 'tram/dampftram_v2.mdl', false },
		{ 'tram/schst_v2.mdl', true },
		{ 'train/usa/milw_ep_2_v2.mdl', false },
		{ 'train/br89_v2.mdl', true },
		{ 'ship/rigi.mdl', true },
	}) do
		local path = 'models/model/vehicle/' .. case[1]
		local data = loadSource(path)
		local original = util.copy(data.metadata.availability)
		assert(allowed('res/' .. path, data) == case[2], path .. ': filter')
		assert(util.equal(data.metadata.availability, original), path .. ': filter changed dates')
		apply('loadModel', 'res/' .. path, data)
		assert(util.equal(data.metadata.availability, original), path .. ': modifier changed dates')
	end
end)
check('historical infrastructure unlocks at year boundaries and preserves later dates', function()
	local apply = modifiers({ vehicle_set = 1, historical_tram_electrification = 1, historical_track_electrification = 1 })
	local cases = {
		{ 'loadConstruction', 'construction/depot/road_depot_era_a.con', 1850 },
		{ 'loadConstruction', 'construction/depot/shipyard_era_a.con', 1850 },
		{ 'loadConstruction', 'construction/depot/train_depot_era_a.con', 1867 },
		{ 'loadConstruction', 'construction/depot/tram_depot_era_a.con', 1869 },
	}
	for _, case in ipairs(cases) do
		local kind, path, first = table.unpack(case)
		local before = loadSource(path)
		local data = apply(kind, 'res/' .. path, util.copy(before))
		local av = data.metadata and data.metadata.availability or data.availability
		assert(av.yearFrom == first, path .. ': ' .. tostring(av.yearFrom))
		assert(not available(data, first - 1) and available(data, first), path .. ': boundary')
		local oldAv = before.metadata and before.metadata.availability or before.availability
		assert(av.yearTo == oldAv.yearTo, path .. ': retirement changed')
	end
	local track = apply('loadTrack', 'res/config/track/standard.lua', { yearFrom = 0, yearTo = 0 })
	assert(track.yearFrom == 1867 and track.yearTo == 0)
	local street = apply('loadStreet', 'res/config/street/standard/town_small_old.lua', readData('res/config/street/standard/town_small_old.lua'))
	assert(street.yearFrom == 1850)
	for _, case in ipairs({
		{ 'signal_path_a.mdl', 1867, 1925 },
		{ 'signal_path_a_one_way.mdl', 1867, 1925 },
		{ 'signal_waypoint.mdl', 1867, 0 },
		{ 'signal_waypoint_horn.mdl', 1867, 0 },
		{ 'signal_path_c.mdl', 2000, 0 },
	}) do
		local path = 'models/model/railroad/' .. case[1]
		local av = apply('loadModel', 'res/' .. path, loadSource(path)).metadata.availability
		assert(av.yearFrom == case[2] and (av.yearTo or 0) == case[3], path .. ': ' .. tostring(av.yearFrom))
	end
	local streetWaypoint = { metadata = { signal = { type = 'WAYPOINT' }, availability = { yearFrom = 0 } } }
	assert(apply('loadModel', 'res/models/model/street/signal_waypoint.mdl', streetWaypoint).metadata.availability.yearFrom == 0)
	local future = apply('loadTrack', 'res/config/track/high_speed.lua', { yearFrom = 1925 })
	assert(future.yearFrom == 1925)
	local depot = apply('loadConstruction', 'res/construction/depot/tram_depot_era_a.con', loadSource('construction/depot/tram_depot_era_a.con'))
	assert(depot.params[1].yearFrom == 1899)
	local railDepot = apply('loadConstruction', 'res/construction/depot/train_depot_era_a.con', loadSource('construction/depot/train_depot_era_a.con'))
	assert(railDepot.params[2].yearFrom == 1925)
end)
check('timeline handles bundled horse trams and leaves other mods and default mode intact', function()
	local path = 'models/model/vehicle/tram/strassenbahn1850_v2.mdl'
	local apply, allowed = modifiers({ vehicle_set = 1 })
	local own = loadSource(path)
	local first = own.metadata.availability.yearFrom
	assert(not allowed('C:\\mods\\indonesia_fever_1\\res\\' .. path, own))
	assert(own.metadata.availability.yearFrom == first)
	local other = loadSource(path)
	local original = util.copy(other)
	apply('loadModel', 'mods/another_mod/res/' .. path, other)
	assert(allowed('mods/another_mod/res/' .. path, other))
	assert(util.equal(other, original))
	local applyDefault, allowedDefault = modifiers({ vehicle_set = 0 })
	local model = loadSource(path)
	local first = model.metadata.availability.yearFrom
	assert(applyDefault('loadModel', 'res/' .. path, model).metadata.availability.yearFrom == first)
	assert(allowedDefault('res/' .. path, model))
	local depot = applyDefault('loadConstruction', 'res/construction/depot/tram_depot_era_a.con', loadSource('construction/depot/tram_depot_era_a.con'))
	assert(depot.availability.yearFrom == nil and depot.params[1].yearFrom == 1875)
end)
check('tram depot icon and era entrances preserve electric and horse tram lanes', function()
	local hook = require 'indonesia_fever_tram_depot'
	local data = hook.adjust(loadSource('construction/depot/tram_depot_era_a.con'))
	assert(data.description.icon == hook.icon)
	for _, suffix in ipairs({ '.tga', '@2x.tga' }) do
		assert(io.open('res/textures/' .. hook.icon:gsub('%.tga$', suffix), 'rb')):close()
	end
	for _, case in ipairs({ {1869, 'old'}, {1945, 'mid'}, {1990, 'new'} }) do
		for electric = 0, 1 do
			local params = { year = case[1], seed = 1, tramCatenary = electric }
			local result = data.updateFn(params)
			local original = loadSource('construction/depot/tram_depot_era_a.con').updateFn(params)
			assert(result.edgeLists[1].params.type == 'street_depot/entrance_' .. case[2] .. '.lua')
			assert(result.edgeLists[1].params.tramTrackType == (electric == 1 and 'ELECTRIC' or 'YES'))
			result.edgeLists[1].params.type = original.edgeLists[1].params.type
			assert(util.equal(result, original), 'depot geometry or lanes changed')
		end
	end
end)
check('street station without an offered tram track param builds without tram track', function()
	local path = 'construction/station/street/modular_terminal.con'
	local apply = modifiers({ vehicle_set = 1, historical_tram_electrification = 1 })
	local con = loadSource(path)
	local seen
	con.updateFn = function(params) seen = params.tramTrack; return {} end
	con = apply('loadConstruction', 'res/' .. path, con)
	-- 1850: both stock tramTrack params are gated out (1869 and the 1899 catenary year).
	for _, param in ipairs(con.params) do
		if param.key == 'tramTrack' then assert(not available(param, 1850) and param.yearFrom >= 1869) end
	end
	con.updateFn({ year = 1850, modules = {} })
	assert(seen == 0, 'missing tramTrack must not fall back to electric: ' .. tostring(seen))
	con.updateFn({ year = 1900, modules = {}, tramTrack = 2 })
	assert(seen == 2)
end)
finishChecks()
