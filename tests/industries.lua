package.path = 'res/scripts/?.lua;' .. GAME_RES .. '/scripts/?.lua;' .. package.path
_ = function(value) return value end
-- Game-provided iterator; actual industryutil/constructionutil run unchanged.
orderedPairs = function(values)
	local keys = {}
	for key in pairs(values) do keys[#keys + 1] = key end
	table.sort(keys)
	local i = 0
	return function() i = i + 1; local key = keys[i]; if key then return key, values[key] end end
end
randomSeedFix = math.randomseed
local failures, checks = 0, 0
local function check(name, fn)
	checks = checks + 1
	local ok, err = pcall(fn)
	print((ok and 'PASS ' or 'FAIL ') .. name .. (ok and '' or ': ' .. tostring(err)))
	if not ok then failures = failures + 1 end
end
local function readData(path)
	local env = setmetatable({}, { __index = _G })
	assert(loadfile(path, 't', env))()
	return env.data()
end
check('all Lua and asset data parse', function()
	for _, path in ipairs(SYNTAX_FILES) do assert(loadfile(path), path) end
end)
check('animal option zeroes model density without filtering models', function()
	local oldGame, oldId, oldFilter, oldModifier = game, getCurrentModId, addFileFilter, addModifier
	local ok, err = pcall(function()
		getCurrentModId = function() return 'indonesia_fever' end
		addFileFilter = function() error('animal option must not filter resource files') end
		for _, option in ipairs({ 0, 1, 'missing', 'no-mod-params' }) do
			local modifiers = {}
			addModifier = function(kind, fn) if kind == 'loadModel' then modifiers[#modifiers + 1] = fn end end
			game = { config = { animal = { populationDensityMultiplier = 2.5, useLocalSpawning = true } } }
			local mod = readData('mod.lua')
			local params = {
				indonesia_fever = option == 'missing' and {} or { spawn_animals = option },
			}
			if option == 'no-mod-params' then params = nil end
			mod.runFn({}, params)
			-- The engine asserts the global multiplier stays above zero.
			assert(game.config.animal.populationDensityMultiplier == 2.5)
			assert(game.config.animal.useLocalSpawning == true)
			local animal = { metadata = { animal = { config = { density = 4 } } } }
			local vehicle = { metadata = { transportVehicle = { compartments = {} } } }
			for _, fn in ipairs(modifiers) do
				animal = fn('res/models/model/animal/deer.mdl', animal)
				vehicle = fn('res/models/model/vehicle/x.mdl', vehicle)
			end
			assert(animal.metadata.animal.config.density == (option == 1 and 0 or 4))
			assert(vehicle.metadata.transportVehicle)
		end
	end)
	game, getCurrentModId, addFileFilter, addModifier = oldGame, oldId, oldFilter, oldModifier
	assert(ok, err)
end)
check('historical vehicle filters keep exact names and allow other mods', function()
	local oldFilter = addFileFilter
	local filters = {}
	addFileFilter = function(kind, fn) filters[kind] = fn end
	local ok, err = pcall(function() require('indonesia_fever_vehicle_filter').install() end)
	addFileFilter = oldFilter
	assert(ok, err)
	for _, case in ipairs({
		{ kind = 'model/vehicle', prefix = 'res/models/model/vehicle/', name = 'horse_cart_as_1850.mdl' },
		{ kind = 'multipleUnit', prefix = 'res/config/multiple_unit/', name = 'ice1.lua' },
	}) do
		local filter = assert(filters[case.kind])
		assert(filter(case.prefix .. case.name))
		assert(not filter(case.prefix .. 'unlisted_' .. case.name))
		assert(not filter(case.prefix .. case.name .. '.bak'))
		assert(filter('mods/another_mod/' .. case.prefix .. 'unlisted.mdl'))
	end
end)
check('shared table helpers isolate nested changes and compare full contents', function()
	local util = require 'indonesia_fever_util'
	local original = { nested = { value = 7 }, enabled = false }
	local copied = util.copy(original)
	assert(util.equal(original, copied))
	copied.nested.value = 8
	assert(original.nested.value == 7 and not util.equal(original, copied))
	assert(not util.equal({}, { enabled = false }))
	assert(not util.equal(1, '1'))
end)
check('all mod option labels exist in both languages', function()
	local labels = readData('strings.lua')
	for _, param in ipairs(readData('mod.lua').info.params) do
		for _, locale in ipairs({ 'en', 'id' }) do
			assert(labels[locale][param.name], param.name)
			assert(labels[locale][param.tooltip], param.tooltip)
			for _, value in ipairs(param.values) do assert(labels[locale][value], value) end
		end
	end
end)
local catalog = {}
check('all industries load with installed industryutil', function()
	for _, path in ipairs(INDUSTRY_FILES) do
		local con = readData(path)
		local result = con.updateFn({ seed = 42, paramX = 0, paramY = 0, state = { groups = {} } })
		catalog[path:match('([^/]+)%.con$')] = { con = con, result = result }
		assert(result.rule and result.stocks and #result.models > 0, path)
	end
end)
local cb = require 'indonesia_fever_callbacks'
check('truck station hook keeps stock platforms, swaps access roads and adds a ground bay', function()
	local labels = readData('strings.lua')
	local util = require 'indonesia_fever_util'
	local transf = require 'transf'
	local stockPath = 'station/street/modular_terminal.con'
	local groundBay = 'station/street/indonesia_fever_ground_bay.module'
	local lamp = 'station/rail/asset/cargo_lamps.mdl'
	local stock = {}
	local function loadStock(name)
		if not stock[name] then
			if name == groundBay then
				stock[name] = readData('res/construction/' .. name)
			else
				local env = setmetatable({}, { __index = _G })
				assert(load(assert(VANILLA_STREET_STATION[name], name), name, 't', env))()
				stock[name] = env.data()
			end
		end
		return stock[name]
	end
	local function adjusted()
		local base = loadStock(stockPath)
		local con = setmetatable({ constructionTemplates = {} }, { __index = base })
		for index, template in ipairs(base.constructionTemplates) do
			con.constructionTemplates[index] = util.copy(template)
		end
		con.updateFn = base.updateFn
		return cb.constructionCallback('res/construction/' .. stockPath, con)
	end
	local function mangle(i, j, variant) return 200000 * (j + 100) + 100 * (i + 100) + variant end
	local function build(con, templateIndex, platL, platR, length, year, options, platform, oneWay)
		local layout = con.createTemplateFn({ platL = platL, platR = platR, length = length, length2 = length, year = year, templateIndex = templateIndex })
		if oneWay then
			-- Separate one-way entrance (bottom) and exit (top) instead of the two-way default.
			layout[mangle(55, 0, 3)] = nil
			layout[mangle(55, 0, 4)] = 'station/street/entrance.module'
			layout[mangle(55, 1, 5)] = 'station/street/exit.module'
		end
		local modules, ids = {}, {}
		for slotId, file in pairs(layout) do
			if platform and (file == 'station/street/cargo_platform.module' or file == groundBay) then file = platform end
			modules[slotId] = loadStock(file)
			ids[#ids + 1] = slotId
		end
		table.sort(ids)
		local params = { year = year, tramTrack = 0, modules = modules }
		for key, value in pairs(options) do params[key] = value end
		local result = con.updateFn(params)
		local slots = {}
		for _, slot in ipairs(result.slots) do slots[slot.id] = slot end
		-- Engine stand-in: run each placed module in its slot, then finish.
		for _, id in ipairs(ids) do
			local slot = assert(slots[id], 'missing slot ' .. id)
			local tag = '__module_' .. tostring(id)
			modules[id].updateFn(result, slot.transf, tag, id, function(model, t)
				table.insert(result.models, { id = model, transf = transf.mul(slot.transf, t), tag = tag })
			end, params)
		end
		result.terminateConstructionHook()
		return result
	end
	local function fills(result)
		local keys = {}
		for _, face in ipairs(result.groundFaces) do
			for _, mode in ipairs(face.modes) do
				if mode.type == 'FILL' then keys[#keys + 1] = mode.key end
			end
		end
		return keys
	end
	local function streets(result)
		local types = {}
		for _, edgeList in ipairs(result.edgeLists) do types[#types + 1] = edgeList.params.type end
		return types
	end

	local con = adjusted()
	for index, template in ipairs(con.constructionTemplates) do
		local options = {}
		for _, param in ipairs(template.data.params) do options[param.key] = param end
		local cargo = template.constructionType == 'STREET_STATION_CARGO'
		assert((options.indonesiaFeverAccessRoad ~= nil) == cargo and options.indonesiaFeverFence == nil, index)
		if cargo then
			assert(options.platL.defaultIndex == (template.availability.yearFrom == 1850 and 0 or 1))
			local option = options.indonesiaFeverAccessRoad
			assert(#option.values == 2, 'access road offers country and town only')
			for _, locale in ipairs({ 'en', 'id' }) do
				assert(labels[locale][option.name], option.name)
				for _, value in ipairs(option.values) do assert(labels[locale][value], value) end
			end
		end
	end
	-- Truck station templates: up to 6 platform columns a side and 100 m, stock defaults kept.
	for index, template in ipairs(con.constructionTemplates) do
		local cargo = template.constructionType == 'STREET_STATION_CARGO'
		for _, param in ipairs(template.data.params) do
			local count = ({ platL = 7, platR = 7, length = 10, length2 = 10 })[param.key]
			if count then
				assert(#param.values == (cargo and count or (param.key:find('plat') and 4 or 3)), index .. ' ' .. param.key)
				assert(param.defaultIndex < #param.values)
			end
		end
	end
	local bayData = loadStock(groundBay)
	for _, locale in ipairs({ 'en', 'id' }) do
		assert(labels[locale][bayData.description.name] and labels[locale][bayData.description.description], locale)
	end

	-- Access roads: country and town, two-way and one-way, each era, on the stock cross-sections.
	local base = loadStock(stockPath)
	local stockRoads = {
		two = readData(GAME_RES .. '/config/street/street_station/entrance_old.lua'),
		one = readData(GAME_RES .. '/config/street/street_station/entrance_one_way_old.lua'),
	}
	local eras = { { 1900, 3, 'era_a', 'old' }, { 1930, 4, 'era_b', 'early' }, { 1950, 4, 'era_b', 'mid' }, { 2000, 5, 'era_c', 'new' } }
	for _, era in ipairs(eras) do
		for road, kind in pairs({ [0] = 'country', [1] = 'town' }) do
			local found, types = {}, {}
			for _, oneWay in ipairs({ false, true }) do
				for _, street in ipairs(streets(build(con, era[2], 1, 1, 1, era[1], { indonesiaFeverAccessRoad = road }, nil, oneWay))) do
					types[#types + 1] = street
				end
			end
			for _, street in ipairs(types) do
				assert(not street:find('/entrance_', 1, true), era[3] .. ' ' .. kind .. ' kept ' .. street)
				local flow = street:find('_one_way_', 1, true) and 'one' or 'two'
				assert(street == 'street_station/indonesia_fever_' .. kind .. (flow == 'one' and '_one_way_' or '_') .. era[4] .. '.lua', street)
				found[flow] = true
				local data, reference = readData('res/config/street/' .. street), stockRoads[flow]
				for _, key in ipairs({ 'numLanes', 'streetWidth', 'sidewalkWidth' }) do
					assert(data[key] == reference[key], street .. ' ' .. key)
				end
				assert(#(data.laneConfig or {}) == #(reference.laneConfig or {}), street .. ' lanes')
				-- Country roads are kerbless; town roads keep the 0.3 m sidewalk of the stock walkway.
				assert(data.sidewalkHeight == (kind == 'town' and 0.3 or 0), street .. ' sidewalk height')
				assert(data.aiLock and data.yearFrom <= era[1] and (data.yearTo == 0 or data.yearTo >= era[1]), street)
			end
			assert(found.one and found.two, era[3] .. ' ' .. kind .. ' misses a flow')
		end
	end

	local function point(model, node)
		local m, p = model.transf, node[1]
		local function axis(i) return m[i] * p[1] + m[i + 4] * p[2] + m[i + 8] * p[3] + m[i + 12] end
		return axis(1), axis(2), axis(3)
	end
	for _, era in ipairs(eras) do
		for _, layout in ipairs({ { 0, 2 }, { 2, 0 }, { 1, 1 }, { 3, 3 } }) do
			local label = era[3] .. ' L' .. layout[1] .. ' R' .. layout[2]
			local options = { indonesiaFeverAccessRoad = 0 }
			-- Era A starts with ground bays; later eras keep the stock platforms.
			local defaults = con.createTemplateFn({ platL = layout[1], platR = layout[2], length = 1, length2 = 1, year = era[1], templateIndex = era[2] })
			for _, file in pairs(defaults) do
				assert(file ~= (era[3] == 'era_a' and 'station/street/cargo_platform.module' or groundBay), label .. ' default ' .. file)
			end
			-- Stock platforms: model list unchanged apart from Era A lamps; outer slots stay free for cargo buildings.
			local platform = 'station/street/cargo_platform.module'
			local result = build(con, era[2], layout[1], layout[2], 1, era[1], options, platform)
			local expected = {}
			for _, model in ipairs(build(base, era[2], layout[1], layout[2], 1, era[1], options, platform).models) do
				if not (era[3] == 'era_a' and model.id == lamp) then
					-- The raised walkway becomes its flat copy in place.
					expected[#expected + 1] = model.id:gsub('^station/road/streetstation/pedestrian_(era_%a)/', 'station/road/indonesia_fever_walkway/%1/')
				end
			end
			assert(#result.models == #expected, label .. ' model count')
			local walkways = 0
			for i, id in ipairs(expected) do
				assert(result.models[i].id == id, label .. ' model ' .. i)
				if id:find('indonesia_fever_walkway/', 1, true) then
					walkways = walkways + 1
					local data = readData('res/models/model/' .. id)
					assert(not data.lods[1].node.children, id .. ' keeps a mesh')
					for _, lanes in ipairs(data.metadata.transportNetworkProvider.laneLists) do
						-- The game refuses a lane list that connects the same two points twice.
						local edges = {}
						for i = 1, #lanes.nodes, 2 do
							local a, b = lanes.nodes[i][1], lanes.nodes[i + 1][1]
							for _, node in ipairs({ a, b }) do assert(math.abs(node[3]) < 1e-6, id .. ' lane above ground') end
							local ka = string.format('%.3f/%.3f', a[1], a[2])
							local kb = string.format('%.3f/%.3f', b[1], b[2])
							local key = ka < kb and ka .. '-' .. kb or kb .. '-' .. ka
							assert(not edges[key], id .. ' repeats lane ' .. key)
							edges[key] = true
						end
					end
				end
			end
			assert(walkways > 0, label .. ' has no walkway')
			for _, key in ipairs(fills(result)) do
				assert(key == (era[3] == 'era_a' and 'indonesia_fever_truck_yard.gtex.lua' or 'industry_floor_high_priority.gtex.lua'), label .. ' ' .. key)
			end

			-- Ground bays: terminals on ground-level lanes, no raised platform, lamps on the ground.
			local bay = build(con, era[2], layout[1], layout[2], 1, era[1], options, groundBay)
			local segments = era[3] == 'era_a' and 0 or (layout[1] + layout[2]) * 2
			local nodes, cargoNodes, lamps = {}, {}, 0
			for index, model in ipairs(bay.models) do
				assert(not model.id:find('cargo_pltfrm', 1, true), label .. ' raised platform ' .. model.id)
				if model.id == lamp then
					lamps = lamps + 1
					assert(math.abs(model.transf[15]) < 1e-6, label .. ' lamp floats')
				end
				if model.id:find('indonesia_fever_ground_bay/', 1, true) then
					local data = readData('res/models/model/' .. model.id)
					for _, lanes in ipairs(data.metadata.transportNetworkProvider.laneLists) do
						if lanes.transportModes[1] == 'CARGO' then
							for _, node in ipairs(lanes.nodes) do
								local x, y, z = point(model, node)
								assert(math.abs(z) < 1e-6, label .. ' cargo lane above ground')
								local key = string.format('%.2f/%.2f', x, y)
								nodes[key] = nodes[key] or {}
								nodes[key][index] = true
								if model.id:find('cargo_path_rep', 1, true) then cargoNodes[#cargoNodes + 1] = key end
							end
						end
					end
				end
			end
			assert(lamps == segments, label .. ' lamps ' .. lamps)
			-- Every terminal lane end meets a neighbouring bay segment or an end cap.
			for _, key in ipairs(cargoNodes) do
				local owners = 0
				for _ in pairs(nodes[key]) do owners = owners + 1 end
				assert(owners >= 2, label .. ' loose cargo lane at ' .. key)
			end
			for coordI, column in pairs(bay.coord2terminalInfo) do
				for coordJ, info in pairs(column) do
					local terminal = bay.models[info.model + 1]
					assert(terminal.id:find('indonesia_fever_ground_bay/' .. era[3] .. '/cargo_path_rep', 1, true), label .. ' terminal ' .. terminal.id)
					assert(readData('res/models/model/' .. terminal.id).metadata.transportNetworkProvider.terminals[1], terminal.id)
				end
			end
		end
	end

	-- The largest template: 6 columns a side, 100 m, ground bays and stock platforms.
	for _, case in ipairs({ { 3, 1900 }, { 5, 2000 } }) do
		local big = build(con, case[1], 6, 6, 9, case[2], { indonesiaFeverAccessRoad = 0 })
		local terminals = 0
		for _, column in pairs(big.coord2terminalInfo) do for _ in pairs(column) do terminals = terminals + 1 end end
		assert(terminals == 12 * 10, 'big station terminals ' .. terminals)
	end

	-- Access road length: the outer end moves out along the street, tangents follow.
	for lengthIndex, length in ipairs({ 20, 40, 60, 80, 100 }) do
		for _, oneWay in ipairs({ false, true }) do
			local result = build(con, 4, 1, 1, 1, 1950, { indonesiaFeverAccessRoad = 1, indonesiaFeverAccessLength = lengthIndex - 1 }, nil, oneWay)
			for _, edgeList in ipairs(result.edgeLists) do
				local a, b = edgeList.edges[1], edgeList.edges[2]
				local dx, dy = b[1][1] - a[1][1], b[1][2] - a[1][2]
				local tangent = math.sqrt(a[2][1] ^ 2 + a[2][2] ^ 2)
				assert(math.abs(math.sqrt(dx * dx + dy * dy) - length) < 1e-6 and math.abs(tangent - length) < 1e-6, 'road length ' .. length)
			end
		end
	end

	-- Stations without the option (built before it existed) and passenger stations keep the stock result.
	for _, street in ipairs(streets(build(con, 4, 1, 1, 1, 1950, {}))) do assert(street:find('/entrance_', 1, true)) end
	local passenger = build(con, 0, 1, 1, 1, 1900, { indonesiaFeverAccessRoad = 0 })
	for _, result in ipairs({ passenger, build(con, 4, 1, 1, 1, 1950, {}), build(con, 3, 0, 2, 1, 1900, { indonesiaFeverAccessRoad = 1 }) }) do
		for _, model in ipairs(result.models) do assert(not model.id:find('indonesia_fever_walkway', 1, true), model.id) end
	end
	for _, street in ipairs(streets(passenger)) do assert(street:find('/entrance_', 1, true)) end
	for _, key in ipairs(fills(passenger)) do assert(key == 'industry_floor_high_priority.gtex.lua') end

	-- Every stock street-station module, the ground bay and every station template use the mod's card icons.
	local function hasIcon(icon, label)
		assert(icon:find('^ui/construction/station/street/indonesia_fever_'), label .. ' ' .. icon)
		for _, suffix in ipairs({ '.tga', '@2x.tga' }) do
			local file = io.open('res/textures/' .. icon:gsub('%.tga$', suffix))
			assert(file, icon .. suffix)
			file:close()
		end
	end
	for name in pairs(VANILLA_STREET_STATION) do
		if name:match('%.module$') then
			local module = cb.moduleCallback('res/construction/' .. name, util.copy(loadStock(name)))
			assert((module.availability.yearTo or 0) == 0, name .. ' expires')
			hasIcon(module.description.icon, name)
		end
	end
	hasIcon(bayData.description.icon, groundBay)
	for index, template in ipairs(con.constructionTemplates) do hasIcon(template.description.icon, 'template ' .. index) end
end)
check('foreign industry is unchanged', function()
	local con = { type = 'INDUSTRY', updateFn = function() return { rule = { capacity = 100 } } end }
	local original = con.updateFn
	cb.constructionCallback('res/construction/industry/foreign_test.con', con)
	assert(con.updateFn == original, 'global callback rewrites another mod industry')
end)
check('modern compartmentsList supports ore and preserves load configuration', function()
	local config = { cargoEntries = { { type = 'IRON_ORE', capacity = 40, cargoBay = { childId = 2 } } }, toHide = { 'cover' } }
	local vehicle = { metadata = { transportVehicle = { carrier = 'RAIL', compartmentsList = { { loadConfigs = { config } } } } } }
	cb.vehicleCallback('res/models/model/vehicle/waggon/test.mdl', vehicle)
	local found = false
	for _, conf in ipairs(vehicle.metadata.transportVehicle.compartmentsList[1].loadConfigs) do
		if conf.cargoEntries[1].type == 'TIN_ORE' then
			found = true
			assert(conf.cargoEntries[1].capacity == 40 and conf.toHide[1] == 'cover')
		end
	end
	assert(found, 'modern vehicle cannot carry Indonesian ore')
end)
check('town building updates are deterministic without mutating params', function()
	local con = { type = 'TOWN_BUILDING', townBuildingParams = { landUseType = 'RESIDENTIAL' }, updateFn = function() return {} end }
	cb.constructionCallback('res/construction/building/test.con', con)
	local params = { seed = 40, capacity = 40, cargoTypes = { 'FOOD' } }
	local first = con.updateFn(params)
	for i = 1, 100 do
		local nextResult = con.updateFn(params)
		assert((first.rule and first.rule.output.UNSORTED_MAIL) == (nextResult.rule and nextResult.rule.output.UNSORTED_MAIL), 'town production changes on rebuild')
	end
	assert(#params.cargoTypes == 1 and params.cargoTypes[1] == 'FOOD', 'callback mutated game params')
end)
check('viable industry recipes for every year 1850-2030', function()
	assert(next(catalog), 'catalog not loaded')
	for year = 1850, 2030 do
		local active, reachable = {}, { MAIL = true, UNSORTED_MAIL = true, WASTE = true }
		for name, item in pairs(catalog) do
			local a = item.con.availability or {}
			if year >= (a.yearFrom or 1850) and ((a.yearTo or 0) == 0 or year < a.yearTo) then active[name] = item end
		end
		local changed = true
		while changed do
			changed = false
			for _, item in pairs(active) do
				for _, recipe in ipairs(item.result.rule.input) do
					local valid = true
					for i, amount in ipairs(recipe) do
						if amount > 0 and not reachable[item.result.stocks[i].cargoType] then valid = false end
					end
					if valid then
						for cargo in pairs(item.result.rule.output) do
							if not reachable[cargo] then reachable[cargo], changed = true, true end
						end
					end
				end
			end
		end
		for name, item in pairs(active) do
			local viable = false
			for _, recipe in ipairs(item.result.rule.input) do
				local valid = true
				for i, amount in ipairs(recipe) do
					if amount > 0 and not reachable[item.result.stocks[i].cargoType] then valid = false end
				end
				viable = viable or valid
			end
			assert(viable, year .. ' ' .. name .. ' has no reachable input recipe')
		end
	end
end)
check('Indonesian resource chains have customers', function()
	for _, cargo in ipairs({ 'TIN', 'NICKEL', 'CPO', 'FIBER', 'BRICKS', 'WASTE_RESTS', 'COFFEE', 'TEA', 'SUGARCANE', 'SUGAR', 'TOBACCO' }) do
		local found = false
		for _, item in pairs(catalog) do
			for _, stock in ipairs(item.result.stocks) do if stock.cargoType == cargo then found = true end end
		end
		assert(found, cargo .. ' has no customer')
	end
end)
check('palm plantation starts with commercial cultivation in 1911', function()
	assert(catalog.palm_plantation.con.availability.yearFrom == 1911)
end)
check('cash crop chains follow their historical start years', function()
	for name, year in pairs({ coffee_plantation = 1850, sugarcane_plantation = 1850, sugar_mill = 1850, commodity_export = 1850, tobacco_plantation = 1863, tea_plantation = 1870, kretek_factory = 1906 }) do
		assert(catalog[name], name .. ' not loaded')
		assert(catalog[name].con.availability.yearFrom == year, name .. ' starts in the wrong year')
	end
end)
check('all outputs can reach a town or disposal/export sink in each era', function()
	for year = 1850, 2030 do
		local active, reachable, desired = {}, { MAIL = true, UNSORTED_MAIL = true, WASTE = true }, { COMMERCIAL_GOODS = true, INDUSTRIAL_GOODS = true, MAIL = true }
		for cargo, from in pairs({ MECHANIZED_GOODS = 1900, CARS = 1910, GOODS = 1950, IT_GOODS = 1980, DEVICES = 2000 }) do
			if year >= from then desired[cargo] = true end
		end
		for name, item in pairs(catalog) do
			local a = item.con.availability or {}
			if year >= (a.yearFrom or 1850) and ((a.yearTo or 0) == 0 or year < a.yearTo) then active[name] = item end
		end
		local function feasible(item, recipe)
			for i, amount in ipairs(recipe) do
				if amount > 0 and not reachable[item.result.stocks[i].cargoType] then return false end
			end
			return true
		end
		local changed = true
		while changed do
			changed = false
			for _, item in pairs(active) do
				for _, recipe in ipairs(item.result.rule.input) do
					if feasible(item, recipe) then
						for cargo in pairs(item.result.rule.output) do
							if not reachable[cargo] then reachable[cargo], changed = true, true end
						end
					end
				end
			end
		end
		changed = true
		while changed do
			changed = false
			for _, item in pairs(active) do
				local useful = next(item.result.rule.output) == nil
				for cargo in pairs(item.result.rule.output) do useful = useful or desired[cargo] end
				if useful then
					for _, recipe in ipairs(item.result.rule.input) do
						if feasible(item, recipe) then
							for i, amount in ipairs(recipe) do
								local cargo = item.result.stocks[i].cargoType
								if amount > 0 and not desired[cargo] then desired[cargo], changed = true, true end
							end
						end
					end
				end
			end
		end
		for name, item in pairs(active) do
			for cargo in pairs(item.result.rule.output) do assert(desired[cargo], year .. ' ' .. name .. ': stranded ' .. cargo) end
		end
	end
end)
check('all production levels use valid cargo recipes and stock storage', function()
	local known = {}
	for _, path in ipairs(CARGO_FILES) do
		local cargo = readData(path)
		assert(not known[cargo.id], 'duplicate cargo ' .. cargo.id)
		known[cargo.id] = true
	end
	local levels, missingGround = 0, {}
	for _, path in ipairs(INDUSTRY_FILES) do
		local con = cb.constructionCallback(path, readData(path))
		for level = 0, #con.params[1].values - 1 do
			levels = levels + 1
			local result = con.updateFn({ productionLevel = level, seed = 42, paramX = 0, paramY = 0, state = { groups = {} } })
			assert(result.cost > 0 and result.bulldozeCost > 0 and result.rule.capacity > 0, path)
			assert(#result.stocks <= 5, path .. ' exceeds stock limit')
			for _, stock in ipairs(result.stocks) do assert(known[stock.cargoType], path .. ' unknown stock ' .. stock.cargoType) end
			for _, recipe in ipairs(result.rule.input) do
				assert(#recipe == #result.stocks, path .. ' recipe size mismatch')
				for _, amount in ipairs(recipe) do assert(amount >= 0 and amount % 1 == 0, path) end
			end
			for cargo, amount in pairs(result.rule.output) do assert(known[cargo] and amount > 0, path .. ' unknown output ' .. cargo) end
			for _, stock in ipairs(result.stocks) do assert(#stock.edges > 0 or (stock.moreCapacity or 0) > 0, path .. ' missing stock capacity for ' .. stock.cargoType) end
			for _, face in ipairs(result.groundFaces) do
				for _, mode in ipairs(face.modes or {}) do
					if mode.key then
						local name = 'config/ground_texture/' .. mode.key
						local file = io.open('res/' .. name, 'r') or io.open(GAME_RES .. '/' .. name, 'r')
						if file then file:close() else missingGround[name] = true end
					end
				end
			end
		end
	end
	local missing = {}
	for name in pairs(missingGround) do missing[#missing + 1] = name end
	table.sort(missing)
	assert(#missing == 0, 'missing ground textures: ' .. table.concat(missing, ', '))
	print('  validated ' .. #INDUSTRY_FILES .. ' industries / ' .. levels .. ' levels / ' .. #CARGO_FILES .. ' cargo types')
end)
check('both languages cover all industry labels and descriptions', function()
	local labels = readData('strings.lua')
	for name, item in pairs(catalog) do
		for _, locale in ipairs({ 'en', 'id' }) do
			assert(labels[locale][item.con.description.name], locale .. ' missing ' .. name .. ' name')
			assert(labels[locale][item.con.description.description], locale .. ' missing ' .. name .. ' description')
		end
	end
	assert(labels.en.mod_name == 'Indonesia Fever')
end)
check('street speeds follow Indonesian limits and rise with era', function()
	local labels = readData('strings.lua')
	local eraRank, bySize, dirtOneWay = { old = 1, early = 2, mid = 3, new = 4 }, {}, {}
	for _, path in ipairs(STREET_FILES) do
		local street = readData(path)
		local words = {}
		for word in street.type:gmatch('%S+') do words[word] = true end
		local highway = street.categories[1] == 'highway'
		local limit = highway and 100 or words.country and 80 or 50
		assert(street.speed > 0 and street.speed <= limit, path .. ' speed ' .. street.speed .. ' above ' .. limit)
		local era = words.old and 'old' or words.early and 'early' or words.mid and 'mid' or 'new'
		local size = street.type:match('(%S+)$')
		local key = table.concat({ path:find('street_depot', 1, true) and 'depot' or '', words.country and 'country' or 'town', words.way and 'oneway' or '', highway and 'highway' or '', size }, '/')
		bySize[key] = bySize[key] or {}
		bySize[key][eraRank[era]] = street.speed
		if words.country and words.way and era == 'old' then
			dirtOneWay[size] = true
			for _, locale in ipairs({ 'en', 'id' }) do
				assert(labels[locale][street.name] and labels[locale][street.desc], locale .. ' missing label for ' .. path)
			end
		end
	end
	for key, speeds in pairs(bySize) do
		local last = 0
		for rank = 1, 4 do
			if speeds[rank] then
				assert(speeds[rank] >= last, key .. ' gets slower in a later era')
				last = speeds[rank]
			end
		end
	end
	for _, size in ipairs({ 'small', 'medium', 'large' }) do assert(dirtOneWay[size], 'missing one-way dirt road: ' .. size) end
	print('  validated ' .. #STREET_FILES .. ' street configs')
end)
check('legacy and modern vehicle alternatives are idempotent and compartment-local', function()
	for _, modern in ipairs({ false, true }) do
		local first = { { type = 'STEEL', capacity = 12, cargoBay = { childId = 7 } } }
		local second = { { type = 'PASSENGERS', capacity = 60 } }
		local vehicle = { metadata = { availability = { yearFrom = 1850 }, transportVehicle = { carrier = 'RAIL' } } }
		local configs
		if modern then
			vehicle.metadata.transportVehicle.compartmentsList = { { loadConfigs = { { cargoEntries = first, toHide = { 'roof' } } } }, { loadConfigs = { { cargoEntries = second } } } }
			configs = vehicle.metadata.transportVehicle.compartmentsList[1].loadConfigs
		else
			vehicle.metadata.transportVehicle.compartments = { { first }, { second } }
			configs = vehicle.metadata.transportVehicle.compartments[1]
		end
		cb.vehicleCallback('res/models/model/vehicle/waggon/test.mdl', vehicle)
		local count = #configs
		cb.vehicleCallback('res/models/model/vehicle/waggon/test.mdl', vehicle)
		assert(#configs == count and count == 5)
		assert(vehicle.metadata.availability.yearFrom == 1850)
		for _, config in ipairs(configs) do
			local entry = modern and config.cargoEntries[1] or config[1]
			assert(entry.capacity == 12 and entry.cargoBay.childId == 7)
		end
		if modern then assert(#vehicle.metadata.transportVehicle.compartmentsList[2].loadConfigs == 1)
		else assert(#vehicle.metadata.transportVehicle.compartments[2] == 1) end
	end
end)
local townModule = require 'indonesia_fever_towns'
local function townFixture(year, population, success)
	local ids, byId = {}, {}
	for _, path in ipairs(CARGO_FILES) do local cargo = readData(path); ids[#ids + 1] = cargo.id; byId[cargo.id] = cargo end
	local recorded = {}
	game = { config = {}, interface = {
		getCargoTypes = function() return ids end,
		getCargoType = function(id) return byId[id] end,
		getGameTime = function() return { time = 100, date = { year = year } } end,
		getTowns = function() return { 42 } end,
		getEntity = function() return { position = { 100000, 100000 } } end,
	} }
	api = { engine = { system = { townBuildingSystem = { getLandUsePersonCapacities = function() return { population, population, population } end } } },
		cmd = { make = { instantlyUpdateTownCargoNeeds = function(id, needs) return { id = id, needs = needs } end },
			sendCommand = function(command, callback) recorded[#recorded + 1] = command; callback(nil, success) end },
	}
	townModule.reset()
	return recorded
end
check('town cargo is dense and respects year gates and small towns', function()
	for _, year in ipairs({ 1850, 1900, 1910, 1950, 1980, 2000, 2030 }) do
		local commands = townFixture(year, 2000, true)
		local state = {}
		townModule.updateTownGoods(state)
		assert(#commands == 1 and state.townsCargoNeeds[42])
		local seen, total = {}, 0
		for _, district in ipairs(commands[1].needs) do
			local count = 0
			for key, id in pairs(district) do
				count = count + 1
				assert(key >= 1 and type(id) == 'number' and not seen[id])
				seen[id] = true
			end
			assert(count == #district, 'sparse cargo array')
			total = total + count
		end
		local expected = 2 + (year >= 1900 and 1 or 0) + (year >= 1910 and 1 or 0) + (year >= 1950 and 1 or 0) + (year >= 1980 and 1 or 0) + (year >= 2000 and 1 or 0)
		assert(total == expected, 'wrong era cargo count: ' .. year)
		townModule.updateTownGoods(state)
		assert(#commands == 1, 'unchanged needs resubmitted')
	end
	local commands = townFixture(1850, 10, true)
	townModule.updateTownGoods({})
	assert(#commands[1].needs[2] == 1 and #commands[1].needs[3] == 1, 'small towns have no demand')
end)
check('failed town commands retry and only successful commands persist', function()
	local commands = townFixture(2000, 2000, false)
	local state = {}
	townModule.updateTownGoods(state)
	assert(state.townsCargoNeeds[42] == nil)
	townModule.updateTownGoods(state)
	assert(#commands == 2, 'failed command was cached')
end)
check('save load never rebuilds industries and disabled spawning avoids scans', function()
	townFixture(1850, 100, true)
	game.interface.upgradeConstruction = function() error('unsafe industry rebuild') end
	game.interface.getEntities = function() error('unnecessary construction scan') end
	local script = readData('res/config/game_script/indonesia_fever_industry.lua')
	script.load({ industryInitialized = false, industryTowns = { 100 } })
	script.update()
	local saved = script.save()
	assert(saved.industryInitialized and saved.industryTowns[1] == 100 and saved.townsCargoNeeds[42])
end)
check('game pauses once after a map finishes loading', function()
	local speeds = {}
	game.interface.setGameSpeed = function(speed) speeds[#speeds + 1] = speed end
	local script = readData('res/config/game_script/indonesia_fever_pause.lua')
	script.update()
	script.update()
	assert(#speeds == 1 and speeds[1] == 0, 'game should pause once after map load')
end)
check('industrial town spawning has a hard cap and waits for command success', function()
	townFixture(2000, 100, true)
	local count = 0
	api.type = { TownInfo = { new = function() return {} end }, Vec2f = { new = function(x, y) return { x, y } end } }
	api.cmd.make.createTowns = function(info) return info end
	api.cmd.sendCommand = function(_, callback) count = count + 1; callback(nil, true) end
	local state = {}
	for id = 1, 5 do
		state.nextTownAttempt = 0
		townModule.createTownAtPlant({ id = id, position = { 0, 0 }, fileName = 'industry/steel_mill.con' }, state)
	end
	assert(count == 3 and state.industryTownCount == 3)
	townModule.reset()
end)
if failures > 0 then error(failures .. '/' .. checks .. ' checks failed') end
print(checks .. ' check groups passed (offline Lua; in-game smoke test still required)')
