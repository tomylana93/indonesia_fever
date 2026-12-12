"""Build seamless road surface maps and their TF2 materials using Pillow."""
import argparse
from io import BytesIO
from pathlib import Path
from random import Random
import re
import struct
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

import sys
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'roads', 'truck_station')]  # shared tool modules, also under python -P
from industry_data import DEFAULT_GAME_RES, root

SIZE = 512
# Base RGB, wear, fine aggregate, gloss and seed.
SURFACES = {
    'dirt_road': ((108, 96, 83), 7, 15, 12, 1850),
    'stone_road': ((102, 99, 93), 5, 11, 18, 1851),
    'early_asphalt': ((94, 91, 86), 5, 14, 28, 1925),
    'conventional_asphalt': ((88, 86, 83), 4, 12, 34, 1945),
    'early_expressway': ((83, 81, 79), 4, 10, 40, 1978),
    'modern_asphalt': ((77, 76, 76), 3, 8, 47, 1990),
}
SIDEWALKS = {
    'sidewalk_concrete': ((111, 110, 106), 3, 9, 26, 1946),
    'sidewalk_pavers': ((109, 108, 105), 3, 10, 21, 2004),
}
PAVING_TEMPLATES = {
    'dirt_road': ('country_old_medium_paving', 'country_old_medium_paving', 'metal_gloss_ao'),
    'stone_road': ('old_medium_paving', 'old_medium_paving', 'metal_gloss_ao'),
    'early_asphalt': ('new_small_paving', 'new_small_paving', 'metall_gloss_ao'),
    'conventional_asphalt': ('new_medium_paving', 'new_medium_paving', 'metall_gloss_ao'),
    'early_expressway': ('country_new_medium_paving', 'country_new_medium_paving', 'metal_gloss_ao'),
    'modern_asphalt': ('country_new_medium_paving', 'country_new_medium_paving', 'metal_gloss_ao'),
    **dict.fromkeys(SIDEWALKS, ('new_medium_sidewalk', 'new_medium_sidewalk_0_paving', 'metal_gloss_ao')),
}
MAP_SIZES = {'albedo': 512, 'metal_gloss_ao': 128, 'normal': 256}
CURB_MAPS = {
    'curb_black_white_face': ('new_medium_sidewalk_curb', 'sidewalk_new_0_curb',
                              'curb_black_white_albedo', (512, 32), 'DXT1'),
    'curb_black_white_top': ('new_medium_sidewalk_border_inner', 'sidewalk_new_0_border_inner',
                             'curb_black_white_top_albedo', (512, 128), 'DXT5'),
}
# Normalized paint rectangles in the stock UV layout.
MARKINGS = {
    'zebra_crosswalk': ('new_medium_crosswalk', (256, 256), (
        (0.10, 0.02, 0.25, 0.98), (0.425, 0.02, 0.575, 0.98), (0.75, 0.02, 0.90, 0.98))),
    'urban_large_median': ('new_large_median', (256, 64), (
        (0, 0.33, 1, 0.46), (0, 0.54, 1, 0.67))),
    'country_large_median': ('country_new_large_median', (256, 64), (
        (0, 0.17, 1, 0.41), (0, 0.60, 1, 0.84))),
    'urban_dash': ('new_medium_stripes', (256, 32), (
        (0.14, 0.34, 0.36, 0.66), (0.64, 0.34, 0.86, 0.66))),
    'country_dash': ('country_new_medium_stripes', (512, 32), tuple(
        ((index + 0.25) / 9, 0.35, (index + 0.75) / 9, 0.65) for index in range(9))),
    'urban_edge': ('new_large_border', (256, 64), ((0, 0.58, 1, 0.88),)),
    'country_edge': ('country_new_large_border', (256, 64), ((0, 0.18, 1, 0.50),)),
}
TEXTURE_DIR = root / 'res/textures/streets/indonesia_fever'
MATERIAL_DIR = root / 'res/models/material/street/indonesia_fever'


def periodic_noise(rng, grid):
    noise = Image.frombytes('L', (grid, grid), rng.randbytes(grid * grid))
    # Resize a repeated border along with the tile so filtering wraps at the seam.
    tiled = Image.new('L', (grid * 3, grid * 3))
    for y in range(3):
        for x in range(3):
            tiled.paste(noise, (x * grid, y * grid))
    return tiled.resize((SIZE * 3, SIZE * 3), Image.Resampling.BICUBIC).crop(
        (SIZE, SIZE, SIZE * 2, SIZE * 2))


