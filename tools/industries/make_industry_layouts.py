#!/usr/bin/env python3
"""Build the mod's own industry layouts (the --Begin/End Generated block of res/construction/industry/*.con).

Each layout starts from a stock industry layout read from construction/construction.zip and applies a small
recipe: drop or swap models, clear areas, add crop rows and single models, then optionally mirror the decor
across the axis at right angles to the access street. The static part (lanes, stock lanes, street, collider,
ground face, terrain meshes) stays stock, so trucks, cargo and placement behave as in the stock industry.
Only the generated block is rewritten; descriptions, recipes and availability below it stay hand-written.
Do not hand-edit the generated blocks of the industries listed in LAYOUTS: change the recipe and rerun.

  python tools/industries/make_industry_layouts.py [--game-res ...] [--check] [--plan DIR]
--check only reports files that differ; --plan also draws a top-down plan PNG per layout (needs Pillow).
"""
import argparse
import math
import random
import re
import sys
from pathlib import Path
from zipfile import ZipFile

sys.path[:0] = [str(Path(__file__).resolve().parent)]  # shared tool modules, also under python -P
from industry_data import DEFAULT_GAME_RES, root

GENERATED = re.compile(r'--Begin Generated\n(.*?)--End Generated', re.S)


def rows(model, rect, step, stagger=False, scale=(1, 1, 1), jitter=0.4, spin=True):
	"""A regular grid of `model` inside rect (x0, y0, x1, y1), step (dx, dy) apart; stagger offsets odd columns."""
	return {'model': model, 'rect': rect, 'step': step, 'stagger': stagger, 'scale': scale, 'jitter': jitter, 'spin': spin}


def at(model, x, y, yaw=0):
	"""Swap part whose footprint centre sits at (x, y) from the old model's origin, along its own axes."""
	return (model, yaw, x, y, 'origin')


# Farm decor that belongs to a livestock or European farm, not to an Indonesian estate.
LIVESTOCK = ('animal/cow.mdl', 'animal/cow_2.mdl', 'animal/horse.mdl', 'animal/sheep.mdl', 'industry/farm/cow_barn.mdl', 'industry/farm/cow_barn_cort.mdl', 'industry/farm/cesspit.mdl', 'industry/farm/fence.mdl',
	'street/street_asset_mix/mailbox_us_a.mdl', 'tree/red_delicious_apple.mdl')
HAY = ('industry/farm/hay_cube.mdl', 'industry/farm/hay_flat.mdl', 'industry/farm/hay_flat_2.mdl', 'industry/farm/hay_pile.mdl',
	'industry/farm/hay_pile_2.mdl', 'industry/farm/hay_round.mdl')
# Stock farm lot: 160 x 120 m, access street along y = -70. Crop blocks stay clear of the boundary lanes.
FIELD = (30, -54, 76, 54)        # east half, where the stock cow barns stand
YARD = (-38, -56, -4, -37)       # south yard behind the street, where the stock apple trees stand
PADDOCK = (-77, -54, -42, -24)   # south-west paddock inside the stock fence
FARM = 'industry/farm.con'

LAYOUTS = {
	# Oil palm estate with its own CPO mill: staggered palms, storage tanks instead of silos.
	'palm_plantation': {
		'base': FARM, 'drop': LIVESTOCK + HAY + ('industry/farm/silo.mdl',), 'clear': (FIELD, YARD, PADDOCK),
		'rows': (rows('tree/tropical/date_palm.mdl', FIELD, (9, 9), stagger=True, scale=(.9, .9, .9)),
			rows('tree/tropical/date_palm.mdl', PADDOCK, (9, 9), stagger=True, scale=(.9, .9, .9))),
		'add': (('industry/fuel_refinery/era_a/fr_fuel_tank_big.mdl', -32, -46, 0), ('industry/fuel_refinery/era_a/fr_fuel_tank_big.mdl', -22, -46, 0),
			('industry/fuel_refinery/era_a/fr_fuel_tanks_small.mdl', -10, -46, 90), ('industry/fuel_refinery/era_a/fr_fuel_tank_big.mdl', -25, 47, 0)),
	},
	# Shade-grown coffee: shrub rows under scattered shade trees; drying shed and store in the yard.
	'coffee_plantation': {
		'base': FARM, 'mirror': True, 'drop': LIVESTOCK + HAY + ('industry/farm/silo.mdl',), 'clear': (FIELD, YARD),
		'rows': (rows('tree/elderberry.mdl', FIELD, (4.6, 4.2)), rows('tree/tropical/korean_stewartia.mdl', (36, -48, 72, 50), (18, 16), stagger=True, scale=(.8, .8, .8))),
		'add': (('industry/forest/era_a/forest_storage_02.mdl', -25, 47, 90), ('industry/cargo/coffee_big.mdl', -30, -44, 0),
			('industry/cargo/coffee_big.mdl', -18, -44, 0), ('industry/cargo/coffee_small.mdl', -10, -44, 15)),
	},
	# Tea garden: continuous clipped hedge rows with a few shade trees; tall tea factory and worker barracks.
	'tea_plantation': {
		'base': FARM, 'drop': LIVESTOCK + HAY, 'swap': {'industry/farm/silo.mdl': 'industry/forest/era_a/forest_barrack_01.mdl'},
		'clear': (FIELD, YARD, PADDOCK),
		'rows': (rows('tree/hedge.mdl', FIELD, (3.4, 7.0), scale=(1, 3, .8), jitter=0, spin=False),
			rows('tree/hedge.mdl', PADDOCK, (3.4, 7.0), scale=(1, 3, .8), jitter=0, spin=False),
			rows('tree/tropical/korean_stewartia.mdl', (40, -44, 70, 46), (26, 22), stagger=True, scale=(.7, .7, .7))),
		'add': (('industry/forest/era_a/forest_barrack_02.mdl', -21, -46, 90),),
	},
	# Sugarcane: dense tall cane rows; bagasse heaps stay, cut cane waits for the mill in the yard.
	'sugarcane_plantation': {
		'base': FARM, 'mirror': True, 'drop': LIVESTOCK + ('industry/farm/hay_cube.mdl', 'industry/farm/hay_round.mdl', 'industry/farm/hay_flat_2.mdl'),
		'clear': (FIELD, YARD),
		'rows': (rows('tree/usa/broom_snakeweed.mdl', FIELD, (5, 4.4), scale=(1.6, 1.6, 1.8), jitter=.6),),
		'add': (('industry/cargo/sugercane_big.mdl', -30, -46, 0), ('industry/cargo/sugercane_big.mdl', -18, -46, 0),
			('industry/cargo/sugercane_big.mdl', -30, -41, 0), ('industry/cargo/sugercane_small.mdl', -9, -45, 30)),
	},
	# Tobacco: broad-leaved plants in the south of the field, a row of tall curing barns in the north.
	'tobacco_plantation': {
		'base': FARM, 'drop': LIVESTOCK + HAY + ('industry/farm/silo.mdl',), 'clear': (FIELD, YARD),
		'rows': (rows('tree/tropical/banana_plant.mdl', (30, -54, 76, 16), (4, 4), scale=(.8, .8, .8)),),
		'add': (('industry/farm/barn_small.mdl', 53, 28, 0), ('industry/farm/barn_small.mdl', 53, 46, 0),
			('industry/farm/barn_small.mdl', -25, 47, 0), ('industry/cargo/tobacco_big.mdl', -28, -45, 0),
			('industry/cargo/tobacco_big.mdl', -16, -45, 0), ('industry/cargo/tobacco_small.mdl', -8, -44, 20)),
	},
	# Rice farm: low paddy rows edged by coconut palms; straw stacks, rice barns and silos stay.
	'crop_farm': {
		'base': FARM, 'mirror': True, 'drop': LIVESTOCK, 'clear': (FIELD, YARD),
		'rows': (rows('tree/azalea.mdl', (36, -54, 76, 54), (4.5, 4), scale=(1.4, 1.4, .5), jitter=.3),
			rows('tree/tropical/coconut_palm.mdl', (31, -54, 31, 54), (1, 12), jitter=1),
			rows('tree/tropical/coconut_palm.mdl', (-36, -52, -6, -52), (10, 1), jitter=1)),
		'add': (('industry/cargo/grain_big.mdl', -28, -44, 0), ('industry/cargo/grain_big.mdl', -16, -44, 0)),
	},
}


