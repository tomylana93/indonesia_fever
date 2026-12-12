"""Validate historical roads, stock vehicle coverage, and generated resources."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile

from PIL import Image

import sys
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'roads', 'truck_station')]  # shared tool modules, also under python -P
from industry_data import DEFAULT_GAME_RES, root, run_lua
from make_road_report import ROAD_FILE, VEHICLE_COLUMNS, VEHICLE_FILE, csv_text, load_vehicles, road_csv
from make_road_textures import CURB_MAPS, MAP_SIZES, MARKINGS, PAVING_TEMPLATES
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


def references(source, extensions):
    return {name.removeprefix('res/textures/') for name in
            re.findall(r'"([^"\n]+\.(?:' + extensions + r'))"', source)}


def validate_dds(data, dimensions, compression, label):
    assert data[:4] == b'DDS ' and data[84:88] == compression.encode('ascii'), label
    height, width = struct.unpack_from('<II', data, 12)
    assert (width, height) == dimensions, label
    mip_count, = struct.unpack_from('<I', data, 28)
    assert mip_count == max(width, height).bit_length(), label
    bytes_per_block = 8 if compression == 'DXT1' else 16
    blocks = sum(max(1, ((width >> level) + 3) // 4) * max(1, ((height >> level) + 3) // 4)
                 for level in range(mip_count))
    assert len(data) == 128 + blocks * bytes_per_block, label
    base_size, = struct.unpack_from('<I', data, 20)
    assert base_size == ((width + 3) // 4) * ((height + 3) // 4) * bytes_per_block, label
    with Image.open(BytesIO(data)) as image:
        image.load()
        if compression == 'DXT5':
            assert image.getchannel('A').getextrema() == (0, 255), label


def validate_assets(roads, game_res):
    local_res = root / 'res'
    with (ZipFile(game_res / 'models/material.zip') as materials,
          ZipFile(game_res / 'models/model.zip') as models,
          ZipFile(game_res / 'textures/misc.zip') as textures):
        stock_materials, stock_models = set(materials.namelist()), set(models.namelist())
        stock_textures = set(textures.namelist())
        used_materials = set()
        ground_types = set()
        street_models = set()
        icon_bytes = 0
        for road in roads:
            source = (root / road['file']).read_text(encoding='utf-8')
            source = re.sub(r'--[^\n]*', '', source)
            used_materials.update(references(source, 'mtl'))
            street_models.update(references(source, 'mdl'))
            ground_types.update(references(source, 'lua'))
            icon_dir = local_res / 'textures/ui/streets' / road['scope']
            for suffix, size in (('', (120, 75)), ('@2x', (240, 150))):
                icon = icon_dir / (Path(road['file']).stem + suffix + '.tga')
                icon_bytes += icon.stat().st_size
                with Image.open(icon) as image:
                    image.load()
                    assert image.size == size and image.mode == 'RGBA' and image.info.get('compression') == 'tga_rle', icon
        for name in street_models:
            resource = 'model/' + name
            local = local_res / 'models' / resource
            loose = game_res / 'models' / resource
            if local.is_file():
                source = local.read_text(encoding='utf-8')
            elif loose.is_file():
                source = loose.read_text(encoding='utf-8')
            else:
                assert resource in stock_models, name
                source = models.read(resource).decode()
            used_materials.update(references(source, 'mtl'))
        texture_paths = set()
        terrain_types = set()
        for name in ground_types:
            ground = Path('config/ground_texture') / name
            source = next((base / ground for base in (local_res, game_res) if (base / ground).is_file()), None)
            assert source, name
            source = source.read_text(encoding='utf-8')
            texture_paths.update(references(source, 'dds|tga|png'))
            terrain_types.update(references(source, 'lua'))
        for name in terrain_types:
            terrain = Path('config/terrain_material') / name
            source = next((base / terrain for base in (local_res, game_res) if (base / terrain).is_file()), None)
            assert source, name
            texture_paths.update(references(source.read_text(encoding='utf-8'), 'dds|tga|png'))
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
            texture_paths.update(references(source, 'dds|tga|png'))
        expected = {f'{name}_{suffix}.dds': ((size, size), 'ATI2' if suffix == 'normal' else 'DXT1')
                    for name in PAVING_TEMPLATES for suffix, size in MAP_SIZES.items()}
        expected.update({name + '.dds': (dimensions, compression)
                         for _, _, name, dimensions, compression in CURB_MAPS.values()})
        expected.update({f'{name}_albedo.dds': (dimensions, 'DXT5')
                         for name, (_, dimensions, _) in MARKINGS.items()})
        custom_dir = local_res / 'textures/streets/indonesia_fever'
        custom_used = {Path(name).name for name in texture_paths if name.startswith('streets/indonesia_fever/')}
        assert custom_used == set(expected) == {p.name for p in custom_dir.glob('*.dds')}
        custom_bytes = 0
        for name in texture_paths:
            path = local_res / 'textures' / name
            stock = game_res / 'textures' / name
            if name.startswith('streets/indonesia_fever/'):
                data = path.read_bytes()
                dimensions, compression = expected[path.name]
                validate_dds(data, dimensions, compression, name)
                custom_bytes += len(data)
            else:
                assert path.is_file() or stock.is_file() or name in stock_textures, name
                source = path if path.is_file() else stock if stock.is_file() else BytesIO(textures.read(name))
                with Image.open(source) as image:
                    image.load()
    print(f'PASS {len(used_materials)} materials, {len(texture_paths)} textures and {len(roads) * 2} RLE icons')
    print(f'     {len(street_models)} street models, {len(ground_types)} ground definitions')
    print(f'     Mod DDS: {custom_bytes:,} bytes; icons: {icon_bytes:,} bytes')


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
