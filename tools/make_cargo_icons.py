#!/usr/bin/env python3
"""Build uniform cargo HUD icons (res/textures/ui/hud/cargo_*.tga) from game-icons.net SVGs.

Glyphs live in tools/icons/cargo/ (CC BY 3.0, see CREDITS.md there). Each icon is the
glyph filled with its cargo colour, lightly shaded, with a dark outline so it reads on
light and dark UI panels. Needs Pillow and resvg-py:  python -m pip install pillow resvg-py
"""
import argparse
import io
import re
from pathlib import Path

import resvg_py
from PIL import Image, ImageChops, ImageFilter

root = Path(__file__).resolve().parents[1]
glyphs = root / 'tools/icons/cargo'
hud = root / 'res/textures/ui/hud'

# Group colours keep related cargo recognisable; ores and metals use their material colour.
AGRI, FOOD, BUILD, GOODS, ENERGY, WASTE, PEOPLE = '#8DBF4A', '#F0A545', '#D08B5B', '#A585D8', '#6F86B0', '#9C9A55', '#6FB3E0'
CARGO = {
	# Agriculture and forestry
	'GRAIN': ('wheat', AGRI), 'FODDER': ('round-straw-bale', AGRI), 'SUGARCANE': ('sugar-cane', AGRI),
	'TEA': ('teapot-leaves', AGRI), 'TOBACCO': ('curled-leaf', AGRI), 'FIBER': ('cotton-flower', AGRI),
	'WOOL': ('wool', AGRI), 'LOGS': ('log', AGRI), 'COFFEE': ('coffee-beans', AGRI), 'CPO': ('palm-tree', AGRI),
	# Food and animal products
	'FOOD': ('bread', FOOD), 'MEAT': ('steak', FOOD), 'FISH': ('tropical-fish', FOOD), 'MILK': ('milk-carton', FOOD),
	'LIVESTOCK': ('cow', FOOD), 'SUGAR': ('cubes', FOOD), 'CANS': ('opened-food-can', FOOD), 'LEATHER': ('animal-hide', FOOD),
	# Minerals, ores and metals
	'COAL': ('coal-pile', '#6B6B6B'), 'IRON_ORE': ('ore', '#B0674A'), 'COPPER_ORE': ('ore', '#4FA89A'),
	'NICKEL_ORE': ('ore', '#93A57A'), 'TIN_ORE': ('ore', '#B9B9B0'), 'BAUXITE': ('ore', '#D0703F'),
	'STONE': ('stone-block', '#A3A3A3'), 'LIMESTONE': ('stone-pile', '#D8D2BE'), 'SAND': ('powder', '#E2C37A'),
	'CLAY': ('amphora', '#C27A4E'), 'STEEL': ('i-beam', '#8FA6BE'), 'COPPER': ('metal-bar', '#D07D45'),
	'NICKEL': ('metal-bar', '#A9B9A6'), 'TIN': ('metal-bar', '#CFCFC6'), 'ALUMINIUM': ('metal-plate', '#C9D3DD'),
	# Construction and industry
	'CEMENT': ('concrete-bag', BUILD), 'CONCRETE': ('stone-wall', BUILD), 'CONSTRUCTION_MATERIALS': ('brick-wall', BUILD),
	'BRICKS': ('brick-pile', BUILD), 'GLASS': ('window', BUILD), 'PLANKS': ('planks', BUILD),
	'TOOLS': ('claw-hammer', BUILD), 'MACHINES': ('gears', BUILD), 'TIRES': ('tyre', BUILD),
	# Energy and chemicals
	'CRUDE': ('oil-drum', ENERGY), 'OIL': ('oil-can', ENERGY), 'FUEL': ('jerrycan', ENERGY),
	'PLASTIC': ('chemical-drop', ENERGY), 'RUBBER': ('droplets', ENERGY), 'SYNTHETIC_FIBER': ('sewing-string', ENERGY),
	# Manufactured and consumer goods
	'GOODS': ('cardboard-box', GOODS), 'COMMERCIAL_GOODS': ('shopping-bag', GOODS), 'INDUSTRIAL_GOODS': ('wooden-crate', GOODS),
	'MECHANIZED_GOODS': ('cog', GOODS), 'TRANSIT_GOODS': ('cargo-crate', GOODS), 'TEXTILES': ('rolled-cloth', GOODS),
	'PAPER': ('folded-paper', GOODS), 'APPLIANCES': ('washing-machine', GOODS), 'ELECTRONICS': ('circuitry', GOODS),
	'COMPUTERS': ('laptop', GOODS), 'DEVICES': ('smartphone', GOODS), 'IT_GOODS': ('processor', GOODS),
	'MULTIMEDIA': ('tv', GOODS), 'CARS': ('city-car', GOODS),
	# Waste, mail and people
	'WASTE': ('trash-can', WASTE), 'WASTE_RESTS': ('barrel-leak', WASTE),
	'MAIL': ('envelope', PEOPLE), 'UNSORTED_MAIL': ('mailbox', PEOPLE), 'PASSENGERS': ('person', PEOPLE),
}
# The base game also ships legacy 1x/_small variants for these; override them so no old style remains.
LEGACY = {'COAL', 'CONSTRUCTION_MATERIALS', 'CRUDE', 'FOOD', 'FUEL', 'GOODS', 'GRAIN', 'IRON_ORE', 'LIVESTOCK',
	'LOGS', 'MACHINES', 'OIL', 'PLANKS', 'PLASTIC', 'STEEL', 'STONE', 'TOOLS'}