# Stock goods factory lot: 126 x 154 m, access street along x = 64.5, four levels. Buildings stand on three slots:
# A south of the yard (0, -58), B east of it (35, 0, long along y), corners (40, 56), (-51, 56) and (40, -64).
# Each theme swaps the stock halls for other stock industries' buildings of a similar footprint; boxes in the
# yard follow the product. Stock lanes, fences and markings stay, so cargo piles and access are unchanged.
GF = 'industry/goods_factory.con'
GF_ERA = 'industry/goods_factory/era_a/'
MB0, MB1, MB2 = (GF_ERA + f'main_building_{i}.mdl' for i in range(3))   # 28 x 20, 51 x 20, 73 x 20 m
SB1, SB2 = GF_ERA + 'side_building_1.mdl', GF_ERA + 'side_building_2.mdl'  # 28 x 28 m
BOXES = ('asset/industry/wooden_box_02.mdl', 'asset/industry/wooden_box_04.mdl')
FP, MF, SM, CP = 'industry/food_processing_plant/', 'industry/machines_factory/era_a/', 'industry/steel_mill/', 'industry/chemical_plant/era_a/'
FACTORY_THEMES = {
	# Brick food and consumer works with the food plant's halls.
	'food': {MB0: (FP + 'main_building_small.mdl', 0), MB1: (FP + 'main_building_big.mdl', 90), MB2: (FP + 'side_building_big.mdl', 0),
		SB1: (FP + 'side_building_small.mdl', 0), SB2: (FP + 'side_building_small.mdl', 0)},
	# Mill sheds: the machine works' office block and long brick warehouses.
	'mill': {MB0: (MF + 'main_building.mdl', 0), MB1: [(MF + 'warehouse_4.mdl', 90, -9, 0), (MF + 'warehouse_2_left.mdl', 0, 16, 0)],
		MB2: [(MF + 'warehouse_5.mdl', 90, -16, 0), (MF + 'warehouse_4.mdl', 90, 20, 0)],
		SB1: (MF + 'warehouse_2_right.mdl', 0), SB2: (MF + 'warehouse_2_left.mdl', 0)},
	# Heavy assembly: steel mill halls.
	'heavy': {MB0: (SM + 'building_small.mdl', 0), MB1: (SM + 'building_big.mdl', 90),
		MB2: [(SM + 'building_big.mdl', 90, -12, 0), (SM + 'building_small.mdl', 0, 25, 0)],
		SB1: ('industry/saw_mill/side_building.mdl', 0), SB2: ('industry/saw_mill/side_building.mdl', 0)},
	# Clean modern works: the chemical plant's concrete blocks without chimneys.
	'modern': {MB0: (CP + 'cp_building_1_plain.mdl', 0), MB1: [(CP + 'cp_building_1_docked.mdl', 90, -6, 0), (CP + 'cp_building_2.mdl', 0, 19, 0)],
		MB2: [(CP + 'cp_building_1_docked.mdl', 90, -16, 0), (CP + 'cp_building_2.mdl', 0, 13, 0), (CP + 'cp_building_1_plain.mdl', 0, 31, 0)],
		SB1: ('industry/oil_refinery/side_building.mdl', 0), SB2: ('industry/oil_refinery/side_building.mdl', 0)},
	# Export warehouses: long low storage sheds and an office.
	'warehouse': {MB0: ('industry/oil_refinery/main_building.mdl', 0), MB1: [(CP + 'cp_building_2.mdl', 90, -11, 0), (CP + 'cp_building_2.mdl', 90, 20, 0)],
		MB2: [(CP + 'cp_building_2.mdl', 90, -22, 0), (CP + 'cp_building_2.mdl', 90, 8, 0), (CP + 'cp_building_2.mdl', 90, 38, 0)],
		SB1: ('industry/forest/era_a/forest_storage_02.mdl', 90), SB2: ('industry/forest/era_a/forest_storage_02.mdl', 90)},
}


def factory(theme, box=None, add=()):
	"""Goods factory recipe: a building theme, the model the yard boxes become, and extra models (x, y, yaw, levels)."""
	swap = dict(FACTORY_THEMES[theme])
	if box:
		swap.update({b: box for b in BOXES})
	return {'base': GF, 'swap': swap, 'add': add}


SILOS = tuple(('asset/ground/silo_vertical_10m_01.mdl', -22 + 6 * i, 64, 0, (2, 3, 4)) for i in range(3))
TANKS = tuple(('asset/industry/vertical_tank_01.mdl', -22 + 5 * i, 64, 0, (2, 3, 4)) for i in range(3))
CHIMNEY = (('asset/industry/ind_chimney_1_full.mdl', 14, 50, 0, (2, 3, 4)),)
CONTAINERS = tuple(('asset/ground/container_generic.mdl', -22, 59 + 3 * i, 0, (2, 3, 4)) for i in range(4))
LAYOUTS.update({
	'early_goods_factory': factory('food', 'asset/ground/barrel_wood.mdl'),
	'goods_factory': factory('food', add=SILOS),
	'canning_factory': factory('food', 'asset/ground/barrel_steel.mdl', TANKS),
	'kretek_factory': factory('food', 'asset/industry/wooden_box_03.mdl', CHIMNEY),
	'textile_mill': factory('mill', 'asset/industry/wooden_box_03.mdl', CHIMNEY),
	'modern_textile_mill': factory('mill', 'asset/industry/cardboard_box_02.mdl'),
	'chemical_plant': factory('mill', 'asset/ground/barrel_steel.mdl', TANKS),
	'modern_industry_park': factory('heavy', 'asset/ground/container_small_steel.mdl', TANKS),
	'car_factory': factory('heavy', 'asset/ground/container_small_steel.mdl', CHIMNEY),
	'appliances_factory': factory('heavy', 'asset/industry/cardboard_box_02.mdl'),
	'electronics_factory': factory('modern', 'asset/industry/cardboard_box_01.mdl'),
	'computer_assembler': factory('modern', 'asset/industry/cardboard_box_02.mdl'),
	'devices_factory': factory('modern', 'asset/industry/cardboard_box_01.mdl', TANKS),
	'multimedia_factory': factory('modern', 'asset/industry/cardboard_box_02.mdl', SILOS),
	'it_center': factory('modern', 'asset/industry/cardboard_box_01.mdl', CONTAINERS),
	'modern_commercial_center': factory('modern', 'asset/industry/cardboard_box_02.mdl', CONTAINERS),
	'commodity_export': factory('warehouse', 'asset/ground/container_wood.mdl'),
	'export_building': factory('warehouse', 'asset/ground/container_small_steel.mdl', CONTAINERS),
	'cotton_emperium': factory('warehouse', 'asset/industry/wooden_box_03.mdl', CONTAINERS),
})

