#!/usr/bin/env python3
"""Run the road depot hook checks (tests/road_depot.lua) against the stock road depot and models read
read-only from the installed construction.zip and model.zip; never starts or edits the game."""
import argparse
import json
import sys
from pathlib import Path
from zipfile import ZipFile

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'roads', 'truck_station')]  # shared tool modules, also under python -P
from check_truck_station import long_string
from industry_data import DEFAULT_GAME_RES, run_lua

STOCK_DEPOT = 'depot/road_depot_era_a.con'


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
	args = parser.parse_args()
	base = args.game_res.resolve()
	if not (base / 'construction/construction.zip').is_file():
		parser.error('--game-res must contain the installed game construction/construction.zip')
	with ZipFile(base / 'construction/construction.zip') as bundle:
		depot = bundle.read(STOCK_DEPOT).decode('utf-8-sig')
	with ZipFile(base / 'models/model.zip') as bundle:
		models = sorted(name.removeprefix('model/') for name in bundle.namelist() if name.endswith('.mdl'))
	run_lua('\n'.join([
		'GAME_RES = ' + json.dumps(base.as_posix()),
		'VANILLA_ROAD_DEPOT = ' + long_string(depot),
		'STOCK_MODELS = {' + ','.join(f'[{json.dumps(name)}]=true' for name in models) + '}',
		'dofile("tests/road_depot.lua")',
		'return ""',
	]))


if __name__ == '__main__':
	main()
