-- Shared offline harness for tests/*.lua: game package path, stand-ins for game globals, check() and readData().
package.path = 'res/scripts/?.lua;' .. GAME_RES .. '/scripts/?.lua;' .. package.path
_ = function(value) return value end
-- Game-provided iterator; actual industryutil/constructionutil run unchanged.
orderedPairs = function(values)
	local keys = {}
	for key in pairs(values) do keys[#keys + 1] = key end
	table.sort(keys)
	local i = 0
	return function() i = i + 1; local key = keys[i]; if key then return key, values[key] end end
end
randomSeedFix = math.randomseed
local failures, checks = 0, 0
function check(name, fn)
	checks = checks + 1
	local ok, err = pcall(fn)
	print((ok and 'PASS ' or 'FAIL ') .. name .. (ok and '' or ': ' .. tostring(err)))
	if not ok then failures = failures + 1 end
end
function readData(path)
	local env = setmetatable({}, { __index = _G })
	assert(loadfile(path, 't', env))()
	return env.data()
end
function finishChecks()
	if failures > 0 then error(failures .. '/' .. checks .. ' checks failed') end
	print(checks .. ' check groups passed (offline Lua; in-game smoke test still required)')
end