# Stock construction material lot: 147 x 102 m, access street along x = 71, four levels. Its works stand on
# up to four spots that grow per level: a small building_1 on level 1, then building_2_base with lvl1-lvl4
# parts stacked on the same origin (base x 1..18, lvl2 annex to x 27, lvl3 tower x -10..4, lvl4 x -20..-7).
# Each theme maps every stock part to its own parts placed from that origin, so the works still grow per level.
CM = 'industry/construction_material.con'
CM_ERA = 'industry/construction_material/era_a/'
CM_PARTS = ('building_1', 'building_2_base', 'building_2_lvl1', 'building_2_lvl2', 'building_2_lvl3', 'building_2_lvl4')
CM_PIPES = tuple('asset/industry/' + p for p in ('pipes_large_curved_horizontal_l.mdl', 'pipes_large_curved_horizontal_r.mdl',
	'pipes_large_curved_vertical.mdl', 'pipes_large_straight.mdl', 'pipes_small_curved_horizontal_l.mdl',
	'pipes_small_curved_horizontal_r.mdl', 'pipes_small_curved_vertical.mdl', 'pipes_small_straight.mdl'))
CM_CHIMNEYS = ('asset/industry/ind_chimney_2_full.mdl', 'asset/industry/ind_chimney_2_reduced.mdl', 'asset/industry/ind_chimney_3_full.mdl')
DRY, SAW, SILO = 'industry/saw_mill/era_a/sm_dry_house.mdl', 'industry/saw_mill/era_a/sm_main_building.mdl', 'asset/ground/silo_vertical_14m_01.mdl'
STILT, STORE, SHED = 'asset/ground/silo_vertical_stilted_9m_02.mdl', 'industry/forest/era_a/forest_storage_02.mdl', 'industry/machines_factory/era_a/warehouse_2_left.mdl'
OFFICE, TANK = 'industry/oil_refinery/era_a/oil_refinery_main_building.mdl', 'industry/fuel_refinery/era_a/fr_fuel_tank_big.mdl'
CM_KITS = {
	# Brick works: drying sheds round a tall kiln chimney, clay heaps.
	'brick': ([at(DRY, 1, -3), at('asset/industry/ind_chimney_1_reduced.mdl', 9, 3)], [at(SAW, 9.6, -1.2)], [],
		[at(DRY, 23, -1, 90)], [at('asset/industry/ind_chimney_1_full.mdl', -3, -1)], [at(DRY, -13, -4, 90), at('asset/ground/heap_small.mdl', -13, 6)]),
	# Cement: a crusher house, clusters of tall silos, a horizontal kiln and a wide chimney.
	'cement': ([at('industry/iron_ore_mine/era_a/iom_main_building.mdl', 1.3, 0)], [at(SILO, x, y) for x in (6.5, 12.5) for y in (-4.5, 1.5)], [],
		[at('asset/ground/silo_horizontal_02.mdl', 22.5, -2, 90), at('asset/ground/silo_horizontal_02.mdl', 22.5, 4, 90)],
		[at('asset/industry/ind_chimney_3_full.mdl', -3, -1, 90)], [at(SILO, -16, -5), at(SILO, -10, -5), at(SILO, -13, 4)]),
	# Concrete batching: stilted cement silos over a mixer shed, sand and gravel heaps.
	'concrete': ([at(STORE, 1, 0, 90)], [at(STILT, x, -6) for x in (5, 9, 13)] + [at(SHED, 10, 4)], [],
		[at('asset/ground/heap_small.mdl', 23, -2)], [at(SILO, -3, -4), at(SILO, -3, 3)], [at('asset/ground/heap_mid.mdl', -13, 0)]),
	# Building materials yard: timber stores and plain warehouses.
	'yard': ([at(STORE, 1, 0, 90)], [at(SHED, 9.6, -1.2)], [], [at('industry/forest/era_a/forest_storage_01.mdl', 22.5, 0)],
		[at('industry/iron_ore_mine/era_a/iom_warehouse_1.mdl', -3, 0)], [at(STORE, -13, 0)]),
	# Steel, glass and concrete supply: an office, a plain hall, steel containers and a tower.
	'supply': ([at(OFFICE, 1, 0)], [at('industry/fuel_refinery/era_a/fr_building_1_plain.mdl', 9.6, -1.2)], [],
		[at('asset/ground/container_big_steel.mdl', 23, -4), at('asset/ground/container_big_steel.mdl', 23, 4)],
		[at('industry/iron_ore_mine/era_a/iom_side_building.mdl', -3, -1)], [at('industry/machines_factory/era_a/warehouse_2_right.mdl', -13, 0)]),
	# Glass works: a furnace hall with a tall chimney and fuel tanks.
	'glass': ([at('industry/iron_ore_mine/era_a/iom_main_building.mdl', 1.3, 0)], [at('industry/fuel_refinery/era_a/fr_building_1_plain.mdl', 9.6, -1.2)], [],
		[at(TANK, 22.5, -4), at(TANK, 22.5, 4)], [at('asset/industry/ind_chimney_1_full.mdl', -3, -1)], [at(OFFICE, -13, 0, 90)]),
	# Recycling: sorting sheds, waste heaps and skips.
	'recycling': ([at(SHED, 1, 0)], [at('industry/machines_factory/era_a/warehouse_2_right.mdl', 9.6, -1.2)], [],
		[at('asset/ground/heap_small.mdl', 23, -3), at('asset/ground/container_waste1.mdl', 23, 5, 90)], [at('asset/ground/heap_mid.mdl', -3, 0)], [at(STORE, -13, 0)]),
}


def works(kit, keep_pipes=False, keep_chimneys=False):
	"""Construction material recipe: every stock building part becomes the kit's parts."""
	return {'base': CM, 'swap': {CM_ERA + part + '.mdl': parts for part, parts in zip(CM_PARTS, CM_KITS[kit])},
		'drop': (() if keep_pipes else CM_PIPES) + (() if keep_chimneys else CM_CHIMNEYS)}


LAYOUTS.update({
	'brick_works': works('brick', keep_chimneys=True),
	'cement_plant': works('cement', keep_pipes=True, keep_chimneys=True),
	'concrete_factory': works('concrete', keep_pipes=True),
	'construction_material': works('yard'),
	'construction_material_ii': works('supply'),
	'glass_factory': works('glass', keep_pipes=True, keep_chimneys=True),
	'recycling_center': works('recycling'),
})

# Food processing works have four production levels and expanding halls. Replacement assemblies fit
# inside each original hall footprint. The big_sides mesh surrounds big and is dropped with the hall swap.
FOOD_BASE = 'industry/food_processing_plant.con'
FOOD_ERA = 'industry/food_processing_plant/era_a/'
FOOD_PARTS = ('fp_main_building_small', 'fp_main_building_medium', 'fp_main_building_big', 'fp_second_building', 'fp_silo')
FOOD_ROOF = tuple('asset/roof/' + name + '.mdl' for name in (
	'era_b_lamp_a_01', 'era_b_lamp_a_02', 'era_b_lamp_b_01', 'generator1', 'generator2',
	'rooflight1', 'rooflight2', 'rooflight3', 'rooflight4', 'ventilation_cube2', 'ventilation_end_curved', 'ventilation_sphere1'))
