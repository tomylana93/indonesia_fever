"""Validate early transport availability and the tram depot against installed stock resources."""
import argparse
import json
import sys
from pathlib import Path
from zipfile import ZipFile

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'truck_station')]
from industry_data import DEFAULT_GAME_RES, root, run_lua
from check_truck_station import long_string


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
    args = parser.parse_args()
    sources = {}
    with ZipFile(args.game_res / 'models/model.zip') as archive:
        for name in archive.namelist():
            if name.startswith(('model/vehicle/', 'model/railroad/')) and name.endswith('.mdl'):
                local = root / 'res/models' / name
                sources['models/' + name] = local.read_text(encoding='utf-8-sig') if local.is_file() else archive.read(name).decode('utf-8-sig')
    with ZipFile(args.game_res / 'construction/construction.zip') as archive:
        for name in archive.namelist():
            if name.startswith('depot/') and name.endswith('.con') or name == 'station/street/modular_terminal.con':
                sources['construction/' + name] = archive.read(name).decode('utf-8-sig')
    run_lua('\n'.join([
        'GAME_RES = ' + json.dumps(args.game_res.resolve().as_posix()),
        'TIMELINE_SOURCES = {' + ','.join(f'[{json.dumps(k)}]={long_string(v)}' for k, v in sources.items()) + '}',
        'dofile("tests/timeline.lua")',
        'return ""',
    ]))


if __name__ == '__main__':
    main()
