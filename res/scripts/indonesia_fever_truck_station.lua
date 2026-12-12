local transf = require "transf"

local truckStation = {}

-- Same cross-sections as street_station/entrance_*.lua, so lanes meet the station models.
local accessRoads = { [0] = "street_station/indonesia_fever_country_", [1] = "street_station/indonesia_fever_town_" }

-- Access road length option; the stock entrance modules build 20 m.
local stockRoadLength = 20
local roadLengths = { 20, 40, 60, 80, 100 }

-- Truck station templates offer more platform columns (stock 0-3) and lengths (stock 10-30 m);
-- the stock createTemplateFn lays out platL/platR columns of length + 1 segments of 10 m.
local maxColumns = 6
local maxSegments = 10

local function counts(first, last, suffix)
	local values = {}
	for value = first, last do values[#values + 1] = tostring(value) .. suffix end
	return values
end

-- Move the outer (snapping) end of a stock entrance street away from the station along the street.
local function extendRoad(edgeList, length, result)
	local edges = edgeList.edges
	local outer = edgeList.snapNodes and edgeList.snapNodes[1]
	if #edges ~= 2 or (outer ~= 0 and outer ~= 1) then return end
	local scale = length / stockRoadLength
	local far, near = edges[outer + 1], edges[2 - outer]
	local old = { far[1][1], far[1][2], far[1][3] }
	local offset = {}
	for axis = 1, 3 do
		offset[axis] = (old[axis] - near[1][axis]) * (scale - 1)
		far[1][axis] = old[axis] + offset[axis]
	end
	-- Stock modules share one tangent table between both nodes: scale each table once.
	local scaled = {}
	for _, edge in ipairs(edges) do
		if not scaled[edge[2]] then
			scaled[edge[2]] = true
			for axis = 1, 3 do edge[2][axis] = edge[2][axis] * scale end
		end
	end
	-- The module's snap point sits 7 m inside that end: keep it there.
	local snap = result.snapPoint and result.snapPoint.transf
	if snap then
		local dx, dy = snap[13] - old[1], snap[14] - old[2]
		if dx * dx + dy * dy < 100 then
			for axis = 1, 3 do snap[12 + axis] = snap[12 + axis] + offset[axis] end
		end
	end
end

local function adjustAccessRoads(result, params)
	local prefix = accessRoads[params.indonesiaFeverAccessRoad]
	if not prefix then return end

	local year = params.year or 0
	-- Same eras as the mod's streets (tools/truck_station/make_station_roads.py).
	local era = year >= 1990 and "new" or year >= 1945 and "mid" or year >= 1925 and "early" or "old"
	local twoWay = prefix .. era .. ".lua"
	local oneWay = prefix .. "one_way_" .. era .. ".lua"
	local length = roadLengths[(params.indonesiaFeverAccessLength or 0) + 1] or stockRoadLength
	for _, edgeList in ipairs(result.edgeLists or {}) do
		if edgeList.type == "STREET" then
			local street = edgeList.params.type
			local replaced = true
			if street == "street_station/entrance_old.lua" or street == "street_station/entrance_new.lua" then
				edgeList.params.type = twoWay
			elseif street == "street_station/entrance_one_way_old.lua" or street == "street_station/entrance_one_way_new.lua" then
				edgeList.params.type = oneWay
			else
				replaced = false
			end
			if replaced and length ~= stockRoadLength then extendRoad(edgeList, length, result) end
		end
	end
end

-- The stock raised walkway around the truck lanes, swapped in place (model indices stay valid) for flat
-- copies from tools/truck_station/make_truck_station_models.py: same person lanes at ground level, no kerb.
local function flattenWalkways(result)
	for _, model in ipairs(result.models) do
		local era, stem = model.id:match("^station/road/streetstation/pedestrian_(era_[abc])/([%w_]+)%.mdl$")
		if era then
			model.id = "station/road/indonesia_fever_walkway/" .. era .. "/" .. stem .. ".mdl"
		end
	end
end

-- The stock finish hook puts a lamp on every cargo segment at platform height (0.34 m).
local lampId = "station/rail/asset/cargo_lamps.mdl"
local platformHeight = 0.34

-- Era A has no electric lamps; later eras keep them, lowered to the ground on ground bays.
local function adjustLamps(result, params)
	local era = result.erastr == "era_a/"
	-- Lamps come after every terminal model, so removing them keeps terminal indices valid.
	local lastTerminal = 0
	for _, column in pairs(result.coord2terminalInfo or {}) do
		for _, info in pairs(column) do lastTerminal = math.max(lastTerminal, info.model + 1) end
	end
	for index = #result.models, lastTerminal + 1, -1 do
		local model = result.models[index]
		if model.id == lampId then
			local slotId = type(model.tag) == "string" and tonumber(model.tag:match("^__module_(%d+)$"))
			local module = slotId and params.modules and params.modules[slotId]
			if era then
				table.remove(result.models, index)
			elseif module and module.metadata and module.metadata.indonesiaFeverGroundBay then
				model.transf[15] = model.transf[15] - platformHeight
			end
		end
	end
end

-- Platform decorations stay stock: the outer slots are left free for cargo buildings.
local function isGroundBay(module)
	return module ~= nil and module.metadata ~= nil and module.metadata.indonesiaFeverGroundBay == true
end

-- The stock platform closes its ends only next to an empty slot. Next to a ground bay its raised end
-- would stay open, so add the stock end cap (wall and cargo ramp down to the ground) there.
local function closePlatformEnds(result, params)
	if not (params.modules and result.MangleId and result.DemangleId) then return end
	local slots = {}
	for _, slot in ipairs(result.slots or {}) do slots[slot.id] = slot end
	local ids = {}
	for slotId in pairs(params.modules) do ids[#ids + 1] = slotId end
	table.sort(ids)
	for _, slotId in ipairs(ids) do
		local module = params.modules[slotId]
		local coordI, coordJ, variant = result.DemangleId(slotId)
		if variant == 1 and coordI ~= 55 and module.metadata and module.metadata.cargo and not module.metadata.building
				and not isGroundBay(module) and slots[slotId] then
			local right = coordI >= 0
			local ends = {
				top = result.MangleId({ coordI, right and coordJ + 1 or coordJ - 1, 1 }),
				btm = result.MangleId({ coordI, right and coordJ - 1 or coordJ + 1, 1 }),
			}
			for _, side in ipairs({ "top", "btm" }) do
				if isGroundBay(params.modules[ends[side]]) then
					-- Same placement as the stock module: slot transform, turned for the left side.
					table.insert(result.models, {
						id = "station/road/streetstation/" .. result.erastr .. "cargo_pltfrm_r_" .. side .. ".mdl",
						transf = transf.mul(slots[slotId].transf, transf.rotZ(right and 0 or math.pi)),
						tag = "__module_" .. tostring(slotId),
					})
				end
			end
		end
	end
end

local function finishCargoStation(result, params)
	adjustLamps(result, params)
	closePlatformEnds(result, params)
	local cargo
	for _, station in ipairs(result.stations or {}) do
		if station.tag == 0 then
			cargo = station
		else
			-- Keep the common surface for mixed passenger and cargo terminals.
			return
		end
	end
	if not cargo then return end

	if result.erastr == "era_a/" then
		for _, groundFace in ipairs(result.groundFaces or {}) do
			for _, mode in ipairs(groundFace.modes or {}) do
				if mode.type == "FILL" and mode.key == "industry_floor_high_priority.gtex.lua" then
					mode.key = "indonesia_fever_truck_yard.gtex.lua"
				end
			end
		end
	end

	if params.indonesiaFeverAccessRoad == 0 then
		-- Kerbless country roads: drop the raised walkway too. Town roads keep it at sidewalk height.
		flattenWalkways(result)
	end
	adjustAccessRoads(result, params)
end

-- Stock street-station modules and templates get the mod's card icons: access modules from
-- tools/roads/make_street_icons.py, the others from tools/truck_station/make_station_icons.py.
local iconFolder = "ui/construction/station/street/indonesia_fever_"
local moduleIcons = {}
for _, name in ipairs({ "entrance", "exit", "entrance_exit", "cargo_platform", "passenger_platform",
		"era_a_cargo_building_10_10", "era_a_cargo_building_20_20",
		"era_a_passenger_building_10_10", "era_a_passenger_building_20_20",
		"era_b_passenger_building_10_10", "era_b_passenger_building_20_20",
		"era_c_passenger_building_10_10", "era_c_passenger_building_20_20" }) do
	local icon = name:gsub("^cargo_platform$", "platform_cargo"):gsub("^passenger_platform$", "platform_passenger")
	moduleIcons["station/street/" .. name .. ".module"] = iconFolder .. icon .. ".tga"
end
local templateEras = { [1850] = "era_a", [1920] = "era_b", [1980] = "era_c" }
local templateKinds = { STREET_STATION = "passenger_", STREET_STATION_CARGO = "cargo_" }
local firstPassengerYear = 1912
local earlyPassengerModules = {
	["station/street/passenger_platform.module"] = true,
	["station/street/era_a_passenger_building_10_10.module"] = true,
	["station/street/era_a_passenger_building_20_20.module"] = true,
}

-- Older-era station buildings stay available into the modern era.
local keepAvailable = {
	["station/street/era_a_passenger_building_10_10.module"] = true,
	["station/street/era_a_passenger_building_20_20.module"] = true,
	["station/street/era_b_passenger_building_10_10.module"] = true,
	["station/street/era_b_passenger_building_20_20.module"] = true,
}

function truckStation.adjustModule(resource, data)
	if type(data) ~= "table" then return data end
	local icon = moduleIcons[resource]
	if icon and type(data.description) == "table" then
		data.description.icon = icon
	end
	if keepAvailable[resource] and type(data.availability) == "table" then
		data.availability.yearTo = 0
	end
	if earlyPassengerModules[resource] and type(data.availability) == "table" then
		data.availability.yearFrom = firstPassengerYear
	end
	return data
end

local groundBay = "station/street/indonesia_fever_ground_bay.module"

function truckStation.adjust(data)
	local earlyCargo = {}
	for templateIndex, template in ipairs(data.constructionTemplates or {}) do
		local kind = templateKinds[template.constructionType]
		local era = template.availability and templateEras[template.availability.yearFrom]
		if kind and era and template.description then
			template.description.icon = iconFolder .. kind .. era .. ".tga"
		end
		if template.constructionType == "STREET_STATION" and era == "era_a" then
			template.availability.yearFrom = firstPassengerYear
		end
		if template.constructionType == "STREET_STATION_CARGO" then
			local early = template.availability.yearFrom == 1850
			for _, param in ipairs(template.data.params) do
				if param.key == "platL" or param.key == "platR" then
					param.values = counts(0, maxColumns, "")
				elseif param.key == "length" or param.key == "length2" then
					param.values = counts(1, maxSegments, "0 m")
				end
			end
			if early then
				-- params.templateIndex counts from 0.
				earlyCargo[templateIndex - 1] = true
				for _, param in ipairs(template.data.params) do
					if param.key == "platL" then param.defaultIndex = 0 end
				end
			end
			table.insert(template.data.params, {
				key = "indonesiaFeverAccessRoad",
				name = _("Access road"),
				values = { _("Country road"), _("Town road") },
				defaultIndex = 0,
			})
			-- A longer access road leaves room for large cargo buildings next to the street.
			local lengths = {}
			for _, length in ipairs(roadLengths) do lengths[#lengths + 1] = tostring(length) .. " m" end
			table.insert(template.data.params, {
				key = "indonesiaFeverAccessLength",
				name = _("Access road length"),
				values = lengths,
				defaultIndex = 0,
			})
		end
	end

	-- The Era A cargo template starts with ground bays instead of raised platforms.
	local originalTemplate = data.createTemplateFn
	if type(originalTemplate) == "function" then
		data.createTemplateFn = function(params)
			local result = originalTemplate(params)
			if earlyCargo[params.templateIndex] then
				for slotId, module in pairs(result) do
					if module == "station/street/cargo_platform.module" then result[slotId] = groundBay end
				end
			end
			return result
		end
	end

	local originalUpdate = data.updateFn
	if type(originalUpdate) ~= "function" then return data end
	data.updateFn = function(params)
		local result = originalUpdate(params)
		local originalFinish = result.terminateConstructionHook
		result.terminateConstructionHook = function()
			local moduleModelCount = #result.models
			if originalFinish then originalFinish() end
			-- Stock appends platform decorations after the module models referenced by terminal groups.
			for index = #result.models, moduleModelCount + 1, -1 do
				if result.models[index].id:match("^station/road/streetstation/asset/shelter_era_a_[%w_]+%.mdl$") then
					table.remove(result.models, index)
				end
			end
			finishCargoStation(result, params)
		end
		return result
	end
	return data
end

return truckStation