FOOD_HALL = 'industry/chemical_plant/era_a/cp_building_1_plain.mdl'
FOOD_STORE = 'industry/chemical_plant/era_a/cp_building_2.mdl'
MILL_STORE = 'industry/machines_factory/era_a/warehouse_4.mdl'
MILL_OFFICE = 'industry/machines_factory/era_a/main_building.mdl'
FOOD_KITS = {
	# Grain handling sheds, growing to parallel mill halls and a long storage row.
	'food_processing_plant': (
		[(MILL_STORE, 90)], [(MILL_STORE, 0, -9, 0), (MILL_STORE, 0, 9, 0)],
		[(MILL_STORE, 0, -18, 0), (MILL_STORE, 0, 0, 0), (MILL_STORE, 0, 18, 0)],
		[(MILL_STORE, 0, -27, 0), (MILL_STORE, 0, -9, 0), (MILL_STORE, 0, 9, 0), (MILL_STORE, 0, 27, 0)],
		[('asset/ground/silo_vertical_14m_01.mdl', 0, x, 0) for x in (-12, -4, 4, 12)]),
	# Processing blocks, tank storage and low service buildings.
	'cooking_oil_plant': (
		[(FOOD_HALL, 0)], [(FOOD_HALL, 0, 0, -12), (FOOD_STORE, 90, 0, 12)],
		[(FOOD_HALL, 0, -13, -12), (FOOD_HALL, 0, 13, -12), (FOOD_STORE, 90, 0, 15)],
		[(FOOD_STORE, 0, x, 0) for x in (-30, -10, 10, 30)],
		[('industry/fuel_refinery/era_a/fr_fuel_tank_big.mdl', 0, x, 0) for x in (-12, -4, 4, 12)]),
	# Boiler hall and warehouses with a chimney between the storage bins.
	'sugar_mill': (
		[('industry/steel_mill/building_small.mdl', 0)],
		[('industry/steel_mill/building_big.mdl', 0)],
		[('industry/steel_mill/building_big.mdl', 0, -14, 0), ('industry/steel_mill/building_big.mdl', 0, 14, 0)],
		[(MILL_STORE, 0, x, 0) for x in (-27, -9, 9, 27)],
		[('asset/ground/silo_vertical_14m_01.mdl', 0, -11, 0), ('asset/industry/ind_chimney_1_full.mdl', 0, 0, 0), ('asset/ground/silo_vertical_14m_01.mdl', 0, 11, 0)]),
	# Low receiving sheds and a compact packing hall.
	'slaugtherhouse': (
		[(FOOD_STORE, 90)], [(FOOD_STORE, 0, -9, 0), (FOOD_STORE, 0, 9, 0)],
		[(FOOD_HALL, 0, -13, -12), (FOOD_HALL, 0, 13, -12), (FOOD_STORE, 90, 0, 15)],
		[(FOOD_STORE, 0, x, 0) for x in (-30, -10, 10, 30)],
		[('asset/industry/wooden_shed_01.mdl', 0, x, 0) for x in (-11, 0, 11)]),
	# Press halls, paper stores and a separate office.
	'printed_press': (
		[(MILL_OFFICE, 0)], [(MILL_STORE, 0, -9, 0), (MILL_STORE, 0, 9, 0)],
		[(MILL_STORE, 0, -18, 0), (MILL_STORE, 0, 0, 0), (MILL_STORE, 0, 18, 0)],
		[(MILL_STORE, 90, -23, 0), (MILL_STORE, 90, 23, 0)],
		[('industry/forest/era_a/forest_storage_01.mdl', 0, x, 0) for x in (-12, 0, 12)]),
	# Sorting halls with separate dispatch sheds.
	'postal_sorting_center': (
		[(FOOD_HALL, 0)], [(FOOD_STORE, 0, -9, 0), (FOOD_STORE, 0, 9, 0)],
		[(FOOD_STORE, 0, x, 0) for x in (-20, 0, 20)],
		[(FOOD_STORE, 0, x, 0) for x in (-30, -10, 10, 30)],
		[('asset/industry/wooden_shed_01.mdl', 0, x, 0) for x in (-11, 0, 11)]),
}
for food_name, food_parts in FOOD_KITS.items():
	food_swap = {FOOD_ERA + part + '.mdl': assembly for part, assembly in zip(FOOD_PARTS, food_parts)}
	LAYOUTS[food_name] = {
		'base': FOOD_BASE,
		'swap': food_swap,
		'drop': FOOD_ROOF + (FOOD_ERA + 'fp_main_building_big_sides.mdl',),
	}


# The ore-mine surface facilities occupy small pads around a terrain pit. Assemblies use the centres
# of the existing buildings so the replacement facilities follow those pads and their rotations.
ORE_BASE = 'industry/iron_ore_mine.con'
ORE_ERA = 'industry/iron_ore_mine/era_a/'
ORE_MAIN, ORE_STORE, ORE_TOWER = (ORE_ERA + part + '.mdl' for part in ('iom_main_building', 'iom_warehouse_1', 'iom_side_building'))
ORE_PROFILES = {
	'iron_ore_mine': (
		[('industry/farm/barn_small.mdl', 0)],
		[('industry/forest/era_a/forest_barrack_02.mdl', 0)],
		[('asset/ground/silo_vertical_14m_01.mdl', 0)]),
	'bauxite_mine': (
		[('industry/saw_mill/era_a/sm_dry_house.mdl', 0, -4, 0), ('asset/ground/silo_vertical_14m_01.mdl', 0, 8, 0)],
		[('industry/coal_mine/era_a/transfer_building_small.mdl', 0)],
		[('asset/ground/silo_vertical_stilted_9m_02.mdl', 0)]),
	'copper_ore_mine': (
		[('industry/forest/era_a/forest_barrack_02.mdl', 90)],
		[('industry/farm/barn_open.mdl', 0)],
		[('asset/industry/silo_spherical_01.mdl', 0)]),
	'nickel_mine': (
		[('industry/saw_mill/era_a/sm_dry_house.mdl', 0, -5, 0), ('industry/forest/era_a/forest_storage_01.mdl', 0, 7, 0)],
		[('industry/coal_mine/era_a/transfer_building_small.mdl', 0)],
		[('asset/ground/silo_vertical_14m_01.mdl', 0)]),
	'tin_mine': (
		[('industry/forest/era_a/forest_storage_02.mdl', 90)],
		[('industry/forest/era_a/forest_barrack_02.mdl', 0)],
		[('asset/industry/silo_spherical_01.mdl', 0)]),
	'landfill': (
		[('industry/forest/era_a/forest_barrack_02.mdl', 90)],
		[('industry/farm/barn_open.mdl', 0)],
		[('asset/ground/heap_small.mdl', 0)]),
}
for ore_name, (main_parts, storage_parts, tower_parts) in ORE_PROFILES.items():
	ore_swap = {ORE_MAIN: main_parts, ORE_STORE: storage_parts, ORE_TOWER: tower_parts}
	ore_drop = ()
	if ore_name == 'tin_mine':
		ore_swap[ORE_ERA + 'iom_stone_crusher_3.mdl'] = [('asset/ground/silo_vertical_stilted_9m_02.mdl', 0)]
	if ore_name == 'landfill':
		ore_drop = tuple(ORE_ERA + part + '.mdl' for part in ('iom_ramp_large', 'iom_ramp_small'))
		for crusher in ('iom_stone_crusher_1', 'iom_stone_crusher_2', 'iom_stone_crusher_3'):
			ore_swap[ORE_ERA + crusher + '.mdl'] = [('asset/ground/heap_small.mdl', 0)]
		ore_drop += tuple('asset/industry/' + box + '.mdl' for box in ('wooden_box_01', 'wooden_box_02', 'wooden_box_04'))
	LAYOUTS[ore_name] = {'base': ORE_BASE, 'swap': ore_swap, 'drop': ore_drop}


# Smelters grow from one production line to two. The big hall is 46 x 22 m, the furnace pad
# 19 x 49 m and the service hall 24 x 36 m. Assemblies align with each pad's local axes.
SMELTER_BASE = 'industry/steel_mill.con'
SMELTER_ERA = 'industry/steel_mill/era_a/'
SMELTER_HALL = SMELTER_ERA + 'steel_mill_big_building.mdl'
SMELTER_FURNACE = SMELTER_ERA + 'steel_mill_furnace.mdl'
SMELTER_SERVICE = SMELTER_ERA + 'steel_mill_small_building.mdl'
SMELTER_STACK2 = SMELTER_ERA + 'steel_mill_chimney_2_full.mdl'
SMELTER_STACK3 = SMELTER_ERA + 'steel_mill_chimney_3_full.mdl'
SMELTER_TRACKS = tuple('industry/assets/era_a/' + part + '.mdl' for part in (
	'mining_track_cart', 'mining_track_curve_90_l_anim', 'mining_track_straight', 'mining_track_straight_anim'))
