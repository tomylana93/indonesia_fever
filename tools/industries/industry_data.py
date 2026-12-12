"""Read the mod's industry recipes by running each .con updateFn in Lua; never starts or edits the game."""
import ctypes
import ctypes.util
import json
import os
from pathlib import Path

root = Path(__file__).resolve().parents[2]
DEFAULT_GAME_RES = Path.home() / 'snap/steam/common/.local/share/Steam/steamapps/common/Transport Fever 2/res'

# Run each industry's updateFn with the installed industryutil, as tests/industries.lua does,
# and return its stocks, recipe, menu category and availability as JSON.
DUMP = r'''
package.path = 'res/scripts/?.lua;' .. GAME_RES .. '/scripts/?.lua;' .. package.path
_ = function(v) return v end
orderedPairs = function(values)
	local keys = {}
	for key in pairs(values) do keys[#keys + 1] = key end
	table.sort(keys)
	local i = 0
	return function() i = i + 1; local key = keys[i]; if key then return key, values[key] end end
end
randomSeedFix = math.randomseed
local function q(s) return '"' .. tostring(s):gsub('\\', '\\\\'):gsub('"', '\\"') .. '"' end
local out = {}
for _, path in ipairs(INDUSTRY_FILES) do
	local env = setmetatable({}, { __index = _G })
	assert(loadfile(path, 't', env))()
	local con = env.data()
	local r = con.updateFn({ seed = 42, paramX = 0, paramY = 0, state = { groups = {} } })
	local stocks, inputs, outputs = {}, {}, {}
	for i, s in ipairs(r.stocks) do stocks[i] = q(s.cargoType) end
	for i, rec in ipairs(r.rule.input or {}) do
		local a = {}
		for j, n in ipairs(rec) do a[j] = tostring(n) end
		inputs[i] = '[' .. table.concat(a, ',') .. ']'
	end
	for k, v in pairs(r.rule.output or {}) do outputs[#outputs + 1] = q(k) .. ':' .. tostring(v) end
	local av = con.availability or {}
	out[#out + 1] = '{"file":' .. q(path:match('([^/]+)%.con$')) .. ',"name":' .. q(con.description and con.description.name or '') ..
		',"category":' .. q(con.categories and con.categories[1] or '') ..
		',"from":' .. tostring(av.yearFrom or 0) .. ',"to":' .. tostring(av.yearTo or 0) .. ',"cap":' .. tostring(r.rule.capacity or 0) ..
		',"stocks":[' .. table.concat(stocks, ',') .. '],"input":[' .. table.concat(inputs, ',') .. '],"output":{' .. table.concat(outputs, ',') .. '}}'
end
return '[' .. table.concat(out, ',') .. ']'
'''


def load(game_res):
	"""Return one dict per res/construction/industry/*.con: file, name, category, from, to, cap, stocks, input, output."""
	base = Path(game_res).resolve()
	if not (base / 'scripts/industryutil.lua').is_file():
		raise SystemExit('--game-res must contain the installed game scripts/industryutil.lua')
	files = sorted(p.relative_to(root).as_posix() for p in (root / 'res/construction/industry').glob('*.con'))
	source = '\n'.join(['GAME_RES = ' + json.dumps(base.as_posix()), 'INDUSTRY_FILES = {' + ','.join(map(json.dumps, files)) + '}', DUMP])
	return json.loads(run_lua(source))


def run_lua(source):
	"""Run a Lua chunk from the mod root and return the string it returns."""
	# Linux packages use lua5.x; Windows builds ship lua5x.dll.
	library = next(filter(None, map(ctypes.util.find_library, ('lua5.4', 'lua54', 'lua5.3', 'lua53'))), None)
	if not library:
		raise SystemExit('Install a Lua 5.3/5.4 shared library to read the mod configs')
	lua = ctypes.CDLL(library)
	lua.luaL_newstate.restype = ctypes.c_void_p
	lua.luaL_openlibs.argtypes = [ctypes.c_void_p]
	lua.luaL_loadstring.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
	lua.lua_pcallk.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_ssize_t, ctypes.c_void_p]
	lua.lua_tolstring.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_size_t)]
	lua.lua_tolstring.restype = ctypes.c_char_p
	lua.lua_close.argtypes = [ctypes.c_void_p]

	cwd = os.getcwd()
	state = lua.luaL_newstate()
	lua.luaL_openlibs(state)
	os.chdir(root)
	try:
		code = lua.luaL_loadstring(state, source.encode()) or lua.lua_pcallk(state, 0, 1, 0, 0, None)
		result = lua.lua_tolstring(state, -1, None).decode()
		if code:
			raise SystemExit(result)
	finally:
		lua.lua_close(state)
		os.chdir(cwd)
	return result
