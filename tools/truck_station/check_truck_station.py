#!/usr/bin/env python3
"""Run the truck station hook checks (tests/truck_station.lua) against the stock modular terminal and
modules read-only from the installed construction.zip; never starts or edits the game."""
import argparse
import json
import sys
from pathlib import Path
from zipfile import ZipFile

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'roads', 'truck_station')]  # shared tool modules, also under python -P
from industry_data import DEFAULT_GAME_RES, run_lua


def long_string(text):
	level = 0
	while f']{"=" * level}]' in text:
		level += 1
	return f'[{"=" * level}[\n{text}]{"=" * level}]'


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
	args = parser.parse_args()
	base = args.game_res.resolve()
	if not (base / 'construction/construction.zip').is_file():
		parser.error('--game-res must contain the installed game construction/construction.zip')
	stock = {}
	with ZipFile(base / 'construction/construction.zip') as bundle:
		for name in bundle.namelist():
			if name.startswith('station/street/') and name.endswith(('.con', '.module')):
				stock[name] = bundle.read(name).decode('utf-8-sig')
	run_lua('\n'.join([
		'GAME_RES = ' + json.dumps(base.as_posix()),
		'VANILLA_STREET_STATION = {' + ','.join(f'[{json.dumps(k)}]={long_string(v)}' for k, v in sorted(stock.items())) + '}',
		'dofile("tests/truck_station.lua")',
		'return ""',
	]))


if __name__ == '__main__':
	main()
