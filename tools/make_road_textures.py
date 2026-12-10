"""Build seamless road surface maps and their TF2 materials using Pillow."""
import argparse
from io import BytesIO
from pathlib import Path
from random import Random
import struct
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

from industry_data import DEFAULT_GAME_RES, root

SIZE = 512
# Base RGB, coarse variation, fine aggregate, gloss and seed.
SURFACES = {
    'early_asphalt': ((89, 83, 75), 23, 30, 28, 1925),
    'conventional_asphalt': ((82, 81, 77), 15, 24, 34, 1945),
    'early_expressway': ((78, 77, 73), 11, 20, 40, 1978),
    'modern_asphalt': ((70, 71, 70), 8, 16, 47, 1990),
}
SIDEWALKS = {
    'sidewalk_concrete': ((141, 138, 130), 6, 12, 26, 1946),
    'sidewalk_pavers': ((129, 127, 122), 7, 14, 21, 2004),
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


def write_dds(image, path):
    levels = []
    while True:
        buf = BytesIO()
        image.save(buf, format='DDS', pixel_format='DXT1')
        levels.append(buf.getvalue())
        if image.width == 1:
            break
        edge = image.width // 2
        image = image.resize((edge, edge), Image.Resampling.BOX)
    header = bytearray(levels[0][:128])
    struct.pack_into('<I', header, 8, struct.unpack_from('<I', header, 8)[0] | 0x20000)
    struct.pack_into('<I', header, 28, len(levels))
    struct.pack_into('<I', header, 108, struct.unpack_from('<I', header, 108)[0] | 0x400008)
    path.write_bytes(header + b''.join(level[128:] for level in levels))


def maps(rgb, coarse, fine, gloss, seed, sidewalk=None):
    rng = Random(seed)
    wear = periodic_noise(rng, 8).tobytes()
    aggregate = periodic_noise(rng, 128)
    detail = aggregate.tobytes()
    grit = rng.randbytes(SIZE * SIZE)
    clamp = lambda value: max(0, min(255, round(value)))
    values = [
        (w - 128) * coarse / 128 + (a - 128) * fine / 128 + (g - 128) / 24
        for w, a, g in zip(wear, detail, grit)
    ]
    albedo = Image.frombytes('RGB', (SIZE, SIZE),
                            bytes(clamp(base + delta) for delta in values for base in rgb))
    flat = Image.new('L', (SIZE, SIZE), 255)
    gloss_map = Image.frombytes('L', (SIZE, SIZE),
                               bytes(clamp(gloss + (a - 128) / 12) for a in detail))
    ao = Image.frombytes('L', (SIZE, SIZE), bytes(clamp(242 + (a - 128) / 17) for a in detail))
    mga = Image.merge('RGB', (ImageOps.invert(flat), gloss_map, ao))
    if sidewalk:
        modern = sidewalk == 'sidewalk_pavers'
        rows, columns = (20, 10) if modern else (4, 4)
        blocks = Image.new('L', (SIZE, SIZE), 85)
        draw = ImageDraw.Draw(blocks)
        for y in range(rows):
            top, bottom = round(y * SIZE / rows), round((y + 1) * SIZE / rows)
            shift = SIZE / (columns * 2) if modern and y % 2 else 0
            for x in range(columns):
                left = round(x * SIZE / columns + shift)
                right = round((x + 1) * SIZE / columns + shift)
                tone = rng.randrange(112, 132)
                for wrap in (0, -SIZE):
                    draw.rectangle((left + wrap + 1, top + 1, right + wrap - 1, bottom - 1), fill=tone)
        albedo = ImageChops.add(albedo, Image.merge('RGB', (blocks, blocks, blocks)), offset=-122)
        ao = ImageChops.multiply(ao, blocks.point(lambda value: min(255, value * 2)))
        # A shallow bevel is enough for a small precast block at street scale.
        aggregate = ImageChops.add(aggregate, blocks.filter(ImageFilter.GaussianBlur(0.65)), offset=-116)
        mga = Image.merge('RGB', (ImageOps.invert(flat), gloss_map, ao))
    dx = ImageChops.subtract(ImageChops.offset(aggregate, 1, 0), ImageChops.offset(aggregate, -1, 0), 7, 128)
    dy = ImageChops.subtract(ImageChops.offset(aggregate, 0, -1), ImageChops.offset(aggregate, 0, 1), 7, 128)
    return albedo, mga, Image.merge('RGB', (dx, dy, flat))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
    args = parser.parse_args()
    with ZipFile(args.game_res / 'models/material.zip') as source:
        asphalt_template = source.read('material/street/new_small_paving.mtl').decode()
        sidewalk_template = source.read('material/street/new_medium_sidewalk.mtl').decode()
    TEXTURE_DIR.mkdir(parents=True, exist_ok=True)
    MATERIAL_DIR.mkdir(parents=True, exist_ok=True)
    filenames = ('albedo', 'metal_gloss_ao', 'normal')
    for name, settings in (SURFACES | SIDEWALKS).items():
        is_sidewalk = name in SIDEWALKS
        material = sidewalk_template if is_sidewalk else asphalt_template
        prefix = 'new_medium_sidewalk_0_paving' if is_sidewalk else 'new_small_paving'
        stock = filenames if is_sidewalk else ('albedo', 'metall_gloss_ao', 'normal')
        for suffix, original, image in zip(filenames, stock, maps(*settings, sidewalk=name if is_sidewalk else None)):
            filename = f'{name}_{suffix}.dds'
            write_dds(image, TEXTURE_DIR / filename)
            material = material.replace(f'streets/{prefix}_{original}.dds',
                                        f'streets/indonesia_fever/{filename}')
        (MATERIAL_DIR / f'{name}.mtl').write_text(material, newline='\n')
    count = len(SURFACES) + len(SIDEWALKS)
    print(f'Wrote {count} street materials and {count * 3} DDS maps')


if __name__ == '__main__':
    main()
