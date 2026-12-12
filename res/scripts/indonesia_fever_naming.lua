-- Automatic station and line names: pure helpers without game globals.
-- Every name pattern is a localization key (strings.lua), so the structure
-- follows the game language; res/config/game_script/indonesia_fever_naming.lua
-- reads the map and applies the names.
local naming = {}

-- English fallback for each pattern key, used when the game language has no entry.
naming.DEFAULT_PATTERNS = {
	autoname_station_rail = "%1 Station",
	autoname_station_rail_cargo = "%1 Goods Station",
	autoname_station_rail_industry = "%1 Siding",
	autoname_station_bus = "%1 Bus Terminal",
	autoname_station_truck = "%1 Freight Terminal",
	autoname_station_truck_industry = "%1 Loading Bay",
	autoname_station_stop = "%1 Stop",
	autoname_station_harbor = "%1 Port",
	autoname_station_harbor_industry = "%1 Wharf",
	autoname_station_airport = "%1 Airport",
	autoname_place_dir = "%1 %2",
	autoname_place_number = "%1 %2",
	autoname_dir_center = "Central",
	autoname_dir_north = "North",
	autoname_dir_south = "South",
	autoname_dir_east = "East",
	autoname_dir_west = "West",
	autoname_line = "%1 %2: %3 – %4",
	autoname_line_single = "%1 %2: %3",
	autoname_mode_rail = "Rail",
	autoname_mode_rail_cargo = "Freight",
	autoname_mode_tram = "Tram",
	autoname_mode_bus = "Bus",
	autoname_mode_truck = "Truck",
	autoname_mode_ship = "Ship",
	autoname_mode_air = "Air",
	autoname_vehicle = "%1 %2-%3",
}

-- Station kinds that switch to the industry pattern next to an industry.
local INDUSTRY_KINDS = { rail_cargo = "rail_industry", truck = "truck_industry", harbor = "harbor_industry" }
-- Station kind -> line mode before vehicles say otherwise.
local KIND_MODES = {
	rail = "rail", rail_cargo = "rail", rail_industry = "rail",
	bus = "road", truck = "road", truck_industry = "road", stop = "road",
	harbor = "water", harbor_industry = "water", airport = "air",
}
naming.CENTER_RADIUS = 250

-- Resolve every pattern key with the translate function (_ in the GUI thread).
-- A key without a translation comes back unchanged and keeps the English default.
function naming.resolvePatterns(translate)
	local patterns = {}
	for key, default in pairs(naming.DEFAULT_PATTERNS) do
		local value = translate and translate(key)
		patterns[key] = (type(value) == "string" and value ~= "" and value ~= key) and value or default
	end
	return patterns
end

-- Replace %1..%9 with the arguments; names may themselves contain %.
function naming.format(pattern, ...)
	local args = { ... }
	return (pattern:gsub("%%(%d)", function(index) return tostring(args[tonumber(index)] or "") end))
end

local function pattern(patterns, key)
	return (patterns and patterns[key]) or naming.DEFAULT_PATTERNS[key]
end

-- Station kind from its construction file name, the cargo flag and whether it
-- is a roadside (edge) stop. Unknown station constructions return nil and keep their name.
function naming.stationKind(fileName, cargo, edgeStop)
	if edgeStop or not fileName then return edgeStop and "stop" or nil end
	if fileName:find("^station/rail/") then return cargo and "rail_cargo" or "rail" end
	if fileName:find("^station/street/") then return cargo and "truck" or "bus" end
	if fileName:find("^station/water/") then return "harbor" end
	if fileName:find("^station/air/") then return "airport" end
	return nil
end

function naming.kindMode(kind) return KIND_MODES[kind] end

-- Compass key of the offset from a town centre (+x east, +y north).
function naming.direction(dx, dy, centerRadius)
	if dx * dx + dy * dy <= (centerRadius or naming.CENTER_RADIUS) ^ 2 then return "autoname_dir_center" end
	if math.abs(dx) >= math.abs(dy) then return dx >= 0 and "autoname_dir_east" or "autoname_dir_west" end
	return dy >= 0 and "autoname_dir_north" or "autoname_dir_south"
end

-- Name a station group. info = { kind, town, dx, dy, industry, street };
-- taken = set of names already in use. Returns name and the short place label
-- used in line names, or nil when there is nothing to name it after.
function naming.stationName(patterns, info, taken)
	local kind = info.kind
	if not kind then return nil end
	local base = info.town
	if info.industry and INDUSTRY_KINDS[kind] then
		kind, base = INDUSTRY_KINDS[kind], info.industry
	elseif kind == "stop" and info.street then
		base = info.street
	end
	if not base or base == "" then return nil end
	local stationPattern = pattern(patterns, "autoname_station_" .. kind)
	taken = taken or {}
	local place = base
	local name = naming.format(stationPattern, place)
	if taken[name] and info.dx and info.dy then
		local dir = pattern(patterns, naming.direction(info.dx, info.dy))
		place = naming.format(pattern(patterns, "autoname_place_dir"), base, dir)
		name = naming.format(stationPattern, place)
	end
	local numbered, n = place, 1
	while taken[name] do
		n = n + 1
		numbered = naming.format(pattern(patterns, "autoname_place_number"), place, n)
		name = naming.format(stationPattern, numbered)
	end
	return name, numbered
end

-- Line mode key from the vehicle carrier ("RAIL", "TRAM", "ROAD", "WATER", "AIR")
-- or a station-derived mode ("rail", "road", "water", "air") and the cargo flag.
function naming.lineMode(carrier, cargo)
	carrier = carrier and carrier:upper()
	if carrier == "RAIL" then return cargo and "rail_cargo" or "rail" end
	if carrier == "TRAM" then return "tram" end
	if carrier == "ROAD" then return cargo and "truck" or "bus" end
	if carrier == "WATER" then return "ship" end
	if carrier == "AIR" then return "air" end
	return nil
end

-- Pick the two ends of a line: the first stop and the stop farthest from it.
-- stops = { { label, x, y } } in line order.
function naming.lineEnds(stops)
	local labels, list = {}, {}
	for _, stop in ipairs(stops) do
		if stop.label and stop.label ~= "" and stop.label ~= (list[#list] or {}).label then
			list[#list + 1] = stop
			labels[stop.label] = true
		end
	end
	if #list == 0 then return nil end
	local first, farthest, best = list[1], nil, -1
	for i = 2, #list do
		local stop = list[i]
		if stop.label ~= first.label then
			local d = ((stop.x or 0) - (first.x or 0)) ^ 2 + ((stop.y or 0) - (first.y or 0)) ^ 2
			if d > best then farthest, best = stop, d end
		end
	end
	return first.label, farthest and farthest.label
end

-- Name a line: mode label, per-mode number, first stop and the farthest stop.
function naming.lineName(patterns, mode, number, stops)
	if not mode then return nil end
	local from, to = naming.lineEnds(stops)
	if not from then return nil end
	local label = pattern(patterns, "autoname_mode_" .. mode)
	if not to then return naming.format(pattern(patterns, "autoname_line_single"), label, number, from) end
	return naming.format(pattern(patterns, "autoname_line"), label, number, from, to)
end

-- Name a vehicle: mode label, line number and its two-digit number on the line.
function naming.vehicleName(patterns, mode, lineNumber, index)
	if not mode or not lineNumber or not index then return nil end
	local label = pattern(patterns, "autoname_mode_" .. mode)
	return naming.format(pattern(patterns, "autoname_vehicle"), label, lineNumber, string.format("%02d", index))
end

return naming
