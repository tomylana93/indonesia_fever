"""Export road configs and whitelisted stock bus/truck metadata as reproducible CSVs."""
import argparse
import csv
import io
import json
from pathlib import Path
from zipfile import ZipFile

import sys
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'roads', 'truck_station')]  # shared tool modules, also under python -P
from industry_data import DEFAULT_GAME_RES, root, run_lua
from road_data import load_roads

DOCUMENTS = root / 'documents'
ROAD_FILE = DOCUMENTS / 'road_status_current.csv'
VEHICLE_FILE = DOCUMENTS / 'vehicle_status_current.csv'
ROAD_COLUMNS = ('file', 'scope', 'era_label', 'year_from', 'year_to', 'category',
                'flow', 'width_class', 'lanes', 'street_width', 'sidewalk_width',
                'speed', 'type', 'name', 'cost', 'ai_lock', 'street_paving', 'surface', 'sidewalk_paving',
                'border', 'junction_border', 'edge_marking')
VEHICLE_COLUMNS = ('file', 'kind', 'year_from', 'year_to', 'top_speed_kmh', 'weight')
FILTER = '''
package.path = 'res/scripts/?.lua;' .. package.path
local allowed
addFileFilter = function(kind, predicate)
	if kind == 'model/vehicle' then allowed = predicate end
end
require('indonesia_fever_vehicle_filter').install()
local result = {}
for _, path in ipairs(VEHICLE_FILES) do
	if allowed('res/models/' .. path) then result[#result + 1] = path end
end
return table.concat(result, '\\n')
'''
METADATA = '''
_ = function(value) return value end
local rows = {}
for _, entry in ipairs(VEHICLES) do
	local env = setmetatable({}, { __index = _G })
	assert(load(entry[2], '@' .. entry[1], 't', env))()
	local m = env.data().metadata
	local av, road = m.availability, m.roadVehicle
	rows[#rows + 1] = table.concat({ av.yearFrom, av.yearTo, road.topSpeed * 3.6, road.weight }, ',')
end
return table.concat(rows, '\\n')
'''


def lua_list(values):
    return '{' + ','.join(values) + '}'


def lua_source(source):
    equals = '='
    while ']' + equals + ']' in source:
        equals += '='
    # Lua discards the first newline in a long string literal.
    return '[' + equals + '[\n' + source + ']' + equals + ']'


def load_vehicles(game_res):
    model_dir = game_res / 'models'
    with ZipFile(model_dir / 'model.zip') as archive:
        prefixes = ('model/vehicle/bus/', 'model/vehicle/truck/')
        packed = {p for p in archive.namelist() if p.startswith(prefixes) and p.endswith('.mdl')}
        loose = {p.relative_to(model_dir).as_posix() for prefix in prefixes
                 for p in (model_dir / prefix).rglob('*.mdl')}
        files = lua_list(map(json.dumps, sorted(packed | loose)))
        paths = run_lua('VEHICLE_FILES = ' + files + '\n' + FILTER).splitlines()
        entries = []
        for path in paths:
            source = (model_dir / path).read_text(encoding='utf-8') if path in loose else archive.read(path).decode()
            entries.append(lua_list((json.dumps(path), lua_source(source))))
    values = run_lua('VEHICLES = ' + lua_list(entries) + '\n' + METADATA).splitlines()
    vehicles = []
    for path, value in zip(paths, values, strict=True):
        first, last, speed, weight = value.split(',')
        vehicles.append(dict(file='res/models/' + path, kind=path.split('/')[2], year_from=int(first),
                             year_to=int(last), top_speed_kmh=round(float(speed), 2), weight=float(weight)))
    return vehicles


def csv_text(rows, columns):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=columns, extrasaction='ignore', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def road_csv(roads):
    return csv_text([
        dict(r, street_width=r['street'], sidewalk_width=r['sidewalk'], ai_lock=str(r['ai_lock']).lower())
        for r in roads
    ], ROAD_COLUMNS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
    args = parser.parse_args()
    roads, vehicles = load_roads(), load_vehicles(args.game_res)
    ROAD_FILE.write_text(road_csv(roads), encoding='utf-8', newline='\n')
    VEHICLE_FILE.write_text(csv_text(vehicles, VEHICLE_COLUMNS), encoding='utf-8', newline='\n')
    print(f'Exported {len(roads)} roads and {len(vehicles)} whitelisted stock road vehicles')


if __name__ == '__main__':
    main()
