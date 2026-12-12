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

-- The stock finish hook puts a lamp on every cargo segment at platform height (0.34 m).
local lampId = "station/rail/asset/cargo_lamps.mdl"
local platformHeight = 0.34

local function lowerGroundBayLamps(result, params)
	for _, model in ipairs(result.models) do
		local slotId = model.id == lampId and type(model.tag) == "string" and tonumber(model.tag:match("^__module_(%d+)$"))
		local module = slotId and params.modules and params.modules[slotId]
		if module and module.metadata and module.metadata.indonesiaFeverGroundBay then
			model.transf[15] = model.transf[15] - platformHeight
		end
	end
end

-- Platform decorations stay stock: the outer slots are left free for cargo buildings.
local function finishCargoStation(result, params)
	lowerGroundBayLamps(result, params)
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

	adjustAccessRoads(result, params)
end

-- Stock access modules get street-card icons from tools/make_street_icons.py.
local moduleIcons = {
	["station/street/entrance.module"] = "ui/construction/station/street/indonesia_fever_entrance.tga",
	["station/street/exit.module"] = "ui/construction/station/street/indonesia_fever_exit.tga",
	["station/street/entrance_exit.module"] = "ui/construction/station/street/indonesia_fever_entrance_exit.tga",
}

function truckStation.adjustModule(resource, data)
	local icon = moduleIcons[resource]
	if icon and type(data) == "table" and type(data.description) == "table" then
		data.description.icon = icon
	end
	return data
end

function truckStation.adjust(data)
	for templateIndex, template in ipairs(data.constructionTemplates or {}) do
		if template.constructionType == "STREET_STATION_CARGO" then
			local early = template.availability.yearFrom == 1850
			if early then
				for _, param in ipairs(template.data.params) do
					if param.key == "platL" then param.defaultIndex = 0 end
				end
			end
			table.insert(template.data.params, {
				key = "indonesiaFeverAccessRoad",
				name = _("Access road"),
				values = { _("Country road"), _("Town road"), _("Standard station access") },
				defaultIndex = 0,
			})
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
