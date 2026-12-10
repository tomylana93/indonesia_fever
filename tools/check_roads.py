"""Validate historical roads, stock vehicle coverage, and generated resources."""
import argparse
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile

from PIL import Image

from industry_data import DEFAULT_GAME_RES, root, run_lua
from make_road_report import ROAD_FILE, VEHICLE_COLUMNS, VEHICLE_FILE, csv_text, load_vehicles, road_csv
from road_data import load_roads


def validate_coverage(roads, vehicles):
    def available(item, year):
        return item['year_from'] <= year and (not item['year_to'] or item['year_to'] >= year)

    for year in range(1850, 2027):
        eligible = [r for r in roads if available(r, year) and r['category'] in ('country', 'highway')
                    and (not r['one_way'] or r['category'] == 'highway')]
        for kind in ('bus', 'truck'):
            fleet = [v for v in vehicles if available(v, year) and v['kind'] == kind]
            assert fleet, f'{year}: no stock {kind} survives the whitelist'
            top_speed = max(v['top_speed_kmh'] for v in fleet)
            speed = max(r['speed'] for r in eligible)
            assert speed >= min(100, top_speed) * 0.8, f'{year}: roads cap {kind} at {speed}/{top_speed} km/h'
        assert any(r['one_way'] and available(r, year) and r['category'] == 'one-way' for r in roads), year


def validate_assets(roads, game_res):
    local_res = root / 'res'
    with ZipFile(game_res / 'models/material.zip') as materials,             ZipFile(game_res / 'textures/misc.zip') as textures:
        stock_materials, stock_textures = set(materials.namelist()), set(textures.namelist())
        used_materials = set()
        for road in roads:
            source = (root / road['file']).read_text(encoding='utf-8')
            source = re.sub(r'--[^\n]*', '', source)
            used_materials.update(re.findall(r'"([^"]+\.mtl)"', source))
            ground = re.findall(r'"([^"]+\.lua)"', source)
            for name in ground:
                assert any((base / 'config/ground_texture' / name).is_file()
                           for base in (local_res, game_res)), name
            icon_dir = local_res / 'textures/ui/streets' / road['scope']
            for suffix, size in (('', (120, 75)), ('@2x', (240, 150))):
                icon = icon_dir / (Path(road['file']).stem + suffix + '.tga')
                with Image.open(icon) as image:
                    image.load()
                    assert image.size == size and image.mode == 'RGBA', icon
        texture_paths = set()
        for name in used_materials:
            resource = 'material/' + name
            local = local_res / 'models' / resource
            loose = game_res / 'models' / resource
            if local.is_file():
                source = local.read_text(encoding='utf-8')
            elif loose.is_file():
                source = loose.read_text(encoding='utf-8')
            else:
                assert resource in stock_materials, name
                source = materials.read(resource).decode()
            texture_paths.update(re.findall(r'"([^"]+\.(?:dds|tga|png))"', source))
        for name in texture_paths:
            path = local_res / 'textures' / name
            if path.is_file() and name.startswith('streets/indonesia_fever/'):
                data = path.read_bytes()
                width, height = struct.unpack_from('<II', data, 12)
                mip_count, = struct.unpack_from('<I', data, 28)
                assert (width, height, mip_count) == (512, 512, 10), name
                assert data[84:88] == b'DXT1', name
                expected_bytes = sum(max(1, ((512 >> level) + 3) // 4) ** 2 * 8 for level in range(10))
                assert len(data) == 128 + expected_bytes, name
                with Image.open(path) as image:
                    image.load()
            else:
                assert path.is_file() or name in stock_textures or (game_res / 'textures' / name).is_file(), name
    print(f'PASS {len(used_materials)} materials, {len(texture_paths)} texture references and {len(roads) * 2} icons')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
    args = parser.parse_args()
    roads, vehicles = load_roads(), load_vehicles(args.game_res)
    files = '{' + ','.join(json.dumps(r['file']) for r in roads) + '}'
    print(run_lua('STREET_FILES = ' + files + '\nreturn dofile("tests/roads.lua")'))
    validate_coverage(roads, vehicles)
    print(f'PASS annual coverage for {len(vehicles)} stock bus/truck models and continuous one-way access')
    validate_assets(roads, args.game_res)
    assert ROAD_FILE.read_text(encoding='utf-8') == road_csv(roads), 'Road CSV is out of date'
    assert VEHICLE_FILE.read_text(encoding='utf-8') == csv_text(vehicles, VEHICLE_COLUMNS), 'Vehicle CSV is out of date'
    print('PASS generated inventories match the installed models and Lua configs')


if __name__ == '__main__':
    main()
