#!/usr/bin/env python3
"""Run the automatic station and line name checks (tests/naming.lua): name patterns, localization,
mod settings and the naming game script on a stand-in map; never starts or edits the game."""
import argparse
import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'industries')]  # shared tool modules, also under python -P
from industry_data import DEFAULT_GAME_RES, run_lua


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
	args = parser.parse_args()
	base = args.game_res.resolve()
	if not (base / 'scripts').is_dir():
		parser.error('--game-res must be the installed game res directory')
	run_lua('\n'.join([
		'GAME_RES = ' + json.dumps(base.as_posix()),
		'dofile("tests/naming.lua")',
		'return ""',
	]))


if __name__ == '__main__':
	main()
