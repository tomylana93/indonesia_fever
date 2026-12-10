-- Check the public street resources and the historical balance matrix.
_ = function(value) return value end
local function loadData(path)
	local env = setmetatable({}, { __index = _G })
	assert(loadfile(path, 't', env))()
	return env.data()
end

local directory = 'res/config/street/'
local roads = {}
for _, path in ipairs(STREET_FILES) do
	roads[path:sub(#directory + 1)] = loadData(path)
end

local classes = { 'x_small', 'small', 'medium', 'large', 'x_large' }
local lanes = { 2, 2, 2, 4, 6 }
local widths = { 5, 6, 8, 16, 24 }
local years = { old = 1850, early = 1925, mid = 1945, new = 1990 }
local expected = {
	town = {
		old = { { 15, 9 }, { 20, 15 }, { 25, 30 }, { 30, 45 } },
		early = { false, { 25, 18 }, { 30, 35 }, { 35, 52.5 } },
		mid = { { 20, 12 }, { 25, 20 }, { 35, 40 }, { 40, 60 }, { 45, 80 } },
		new = { { 25, 15 }, { 30, 25 }, { 40, 50 }, { 45, 75 }, { 50, 100 } },
	},
	country = {
		old = { { 15, 8 }, { 20, 12.5 }, { 30, 25 }, { 35, 37.5 } },
		early = { false, { 30, 20 }, { 40, 40 }, { 50, 60 } },
		mid = { { 25, 16 }, { 35, 25 }, { 50, 50 }, { 60, 75 }, { 75, 100 } },
		new = { { 30, 20 }, { 45, 31.25 }, { 60, 62.5 }, { 75, 93.75 }, { 80, 125 } },
	},
}
local function exact(path, year, speed, cost, laneCount, width)
	local road = assert(roads['standard/' .. path .. '.lua'], path)
	local actualLanes = road.laneConfig and #road.laneConfig - 2 or road.numLanes
	assert(road.yearFrom == year and road.yearTo == 0, path .. ' availability')
	assert(road.speed == speed and road.cost == cost, path .. ' balance')
	assert(actualLanes == laneCount and road.streetWidth == width, path .. ' cross-section')
	return road
end

local function material(road, slot, name)
	assert(road.materials[slot].name == 'street/indonesia_fever/' .. name .. '.mtl', road.type .. ' ' .. slot)
end

local surfacing = { early = 'early_asphalt', mid = 'conventional_asphalt', new = 'modern_asphalt' }
for family, eras in pairs(expected) do
	for era, entries in pairs(eras) do
		for index, pair in ipairs(entries) do
			if pair then
				local year = era == 'mid' and index == 5 and 1965 or years[era]
				local path = family .. '_' .. classes[index] .. '_' .. era
				local road = exact(path, year, pair[1], pair[2], lanes[index], widths[index])
				assert(road.categories[1] == (family == 'country' and 'country' or 'urban'), path)
				assert(road.country == (family == 'country'), path)
				local surface = surfacing[era] or (family == 'country' and 'dirt_road' or 'stone_road')
				material(road, 'streetPaving', surface)
				if family == 'town' and era ~= 'old' then
					material(road, 'sidewalkPaving', era == 'new' and 'sidewalk_pavers' or 'sidewalk_concrete')
				end
			end
		end
	end
end

local highways = {
	{ 'small', 1978, 40, 30, 1990, 60, 40, 1, 3 },
	{ 'medium', 1978, 70, 70, 1990, 80, 90, 2, 8 },
	{ 'large', 1978, 80, 100, 1990, 100, 135, 3, 12 },
}
for _, h in ipairs(highways) do
	local stem = 'country_' .. h[1] .. '_one_way_'
	local early = exact(stem .. 'early', h[2], h[3], h[4], h[8], h[9])
	local modern = exact(stem .. 'new', h[5], h[6], h[7], h[8], h[9])
	material(early, 'streetPaving', 'early_expressway')
	material(modern, 'streetPaving', 'modern_asphalt')
end
exact('country_x_large_one_way_new', 2010, 100, 180, 4, 16)

local oldPaths = {
	'street_depot/entrance_old.lua', 'street_depot/entrance_mid.lua', 'street_depot/entrance_new.lua',
	'standard/town_small_one_way_old.lua', 'standard/town_small_one_way_new.lua',
	'standard/town_medium_one_way_new.lua', 'standard/town_large_one_way_new.lua',
}
for _, path in ipairs(oldPaths) do assert(roads[path], 'Missing legacy resource: ' .. path) end
for i, size in ipairs({ 'small', 'medium', 'large' }) do
	local road = assert(roads['standard/country_' .. size .. '_one_way_old.lua'], size)
	assert(road.yearFrom == 1850 and road.yearTo == 0 and #road.laneConfig == i + 2, size)
	material(road, 'streetPaving', 'dirt_road')
end
material(roads['standard/town_medium_new.lua'], 'crossingCrosswalk', 'zebra_crosswalk')
material(roads['standard/town_large_new.lua'], 'streetStripeMedian', 'urban_large_median')
material(roads['standard/country_large_new.lua'], 'streetStripeMedian', 'country_large_median')
material(roads['standard/country_medium_new.lua'], 'streetStripeMedian', 'country_dash')
for path, road in pairs(roads) do
	local category = road.categories[1]
	local primary = path:find('_medium_', 1, true) or path:find('_large_', 1, true)
	if category == 'highway' or (path:match('^standard/') and primary and road.yearFrom >= 1925) then
		local edge = road.country and 'country_edge' or 'urban_edge'
		material(road, 'streetBorder', edge)
		if road.materials.junctionBorder then
			material(road, 'junctionBorder', edge)
		end
	end
	if path:match('^standard/town_.*_new%.lua$') then
		material(road, 'sidewalkBorderInner', 'curb_black_white_top')
		material(road, 'sidewalkCurb', 'curb_black_white_face')
	end
	if category == 'highway' then
		assert(road.yearFrom >= 1978 and road.aiLock and road.laneConfig, path)
	end
	if road.laneConfig then
		for _, lane in ipairs(road.laneConfig) do assert(lane.forward == true, path) end
	end
end

local labels = loadData('strings.lua')
for _, key in ipairs({ 'Neighborhood street', 'Plantation road', 'Extra-large highway',
	'Four-lane one-way highway with a speed limit of %2%.' }) do
	assert(labels.en[key] and labels.id[key], key)
end
return 'PASS road balance matrix, material assignments, availability and legacy paths'
