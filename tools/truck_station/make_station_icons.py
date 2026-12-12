#!/usr/bin/env python3
"""Build street-station and roadside stop menu images in the style of the street and industry cards.

Each card is a white glyph on the station kind's colour (cargo or passenger), with a bottom band holding
the kind's glyph and, for era-specific items, an era badge. Raised platforms stand on a drawn slab.
The entrance/exit modules are drawn like the street cards: the access road in perspective with a
direction sign.
The hook in res/scripts/indonesia_fever_truck_station.lua points the stock modules and templates here.
Glyphs come from tools/icons/ (game-icons.net, CC BY 3.0, see CREDITS.md in each folder).
Needs Pillow, resvg-py:  python -m pip install pillow resvg-py
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'roads', 'truck_station')]  # shared tool modules, also under python -P
import make_cargo_icons as cargo_icons
from make_industry_icons import H, S, W, card
from make_street_icons import BAND, KIND as STREET_KIND, WHITE, flat_road, font, glyphs as street_glyphs, road_glyph_from
from road_data import root

ICONS = root / 'tools/icons'
OUT = root / 'res/textures/ui/construction/station/street'
ROADSIDE_ICON = root / 'res/textures/ui/models/station/bus/small_old'

KIND = {
	'cargo': ('#B5653A', '#6B3517', ('cargo', 'cargo-crate')),
	'passenger': ('#4A7DB5', '#26476F', ('cargo', 'person')),
}

# name: (kind, main glyph (folder, name), slab under the glyph, era letter, size label)
STATION = {
	'platform_cargo': ('cargo', ('cargo', 'cargo-crate'), 'raised', None, None),
	'ground_bay': ('cargo', ('cargo', 'wooden-crate'), 'ground', None, None),
	'platform_passenger': ('passenger', ('cargo', 'person'), 'raised', None, None),
	'era_a_cargo_building_10_10': ('cargo', ('industry', 'warehouse'), None, 'A', '10×10'),
	'era_a_cargo_building_20_20': ('cargo', ('industry', 'warehouse'), None, 'A', '20×20'),
	'era_a_passenger_building_10_10': ('passenger', ('street', 'house'), None, 'A', '10×10'),
	'era_a_passenger_building_20_20': ('passenger', ('street', 'house'), None, 'A', '20×20'),
	'era_b_passenger_building_10_10': ('passenger', ('industry', 'shop'), None, 'B', '10×10'),
	'era_b_passenger_building_20_20': ('passenger', ('industry', 'shop'), None, 'B', '20×20'),
	'era_c_passenger_building_10_10': ('passenger', ('industry', 'modern-city'), None, 'C', '10×10'),
	'era_c_passenger_building_20_20': ('passenger', ('industry', 'modern-city'), None, 'C', '20×20'),
	'cargo_era_a': ('cargo', ('industry', 'hand-truck'), None, 'A', None),
	'cargo_era_b': ('cargo', ('industry', 'hand-truck'), None, 'B', None),
	'cargo_era_c': ('cargo', ('industry', 'hand-truck'), None, 'C', None),
	'passenger_era_a': ('passenger', ('cargo', 'person'), 'raised', 'A', None),
	'passenger_era_b': ('passenger', ('cargo', 'person'), None, 'B', None),
	'passenger_era_c': ('passenger', ('cargo', 'person'), None, 'C', None),
	'bus_stop_era_a': ('passenger', ('street', 'bus-stop-sign'), None, 'A', None),
}


def mask(source, box):
	folder, name = source
	m = cargo_icons.glyph_mask(name, ICONS / folder)
	m = m.crop(m.getbbox())
	ratio = min(box[0] / m.width, box[1] / m.height)
	return m.resize((round(m.width * ratio), round(m.height * ratio)), Image.LANCZOS)


def slab(kind, size):
	"""A platform seen slightly from above: raised (top face and front edge) or flush with the ground."""
	w, h = size
	image = Image.new('L', size)
	d = ImageDraw.Draw(image)
	inset = w * 0.12
	if kind == 'raised':
		d.polygon([(inset, 0), (w - inset, 0), (w, h * 0.62), (0, h * 0.62)], fill=255)
		d.rectangle((0, h * 0.62, w, h), fill=170)
	else:  # ground: an outlined patch, dashed like a painted bay
		d.polygon([(inset, h * 0.38), (w - inset, h * 0.38), (w, h), (0, h)], fill=90)
		for x in range(0, round(w), round(w / 8)):
			d.rectangle((x, h - 3 * S, x + w / 16, h), fill=255)
	return image


def era_badge(letter, size):
	image = Image.new('RGBA', (size, size))
	d = ImageDraw.Draw(image)
	d.ellipse((0, 0, size - 1, size - 1), fill=(*WHITE, 255))
	ring = size * 0.09
	d.ellipse((ring, ring, size - 1 - ring, size - 1 - ring), fill=(40, 40, 40, 255))
	d.text((size / 2, size / 2), letter, fill=(*WHITE, 255), font=font(round(size * 0.52)), anchor='mm')
	return image


def render(name):
	kind, main, base, era, label = STATION[name]
	top, bottom, band_glyph = KIND[kind]
	image = card(top, bottom)
	area_h = H * S - BAND
	art = Image.new('L', (W * S, area_h))
	if base:
		sw, sh = round(W * S * 0.62), round(area_h * 0.3)
		art.paste(slab(base, (sw, sh)), ((W * S - sw) // 2, area_h - sh - 6 * S))
		g = mask(main, (W * S * 0.42, area_h * 0.5))
		art.paste(255, ((W * S - g.width) // 2, area_h - sh - 6 * S - g.height + round(sh * 0.35)), g)
	else:
		g = mask(main, (W * S * 0.6, area_h * 0.72))
		art.paste(255, ((W * S - g.width) // 2, (area_h - g.height) // 2 + S), g)
	full = Image.new('L', image.size)
	full.paste(art, (0, 0))
	shadow = Image.new('L', image.size)
	shadow.paste(full, (2 * S, 3 * S))
	shadow = shadow.filter(ImageFilter.GaussianBlur(3 * S))
	image.alpha_composite(Image.merge('RGBA', (*[Image.new('L', image.size, 0)] * 3, ImageChops.multiply(shadow, Image.new('L', image.size, 120)))))
	image.paste(Image.new('RGBA', image.size, (*WHITE, 255)), (0, 0), full)
	# Band: kind glyph left; size label and era badge right.
	image.alpha_composite(Image.new('RGBA', (W * S, BAND), (0, 0, 0, 80)), (0, H * S - BAND))
	pad, mid = 8 * S, H * S - BAND / 2
	icon = mask(band_glyph, (24 * S, 24 * S))
	image.paste(Image.new('RGBA', icon.size, (*WHITE, 255)), (pad, round(mid - icon.height / 2)), icon)
	right = W * S - pad
	if era:
		badge = era_badge(era, 30 * S)
		image.alpha_composite(badge, (right - badge.width, round(mid - badge.height / 2)))
		right -= badge.width + 6 * S
	if label:
		ImageDraw.Draw(image).text((right, mid), label, fill=(*WHITE, 255), font=font(18 * S), anchor='rm')
	return image


# Stock street-station access modules, drawn like the street cards: the stock cross-section seen
# kerbless (as the Indonesia Fever access roads are) and a blue mandatory-direction sign.
MODULES = {
	'entrance': ('one-way', True, (1,)),
	'exit': ('one-way', True, (-1,)),
	'entrance_exit': ('country', False, (1, -1)),
}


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
	top, bottom, glyph_name = STREET_KIND[kind]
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
	icon = cargo_icons.glyph_mask(glyph_name, street_glyphs)
	icon = icon.crop(icon.getbbox())
	if glyph_name == 'plain-arrow' and directions != (-1,):
		icon = icon.rotate(180)
	ratio = 24 * S / max(icon.size)
	icon = icon.resize((round(icon.width * ratio), round(icon.height * ratio)), Image.LANCZOS)
	image.paste(Image.new('RGBA', icon.size, (*WHITE, 255)), (pad, round(mid - icon.height / 2)), icon)
	sign = direction_sign(directions, 32 * S)
	image.alpha_composite(sign, (W * S - pad - sign.width, round(mid - sign.height / 2)))
	return image


def write_module_icons():
	OUT.mkdir(parents=True, exist_ok=True)
	for name in MODULES:
		image = module_card(name)
		big = image.resize((W, H), Image.LANCZOS)
		stem = OUT / f'indonesia_fever_{name}'
		cargo_icons.save(big, stem.with_name(stem.name + '@2x.tga'))
		cargo_icons.save(image.resize((W // 2, H // 2), Image.LANCZOS), stem.with_name(stem.name + '.tga'))
	return len(MODULES)


def main():
	for name in STATION:
		write_station_icon(name)
	print(f'Wrote {len(STATION) + write_module_icons()} station and stop icons')


def write_station_icon(name):
	image = render(name)
	stem = ROADSIDE_ICON if name == 'bus_stop_era_a' else OUT / f'indonesia_fever_{name}'
	stem.parent.mkdir(parents=True, exist_ok=True)
	cargo_icons.save(image.resize((W, H), Image.LANCZOS), stem.with_name(stem.name + '@2x.tga'))
	cargo_icons.save(image.resize((W // 2, H // 2), Image.LANCZOS), stem.with_suffix('.tga'))


if __name__ == '__main__':
	main()
