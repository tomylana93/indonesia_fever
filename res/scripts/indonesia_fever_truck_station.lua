local truckStation = {}

local shelterParts = {
	{ file = "l", offset = -1.3 },
	{ file = "rep", offset = -1.3 },
	{ file = "rep", offset = 0 },
	{ file = "r", offset = 1.3 },
}

local fences = {
	[1] = { id = "asset/fence_wood.mdl", lengthScale = 2.5 / 3.374, heightScale = 1 },
	[2] = { id = "station/air/asset/fence_metal.mdl", lengthScale = 2.5 / 3.05, heightScale = 0.44 },
}

local function adjustAccessRoads(result, params)
	local road = params.indonesiaFeverAccessRoad
	if road ~= 0 and road ~= 1 then return end

	local era = params.year >= 1990 and "new" or params.year >= 1945 and "mid" or "old"
	local twoWay = (road == 0 and "standard/country_x_small_" or "standard/country_small_") .. era .. ".lua"
	local oneWay = params.year >= 1990 and "standard/town_small_one_way_new.lua" or "standard/country_small_one_way_old.lua"
	for _, edgeList in ipairs(result.edgeLists) do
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

local function finishCargoStation(result, firstDecoration, params)
	local cargo
	for _, station in ipairs(result.stations) do
		if station.tag == 0 then
			cargo = station
		else
			-- Keep the common surface for mixed passenger and cargo terminals.
			return
		end
	end
	if not cargo then return end

	local early = result.erastr == "era_a/"
	if early then
		for _, groundFace in ipairs(result.groundFaces) do
			for _, mode in ipairs(groundFace.modes) do
				if mode.type == "FILL" and mode.key == "industry_floor_high_priority.gtex.lua" then
					mode.key = "indonesia_fever_truck_yard.gtex.lua"
				end
			end
		end
	end

	adjustAccessRoads(result, params)

	local fence = fences[params.indonesiaFeverFence]
	local left = result.coordI2variantAndPos[result.leftLen]
	local right = result.coordI2variantAndPos[result.rightLen]
	-- Each cargo platform section gets one tagged decoration from the finish hook.
	for index = firstDecoration, #result.models do
		local lamp = result.models[index]
		if lamp.id == "station/rail/asset/cargo_lamps.mdl" then
			local x, y, z = lamp.transf[13], lamp.transf[14], lamp.transf[15]
			local side = x < 0 and -1 or 1
			local shelterX = x - side * 0.75
			if early then
				result.models[index] = {
					id = "asset/industry/wooden_shed_02.mdl",
					tag = lamp.tag,
					transf = { 0, side, 0, 0, -side, 0, 0, 0, 0, 0, 1, 0, shelterX, y, z, 1 },
				}
			else
				lamp.transf[13] = x + side * 3
				local prefix = "station/road/streetstation/asset/shelter_" .. result.erastr:gsub("/", "_")
				for _, part in ipairs(shelterParts) do
					table.insert(result.models, {
						id = prefix .. part.file .. "_1.mdl",
						tag = lamp.tag,
						transf = { 0, side, 0, 0, -side, 0, 0, 0, 0, 0, 1, 0, shelterX, y + side * part.offset, z, 1 },
					})
				end
			end
			if fence and ((left and x == left[2]) or (right and x == right[2])) then
				local span = fence.lengthScale * side
				for offset = -1.25, 1.25, 2.5 do
					table.insert(result.models, {
						id = fence.id,
						tag = lamp.tag,
						transf = { 0, span, 0, 0, -side, 0, 0, 0, 0, 0, fence.heightScale, 0, x + side * 4.75, y + offset, z, 1 },
					})
				end
			end
		end
	end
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
				values = { _("Plantation road"), _("Small country road"), _("Standard station access") },
				defaultIndex = early and 0 or 1,
			})
			table.insert(template.data.params, {
				key = "indonesiaFeverFence",
				name = _("Fence"),
				values = { _("No fence"), _("Wooden fence"), _("Metal fence") },
				defaultIndex = 0,
			})
		end
	end

	local originalUpdate = data.updateFn
	if type(originalUpdate) ~= "function" then return data end
	data.updateFn = function(params)
		local result = originalUpdate(params)
		if result.erastr == "era_a/" or result.erastr == "era_b/" or result.erastr == "era_c/" then
			local originalFinish = result.terminateConstructionHook
			result.terminateConstructionHook = function()
				local firstDecoration = #result.models + 1
				originalFinish()
				finishCargoStation(result, firstDecoration, params)
			end
		end
		return result
	end
	return data
end

return truckStation
