#!/usr/bin/env python3
"""Build uniform street menu images (res/textures/ui/streets/**/*.tga) in the industry-card style.

Each card shows the street in perspective as a white glyph on its menu category's colour: its real
width (carriageway plus sidewalks or shoulders), surface, lane markings and direction. The bottom band
holds a category glyph and a speed-limit sign. Everything is read
from res/config/street; band glyphs live in tools/icons/street/ (CC BY 3.0, see CREDITS.md there).
Needs Pillow, resvg-py and a Lua 5.3/5.4 shared library:  python -m pip install pillow resvg-py
"""
import argparse
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))  # also under python -P
import make_cargo_icons as cargo_icons
from road_data import load_roads, root
from make_industry_icons import H, S, W, card

glyphs = root / 'tools/icons/street'
out = root / 'res/textures/ui/streets'

# Card colours (top, bottom) and band glyph per street kind.
KIND = {
	'urban': ('#C2834E', '#7A4A26', 'house'),
	'one-way': ('#3E9A93', '#205C58', 'plain-arrow'),
	'country': ('#6E9A45', '#3E5F27', 'pine-tree'),
	'highway': ('#D29A35', '#8A5A12', 'double-street-lights'),
	'depot': ('#8A68B8', '#4F3878', 'mechanic-garage'),
}
FONTS = ['C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/segoeuib.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
	'/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf']
WHITE = (250, 250, 247)
BAND = 40 * S
PX = 24  # flat-texture pixels per metre
LENGTH = 900  # flat-texture length in pixels

def load():
	streets = load_roads()
	for street in streets:
		path = Path(street['file'])
		street['kind'] = 'depot' if street['scope'] == 'street_depot' else street['category']
		street['out'] = out / path.parent.name / path.stem
	return streets


def font(size):
	for path in FONTS:
		if Path(path).is_file():
			return ImageFont.truetype(path, size)
	return ImageFont.load_default(size)


def dashes(d, x, width, dash, gap, offset=0):
	for y in range(-offset, LENGTH, dash + gap):
		d.rectangle((x - width / 2, y, x + width / 2, y + dash), fill=0)


