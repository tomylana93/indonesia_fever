"""Load street resources with Lua so reports and icons agree with the game."""
import json
from pathlib import Path

import sys
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'roads', 'truck_station')]  # shared tool modules, also under python -P
from industry_data import root, run_lua

STREETS = root / 'res/config/street'
DUMP = r'''
_ = function(value) return value end
local function quote(value)
	return '"' .. value:gsub('\\', '\\\\'):gsub('"', '\\"') .. '"'
end
local function json(value)
	if type(value) == 'string' then return quote(value) end
	return tostring(value)
end
local rows = {}
for _, path in ipairs(STREET_FILES) do
	local env = setmetatable({}, { __index = _G })
	assert(loadfile(path, 't', env))()
	local s = env.data()
	local function material(slot)
		return s.materials[slot] and s.materials[slot].name or ''
	end
	local laneConfig = s.laneConfig
	local row = {
		file = path, name = s.name, desc = s.desc, category = s.categories[1], type = s.type,
		lanes = laneConfig and #laneConfig - 2 or s.numLanes, one_way = laneConfig ~= nil,
		street = s.streetWidth, sidewalk = s.sidewalkWidth, speed = s.speed, cost = s.cost,
		year_from = s.yearFrom, year_to = s.yearTo, ai_lock = s.aiLock,
		street_paving = material('streetPaving'), median = material('streetStripeMedian'),
		stripe = material('streetStripe'), border = material('streetBorder'),
		junction_border = material('junctionBorder'),
		sidewalk_paving = material('sidewalkPaving'),
	}
	local fields = {}
	for key, value in pairs(row) do fields[#fields + 1] = quote(key) .. ':' .. json(value) end
	rows[#rows + 1] = '{' .. table.concat(fields, ',') .. '}'
end
return '[' .. table.concat(rows, ',') .. ']'
'''


def load_roads():
    files = sorted(p.relative_to(root).as_posix() for p in STREETS.rglob('*.lua'))
    roads = json.loads(run_lua('STREET_FILES = {' + ','.join(map(json.dumps, files)) + '}\n' + DUMP))
    for road in roads:
        path = Path(road['file'])
        road['scope'] = path.parent.name
        road['from'], road['to'] = road['year_from'], road['year_to']
        road['flow'] = 'one_way' if road['one_way'] else 'two_way'
        suffix = road['type'].split()[-1]
        road['width_class'] = {'xsmall': 'x_small', 'xlarge': 'x_large'}.get(suffix, suffix)
        era = next(word for word in road['type'].split() if word in {'old', 'early', 'mid', 'new'})
        road['era_label'] = {1925: 'era_a_plus', 1965: 'era_b_plus', 1978: 'era_b_expressway'}.get(
            road['from'], {'old': 'era_a', 'mid': 'era_b', 'new': 'era_c'}.get(era, era))
        paving = road['street_paving']
        if 'country_old_' in paving or paving.endswith('/dirt_road.mtl'):
            road['surface'] = 'dirt'
        elif '/old_' in paving or paving.endswith('/stone_road.mtl'):
            road['surface'] = 'stone'
        elif 'early_asphalt' in paving or 'early_expressway' in paving:
            road['surface'] = 'early_asphalt'
        elif 'conventional_asphalt' in paving:
            road['surface'] = 'conventional_asphalt'
        else:
            road['surface'] = 'asphalt'
        road['edge_marking'] = any(
            road['border'].endswith('/' + name + '.mtl')
            for name in ('country_edge', 'urban_edge'))
    return roads