SMELTER_PROFILES = {
	'steel_mill': {
		SMELTER_HALL: [(MILL_STORE, 90, -6, 0), (DRY, 90, 16, 0)],
		SMELTER_SERVICE: [(FOOD_HALL, 0), ('asset/industry/ind_chimney_1_full.mdl', 0, 0, 14)],
	},
	'aluminium_smelter': {
		SMELTER_HALL: [(FOOD_HALL, 0, -11.5, 0), (FOOD_HALL, 0, 11.5, 0)],
		SMELTER_FURNACE: [(FOOD_STORE, 0, 0, -8), (TANK, 0, 0, 14)],
		SMELTER_SERVICE: [(MILL_STORE, 0)],
		SMELTER_STACK2: [('asset/ground/silo_vertical_stilted_9m_02.mdl', 0)],
		SMELTER_STACK3: [('asset/industry/silo_spherical_01.mdl', 0)],
	},
	'copper_mill': {
		SMELTER_HALL: [(MILL_STORE, 90, -6, 0), (DRY, 90, 16, 0)],
		SMELTER_FURNACE: [(FOOD_STORE, 0, 0, -7), ('asset/industry/ind_chimney_1_full.mdl', 0, 0, 17)],
		SMELTER_SERVICE: [(MILL_STORE, 0)],
		SMELTER_STACK3: [('asset/ground/silo_vertical_stilted_9m_02.mdl', 0)],
	},
	'nickel_smelter': {
		SMELTER_HALL: [(FOOD_HALL, 0, -11.5, 0), (FOOD_HALL, 0, 11.5, 0)],
		SMELTER_FURNACE: [('industry/coal_mine/era_a/transfer_building_small.mdl', 0, 0, -10), (SILO, 0, 0, 10), (SILO, 0, 0, 18)],
		SMELTER_SERVICE: [(STORE, 0, 0, -7), ('asset/ground/silo_vertical_stilted_9m_02.mdl', 0, 0, 12)],
		SMELTER_STACK3: [('asset/industry/ind_chimney_1_full.mdl', 0)],
	},
	'tin_smelter': {
		SMELTER_HALL: [(SHED, 0, -12, 0), (DRY, 0, 9, 0)],
		SMELTER_FURNACE: [(DRY, 0, 0, -15), (DRY, 0, 0, -4), ('asset/industry/ind_chimney_1_full.mdl', 0, 0, 13)],
		SMELTER_SERVICE: [(STORE, 0, 0, -7), ('industry/forest/era_a/forest_storage_01.mdl', 0, 0, 10)],
		SMELTER_STACK2: [('asset/ground/silo_vertical_stilted_9m_02.mdl', 0)],
		SMELTER_STACK3: [('asset/industry/silo_spherical_01.mdl', 0)],
	},
}
for smelter_name, smelter_swap in SMELTER_PROFILES.items():
	LAYOUTS[smelter_name] = {'base': SMELTER_BASE, 'swap': smelter_swap, 'drop': SMELTER_TRACKS}


# Refinery hall assemblies grow across four levels. Tank replacements retain the original sunken
# tank-pad elevations and fit within the existing containment pools.
REFINERY_BASE = 'industry/fuel_refinery.con'
REFINERY_ERA = 'industry/fuel_refinery/era_a/'
REFINERY_HALL = REFINERY_ERA + 'fr_building_1_docked.mdl'
REFINERY_SERVICE = REFINERY_ERA + 'fr_building_2.mdl'
REFINERY_STACK = REFINERY_ERA + 'fr_building_1_chimney.mdl'
REFINERY_TANK = REFINERY_ERA + 'fr_fuel_tank_big.mdl'
REFINERY_SMALL_TANK = REFINERY_ERA + 'fr_fuel_tanks_small.mdl'
REFINERY_PROFILES = {
	'fuel_refinery': {
		REFINERY_HALL: [(MILL_STORE, 0)],
		REFINERY_SERVICE: [('industry/coal_mine/era_a/transfer_building_small.mdl', 0)],
		REFINERY_STACK: [('asset/industry/ind_chimney_1_full.mdl', 0)],
	},
	'biodiesel_refinery': {
		REFINERY_HALL: [(FOOD_HALL, 0, 0, -6), ('asset/industry/vertical_tank_01.mdl', 0, -5, 12), ('asset/industry/vertical_tank_01.mdl', 0, 5, 12)],
		REFINERY_SERVICE: [('industry/forest/era_a/forest_barrack_02.mdl', 0)],
		REFINERY_SMALL_TANK: [('asset/industry/vertical_tank_01.mdl', 0, -2.6, 0), ('asset/industry/vertical_tank_01.mdl', 0, 2.6, 0)],
		REFINERY_STACK: [('asset/industry/ind_chimney_1_reduced.mdl', 0)],
	},
	'bioremediation_center': {
		REFINERY_HALL: [('industry/saw_mill/era_a/sm_second_building.mdl', 0)],
		REFINERY_SERVICE: [('industry/forest/era_a/forest_barrack_02.mdl', 0)],
		REFINERY_TANK: [('asset/industry/silo_spherical_01.mdl', 0)],
		REFINERY_SMALL_TANK: [('asset/industry/vertical_tank_01.mdl', 0, -2.6, 0), ('asset/industry/vertical_tank_01.mdl', 0, 2.6, 0)],
		REFINERY_STACK: [],
	},
	'incinerating_plant': {
		REFINERY_HALL: [('industry/steel_mill/era_a/steel_mill_small_building.mdl', 0)],
		REFINERY_SERVICE: [('industry/farm/barn_open.mdl', 0)],
		REFINERY_TANK: [('asset/ground/silo_vertical_14m_01.mdl', 0)],
		REFINERY_SMALL_TANK: [('asset/ground/silo_vertical_stilted_9m_02.mdl', 0, -2.6, 0), ('asset/ground/silo_vertical_stilted_9m_02.mdl', 0, 2.6, 0)],
		REFINERY_STACK: [('asset/industry/ind_chimney_1_full.mdl', 0)],
	},
}
for refinery_name, refinery_swap in REFINERY_PROFILES.items():
	LAYOUTS[refinery_name] = {
		'base': REFINERY_BASE, 'swap': refinery_swap,
		'drop': (REFINERY_ERA + 'fr_building_1_front.mdl', 'asset/roof/ventbase_high.mdl'),
	}


# Quarry processing pads use service sheds and material handling equipment.
QUARRY_ERA = 'industry/quarry/era_a/'
QUARRY_PROFILES = {
 'quarry': {'building_1': [('industry/forest/era_a/forest_barrack_01.mdl', 0)], 'building_2': [('industry/forest/era_a/forest_storage_01.mdl', 0)]},
 'limestone_quarry': {'building_1': [('industry/forest/era_a/forest_barrack_01.mdl', 0)], 'building_2': [('asset/ground/silo_vertical_14m_01.mdl', 0)]},
 'clay_pit': {'building_1': [('industry/forest/era_a/forest_storage_01.mdl', 0)], 'building_2': [('asset/industry/wooden_shed_01.mdl', 0)], 'stone_crusher_3': [('asset/ground/heap_small.mdl', 0)]},
 'sand_pit': {'building_1': [('industry/forest/era_a/forest_barrack_01.mdl', 0)], 'building_2': [('asset/industry/wooden_shed_01.mdl', 0)], 'stone_crusher_3': [('asset/ground/silo_vertical_stilted_9m_02.mdl', 0)]},
}
for quarry_name, parts in QUARRY_PROFILES.items():
 LAYOUTS[quarry_name] = {'base': 'industry/quarry.con', 'swap': {QUARRY_ERA + part + '.mdl': value for part, value in parts.items()}}


