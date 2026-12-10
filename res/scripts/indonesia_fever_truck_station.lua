local truckStation = {}

local function finishCargoStation(result)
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

	-- The vanilla finish hook appends the main station footprint last.
	local footprint = result.groundFaces[#result.groundFaces]
	if footprint and footprint.modes[1].key == "industry_floor_high_priority.gtex.lua" then
		footprint.modes[1].key = "indonesia_fever_truck_yard.gtex.lua"
	end

	local platform = result.coordI2variantAndPos[result.rightLen]
	local side = result.rightLen >= 0 and 1 or -1
	table.insert(result.models, {
		id = "station/rail/asset/era_a_station_name.mdl",
		transf = { 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1, 0, platform[2] + side * 3, 0, 0.37, 1 },
	})
end

function truckStation.adjust(data, fileName)
	local name = _("Los Angkutan")
	local description = _("Early road cargo station with a dirt yard and a station name board.")
	for _, template in ipairs(data.constructionTemplates or {}) do
		if template.constructionType == "STREET_STATION_CARGO" and template.availability.yearFrom == 1850 then
			template.description.name = name
			template.description.description = description
			for _, param in ipairs(template.data.params) do
				if param.key == "platL" then param.defaultIndex = 0 end
			end
		end
	end

	local originalUpdate = data.updateFn
	print("Indonesia Fever: Era A truck station resource matched: " .. fileName
		.. " (updateFn: " .. type(originalUpdate) .. ")")
	if type(originalUpdate) ~= "function" then return data end
	data.updateFn = function(params)
		local result = originalUpdate(params)
		if result.erastr == "era_a/" then
			local originalFinish = result.terminateConstructionHook
			result.terminateConstructionHook = function()
				originalFinish()
				finishCargoStation(result)
			end
		end
		return result
	end
	return data
end

return truckStation
