-- Automatic station, line and vehicle names (settings auto_station_name, auto_line_name, auto_vehicle_name).
-- The GUI thread resolves the localized patterns with _() and sends them here;
-- the engine thread scans station groups, lines and line vehicles and names new ones.
-- A name the player changed is never overwritten.
local naming = require "indonesia_fever_naming"

local EVENT = "__indonesia_fever_naming__"
local SCAN_TICKS = 25
local TOWN_RADIUS = 5000
local INDUSTRY_RADIUS = 400
local STREET_RADIUS = 40
local MOVED = 50 * 50
local RETRIES = 3

local state = { stations = {}, lines = {}, counters = {}, vehicles = {} }
local ticks, scanRequested = 0, true
local warned = {}

local function warn(what, err)
	if warned[what] then return end
	warned[what] = true
	print("Indonesia Fever naming: " .. what .. " failed: " .. tostring(err))
end

local function try(what, fn, ...)
	local ok, result = pcall(fn, ...)
	if ok then return result end
	warn(what, result)
	return nil
end

local function entity(id) return try("getEntity", game.interface.getEntity, id) end

local function xy(position)
	if type(position) ~= "table" then return nil end
	local x, y = position[1] or position.x, position[2] or position.y
	if x and y then return x, y end
	return nil
end

local function enabled(key)
	local value = game.config and game.config[key]
	return value == nil or value == true
end

local function setName(id, name)
	try("setName", game.interface.setName, id, name)
end

