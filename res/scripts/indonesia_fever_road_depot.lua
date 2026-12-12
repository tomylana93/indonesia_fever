local roadDepot = {}

-- Wraps the stock depot/road_depot_era_a.con instead of copying it: the build year picks the entrance
-- street and the yard clutter, so one menu entry serves every era.
roadDepot.icon = "ui/construction/depot/indonesia_fever_road_depot.tga"

-- Era A ends 1945, Era B 1990 (the mod's depot entrance streets, res/config/street/street_depot).
local function eraOf(year)
	year = tonumber(year) or 0
	return year >= 1990 and "c" or year >= 1945 and "b" or "a"
end
roadDepot.eraOf = eraOf

local entrance = {
	a = "street_depot/entrance_old.lua",
	b = "street_depot/entrance_mid.lua",
	c = "street_depot/entrance_new.lua",
}

-- Stock yard models swapped in place (same transform) per era; false drops the model.
local yard = {
	a = {
		["asset/ground/barrel_steel.mdl"] = "asset/ground/barrel_wood.mdl",
		["asset/industry/pallet_01.mdl"] = false,
		["station/rail/asset/cargo_pallet_jack.mdl"] = false,
	},
	b = {
		["asset/construction/scaffolding/era_a_normal.mdl"] = "asset/construction/scaffolding/era_b_normal.mdl",
		["asset/industry/wooden_box_01.mdl"] = "asset/industry/wooden_box_02.mdl",
	},
	c = {
		["asset/construction/scaffolding/era_a_normal.mdl"] = false,
		["asset/ground/barrel_steel.mdl"] = "asset/ground/container_waste2.mdl",
		["asset/industry/wooden_box_01.mdl"] = "asset/industry/cardboard_box_01.mdl",
	},
}
roadDepot.yard = yard

local stockEntrance = "street_depot/entrance_old.lua"

local function adjustResult(result, era)
	local swaps = yard[era]
	-- The depot has no terminals or model-indexed data, so dropping models is safe.
	for index = #(result.models or {}), 1, -1 do
		local model = result.models[index]
		local swap = swaps[model.id]
		if swap == false then
			table.remove(result.models, index)
		elseif swap then
			model.id = swap
		end
	end
	for _, edgeList in ipairs(result.edgeLists or {}) do
		if edgeList.type == "STREET" and edgeList.params and edgeList.params.type == stockEntrance then
			edgeList.params.type = entrance[era]
		end
	end
end

function roadDepot.adjust(data)
	if type(data.description) == "table" then
		data.description.icon = roadDepot.icon
	end
	local original = data.updateFn
	if type(original) ~= "function" then return data end
	data.updateFn = function(params)
		local result = original(params)
		if result then adjustResult(result, eraOf(params.year)) end
		return result
	end
	return data
end

return roadDepot
