-- Stock station models the mod keeps out of the game. Paths are exact, so other mods stay untouched.
local blocked = {
	-- "Truck unload stop": the stock roadside cargo stop (streetTerminal, cargo = true).
	["res/models/model/station/road/small_cargo.mdl"] = true,
}

local filter = { blocked = blocked }

function filter.allow(fileName)
	return not blocked[fileName:gsub("\\", "/")]
end

function filter.install()
	-- Station models load under "model/other" (res/scripts/filefilterutil.lua).
	addFileFilter("model/other", filter.allow)
end

return filter
