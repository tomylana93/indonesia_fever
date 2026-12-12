#!/usr/bin/env python3
"""Build the road depot menu image (res/textures/ui/construction/depot/indonesia_fever_road_depot*.tga)
in the mod's card style: the garage glyph on the depot street colour, a vehicle glyph in the band and
the era range the build year picks from (A-C).
The hook in res/scripts/indonesia_fever_road_depot.lua points the stock depot here.
Glyphs come from tools/icons/ (game-icons.net, CC BY 3.0, see CREDITS.md in each folder).
Needs Pillow, resvg-py:  python -m pip install pillow resvg-py
"""
import sys
from pathlib import Path

from PIL import Image

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / group) for group in ('industries', 'roads', 'truck_station')]  # shared tool modules, also under python -P
import make_cargo_icons as cargo_icons
import make_station_icons as station_icons
from make_industry_icons import H, W
from make_street_icons import KIND as STREET_KIND
from road_data import root

OUT = root / 'res/textures/ui/construction/depot'

top, bottom, _ = STREET_KIND['depot']
station_icons.KIND['depot'] = (top, bottom, ('cargo', 'city-car'))
station_icons.STATION['road_depot'] = ('depot', ('street', 'mechanic-garage'), None, None, 'A–C')


def main():
	OUT.mkdir(parents=True, exist_ok=True)
	image = station_icons.render('road_depot')
	stem = OUT / 'indonesia_fever_road_depot'
	cargo_icons.save(image.resize((W, H), Image.LANCZOS), stem.with_name(stem.name + '@2x.tga'))
	cargo_icons.save(image.resize((W // 2, H // 2), Image.LANCZOS), stem.with_name(stem.name + '.tga'))
	print(f'Wrote road depot images to {OUT.relative_to(root)}')


if __name__ == '__main__':
	main()
