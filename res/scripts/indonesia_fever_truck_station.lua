local truckStation = {}

local function finishCargoStation(result, firstDecoration)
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

	for _, groundFace in ipairs(result.groundFaces) do
		for _, mode in ipairs(groundFace.modes) do
			if mode.type == "FILL" and mode.key == "industry_floor_high_priority.gtex.lua" then
				mode.key = "indonesia_fever_truck_yard.gtex.lua"
			end
		end
	end

	-- The finish hook adds lamps after the models referenced by the terminal groups.
	for index = #result.models, firstDecoration, -1 do
		if result.models[index].id == "station/rail/asset/cargo_lamps.mdl" then
			table.remove(result.models, index)
		end
	end

	local platform = result.coordI2variantAndPos[result.rightLen]
	local side = result.rightLen >= 0 and 1 or -1
	table.insert(result.models, {
		id = "station/rail/asset/era_a_station_name.mdl",
		transf = { 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, platform[2] + side * 3, -3, 0.37, 1 },
	})
end

function truckStation.adjust(data)
	for _, template in ipairs(data.constructionTemplates or {}) do
		if template.constructionType == "STREET_STATION_CARGO" and template.availability.yearFrom == 1850 then
			for _, param in ipairs(template.data.params) do
				if param.key == "platL" then param.defaultIndex = 0 end
			end
		end
	end

	local originalUpdate = data.updateFn
	if type(originalUpdate) ~= "function" then return data end
	data.updateFn = function(params)
		local result = originalUpdate(params)
		if result.erastr == "era_a/" then
			local originalFinish = result.terminateConstructionHook
			result.terminateConstructionHook = function()
				local firstDecoration = #result.models + 1
				originalFinish()
				finishCargoStation(result, firstDecoration)
			end
		end
		return result
	end
	return data
end

return truckStation