WORK = 512


def glyph_mask(name, folder=glyphs):
	svg = (folder / f'{name}.svg').read_text(encoding='utf-8')
	# game-icons SVGs draw a black backdrop square, then the white glyph.
	svg = svg.replace('<path d="M0 0h512v512H0z"/>', '')
	svg = re.sub(r'fill="#[0-9a-fA-F]{3,6}"', 'fill="#fff"', svg)
	png = bytes(resvg_py.svg_to_bytes(svg_string=svg, width=WORK, height=WORK))
	return Image.open(io.BytesIO(png)).convert('RGBA').getchannel('A')


def shade(colour, size):
	r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
	top, bottom = 1.18, 0.82
	gradient = Image.new('RGB', (1, size[1]))
	for y in range(size[1]):
		f = top + (bottom - top) * y / max(1, size[1] - 1)
		gradient.putpixel((0, y), tuple(min(255, int(c * f)) for c in (r, g, b)))
	return gradient.resize(size)


def render(cargo, size):
	name, colour = CARGO[cargo]
	mask = glyph_mask(name)
	box = mask.getbbox()
	mask = mask.crop(box)
	width, height = size
	scale = WORK // max(width, height)
	outline = max(1, round(min(width, height) / 25))  # 2px at 50px
	inner = (width * scale - 2 * outline * scale, height * scale - 2 * outline * scale)
	ratio = min(inner[0] / mask.width, inner[1] / mask.height)
	mask = mask.resize((max(1, round(mask.width * ratio)), max(1, round(mask.height * ratio))), Image.LANCZOS)
	canvas = Image.new('L', (width * scale, height * scale))
	canvas.paste(mask, ((canvas.width - mask.width) // 2, (canvas.height - mask.height) // 2))
	edge = canvas.filter(ImageFilter.MaxFilter(2 * outline * scale + 1))
	fill = Image.new('RGBA', canvas.size)
	fill.paste(shade(colour, canvas.size), mask=canvas)
	result = Image.new('RGBA', canvas.size, (24, 24, 24, 0))
	result.putalpha(ImageChops.multiply(edge, Image.new('L', canvas.size, 235)))
	result.alpha_composite(fill)
	return result.resize(size, Image.LANCZOS)


def save(image, path):
	image.save(path, compression='tga_rle')  # 32-bit RLE, bottom-left origin like the existing files


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--preview', type=Path, help='also write a PNG contact sheet here')
	args = parser.parse_args()
	ids = sorted(re.search(r'id\s*=\s*"([A-Z_]+)"', p.read_text()).group(1) for p in (root / 'res/config/cargo_types').glob('*.lua'))
	missing = [cargo for cargo in ids if cargo not in CARGO]
	if missing:
		raise SystemExit('No icon mapping for: ' + ', '.join(missing))
	sheet = []
	for cargo in ids:
		key = cargo.lower()
		big = (25, 50) if cargo == 'PASSENGERS' else (50, 50)
		icon = render(cargo, big)
		save(icon, hud / f'cargo_{key}@2x.tga')
		sheet.append((cargo, icon))
		if cargo in LEGACY:
			save(render(cargo, (24, 19)), hud / f'cargo_{key}.tga')
			save(render(cargo, (10, 8)), hud / f'cargo_{key}_small.tga')
		elif cargo == 'PASSENGERS':
			save(render(cargo, (16, 32)), hud / f'cargo_{key}.tga')
	print(f'Wrote {len(ids)} cargo icons to {hud.relative_to(root)}')
	if args.preview:
		columns = 12
		rows = (len(sheet) + columns - 1) // columns
		contact = Image.new('RGBA', (columns * 60, rows * 60 * 2), (0, 0, 0, 0))
		for band, background in enumerate(((52, 52, 52, 255), (222, 222, 222, 255))):
			contact.paste(background, (0, band * rows * 60, contact.width, (band + 1) * rows * 60))
			for i, (_, icon) in enumerate(sheet):
				contact.alpha_composite(icon, ((i % columns) * 60 + 5, band * rows * 60 + (i // columns) * 60 + 5))
		contact.save(args.preview)


if __name__ == '__main__':
	main()
