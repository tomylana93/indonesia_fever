-- Truck station hook (res/scripts/indonesia_fever_truck_station.lua) against the stock modular terminal and
-- modules read from construction.zip (VANILLA_STREET_STATION), run by tools/truck_station/check_truck_station.py.
dofile("tests/lib.lua")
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
			if platform and (file == 'station/street/cargo_platform.module' or file == groundBay) then
				file = type(platform) == 'function' and platform(slotId) or platform
			end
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
	assert(#con.constructionTemplates == 6)
	for index, year in ipairs({ 1912, 1920, 1980, 1850, 1920, 1980 }) do
		assert(con.constructionTemplates[index].availability.yearFrom == year)
	end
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

	-- Mixed columns: ground bays alternate with raised stock platforms. Every raised platform end that does
	-- not meet another raised platform gets a stock end cap, ground bays close next to raised platforms,
	-- and every ground-bay cargo lane end meets a neighbour or a cap.
	local stockPlatform = 'station/street/cargo_platform.module'
	local function mixed_demangle(slotId)
		local variant = slotId % 100
		local rest = (slotId - variant) / 100
		local coordI = rest % 2000 - 100
		return coordI, (rest - rest % 2000) / 2000 - 100
	end
	for _, era in ipairs({ { 1900, 3 }, { 2000, 5 } }) do
		local kinds = {}
		local mixed = build(con, era[2], 1, 1, 3, era[1], { indonesiaFeverAccessRoad = 0 }, function(slotId)
			local _, coordJ = mixed_demangle(slotId)
			kinds[slotId] = coordJ % 2 == 0 and groundBay or stockPlatform
			return kinds[slotId]
		end)
		local caps, nodes, ends = {}, {}, {}
		for index, model in ipairs(mixed.models) do
			local slotId = tonumber((model.tag or ''):match('^__module_(%d+)$'))
			if slotId and model.id:find('cargo_pltfrm_r_t', 1, true) or slotId and model.id:find('cargo_pltfrm_r_b', 1, true) then
				caps[slotId] = (caps[slotId] or 0) + 1
			end
			if model.id:find('indonesia_fever_ground_bay/', 1, true) then
				local data = readData('res/models/model/' .. model.id)
				for _, lanes in ipairs(data.metadata.transportNetworkProvider.laneLists) do
					if lanes.transportModes[1] == 'CARGO' then
						for _, node in ipairs(lanes.nodes) do
							local x, y = point(model, node)
							local key = string.format('%.2f/%.2f', x, y)
							nodes[key] = (nodes[key] or 0) + 1
							if model.id:find('cargo_path_rep', 1, true) then ends[#ends + 1] = key end
						end
					end
				end
			end
		end
		for slotId, file in pairs(kinds) do
			local coordI, coordJ = mixed.DemangleId(slotId)
			local open = 0
			for _, step in ipairs({ -1, 1 }) do
				if kinds[mixed.MangleId({ coordI, coordJ + step, 1 })] ~= stockPlatform then open = open + 1 end
			end
			if file == stockPlatform then assert((caps[slotId] or 0) == open, era[1] .. ' open platform end at ' .. coordI .. ',' .. coordJ) end
		end
		for _, key in ipairs(ends) do assert(nodes[key] >= 2, era[1] .. ' loose ground-bay lane at ' .. key) end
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
	local passenger = build(con, 0, 1, 1, 1, 1912, { indonesiaFeverAccessRoad = 0 })
	for _, year in ipairs({ 1912, 1920, 1921, 1981 }) do
		local index = year < 1920 and 0 or year < 1980 and 1 or 2
		local original = build(loadStock(stockPath), index, 1, 1, 1, year, {})
		local modified = build(con, index, 1, 1, 1, year, {})
		local removed = 0
		local kept = {}
		for _, model in ipairs(original.models) do
			if model.id:find('/asset/shelter_era_a_', 1, true) then
				removed = removed + 1
			else
				kept[#kept + 1] = model
			end
		end
		assert((removed > 0) == (year <= 1920), year)
		assert(util.equal(modified.models, kept), year)
		assert(util.equal(modified.terminalGroups, original.terminalGroups), year)
	end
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
			if name:find('/era_a_passenger_building_', 1, true) or name == 'station/street/passenger_platform.module' then
				assert(module.availability.yearFrom == 1912, name)
			else
				assert(module.availability.yearFrom == loadStock(name).availability.yearFrom, name)
			end
			hasIcon(module.description.icon, name)
		end
	end
	hasIcon(bayData.description.icon, groundBay)
	for index, template in ipairs(con.constructionTemplates) do hasIcon(template.description.icon, 'template ' .. index) end

	for _, era in ipairs({ 'old', 'mid', 'new' }) do
		local path = 'station/bus/small_' .. era .. '.mdl'
		local original = loadStock(path)
		local modified = cb.busStopCallback('res/models/model/' .. path, util.copy(original))
		local expected = util.copy(original)
		if era == 'old' then
			local children = expected.lods[1].node.children
			for _ = 1, 3 do
				assert(children[1].mesh:find('/asset/shelter_era_a_', 1, true))
				table.remove(children, 1)
			end
		end
		assert(util.equal(modified, expected), path)
	end
end)
finishChecks()