# Coal handling halls replace the paired headframe buildings on their existing pads.
COAL_ERA = 'industry/coal_mine/era_a/'
LAYOUTS['coal_mine'] = {
 'base': 'industry/coal_mine.con',
 'swap': {
  COAL_ERA + 'coal_mine_l.mdl': [(FOOD_HALL, 0)],
  COAL_ERA + 'coal_mine_r.mdl': [(FOOD_HALL, 0)],
  COAL_ERA + 'coal_mine_modern_l.mdl': [(FOOD_STORE, 0)],
  COAL_ERA + 'coal_mine_modern_r.mdl': [(FOOD_STORE, 0)],
  COAL_ERA + 'transfer_building_large.mdl': [('industry/forest/era_a/forest_barrack_02.mdl', 0)],
  COAL_ERA + 'transfer_building_small.mdl': [('industry/forest/era_a/forest_barrack_02.mdl', 0)],
 },
}


# Livestock and fibre farms have their own service buildings and crop blocks.
FARM_ANIMALS = ('animal/cow.mdl', 'animal/cow_2.mdl', 'animal/horse.mdl', 'animal/sheep.mdl')
LAYOUTS['farm'] = {'base': FARM, 'swap': {
 'industry/farm/barn_large.mdl': [('industry/forest/era_a/forest_storage_02.mdl', 0)],
 'industry/farm/barn_small.mdl': [('industry/forest/era_a/forest_barrack_02.mdl', 90)],
 'industry/farm/silo.mdl': [('asset/ground/silo_vertical_14m_01.mdl', 0)],
}}
LAYOUTS['flax_farm'] = {'base': FARM, 'drop': LIVESTOCK,
 'clear': (FIELD,),
 'swap': {'industry/farm/barn_large.mdl': [('industry/forest/era_a/forest_storage_02.mdl', 0)], 'industry/farm/barn_small.mdl': [('industry/saw_mill/era_a/sm_dry_house.mdl', 0)]},
 'rows': (rows('tree/usa/broom_snakeweed.mdl', FIELD, (4, 4), scale=(.7, .7, .7)),),
}
LAYOUTS['sheep_farm'] = {'base': FARM, 'drop': FARM_ANIMALS + ('industry/farm/cesspit.mdl', 'industry/farm/cow_barn_cort.mdl'),
 'swap': {'industry/farm/cow_barn.mdl': [('industry/forest/era_a/forest_storage_02.mdl', 0)], 'industry/farm/barn_large.mdl': [('industry/forest/era_a/forest_barrack_02.mdl', 0)], 'industry/farm/silo.mdl': [('asset/ground/silo_vertical_stilted_9m_02.mdl', 0)]},
 'rows': (rows('animal/sheep.mdl', (39, -28, 57, 28), (8, 10), jitter=.5),),
}


# Forestry camp uses low drying shelters and a service cabin around the log yard.
FOREST_ERA = 'industry/forest/era_a/'
LAYOUTS['forest'] = {'base': 'industry/forest.con', 'swap': {
 FOREST_ERA + 'forest_barrack_01.mdl': [('asset/industry/wooden_shed_01.mdl', 0)],
 FOREST_ERA + 'forest_barrack_02.mdl': [('industry/farm/barn_open.mdl', 0)],
 FOREST_ERA + 'forest_storage_02.mdl': [('industry/saw_mill/era_a/sm_dry_house.mdl', 90)],
}}


# Chemical process blocks and rubber works share the stock process-yard pads.
CHEM_ERA = 'industry/chemical_plant/era_a/'
LAYOUTS['industry_park'] = {'base': 'industry/chemical_plant.con', 'swap': {
 CHEM_ERA + 'cp_building_1_docked.mdl': [(MILL_STORE, 0)],
 CHEM_ERA + 'cp_building_1_plain.mdl': [(SHED, 0)],
 CHEM_ERA + 'cp_building_2.mdl': [('industry/coal_mine/era_a/transfer_building_small.mdl', 0)],
 CHEM_ERA + 'cp_building_1_chimney.mdl': [('asset/industry/ind_chimney_1_full.mdl', 0)],
 }, 'drop': (CHEM_ERA + 'cp_building_1_front.mdl',)}
LAYOUTS['tire_factory'] = {'base': 'industry/chemical_plant.con', 'swap': {
 CHEM_ERA + 'cp_building_1_docked.mdl': [('industry/steel_mill/era_a/steel_mill_small_building.mdl', 0)],
 CHEM_ERA + 'cp_building_1_plain.mdl': [(SHED, 0)],
 CHEM_ERA + 'cp_building_2.mdl': [('industry/farm/barn_open.mdl', 0)],
 CHEM_ERA + 'cp_fuel_tank_big.mdl': [('asset/ground/silo_vertical_14m_01.mdl', 0)],
 CHEM_ERA + 'cp_building_1_chimney.mdl': [('asset/industry/ind_chimney_1_reduced.mdl', 0)],
 }, 'drop': (CHEM_ERA + 'cp_building_1_front.mdl',)}


# Machine works retain their modular warehouse rows and use smaller service buildings.
MACHINE_ERA = 'industry/machines_factory/era_a/'
LAYOUTS['machines_factory'] = {'base': 'industry/machines_factory.con', 'swap': {
 MACHINE_ERA + 'main_building.mdl': [('industry/farm/barn_small.mdl', 0)],
 MACHINE_ERA + 'warehouse_2_left.mdl': [('industry/saw_mill/era_a/sm_second_building.mdl', 0)],
 MACHINE_ERA + 'warehouse_2_right.mdl': [('industry/saw_mill/era_a/sm_second_building.mdl', 0)],
 MACHINE_ERA + 'warehouse_4.mdl': [('industry/farm/barn_open.mdl', 0)],
 MACHINE_ERA + 'warehouse_5.mdl': [('industry/farm/barn_open.mdl', 0, 0, -7), (DRY, 0, 0, 12)],
 }, 'drop': ('asset/roof/era_b_lamp_b_01.mdl', 'asset/roof/ventilation_cube2.mdl')}


# Oil processing units become two parallel process rows, while nylon uses low polymer halls.
OIL_ERA = 'industry/oil_refinery/era_a/'
LAYOUTS['oil_refinery'] = {'source': 'tools/industries/layout_sources/oil_refinery.lua', 'swap': {
 OIL_ERA + 'oil_refinery_main_building.mdl': [('industry/saw_mill/era_a/sm_second_building.mdl', 0)],
 OIL_ERA + 'oil_refinery_unit_lvl1.mdl': [(FOOD_HALL, 0, -12, 0), (FOOD_HALL, 0, 12, 0)],
 OIL_ERA + 'oil_refinery_unit_lvl2.mdl': [(MILL_STORE, 90, -8, 0), ('asset/ground/silo_vertical_14m_01.mdl', 0, 18, 0)],
 }, 'drop': (OIL_ERA + 'oil_refinery_unit_merge_lvl1.mdl', OIL_ERA + 'oil_refinery_unit_merge_lvl2.mdl')}
LAYOUTS['nylon_factory'] = {'base': 'industry/oil_refinery.con', 'swap': {
 OIL_ERA + 'oil_refinery_main_building.mdl': [('industry/saw_mill/era_a/sm_dry_house.mdl', 0)],
 OIL_ERA + 'oil_refinery_unit_lvl1.mdl': [(MILL_STORE, 90, -8, 0), (DRY, 90, 16, 0)],
 OIL_ERA + 'oil_refinery_unit_lvl2.mdl': [(FOOD_STORE, 90, -10, 0), (DRY, 90, 14, 0)],
 OIL_ERA + 'oil_refinery_tank.mdl': [('asset/industry/vertical_tank_01.mdl', 0)],
 }, 'drop': (OIL_ERA + 'oil_refinery_unit_merge_lvl1.mdl', OIL_ERA + 'oil_refinery_unit_merge_lvl2.mdl')}


