-- Road depot hook (res/scripts/indonesia_fever_road_depot.lua) against the stock depot read from
-- construction.zip (VANILLA_ROAD_DEPOT), run by tools/road_depot/check_road_depot.py.
dofile("tests/lib.lua")
local cb = require 'indonesia_fever_callbacks'
local roadDepot = require 'indonesia_fever_road_depot'
-- Game-provided string.split, used by constructionutil for ground-face texture keys.
string.split = string.split or function(text, separator)
	local parts, start = {}, 1
	while true do
		local first, last = text:find(separator, start, true)
		if not first then parts[#parts + 1] = text:sub(start); return parts end
		parts[#parts + 1] = text:sub(start, first - 1)
		start = last + 1
	end
end
check('road depot hook picks entrance street and yard models by build year', function()
	local function stock()
		local env = setmetatable({}, { __index = _G })
		assert(load(VANILLA_ROAD_DEPOT, 'road_depot_era_a.con', 't', env))()
		return env.data()
	end
	local function build(con, year)
		local result = con.updateFn({ year = year, seed = 1 })
		local counts, streets = {}, {}
		for _, model in ipairs(result.models) do counts[model.id] = (counts[model.id] or 0) + 1 end
		for _, edgeList in ipairs(result.edgeLists) do streets[#streets + 1] = edgeList.params.type end
		return counts, streets, result
	end
	local base = stock()
	assert(not base.description.icon, 'stock depot already sets an icon')
	local stockCounts, stockStreets, stockResult = build(base, 1850)
	assert(#stockStreets == 1 and stockStreets[1] == 'street_depot/entrance_old.lua', 'stock entrance changed')
	local con = cb.constructionCallback('res/construction/depot/road_depot_era_a.con', stock())
	assert(con.description.icon == roadDepot.icon, 'icon not set')
	local iconFile = 'res/textures/' .. roadDepot.icon
	for _, file in ipairs({ iconFile, (iconFile:gsub('%.tga$', '@2x.tga')) }) do
		assert(io.open(file, 'rb'), 'missing ' .. file):close()
	end
	assert(con.description.name == base.description.name, 'stock name must stay')
	local expected = {
		{ 1850, 'a', 'street_depot/entrance_old.lua' }, { 1944, 'a', 'street_depot/entrance_old.lua' },
		{ 1945, 'b', 'street_depot/entrance_mid.lua' }, { 1989, 'b', 'street_depot/entrance_mid.lua' },
		{ 1990, 'c', 'street_depot/entrance_new.lua' }, { 2050, 'c', 'street_depot/entrance_new.lua' },
	}
	for _, case in ipairs(expected) do
		local year, era, street = case[1], case[2], case[3]
		assert(roadDepot.eraOf(year) == era, year)
		local counts, streets, result = build(con, year)
		assert(#streets == 1 and streets[1] == street, year .. ': entrance ' .. tostring(streets[1]))
		assert(io.open('res/config/street/' .. street, 'r'), 'missing ' .. street):close()
		local swaps = roadDepot.yard[era]
		local wanted = {}
		for id, count in pairs(stockCounts) do
			local swap = swaps[id]
			if swap == nil then swap = id end
			if swap then wanted[swap] = (wanted[swap] or 0) + count end
		end
		for id, count in pairs(wanted) do assert(counts[id] == count, year .. ': ' .. id) end
		for id in pairs(counts) do
			assert(wanted[id], year .. ': unexpected ' .. id)
			assert(STOCK_MODELS[id], year .. ': model not in model.zip ' .. id)
		end
		-- The depot model with its lanes and vehicleDepot stays.
		assert(counts['depot/road/road_depot_era_a.mdl'] == 1, year .. ': depot model')
		assert(#result.groundFaces == #stockResult.groundFaces, year .. ': ground faces')
	end
	-- Every era actually changes something.
	for _, era in ipairs({ 'a', 'b', 'c' }) do
		for id in pairs(roadDepot.yard[era]) do assert(stockCounts[id], era .. ': stock has no ' .. id) end
	end
end)
check('road depot copies and labels are gone', function()
	local labels = readData('strings.lua')
	for _, lang in pairs(labels) do
		for key in pairs(lang) do assert(not key:match('^road_depot_era_'), key) end
	end
	for _, era in ipairs({ 'a', 'b', 'c' }) do
		assert(not io.open('res/construction/depot/road_depot_era_' .. era .. '.con', 'r'), 'copy left: ' .. era)
	end
end)
finishChecks()