-- Towns once per scan: { name, x, y }.
local function loadTowns()
	local towns = {}
	for _, id in ipairs(try("getTowns", game.interface.getTowns) or {}) do
		local town = entity(id)
		local x, y = xy(town and town.position)
		if x and town.name then towns[#towns + 1] = { name = town.name, x = x, y = y } end
	end
	return towns
end

local function nearestTown(towns, x, y)
	local best, bestD
	for _, town in ipairs(towns) do
		local d = (town.x - x) ^ 2 + (town.y - y) ^ 2
		if d <= TOWN_RADIUS ^ 2 and (not bestD or d < bestD) then best, bestD = town, d end
	end
	return best
end

local function around(x, y, radius, kind)
	return try("getEntities " .. kind, game.interface.getEntities, { pos = { x, y }, radius = radius }, { type = kind }) or {}
end

local function constructionOf(stationId, x, y)
	local map = try("getStation2ConstructionMap", function()
		return api.engine.system.stationSystem.getStation2ConstructionMap()
	end)
	local id = map and map[stationId]
	if id and id >= 0 then return entity(id) end
	for _, candidate in ipairs(around(x, y, 300, "CONSTRUCTION")) do
		local con = entity(candidate)
		for _, sid in ipairs(con and con.stations or {}) do
			if sid == stationId then return con end
		end
	end
	return nil
end

local function nearestIndustry(x, y)
	local best, bestD
	for _, id in ipairs(around(x, y, INDUSTRY_RADIUS, "CONSTRUCTION")) do
		local con = entity(id)
		local cx, cy = xy(con and con.position)
		if cx and con.fileName and con.fileName:find("^industry/") and con.name then
			local d = (cx - x) ^ 2 + (cy - y) ^ 2
			if not bestD or d < bestD then best, bestD = con.name, d end
		end
	end
	return best
end

local function nearestStreet(x, y)
	for _, id in ipairs(around(x, y, STREET_RADIUS, "BASE_EDGE")) do
		local name = try("street name", function()
			local component = api.engine.getComponent(id, api.type.ComponentType.NAME)
			return component and component.name
		end)
		if type(name) == "string" and name ~= "" then return name end
	end
	return nil
end

local function groupStations(id, group)
	if group and type(group.stations) == "table" and #group.stations > 0 then return group.stations end
	return try("station group component", function()
		local stations = {}
		for _, sid in ipairs(api.engine.getComponent(id, api.type.ComponentType.STATION_GROUP).stations) do
			stations[#stations + 1] = sid
		end
		return stations
	end) or {}
end

-- Station group facts for naming: kind, town offset, industry or street.
local function describeGroup(id, group, towns)
	local stations = groupStations(id, group)
	local station = entity(stations[1])
	local x, y = xy(group.position)
	if not x then x, y = xy(station and station.position) end
	if not station or not x then return nil end
	local cargo = true
	for _, sid in ipairs(stations) do
		local s = entity(sid)
		if not (s and s.cargo) then cargo = false end
	end
	local con = constructionOf(stations[1], x, y)
	local kind = naming.stationKind(con and con.fileName, cargo, con == nil)
	local town = nearestTown(towns, x, y)
	local info = { kind = kind, x = x, y = y, cargo = cargo, stations = stations, construction = con }
	if town then info.town, info.dx, info.dy = town.name, x - town.x, y - town.y end
	if kind == "rail_cargo" or kind == "truck" or kind == "harbor" then info.industry = nearestIndustry(x, y) end
	if kind == "stop" then info.street = nearestStreet(x, y) end
	return info
end

-- Track a name we set: confirm it, retry a few times, or lock it when the player renamed it.
local function follow(entry, currentName)
	if entry.locked then return false end
	if currentName == entry.name then entry.confirmed = true; return false end
	if entry.confirmed then entry.locked = true; return false end
	entry.tries = (entry.tries or 0) + 1
	if entry.tries > RETRIES then entry.locked = true; return false end
	return true
end

local function applyStationName(id, info, name)
	setName(id, name)
	for _, sid in ipairs(info.stations) do setName(sid, name) end
	local con = info.construction
	if con and con.id and #(con.stations or {}) <= 1 then setName(con.id, name) end
end

local function scanStations(towns, adopt, active)
	local seen, taken, groups = {}, {}, {}
	for _, id in ipairs(try("getEntities STATION_GROUP", game.interface.getEntities, { radius = 1e100 }, { type = "STATION_GROUP" }) or {}) do
		local group = entity(id)
		if group then
			groups[#groups + 1] = { id = id, group = group }
			if group.name then taken[group.name] = true end
		end
	end
	for _, item in ipairs(groups) do
		local id, group = item.id, item.group
		local key = tostring(id)
		local entry = state.stations[key]
		local x, y = xy(group.position)
		-- Entity ids are reused: a group far from the stored one is a new group.
		if entry and x and entry.x and (entry.x - x) ^ 2 + (entry.y - y) ^ 2 > MOVED then entry = nil end
		seen[key] = true
		if not entry then
			entry = { x = x, y = y }
			state.stations[key] = entry
			if adopt or not active then
				entry.locked = true
			else
				local info = describeGroup(id, group, towns)
				local name, place = nil, nil
				if info then name, place = naming.stationName(state.patterns, info, taken) end
				if name then
					entry.name, entry.place, entry.x, entry.y = name, place, info.x, info.y
					entry.mode, entry.cargo = naming.kindMode(info.kind), info.cargo
					taken[name] = true
					applyStationName(id, info, name)
				else
					entry.locked = true
				end
			end
		elseif follow(entry, group.name) then
			local info = describeGroup(id, group, towns)
			if info then applyStationName(id, info, entry.name) end
		end
	end
	for key in pairs(state.stations) do
		if not seen[key] then state.stations[key] = nil end
	end
end

local carrierNames
local function carrierName(value)
	if type(value) == "string" then return value end
	if not carrierNames then
		carrierNames = {}
		try("carrier enum", function()
			for name, number in pairs(api.type.enum.Carrier) do carrierNames[number] = name end
		end)
	end
	return carrierNames[value]
end

local function lineCarrier(lineId)
	return try("line vehicles", function()
		for _, vehicle in ipairs(api.engine.system.transportVehicleSystem.getLineVehicles(lineId)) do
			local component = api.engine.getComponent(vehicle, api.type.ComponentType.TRANSPORT_VEHICLE)
			local name = component and carrierName(component.carrier)
			if name then return name end
		end
		return nil
	end)
end

-- Vehicles of every line once per scan: line id -> { vehicle ids }.
-- The transport vehicle system first, the vehicle entities' line as fallback.
local function vehiclesByLine(ids)
	local result = try("line vehicle list", function()
		local byLine = {}
		for _, lineId in ipairs(ids) do
			local list = {}
			for _, vehicle in ipairs(api.engine.system.transportVehicleSystem.getLineVehicles(lineId)) do list[#list + 1] = vehicle end
			byLine[lineId] = list
		end
		return byLine
	end)
	if result then return result end
	result = {}
	for _, id in ipairs(try("getEntities VEHICLE", game.interface.getEntities, { radius = 1e100 }, { type = "VEHICLE" }) or {}) do
		local vehicle = entity(id)
		local lineId = vehicle and vehicle.line
		if lineId and lineId >= 0 then
			result[lineId] = result[lineId] or {}
			table.insert(result[lineId], id)
		end
	end
	return result
end

local function lineGroups(lineId, line)
	local groups = try("line component", function()
		local result = {}
		for _, stop in ipairs(api.engine.getComponent(lineId, api.type.ComponentType.LINE).stops) do
			result[#result + 1] = stop.stationGroup
		end
		return result
	end)
	if groups and #groups > 0 then return groups end
	groups = {}
	for _, stop in ipairs(line and line.stops or {}) do
		local id = type(stop) == "table" and (stop.stationGroup or stop.id) or stop
		local e = entity(id)
		if e and e.type == "STATION" then id = e.stationGroup end
		groups[#groups + 1] = id
	end
	return groups
end

-- Line mode and cargo flag of a stop's station group, cached in its entry.
local function groupFacts(groupId, group, groupEntry, towns)
	if groupEntry and groupEntry.cargo ~= nil then return groupEntry.mode, groupEntry.cargo end
	local info = group and describeGroup(groupId, group, towns)
	if not info then return nil, false end
	local mode = naming.kindMode(info.kind)
	if groupEntry then groupEntry.mode, groupEntry.cargo = mode, info.cargo end
	return mode, info.cargo
end

-- All line ids: the line system first, the entity search as fallback.
local function lineIds()
	local ids = try("line system", function()
		local result = {}
		for _, id in ipairs(api.engine.system.lineSystem.getLines()) do result[#result + 1] = id end
		return result
	end)
	if ids and #ids > 0 then return ids end
	return try("getEntities LINE", game.interface.getEntities, { radius = 1e100 }, { type = "LINE" }) or {}
end

local reportedLines
local function scanLines(towns, adopt, active, ids)
	local seen = {}
	if active and reportedLines ~= #ids then
		reportedLines = #ids
		print("Indonesia Fever naming: " .. #ids .. " lines found")
	end
	for _, id in ipairs(ids) do
		local key = tostring(id)
		local line = entity(id)
		if line then
			seen[key] = true
			local entry = state.lines[key]
			if not entry then
				entry = {}
				state.lines[key] = entry
				if adopt or not active then entry.locked = true end
			end
			if not entry.locked and entry.name then
				if line.name == entry.name then
					entry.confirmed = true
				elseif entry.confirmed then
					entry.locked = true
				else
					entry.tries = (entry.tries or 0) + 1
					if entry.tries > RETRIES then entry.locked = true end
				end
			end
			if not entry.locked then
				local stops, cargo, kindMode = {}, true, nil
				for _, groupId in ipairs(lineGroups(id, line)) do
					local group = entity(groupId)
					local groupEntry = state.stations[tostring(groupId)]
					local x, y = xy(group and group.position)
					local label = groupEntry and not groupEntry.locked and groupEntry.place or (group and group.name)
					stops[#stops + 1] = { label = label, x = x, y = y }
					local mode, groupCargo = groupFacts(groupId, group, groupEntry, towns)
					kindMode = kindMode or mode
					if not groupCargo then cargo = false end
				end
				local mode = naming.lineMode(lineCarrier(id) or kindMode, cargo)
				if mode and entry.mode ~= mode then
					state.counters[mode] = (state.counters[mode] or 0) + 1
					entry.mode, entry.number = mode, state.counters[mode]
				end
				if #stops == 0 then warn("line stops", tostring(line.name) .. " has no stops")
				elseif not entry.mode then warn("line mode", tostring(line.name) .. " has no known carrier or station kind") end
				local name = #stops > 0 and naming.lineName(state.patterns, entry.mode, entry.number, stops)
				if name and name ~= line.name then
					if name ~= entry.name then entry.tries = 0 end
					entry.name, entry.confirmed = name, false
					setName(id, name)
				end
			end
		end
	end
	for key in pairs(state.lines) do
		if not seen[key] then state.lines[key] = nil end
	end
end

-- Name line vehicles "<mode> <line number>-<nn>". Numbers are not reused on a line;
-- a vehicle moved to another line takes the next number there. Vehicles of lines
-- without an automatic number, and vehicles without a line, keep their names.
local function scanVehicles(adopt, active, ids)
	local seen = {}
	for lineId, vehicles in pairs(vehiclesByLine(ids)) do
		local lineKey = tostring(lineId)
		local lineEntry = state.lines[lineKey]
		for _, id in ipairs(vehicles) do
			local key = tostring(id)
			local vehicle = entity(id)
			if vehicle and not seen[key] then
				seen[key] = true
				local entry = state.vehicles[key]
				if not entry then
					entry = { line = lineKey }
					state.vehicles[key] = entry
					if adopt or not active then entry.locked = true end
				end
				if not entry.locked and entry.name then
					if vehicle.name == entry.name then
						entry.confirmed = true
					elseif entry.confirmed then
						entry.locked = true
					else
						entry.tries = (entry.tries or 0) + 1
						if entry.tries > RETRIES then entry.locked = true end
					end
				end
				if not entry.locked and lineEntry and lineEntry.number then
					if entry.line ~= lineKey or not entry.index then
						lineEntry.vehicles = (lineEntry.vehicles or 0) + 1
						entry.line, entry.index = lineKey, lineEntry.vehicles
					end
					local name = naming.vehicleName(state.patterns, lineEntry.mode, lineEntry.number, entry.index)
					if name and name ~= vehicle.name then
						if name ~= entry.name then entry.tries = 0 end
						entry.name, entry.confirmed = name, false
						setName(id, name)
					end
				end
			end
		end
	end
	-- Forget sold vehicles (their ids are reused); keep those that only left their line.
	for key in pairs(state.vehicles) do
		if not seen[key] then
			local ok, vehicle = pcall(game.interface.getEntity, tonumber(key))
			if ok and not (vehicle and vehicle.type == "VEHICLE") then state.vehicles[key] = nil end
		end
	end
end

local function scan()
	if not state.patterns then return end
	local stationsOn, linesOn = enabled("_IndonesiaFever_AutoStationName"), enabled("_IndonesiaFever_AutoLineName")
	local vehiclesOn = enabled("_IndonesiaFever_AutoVehicleName")
	-- First run on a map: existing stations and lines keep their names unless rename_existing is on.
	local adopt = not state.initialized and game.config._IndonesiaFever_AutoNameExisting ~= true
	local towns = loadTowns()
	scanStations(towns, adopt, stationsOn)
	local ids = lineIds()
	scanLines(towns, adopt, linesOn, ids)
	-- Vehicle names came after station and line names, so they have their own first run.
	local adoptVehicles = not state.vehiclesInitialized and game.config._IndonesiaFever_AutoNameExisting ~= true
	scanVehicles(adoptVehicles, vehiclesOn, ids)
	state.initialized, state.vehiclesInitialized = true, true
end

function data()
	return {
		update = function()
			ticks = ticks + 1
			if not scanRequested and ticks < SCAN_TICKS then return end
			ticks, scanRequested = 0, false
			scan()
		end,
		handleEvent = function(src, id, name, param)
			if id ~= EVENT then return end
			if name == "patterns" and type(param) == "table" then
				state.patterns = param
				scanRequested = true
			elseif name == "scan" then
				scanRequested = true
			end
		end,
		save = function() return state end,
		load = function(saved)
			state = type(saved) == "table" and saved or {}
			state.stations = state.stations or {}
			state.lines = state.lines or {}
			state.counters = state.counters or {}
			state.vehicles = state.vehicles or {}
		end,
		guiInit = function()
			game.interface.sendScriptEvent(EVENT, "patterns", naming.resolvePatterns(_))
		end,
		guiHandleEvent = function(id, name, param)
			if name == "builder.apply" and (id == "constructionBuilder" or id == "streetBuilder") then
				game.interface.sendScriptEvent(EVENT, "scan", {})
			end
		end,
	}
end
