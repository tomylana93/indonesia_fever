#!/usr/bin/env python3
"""Build uniform industry menu images (res/textures/ui/construction/industry/*.tga) from game-icons.net SVGs.

Each card is a white industry glyph on its menu category's colour, with the industry's input cargo
icons, an arrow and its output cargo icons along the bottom, read from the recipes. Glyphs live in
tools/icons/industry/ (CC BY 3.0, see CREDITS.md there); cargo icons come from make_cargo_icons.py.
Needs Pillow, resvg-py and a Lua 5.3/5.4 shared library:  python -m pip install pillow resvg-py
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'roads', 'truck_station')]  # shared tool modules, also under python -P
import make_cargo_icons as cargo_icons
from industry_data import DEFAULT_GAME_RES, load, root

glyphs = root / 'tools/icons/industry'
out = root / 'res/textures/ui/construction/industry'

INDUSTRY = {
	# Agriculture, food and textiles
	'farm': 'barn', 'crop_farm': 'farm-tractor', 'sheep_farm': 'sheep', 'fishery': 'fishing-boat',
	'slaugtherhouse': 'meat-cleaver', 'food_processing_plant': 'cooking-pot', 'palm_plantation': 'palm-tree',
	'cooking_oil_plant': 'pouring-pot', 'biodiesel_refinery': 'green-power', 'flax_farm': 'cotton-flower',
	'textile_mill': 'spinning-wheel', 'modern_textile_mill': 'sewing-machine', 'canning_factory': 'canned-fish',
	'early_goods_factory': 'hand-truck', 'goods_factory': 'warehouse',
	# Export plantations and kretek
	'coffee_plantation': 'coffee-cup', 'tea_plantation': 'teapot', 'sugarcane_plantation': 'sugar-cane',
	'tobacco_plantation': 'three-leaves', 'sugar_mill': 'stone-wheel', 'kretek_factory': 'cigarette',
	'commodity_export': 'cargo-ship',
	# Wood and building materials
	'forest': 'pine-tree', 'saw_mill': 'circular-sawblade', 'paper_mill': 'papers', 'quarry': 'stone-crafting',
	'clay_pit': 'dig-hole', 'brick_works': 'clay-brick', 'limestone_quarry': 'stone-stack', 'sand_pit': 'wheelbarrow',
	'cement_plant': 'round-silo', 'concrete_factory': 'crane', 'glass_factory': 'square-bottle',
	'construction_material': 'wood-frame', 'construction_material_ii': 'modern-city', 'tools_factory': 'anvil',
	'chemical_plant': 'toolbox',
	# Mining, metals and machines
	'coal_mine': 'mine-wagon', 'iron_ore_mine': 'mining', 'steel_mill': 'furnace', 'tin_mine': 'mining-helmet',
	'tin_smelter': 'melting-metal', 'nickel_mine': 'minerals', 'nickel_smelter': 'full-metal-bucket',
	'copper_ore_mine': 'gold-mine', 'copper_mill': 'wire-coil', 'bauxite_mine': 'bucket-wheel-excavator',
	'aluminium_smelter': 'power-lightning', 'machines_factory': 'factory-arm', 'modern_industry_park': 'factory',
	'tire_factory': 'car-wheel', 'car_factory': 'steering-wheel', 'cotton_emperium': 'cargo-crane',
	'export_building': 'anchor', 'customs': 'stamper',
	# Oil, chemicals and electronics
	'oil_well': 'oil-pump', 'oil_refinery': 'refinery', 'fuel_refinery': 'fuel-tank', 'industry_park': 'round-bottom-flask',
	'nylon_factory': 'sewing-needle', 'electronics_factory': 'soldering-iron', 'appliances_factory': 'fridge',
	'multimedia_factory': 'pocket-radio', 'computer_assembler': 'pc', 'devices_factory': 'vibrating-smartphone',
	'modern_commercial_center': 'shop', 'it_center': 'server-rack',
	# Mail and waste
	'printed_press': 'newspaper', 'postal_sorting_center': 'post-office', 'incinerating_plant': 'chimney',
	'recycling_center': 'recycle', 'landfill': 'bulldozer', 'bioremediation_center': 'plant-roots',
}
# Background colour per construction-menu category: (top, bottom).
CATEGORY = {
	'raw_resources': ('#6E9A45', '#3E5F27'),
	'processing': ('#4C7FB0', '#2A4A6E'),
	'distribution': ('#8A68B8', '#4F3878'),
	'government': ('#7E8790', '#474E55'),
}
W, H = 240, 150
S = 2  # supersampling factor


def rgb(colour):
	return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def background(category):
	return card(*CATEGORY[category])


def card(top, bottom):
	"""A W×H card (supersampled) with a top-to-bottom gradient and a soft light near the top."""
	top, bottom = rgb(top), rgb(bottom)
	grad = Image.new('RGB', (1, H * S))
	for y in range(H * S):
		f = y / (H * S - 1)
		grad.putpixel((0, y), tuple(round(a + (b - a) * f) for a, b in zip(top, bottom)))
	image = grad.resize((W * S, H * S)).convert('RGBA')
	# Soft light behind the glyph.
	glow = Image.new('L', image.size)
	ImageDraw.Draw(glow).ellipse((W * S * 0.22, -H * S * 0.25, W * S * 0.78, H * S * 0.85), fill=70)
	glow = glow.filter(ImageFilter.GaussianBlur(28 * S))
	image.alpha_composite(Image.merge('RGBA', (*[Image.new('L', image.size, 255)] * 3, glow)))
	return image


def glyph(name, box):
	mask = cargo_icons.glyph_mask(name, glyphs)
	mask = mask.crop(mask.getbbox())
	ratio = min(box[0] / mask.width, box[1] / mask.height)
	return mask.resize((round(mask.width * ratio), round(mask.height * ratio)), Image.LANCZOS)


def arrow(size):
	image = Image.new('RGBA', (size, size))
	d = ImageDraw.Draw(image)
	mid = size / 2
	d.rectangle((size * 0.08, mid - size * 0.09, size * 0.6, mid + size * 0.09), fill=(255, 255, 255, 230))
	d.polygon([(size * 0.5, size * 0.22), (size * 0.95, mid), (size * 0.5, size * 0.78)], fill=(255, 255, 255, 230))
	return image


def render(industry):
	card = background(industry['category'])
	inputs = list(dict.fromkeys(industry['stocks']))
	outputs = sorted(industry['output'], key=lambda c: (-industry['output'][c], c))
	band = 40 * S if inputs or outputs else 0
	# Industry glyph, centred above the cargo band, with a drop shadow.
	mask = glyph(INDUSTRY[industry['file']], (W * S * 0.6, (H * S - band) * 0.68))
	x, y = (W * S - mask.width) // 2, (H * S - band - mask.height) // 2 + S
	shadow = Image.new('L', card.size)
	shadow.paste(mask, (x + 2 * S, y + 3 * S))
	shadow = shadow.filter(ImageFilter.GaussianBlur(3 * S))
	card.alpha_composite(Image.merge('RGBA', (*[Image.new('L', card.size, 0)] * 3, ImageChops.multiply(shadow, Image.new('L', card.size, 120)))))
	white = Image.new('RGBA', mask.size, (250, 250, 247, 255))
	card.paste(white, (x, y), mask)
	if not band:
		return card
	strip = Image.new('RGBA', (W * S, band), (0, 0, 0, 80))
	card.alpha_composite(strip, (0, H * S - band))
	# Inputs → outputs; plantations and mines show outputs only, export sinks inputs only.
	gap, pad = 3 * S, 8 * S
	arrow_w = 18 * S if inputs and outputs else 0
	count = len(inputs) + len(outputs)
	size = min(30 * S, (W * S - 2 * pad - arrow_w - (count + 1) * gap) // max(1, count))
	items = [('cargo', c) for c in inputs] + ([('arrow', None)] if arrow_w else []) + [('cargo', c) for c in outputs]
	total = sum(arrow_w if kind == 'arrow' else size for kind, _ in items) + gap * (len(items) - 1)
	cx, cy = (W * S - total) // 2, H * S - band + (band - size) // 2
	for kind, cargo in items:
		if kind == 'arrow':
			card.alpha_composite(arrow(arrow_w), (cx, H * S - band + (band - arrow_w) // 2))
			cx += arrow_w + gap
			continue
		card.alpha_composite(cargo_icons.render(cargo, (size, size)), (cx, cy))
		cx += size + gap
	return card


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
	parser.add_argument('--preview', type=Path, help='also write a PNG contact sheet here')
	args = parser.parse_args()
	data = load(args.game_res)
	missing = sorted(d['file'] for d in data if d['file'] not in INDUSTRY)
	if missing:
		raise SystemExit('No glyph mapping for: ' + ', '.join(missing))
	unknown = sorted({d['category'] for d in data} - set(CATEGORY))
	if unknown:
		raise SystemExit('No colour for category: ' + ', '.join(unknown))
	sheet = []
	for industry in sorted(data, key=lambda d: d['file']):
		card = render(industry)
		big = card.resize((W, H), Image.LANCZOS)
		cargo_icons.save(big, out / f"{industry['file']}@2x.tga")
		cargo_icons.save(card.resize((W // 2, H // 2), Image.LANCZOS), out / f"{industry['file']}.tga")
		sheet.append(big)
	print(f'Wrote {len(sheet)} industry images to {out.relative_to(root)}')
	if args.preview:
		columns = 8
		rows = (len(sheet) + columns - 1) // columns
		contact = Image.new('RGBA', (columns * (W + 6), rows * (H + 6)), (40, 40, 40, 255))
		for i, card in enumerate(sheet):
			contact.alpha_composite(card, ((i % columns) * (W + 6) + 3, (i // columns) * (H + 6) + 3))
		contact.save(args.preview)


if __name__ == '__main__':
	main()