# Compact pump pads and steel derricks distinguish the oil field's surface silhouette.
WELL_ERA = 'industry/oil_well/era_a/'
LAYOUTS['oil_well'] = {'base': 'industry/oil_well.con', 'swap': {
 WELL_ERA + 'wood_tower.mdl': [(WELL_ERA + 'steel_tower.mdl', 0)],
 WELL_ERA + 'steel_tower.mdl': [(WELL_ERA + 'pump.mdl', 0, 0, -3), (WELL_ERA + 'pump.mdl', 0, 0, 3)],
 }, 'drop': ('asset/roof/ventbase_high.mdl',)}


# Timber and paper works use separate warehouse and process-building silhouettes.
SAW_ERA = 'industry/saw_mill/era_a/'
LAYOUTS['saw_mill'] = {'base': 'industry/saw_mill.con', 'swap': {
 SAW_ERA + 'sm_main_building.mdl': [(SHED, 0)],
 SAW_ERA + 'sm_second_building.mdl': [('industry/forest/era_a/forest_storage_02.mdl', 0)],
 SAW_ERA + 'sm_dry_house.mdl': [('asset/industry/wooden_shed_01.mdl', 0)],
 }, 'drop': (SAW_ERA + 'sm_main_building_extension.mdl', SAW_ERA + 'sm_main_building_garage.mdl', 'asset/roof/ventbase_high.mdl', 'asset/roof/ventilation_cube2.mdl', 'asset/roof/ventilation_sphere1.mdl')}
LAYOUTS['paper_mill'] = {'base': 'industry/saw_mill.con', 'swap': {
 SAW_ERA + 'sm_main_building.mdl': [(SHED, 0)],
 SAW_ERA + 'sm_second_building.mdl': [('industry/saw_mill/era_a/sm_second_building.mdl', 90)],
 SAW_ERA + 'sm_dry_house.mdl': [('asset/ground/silo_vertical_stilted_9m_02.mdl', 0, -4, 0), ('asset/ground/silo_vertical_stilted_9m_02.mdl', 0, 4, 0)],
 }, 'drop': (SAW_ERA + 'sm_main_building_extension.mdl', SAW_ERA + 'sm_main_building_garage.mdl', 'asset/roof/ventbase_high.mdl', 'asset/roof/ventilation_cube2.mdl', 'asset/roof/ventilation_sphere1.mdl')}


# Tool workshops keep the modular store rows with a low office and drying-house workshops.
TOOLS_ERA = 'industry/tools_factory/era_a/'
LAYOUTS['tools_factory'] = {'base': 'industry/tools_factory.con', 'swap': {
 TOOLS_ERA + 'main_building_1.mdl': [('industry/farm/barn_small.mdl', 0)],
 TOOLS_ERA + 'main_building_2.mdl': [(DRY, 0)],
 TOOLS_ERA + 'warehouse_chimney_connector.mdl': [('asset/ground/silo_vertical_14m_01.mdl', 0)],
 }, 'drop': ('asset/roof/era_b_lamp_b_02.mdl', 'asset/roof/rooflight3.mdl')}


# Fish farming uses receiving sheds, packing halls and rows of round treatment tanks.
FISH_PARTS = dict(zip(FOOD_PARTS, FOOD_KITS['slaugtherhouse']))
FISH_PARTS['fp_silo'] = [('asset/industry/silo_spherical_01.mdl', 0, x, 0) for x in (-12, -4, 4, 12)]
LAYOUTS['fishery'] = {'base': FOOD_BASE,
 'swap': {FOOD_ERA + part + '.mdl': assembly for part, assembly in FISH_PARTS.items()},
 'drop': FOOD_ROOF + (FOOD_ERA + 'fp_main_building_big_sides.mdl',),
}


# Customs has a mod-owned warehouse layout. Keep its baseline as a literal source for repeatable generation.
LAYOUTS['customs'] = {'source': 'tools/industries/layout_sources/customs.lua',
 'swap': {'asset/industry/ind_shelter_01.mdl': [('asset/industry/wooden_shed_01.mdl', 0)],
          'asset/industry/ind_shelter_02.mdl': [('asset/industry/wooden_shed_01.mdl', 0)]},
 'drop': ('asset/construction/scaffolding/era_a_ladder.mdl', 'asset/construction/scaffolding/era_a_normal.mdl', 'asset/industry/wood_plates_01.mdl', 'asset/industry/wood_plates_02.mdl'),
}


# --- Lua table literals (strings, numbers and nested tables only, as the game's layout export writes them) ---

TOKEN = re.compile(r'\s*(?:(--[^\n]*)|("(?:[^"\\]|\\.)*")|([-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)|([A-Za-z_]\w*)|(\S))', re.S)


def parse(text):
	"""Parse one Lua table constructor into dicts (keyed fields) and lists (positional fields)."""
	tokens = []
	for comment, string, number, name, sym in TOKEN.findall(text):
		if string:
			tokens.append(('s', string[1:-1]))
		elif number:
			tokens.append(('n', float(number)))
		elif name:
			tokens.append(('id', name))
		elif sym:
			tokens.append(('p', sym))
	pos = 0

	def value():
		nonlocal pos
		kind, v = tokens[pos]
		pos += 1
		if (kind, v) != ('p', '{'):
			return v
		items, keyed = [], {}
		while tokens[pos] != ('p', '}'):
			if tokens[pos] == ('p', '['):
				key = tokens[pos + 1][1]
				pos += 4
				keyed[key] = value()
			elif tokens[pos][0] == 'id' and tokens[pos + 1] == ('p', '='):
				key = tokens[pos][1]
				pos += 2
				keyed[key] = value()
			else:
				items.append(value())
			if tokens[pos] == ('p', ','):
				pos += 1
		pos += 1
		return keyed if keyed else items

	return value()


def number(v):
	s = f'{v:.5f}'
	return '0.00000' if s == '-0.00000' else s


def inline(v):
	return '{ ' + ', '.join(inline(x) if isinstance(x, list) else number(x) for x in v) + ', }' if v else '{ }'


FIELDS = {'models', 'groups', 'curves', 'meshes'}


def write(v, depth=1):
	"""Write a parsed layout back in the export's style: tabs, one transform or curve per line."""
	pad = '\t' * depth
	if isinstance(v, dict):
		lines = ['{']
		for key in sorted(v):
			name = key if key in FIELDS else f'["{key}"]'
			lines.append(f'{pad}{name} = {write(v[key], depth + 1)},')
		return '\n'.join(lines + ['\t' * (depth - 1) + '}'])
	if v and all(isinstance(x, list) for x in v):
		return '\n'.join(['{'] + [f'{pad}{inline(x)},' for x in v] + ['\t' * (depth - 1) + '}'])
	return inline(v)


# --- Layout recipe ---

def transform(x, y, yaw=0.0, scale=(1, 1, 1), z=0.0):
	"""Column-major 4x4 transform: scale, then turn by yaw degrees about z, then move to (x, y, z)."""
	c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
	sx, sy, sz = scale
	return [c * sx, s * sx, 0, 0, -s * sy, c * sy, 0, 0, 0, 0, sz, 0, x, y, z, 1]


def mirror(m):
	"""Reflect a transform across the plane x = 0 as S*M*S, so models move and turn but keep their handedness."""
	m = list(m)
	for col in range(3):
		for row in range(3):
			if (row == 0) != (col == 0):
				m[col * 4 + row] = -m[col * 4 + row]
	m[12] = -m[12]
	return m


def inside(rect, x, y):
	x0, y0, x1, y1 = rect
	return x0 - 1e-6 <= x <= x1 + 1e-6 and y0 - 1e-6 <= y <= y1 + 1e-6


