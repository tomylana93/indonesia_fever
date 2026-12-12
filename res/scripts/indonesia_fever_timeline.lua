-- Infrastructure dates only. Vehicle selection belongs to indonesia_fever_vehicle_filter.lua.
local timeline = { road = 1850, ship = 1850, rail = 1867, tram = 1869 }

local function floorYear(availability, year)
	availability.yearFrom = math.max(availability.yearFrom or 0, year)
end

function timeline.install(modId)
	-- Limit changes to stock resources and this mod's bundled overrides, not other vehicle mods.
	local function resource(fileName, folder)
		fileName = fileName:gsub("\\", "/")
		local prefix = "res/" .. folder .. "/"
		if fileName:sub(1, #prefix) == prefix then return fileName:sub(#prefix + 1) end
		local own = modId .. "/" .. prefix
		local start = fileName:find(own, 1, true)
		if start and (start == 1 or fileName:sub(start - 1, start - 1) == "/") then
			return fileName:sub(start + #own)
		end
	end
	local config = game.config
	local tramElectric = config.tramCatenaryYearFrom
	local railElectric = config.trackCatenaryYearFrom
	addModifier("loadTrack", function(fileName, data)
		if resource(fileName, "config/track") and type(data) == "table" then floorYear(data, timeline.rail) end
		return data
	end)
	addModifier("loadStreet", function(fileName, data)
		if resource(fileName, "config/street") and type(data) == "table" then floorYear(data, timeline.road) end
		return data
	end)
	addModifier("loadConstruction", function(fileName, data)
		local path = resource(fileName, "construction")
		if not path or type(data) ~= "table" then return data end
		local year = ({
			["depot/road_depot_era_a.con"] = timeline.road,
			["depot/shipyard_era_a.con"] = timeline.ship,
			["depot/train_depot_era_a.con"] = timeline.rail,
			["depot/tram_depot_era_a.con"] = timeline.tram,
			["station/rail/modular_station/modular_station.con"] = timeline.rail,
		})[path]
		if year then
			data.availability = data.availability or {}
			floorYear(data.availability, year)
			for _, template in ipairs(data.constructionTemplates or {}) do
				template.availability = template.availability or {}
				floorYear(template.availability, year)
			end
		end
		-- Stock construction helpers hardcode 1875/1910; match the actual catenary settings.
		local tramGated = false
		for _, param in ipairs(data.params or {}) do
			if param.key == "tramTrack" then
				tramGated = true
				floorYear(param, #(param.values or {}) >= 3 and tramElectric or timeline.tram)
				if (param.yearTo or 0) > 0 then param.yearTo = tramElectric end
			elseif param.key == "tramCatenary" then
				floorYear(param, tramElectric)
			elseif param.key == "catenary" and (data.type == "RAIL_DEPOT" or data.type == "RAIL_STATION") then
				floorYear(param, railElectric)
			end
		end
		-- Before the tram year no tramTrack param is offered, so params.tramTrack is nil, which the stock
		-- street station treats as electric (cat = ""). Build those years without tram track instead.
		local originalUpdate = data.updateFn
		if tramGated and type(originalUpdate) == "function" then
			data.updateFn = function(params)
				if type(params) == "table" and params.tramTrack == nil then params.tramTrack = 0 end
				return originalUpdate(params)
			end
		end
		return data
	end)
	-- Rail signals and waypoints are models, not constructions; stock ones default to year 0.
	addModifier("loadModel", function(fileName, data)
		local path = resource(fileName, "models")
		local metadata = type(data) == "table" and data.metadata
		if path and path:sub(1, 15) == "model/railroad/" and type(metadata) == "table" and metadata.signal then
			metadata.availability = metadata.availability or {}
			floorYear(metadata.availability, timeline.rail)
		end
		return data
	end)
	addModifier("loadModule", function(fileName, data)
		local path = resource(fileName, "construction")
		if path and path:sub(1, 13) == "station/rail/" and type(data) == "table" then
			data.availability = data.availability or {}
			floorYear(data.availability, timeline.rail)
		end
		return data
	end)
end

return timeline