def write_dds(image, path, pixel_format='DXT1'):
    levels = []
    header_length = 148 if pixel_format == 'ATI2' else 128
    while True:
        buf = BytesIO()
        image.save(buf, format='DDS', pixel_format='BC5' if pixel_format == 'ATI2' else pixel_format)
        levels.append(buf.getvalue())
        if image.size == (1, 1):
            break
        dimensions = (max(1, image.width // 2), max(1, image.height // 2))
        image = image.resize(dimensions, Image.Resampling.BOX)
    header = bytearray(levels[0][:128])
    if pixel_format == 'ATI2':
        # BC5's two-channel payload is also used by the game's legacy ATI2 normal maps.
        header[84:88] = b'ATI2'
    struct.pack_into('<I', header, 8, struct.unpack_from('<I', header, 8)[0] | 0x20000)
    struct.pack_into('<I', header, 20, len(levels[0]) - header_length)
    struct.pack_into('<I', header, 28, len(levels))
    struct.pack_into('<I', header, 108, struct.unpack_from('<I', header, 108)[0] | 0x400008)
    path.write_bytes(header + b''.join(level[header_length:] for level in levels))


def maps(rgb, wear_strength, fine, gloss, seed, blocks_layout=None):
    rng = Random(seed)
    # Keep large-scale variation in the stock world-space overlays. Low-contrast
    # wear at two smaller scales avoids obvious repetition in the paving UVs.
    wear = Image.blend(periodic_noise(rng, 19), periodic_noise(rng, 53), 0.4).tobytes()
    aggregate = periodic_noise(rng, 192)
    detail = aggregate.tobytes()
    grit = rng.randbytes(SIZE * SIZE)
    clamp = lambda value: max(0, min(255, round(value)))
    values = [
        (w - 128) * wear_strength / 128 + (a - 128) * fine / 128 + (g - 128) / 40
        for w, a, g in zip(wear, detail, grit)
    ]
    albedo = Image.frombytes('RGB', (SIZE, SIZE),
                            bytes(clamp(base + delta) for delta in values for base in rgb))
    flat = Image.new('L', (SIZE, SIZE), 255)
    gloss_map = Image.frombytes('L', (SIZE, SIZE),
                               bytes(clamp(gloss + (a - 128) / 12) for a in detail))
    ao = Image.frombytes('L', (SIZE, SIZE), bytes(clamp(242 + (a - 128) / 17) for a in detail))
    mga = Image.merge('RGB', (ImageOps.invert(flat), gloss_map, ao))
    if blocks_layout:
        rows, columns, staggered, joint_tone = blocks_layout
        blocks = Image.new('L', (SIZE, SIZE), joint_tone)
        draw = ImageDraw.Draw(blocks)
        for y in range(rows):
            top, bottom = round(y * SIZE / rows), round((y + 1) * SIZE / rows)
            shift = SIZE / (columns * 2) if staggered and y % 2 else 0
            for x in range(columns):
                left = round(x * SIZE / columns + shift)
                right = round((x + 1) * SIZE / columns + shift)
                tone = rng.randrange(117, 128)
                for wrap in (0, -SIZE):
                    draw.rectangle((left + wrap + 1, top + 1, right + wrap - 1, bottom - 1), fill=tone)
        albedo = ImageChops.add(albedo, Image.merge('RGB', (blocks, blocks, blocks)), offset=-122)
        ao = ImageChops.multiply(ao, blocks.point(lambda value: min(255, value * 2)))
        # A shallow bevel preserves the joints at street scale.
        aggregate = ImageChops.add(aggregate, blocks.filter(ImageFilter.GaussianBlur(0.65)), offset=-116)
        mga = Image.merge('RGB', (ImageOps.invert(flat), gloss_map, ao))
    dx = ImageChops.subtract(ImageChops.offset(aggregate, 1, 0), ImageChops.offset(aggregate, -1, 0), 7, 128)
    dy = ImageChops.subtract(ImageChops.offset(aggregate, 0, -1), ImageChops.offset(aggregate, 0, 1), 7, 128)
    return albedo, mga, Image.merge('RGB', (dx, dy, flat))


def write_painted_curbs(material_archive):
    # Four half-open paint bands span the three-meter repeat along the street.
    paint = Image.new('L', (SIZE, SIZE))
    for band, value in enumerate((43, 191, 43, 191)):
        paint.paste(value, (band * SIZE // 4, 0, (band + 1) * SIZE // 4, SIZE))
    wear = periodic_noise(Random(1990), 64).point(lambda value: 128 + (value - 128) // 16)
    albedo = ImageChops.add(paint, wear, offset=-128).convert('RGB')
    for name, (template, original, target, dimensions, compression) in CURB_MAPS.items():
        image = albedo.resize(dimensions, Image.Resampling.BOX)
        if compression == 'DXT5':
            # Match the stock inner border's gradual fade into the sidewalk paving.
            alpha = Image.new('L', (1, dimensions[1]))
            alpha.putdata([max(0, min(255, round((100 - row) * 255 / 32)))
                           for row in range(dimensions[1])])
            image.putalpha(alpha.resize(dimensions, Image.Resampling.NEAREST))
        filename = target + '.dds'
        write_dds(image, TEXTURE_DIR / filename, compression)
        material = material_archive.read(f'material/street/{template}.mtl').decode()
        material = material.replace(f'streets/{original}.dds', f'streets/indonesia_fever/{filename}')
        (MATERIAL_DIR / f'{name}.mtl').write_text(material, newline='\n')


def write_markings(material_archive):
    for name, (template, dimensions, rectangles) in MARKINGS.items():
        width, height = dimensions
        alpha = Image.new('L', dimensions)
        draw = ImageDraw.Draw(alpha)
        for left, top, right, bottom in rectangles:
            draw.rectangle((round(left * width), round(top * height),
                            round(right * width) - 1, round(bottom * height) - 1), fill=255)
        wear = periodic_noise(Random(name), 64).resize(dimensions, Image.Resampling.BOX)
        paint = Image.merge('RGB', tuple(wear.point(lambda value: base + (value - 128) // 12)
                                         for base in (204, 202, 194)))
        paint.putalpha(alpha.filter(ImageFilter.GaussianBlur(0.45)))
        filename = f'{name}_albedo.dds'
        write_dds(paint, TEXTURE_DIR / filename, 'DXT5')
        material = material_archive.read(f'material/street/{template}.mtl').decode()
        for slot, texture in (
            ('map_albedo_opacity', f'streets/indonesia_fever/{filename}'),
            ('map_metal_gloss_ao', 'default_metal_gloss_ao.dds'),
            ('map_normal', 'default_normal_map.dds'),
        ):
            material = re.sub(r'(' + slot + r' = \{\s*fileName = ")[^"]+', r'\g<1>' + texture, material)
        (MATERIAL_DIR / f'{name}.mtl').write_text(material, newline='\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
    args = parser.parse_args()
    TEXTURE_DIR.mkdir(parents=True, exist_ok=True)
    MATERIAL_DIR.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.game_res / 'models/material.zip') as source:
        for name, settings in (SURFACES | SIDEWALKS).items():
            template, prefix, stock_mga = PAVING_TEMPLATES[name]
            material = source.read(f'material/street/{template}.mtl').decode()
            stock_files = (
                ('old_medium_paving', 'old_medium_paving_metal_gloss_ao', 'old_medium_paving_nrml')
                if name == 'stone_road'
                else (f'{prefix}_albedo', f'{prefix}_{stock_mga}', f'{prefix}_normal')
            )
            blocks = {'stone_road': (12, 8, True, 93), 'sidewalk_pavers': (20, 10, True, 103),
                      'sidewalk_concrete': (4, 4, False, 103)}
            images = maps(*settings, blocks_layout=blocks.get(name))
            for (suffix, size), stock_file, image in zip(MAP_SIZES.items(), stock_files, images):
                filename = f'{name}_{suffix}.dds'
                compression = 'ATI2' if suffix == 'normal' else 'DXT1'
                write_dds(image.resize((size, size), Image.Resampling.BOX), TEXTURE_DIR / filename, compression)
                reference = f'streets/{stock_file}.dds'
                material = material.replace(reference, f'streets/indonesia_fever/{filename}', 1)
                if f'streets/indonesia_fever/{filename}' not in material:
                    raise ValueError(f'{template}: missing material map {reference}')
            (MATERIAL_DIR / f'{name}.mtl').write_text(material, newline='\n')
        write_painted_curbs(source)
        write_markings(source)
    paving_count = len(SURFACES) + len(SIDEWALKS)
    overlays = len(CURB_MAPS) + len(MARKINGS)
    print(f'Wrote {paving_count + overlays} street materials and {paving_count * len(MAP_SIZES) + overlays} DDS maps')


if __name__ == '__main__':
    main()