def grid(spec, rng):
	"""Yield transforms for one crop block, with a little position, turn and size variation per plant."""
	x0, y0, x1, y1 = spec['rect']
	dx, dy = spec['step']
	cols = int((x1 - x0) / dx + 1e-6) + 1
	count = int((y1 - y0) / dy + 1e-6) + 1
	ox = (x1 - x0 - (cols - 1) * dx) / 2
	oy = (y1 - y0 - (count - 1) * dy) / 2
	for i in range(cols):
		for j in range(count):
			y = y0 + oy + j * dy + (dy / 2 if spec['stagger'] and i % 2 else 0)
			if y > y1 + 1e-6:
				continue
			j1, j2 = (rng.uniform(-spec['jitter'], spec['jitter']) for _ in range(2))
			size = rng.uniform(.9, 1.1) if spec['spin'] else 1
			yaw = rng.uniform(0, 360) if spec['spin'] else 0
			yield transform(x0 + ox + i * dx + j1, y + j2, yaw, tuple(s * size for s in spec['scale']))


def multiply(a, b):
	"""Product of two column-major 4x4 transforms."""
	return [sum(a[k * 4 + row] * b[col * 4 + k] for k in range(4)) for col in range(4) for row in range(4)]


def centre(model):
	(x0, y0, _), (x1, y1, _) = bounding_box(model) or ((0, 0, 0), (0, 0, 0))
	return (x0 + x1) / 2, (y0 + y1) / 2


def replace(m, old, new):
	"""Yield (model, transform) for a swapped model. A plain name keeps the old origin. A part (name, yaw[, dx, dy]),
	or a list of parts (empty drops the model), puts each part's footprint centre on the old model's
	(or at its origin, see at()), shifted dx/dy along the old model's
	own axes and turned by yaw degrees, so buildings with other origins and sizes line up."""
	if isinstance(new, str):
		yield new, m
		return
	for model, yaw, *shift in ([new] if new and isinstance(new[0], str) else new):
		dx, dy, *origin = shift or (0, 0)
		ox, oy = (0, 0) if origin else centre(old)
		nx, ny = centre(model)
		yield model, multiply(multiply(m, transform(ox + dx, oy + dy, yaw)), transform(-nx, -ny))


def build(name, recipe, stock):
	"""Apply a recipe to every level of a stock layout and return the new generated data."""
	data = parse(stock)
	rng = random.Random(name)
	clear = recipe.get('clear', ())
	swap = recipe.get('swap', {})
	keep = lambda m: not any(inside(r, m[12], m[13]) for r in clear)
	for key in sorted(k for k in data if k.startswith('level')):
		level, number = data[key], int(key[5:])
		models = {}
		for model, items in level.get('models', {}).items():
			if model in recipe.get('drop', ()):
				continue
			for m in filter(keep, items):
				for new, t in replace(m, model, swap.get(model, model)):
					models.setdefault(new, []).append(t)
		level['groups'] = {g: kept for g, items in level.get('groups', {}).items() if (kept := [m for m in items if keep(m)])}
		for spec in recipe.get('rows', ()):
			models.setdefault(spec['model'], []).extend(grid(spec, rng))
		for model, x, y, yaw, *levels in recipe.get('add', ()):
			if not levels or number in levels[0]:
				models.setdefault(model, []).append(transform(x, y, yaw))
		if recipe.get('mirror'):
			models = {model: [mirror(m) for m in items] for model, items in models.items()}
			level['groups'] = {g: [mirror(m) for m in items] for g, items in level['groups'].items()}
		level['models'] = models
		if not level['groups']:
			del level['groups']
	return data


def render(data, out, level='level1'):
	"""Draw the lot, street, kept and added model footprints from their stock bounding boxes."""
	import colorsys
	import hashlib
	from PIL import Image, ImageDraw
	size, scale = 220, 4
	img = Image.new('RGB', (size * scale, size * scale), (235, 235, 225))
	draw = ImageDraw.Draw(img)
	point = lambda x, y: ((x + size / 2) * scale, (size / 2 - y) * scale)
	curves = data['static'].get('curves', {})
	for face in curves.get('ground_face', []):
		draw.polygon([point(p[0], p[1]) for p in face], fill=(215, 205, 180))
	for street in curves.get('street', []):
		draw.line([point(*street[0][:2]), point(*street[-1][:2])], fill=(90, 90, 90), width=6 * scale)
	items = [(model, m) for part in ('static', level) for model, ms in data[part].get('models', {}).items() for m in ms]
	boxes = {model: bounding_box(model) for model, _ in items}
	items.sort(key=lambda item: boxes[item[0]][1][2] if boxes[item[0]] else 0)
	for model, m in items:
		if not boxes[model] or model == 'industry/lane.mdl':
			continue
		(x0, y0, _), (x1, y1, _) = boxes[model]
		hue = int(hashlib.md5(model.encode()).hexdigest()[:4], 16) / 65535
		colour = (40, 130, 40) if model.startswith('tree/') else tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hue, .55, .8))
		corners = [point(m[12] + bx * m[0] + by * m[4], m[13] + bx * m[1] + by * m[5]) for bx, by in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
		flat = boxes[model][1][2] < .5  # ground markings and pools: outline only
		draw.polygon(corners, fill=None if flat else colour, outline=colour if flat else (30, 30, 30))
	for part in ('static', level):
		for items in data[part].get('groups', {}).values():
			for m in items:
				draw.ellipse([point(m[12] - 2, m[13] + 2), point(m[12] + 2, m[13] - 2)], fill=(60, 140, 60))
	img.resize((size * 3, size * 3), Image.LANCZOS).save(out)


MODELS = None


def bounding_box(model):
	text = ''
	try:
		text = MODELS.read('model/' + model).decode('utf8', 'replace')
	except KeyError:
		path = root / 'res/models/model' / model
		text = path.read_text(errors='replace') if path.is_file() else ''
	m = re.search(r'bbMax = \{([^}]*)\},\s*bbMin = \{([^}]*)\}', text)
	return ([float(v) for v in m.group(2).split(',')[:3]], [float(v) for v in m.group(1).split(',')[:3]]) if m else None


def main():
	global MODELS
	parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	parser.add_argument('--game-res', type=Path, default=DEFAULT_GAME_RES)
	parser.add_argument('--check', action='store_true', help='only report layouts that are out of date')
	parser.add_argument('--plan', type=Path, help='also write a plan PNG per layout into this folder')
	args = parser.parse_args()
	archive = args.game_res / 'construction/construction.zip'
	if not archive.is_file():
		parser.error('--game-res must contain construction/construction.zip')
	stale = []
	MODELS = ZipFile(args.game_res / 'models/model.zip')
	with ZipFile(archive) as constructions:
		for name, recipe in LAYOUTS.items():
			if 'source' in recipe:
				stock = (root / recipe['source']).read_text(encoding='utf8')
				stock = stock[stock.index('{'):]
			else:
				stock = GENERATED.search(constructions.read(recipe['base']).decode().replace('\r\n', '\n')).group(1)
				stock = stock[stock.index('{'):]
			data = build(name, recipe, stock)
			path = root / f'res/construction/industry/{name}.con'
			source = path.read_text(encoding='utf8')
			block = f'--Begin Generated\nlocal generatedData = {write(data)}\n--End Generated'
			updated = GENERATED.sub(lambda _: block, source, count=1)
			if updated != source:
				stale.append(path.relative_to(root).as_posix())
				if not args.check:
					path.write_text(updated, encoding='utf8', newline='\n')
			if args.plan:
				args.plan.mkdir(parents=True, exist_ok=True)
				for level in sorted(k for k in data if k.startswith('level')):
					render(data, args.plan / (f'{name}.png' if level == 'level1' and 'level2' not in data else f'{name}_{level}.png'), level)
	if args.check and stale:
		raise SystemExit('Out of date (run tools/industries/make_industry_layouts.py): ' + ', '.join(stale))
	print(('Out of date: ' if args.check else 'Updated: ') + (', '.join(stale) or 'none'))


if __name__ == '__main__':
	main()
