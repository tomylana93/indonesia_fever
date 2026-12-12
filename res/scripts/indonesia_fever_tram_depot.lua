local roadDepot = require "indonesia_fever_road_depot"
local tramDepot = { icon = "ui/construction/depot/indonesia_fever_tram_depot.tga" }

local entrance = {
	a = "street_depot/entrance_old.lua",
	b = "street_depot/entrance_mid.lua",
	c = "street_depot/entrance_new.lua",
}

function tramDepot.adjust(data)
	if type(data.description) == "table" then data.description.icon = tramDepot.icon end
	local original = data.updateFn
	if type(original) ~= "function" then return data end
	data.updateFn = function(params)
		local result = original(params)
		for _, edgeList in ipairs(result and result.edgeLists or {}) do
			if edgeList.type == "STREET" and edgeList.params and edgeList.params.type == "street_depot/entrance_old.lua" then
				edgeList.params.type = entrance[roadDepot.eraOf(params.year)]
			end
		end
		return result
	end
	return data
end

return tramDepot