def flat_road(street):
	"""The street seen from above as an alpha mask: white surface, cut-out markings."""
	side, carriage = street['sidewalk'], street['street']
	total = carriage + 2 * side
	w = round(total * PX)
	mask = Image.new('L', (w, LENGTH), 0)
	d = ImageDraw.Draw(mask)
	left, right = side * PX, (side + carriage) * PX
	urban = 'country' not in street['type'].split()
	# Country roads and highways get a fainter shoulder.
	for x0 in (0, right):
		d.rectangle((x0, 0, x0 + side * PX, LENGTH), fill=170 if urban else 90)
		if urban:
			spacing = PX if 'sidewalk_pavers' in street['sidewalk_paving'] else 2 * PX
			for y in range(0, LENGTH, spacing):
				d.rectangle((x0, y, x0 + side * PX, y + 2), fill=110)
	d.rectangle((left, 0, right, LENGTH), fill=255)
	if urban:
		for x in (left, right):  # kerbs
			d.rectangle((x - 3, 0, x + 3, LENGTH), fill=0)
	line = 0.18 * PX
	lanes, surface = street['lanes'], street['surface']
	lane_w = carriage * PX / lanes
	if surface in ('stone', 'dirt'):
		rng = random.Random(street['file'])
		if surface == 'stone':  # cobbles: staggered setts
			sett = 0.9 * PX
			for row, y in enumerate(range(0, LENGTH, round(sett))):
				d.line((left, y, right, y), fill=150, width=3)
				for x in range(round(left + (row % 2) * sett / 2), round(right), round(sett)):
					d.line((x, y, x, y + sett), fill=150, width=3)
		else:  # dirt: ruts and gravel
			for x in (left + lane_w * 0.5, right - lane_w * 0.5) if lanes > 1 else (left + lane_w * 0.3, right - lane_w * 0.3):
				d.rectangle((x - 0.35 * PX, 0, x + 0.35 * PX, LENGTH), fill=185)
			for _ in range(int(carriage * 40)):
				x, y, r = rng.uniform(left, right), rng.uniform(0, LENGTH), rng.uniform(2, 5)
				d.ellipse((x - r, y - r, x + r, y + r), fill=150)
	else:
		if surface in ('early_asphalt', 'conventional_asphalt'):
			rng = random.Random(street['file'])
			for _ in range(round(carriage * (36 if surface == 'early_asphalt' else 16))):
				x = rng.uniform(left + 3, right - 3)
				y = rng.randrange(LENGTH)
				d.point((round(x), y), fill=165)
		if street['edge_marking']:
			for x in (left + 0.4 * PX, right - 0.4 * PX):  # edge lines
				d.rectangle((x - line / 2, 0, x + line / 2, LENGTH), fill=0)
		for i in range(1, lanes):
			x = left + i * lane_w
			if not street['one_way'] and i == lanes // 2:
				if not street['median']:
					continue
				if 'large_median' in street['median']:  # double centre line
					for dx in (-line, line):
						d.rectangle((x + dx - line / 2, 0, x + dx + line / 2, LENGTH), fill=0)
				else:
					dashes(d, x, line, 3 * PX, 3 * PX)
			elif street['stripe']:
				dashes(d, x, line * 0.8, 2 * PX, 4 * PX, PX)
	if street['one_way']:  # arrows pointing away from the viewer
		aw = min(lane_w * 0.32, 1.3 * PX)
		for i in range(lanes):
			x = left + (i + 0.5) * lane_w
			for y in (LENGTH * 0.62, LENGTH * 0.22):
				d.polygon([(x, y), (x - aw, y + aw * 1.2), (x - aw * 0.35, y + aw * 1.2), (x - aw * 0.35, y + aw * 3),
					(x + aw * 0.35, y + aw * 3), (x + aw * 0.35, y + aw * 1.2), (x + aw, y + aw * 1.2)], fill=0)
	return mask


def solve(a, b):
	"""Solve aÂ·x = b (8Ã—8) by Gaussian elimination with partial pivoting."""
	n = len(b)
	m = [row[:] + [v] for row, v in zip(a, b)]
	for c in range(n):
		p = max(range(c, n), key=lambda r: abs(m[r][c]))
		m[c], m[p] = m[p], m[c]
		for r in range(n):
			if r != c:
				f = m[r][c] / m[c][c]
				m[r] = [x - f * y for x, y in zip(m[r], m[c])]
	return [m[i][n] / m[i][i] for i in range(n)]


def perspective(mask, quad, size):
	"""Map the flat mask onto quad (top-left, top-right, bottom-right, bottom-left) in an image of size."""
	w, h = mask.size
	src = [(0, 0), (w, 0), (w, h), (0, h)]
	a, b = [], []
	for (x, y), (u, v) in zip(quad, src):  # output (x, y) â†’ input (u, v)
		a.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
		a.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
	return mask.transform(size, Image.PERSPECTIVE, solve(a, b), Image.BICUBIC)


def road_glyph(street, size):
	total = street['street'] + 2 * street['sidewalk']
	t = max(0.0, min(1.0, (total - 9) / (32 - 9)))
	bottom = size[0] * (0.42 + 0.52 * t)
	top = bottom * 0.26
	cx, y0, y1 = size[0] / 2, 12 * S, size[1]
	quad = [(cx - top / 2, y0), (cx + top / 2, y0), (cx + bottom / 2, y1), (cx - bottom / 2, y1)]
	mask = perspective(flat_road(street), quad, size)
	# Fade into the distance.
	fade = Image.linear_gradient('L').resize(size)
	fade = fade.point(lambda v: min(255, 90 + v * 2))
	return ImageChops.multiply(mask, fade)


