-- Better draft horses (Flaconia, Workshop 3663347620, CC BY-NC 4.0) ported into
-- Indonesia Fever. The bundled .mdl files override the stock horse-drawn
-- vehicles and keep the original "better_draft_horse" tag.
--
-- Stock region filtering does not cover a mod's copy of a stock vehicle, so a
-- tagged vehicle is shown only in its own vehicle set (europe, usa or asia).
local draftHorses = {}

local function regionOf(fileName)
	if fileName:find("/asia/", 1, true) then return "asia" end
	if fileName:find("/usa/", 1, true) then return "usa" end
	return "europe"
end

function draftHorses.install(settings)
	local vehicleSet = settings and settings.vehicles
	if not vehicleSet or vehicleSet == "all" then return end

	addFileFilter("model/vehicle", function(fileName, data)
		if not (data and data.tags and data.tags.mod == "better_draft_horse") then return true end
		return regionOf(fileName) == vehicleSet
	end)
end

return draftHorses
