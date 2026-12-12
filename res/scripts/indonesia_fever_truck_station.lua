local truckStation = {}

-- Same cross-sections as street_station/entrance_*.lua, so lanes meet the station models.
local accessRoads = { [0] = "street_station/indonesia_fever_country_", [1] = "street_station/indonesia_fever_town_" }

local function adjustAccessRoads(result, params)
	local prefix = accessRoads[params.indonesiaFeverAccessRoad]
	if not prefix then return end

	local year = params.year or 0
	local era = year >= 1990 and "new" or year >= 1945 and "mid" or "old"
	local twoWay = prefix .. era .. ".lua"
	local oneWay = prefix .. "one_way_" .. era .. ".lua"
	for _, edgeList in ipairs(result.edgeLists or {}) do
		if edgeList.type == "STREET" then
			local street = edgeList.params.type
			if street == "street_station/entrance_old.lua" or street == "street_station/entrance_new.lua" then
				edgeList.params.type = twoWay
			elseif street == "street_station/entrance_one_way_old.lua" or street == "street_station/entrance_one_way_new.lua" then
				edgeList.params.type = oneWay
			end
		end
	end
end

-- The stock raised walkway around the truck lanes, swapped in place (model indices stay valid) for flat
-- copies from tools/make_truck_station_models.py: same person lanes at ground level, no kerb.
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
local function finishCargoStation(result, params)
	adjustLamps(result, params)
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
-- tools/make_street_icons.py, the others from tools/make_station_icons.py.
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
		if template.constructionType == "STREET_STATION_CARGO" then
			local early = template.availability.yearFrom == 1850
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
			if originalFinish then originalFinish() end
			finishCargoStation(result, params)
		end
		return result
	end
	return data
end

return truckStation