def speed_sign(speed, size):
	image = Image.new('RGBA', (size, size))
	d = ImageDraw.Draw(image)
	d.ellipse((0, 0, size - 1, size - 1), fill=(204, 40, 40, 255))
	ring = size * 0.12
	d.ellipse((ring, ring, size - 1 - ring, size - 1 - ring), fill=(*WHITE, 255))
	text = str(round(speed))
	f = font(round(size * (0.42 if len(text) < 3 else 0.34)))
	d.text((size / 2, size / 2), text, fill=(30, 30, 30, 255), font=f, anchor='mm')
	return image



def render(street):
	top, bottom, glyph_name = KIND[street['kind']]
	image = card(top, bottom)
	area = (W * S, H * S - BAND)
	mask = road_glyph(street, area)
	shadow = Image.new('L', image.size)
	shadow.paste(mask, (2 * S, 3 * S))
	shadow = shadow.filter(ImageFilter.GaussianBlur(3 * S))
	image.alpha_composite(Image.merge('RGBA', (*[Image.new('L', image.size, 0)] * 3, ImageChops.multiply(shadow, Image.new('L', image.size, 110)))))
	image.paste(Image.new('RGBA', area, (*WHITE, 255)), (0, 0), mask)
	# Band: category glyph and speed limit.
	image.alpha_composite(Image.new('RGBA', (W * S, BAND), (0, 0, 0, 80)), (0, H * S - BAND))
	pad, mid = 8 * S, H * S - BAND / 2
	icon = cargo_icons.glyph_mask(glyph_name, glyphs)
	icon = icon.crop(icon.getbbox())
	if glyph_name == 'plain-arrow':  # point up the road, like the lane arrows
		icon = icon.rotate(180)
	ratio = 24 * S / max(icon.size)
	icon = icon.resize((round(icon.width * ratio), round(icon.height * ratio)), Image.LANCZOS)
	image.paste(Image.new('RGBA', icon.size, (*WHITE, 255)), (pad, round(mid - icon.height / 2)), icon)
	sign = speed_sign(street['speed'], 32 * S)
	image.alpha_composite(sign, (W * S - pad - sign.width, round(mid - sign.height / 2)))
	return image


# Stock street-station access modules, drawn like the street cards: the stock cross-section seen
# kerbless (as the Indonesia Fever access roads are) and a blue mandatory-direction sign.
MODULES = {
	'entrance': ('one-way', True, (1,)),
	'exit': ('one-way', True, (-1,)),
	'entrance_exit': ('country', False, (1, -1)),
}
modules_out = root / 'res/textures/ui/construction/station/street'


def direction_sign(directions, size):
	image = Image.new('RGBA', (size, size))
	d = ImageDraw.Draw(image)
	d.ellipse((0, 0, size - 1, size - 1), fill=(*WHITE, 255))
	ring = size * 0.07
	d.ellipse((ring, ring, size - 1 - ring, size - 1 - ring), fill=(28, 84, 168, 255))
	aw = size * 0.13
	for i, sign in enumerate(directions):
		x = size / 2 + (i - (len(directions) - 1) / 2) * size * 0.24
		tip, tail = size / 2 - sign * size * 0.3, size / 2 + sign * size * 0.3
		head = tip + sign * aw * 1.3
		d.rectangle((x - aw * 0.38, min(head, tail), x + aw * 0.38, max(head, tail)), fill=(*WHITE, 255))
		d.polygon([(x, tip), (x - aw, head), (x + aw, head)], fill=(*WHITE, 255))
	return image


