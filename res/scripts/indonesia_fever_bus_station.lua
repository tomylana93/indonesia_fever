local busStation = {}

local firstYear = 1912
local iconFolder = "ui/construction/station/street/indonesia_fever_"
local templateEras = { [1850] = "era_a", [1920] = "era_b", [1980] = "era_c" }
local passengerPlatform = "station/street/passenger_platform.module"

function busStation.adjustModule(resource, data)
	if type(data) ~= "table" then return data end
	local era, size = resource:match("^station/street/(era_[abc])_passenger_building_(%d+_%d+)%.module$")
	local icon
	if resource == passengerPlatform then
		icon = "platform_passenger"
	elseif size == "10_10" or size == "20_20" then
		icon = era .. "_passenger_building_" .. size
	end
	if not icon then return data end
	if type(data.description) == "table" then
		data.description.icon = iconFolder .. icon .. ".tga"
	end
	if type(data.availability) == "table" then
		if resource == passengerPlatform or era == "era_a" then
			data.availability.yearFrom = firstYear
		end
		if era == "era_a" or era == "era_b" then
			data.availability.yearTo = 0
		end
	end
	return data
end

function busStation.adjust(data)
	for _, template in ipairs(data.constructionTemplates or {}) do
		if template.constructionType == "STREET_STATION" and template.availability then
			local era = templateEras[template.availability.yearFrom]
			if era and template.description then
				template.description.icon = iconFolder .. "passenger_" .. era .. ".tga"
			end
			if era == "era_a" then template.availability.yearFrom = firstYear end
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
		end
		return result
	end
	return data
end

function busStation.adjustStop(fileName, data)
	local resource = fileName:gsub("\\", "/"):gsub("^.*res/models/model/", ""):gsub("^models/model/", ""):gsub("^model/", "")
	if resource ~= "station/bus/small_old.mdl" or type(data) ~= "table" then return data end
	for _, lod in ipairs(data.lods or {}) do
		local children = lod.node and lod.node.children or {}
		for index = #children, 1, -1 do
			local mesh = children[index].mesh
			if type(mesh) == "string" and mesh:match("^station/road/streetstation/asset/shelter_era_a_") then
				table.remove(children, index)
			end
		end
	end
	return data
end

return busStation