def module_card(name):
	kind, one_way, directions = MODULES[name]
	street = {
		'file': 'module/' + name, 'type': 'country station', 'street': 3.0 if one_way else 10.0,
		'sidewalk': 3.0 if one_way else 4.0, 'lanes': 1 if one_way else 2, 'one_way': one_way,
		'surface': 'modern_asphalt', 'sidewalk_paving': '', 'edge_marking': False, 'median': '',
		'stripe': '', 'speed': 0,
	}
	top, bottom, glyph_name = KIND[kind]
	image = card(top, bottom)
	area = (W * S, H * S - BAND)
	flat = flat_road(street)
	if directions == (-1,):  # exit: lane arrows point back towards the viewer
		flat = flat.rotate(180)
	mask = road_glyph_from(flat, street['street'] + 2 * street['sidewalk'], area)
	shadow = Image.new('L', image.size)
	shadow.paste(mask, (2 * S, 3 * S))
	shadow = shadow.filter(ImageFilter.GaussianBlur(3 * S))
	image.alpha_composite(Image.merge('RGBA', (*[Image.new('L', image.size, 0)] * 3, ImageChops.multiply(shadow, Image.new('L', image.size, 110)))))
	image.paste(Image.new('RGBA', area, (*WHITE, 255)), (0, 0), mask)
	image.alpha_composite(Image.new('RGBA', (W * S, BAND), (0, 0, 0, 80)), (0, H * S - BAND))
	pad, mid = 8 * S, H * S - BAND / 2
	icon = cargo_icons.glyph_mask(glyph_name, glyphs)
	icon = icon.crop(icon.getbbox())
	if glyph_name == 'plain-arrow' and directions != (-1,):
		icon = icon.rotate(180)
	ratio = 24 * S / max(icon.size)
	icon = icon.resize((round(icon.width * ratio), round(icon.height * ratio)), Image.LANCZOS)
	image.paste(Image.new('RGBA', icon.size, (*WHITE, 255)), (pad, round(mid - icon.height / 2)), icon)
	sign = direction_sign(directions, 32 * S)
	image.alpha_composite(sign, (W * S - pad - sign.width, round(mid - sign.height / 2)))
	return image


def road_glyph_from(flat, total, size):
	"""road_glyph for an already drawn flat mask."""
	t = max(0.0, min(1.0, (total - 9) / (32 - 9)))
	bottom = size[0] * (0.42 + 0.52 * t)
	top = bottom * 0.26
	cx, y0, y1 = size[0] / 2, 12 * S, size[1]
	quad = [(cx - top / 2, y0), (cx + top / 2, y0), (cx + bottom / 2, y1), (cx - bottom / 2, y1)]
	fade = Image.linear_gradient('L').resize(size).point(lambda v: min(255, 90 + v * 2))
	return ImageChops.multiply(perspective(flat, quad, size), fade)


def write_module_icons():
	modules_out.mkdir(parents=True, exist_ok=True)
	for name in MODULES:
		image = module_card(name)
		big = image.resize((W, H), Image.LANCZOS)
		stem = modules_out / f'indonesia_fever_{name}'
		cargo_icons.save(big, stem.with_name(stem.name + '@2x.tga'))
		cargo_icons.save(image.resize((W // 2, H // 2), Image.LANCZOS), stem.with_name(stem.name + '.tga'))
	return len(MODULES)


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument('--preview', type=Path, help='also write a PNG contact sheet here')
	args = parser.parse_args()
	streets = load()
	unknown = sorted({s['kind'] for s in streets} - set(KIND))
	if unknown:
		raise SystemExit('No colour for street kind: ' + ', '.join(unknown))
	sheet = []
	for street in streets:
		image = render(street)
		big = image.resize((W, H), Image.LANCZOS)
		cargo_icons.save(big, street['out'].with_name(street['out'].name + '@2x.tga'))
		cargo_icons.save(image.resize((W // 2, H // 2), Image.LANCZOS), street['out'].with_name(street['out'].name + '.tga'))
		sheet.append(big)
	print(f'Wrote {len(sheet)} street images to {out.relative_to(root)}')
	print(f'Wrote {write_module_icons()} station access module images to {modules_out.relative_to(root)}')
	if args.preview:
		columns = 6
		rows = (len(sheet) + columns - 1) // columns
		contact = Image.new('RGBA', (columns * (W + 6), rows * (H + 6)), (40, 40, 40, 255))
		for i, image in enumerate(sheet):
			contact.alpha_composite(image, ((i % columns) * (W + 6) + 3, (i // columns) * (H + 6) + 3))
		contact.save(args.preview)


if __name__ == '__main__':
	main()
