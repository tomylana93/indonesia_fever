#!/usr/bin/env python3
"""Regenerate INDUSTRY_DIAGRAM.md from the mod's industry recipes; never start or edit the game."""
import argparse
import ctypes
import ctypes.util
import json
import os
import re
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--game-res', type=Path, default=Path.home() / 'snap/steam/common/.local/share/Steam/steamapps/common/Transport Fever 2/res')
parser.add_argument('--output', type=Path, default=root / 'INDUSTRY_DIAGRAM.md')
args = parser.parse_args()
base = args.game_res.resolve()
if not (base / 'scripts/industryutil.lua').is_file():
    parser.error('--game-res must contain the installed game scripts/industryutil.lua')
# Linux packages use lua5.x; Windows builds ship lua5x.dll.
library = next(filter(None, map(ctypes.util.find_library, ('lua5.4', 'lua54', 'lua5.3', 'lua53'))), None)
if not library:
    parser.error('Install a Lua 5.3/5.4 shared library to read the industry recipes')
lua = ctypes.CDLL(library)
lua.luaL_newstate.restype = ctypes.c_void_p
lua.luaL_openlibs.argtypes = [ctypes.c_void_p]
lua.luaL_loadstring.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
lua.lua_pcallk.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_ssize_t, ctypes.c_void_p]
lua.lua_tolstring.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_size_t)]
lua.lua_tolstring.restype = ctypes.c_char_p
lua.lua_close.argtypes = [ctypes.c_void_p]

# Run each industry's updateFn with the installed industryutil, as tests/industries.lua does,
# and return its stocks, recipe and availability as JSON.
DUMP = r'''
package.path = 'res/scripts/?.lua;' .. GAME_RES .. '/scripts/?.lua;' .. package.path
_ = function(v) return v end
orderedPairs = function(values)
	local keys = {}
	for key in pairs(values) do keys[#keys + 1] = key end
	table.sort(keys)
	local i = 0
	return function() i = i + 1; local key = keys[i]; if key then return key, values[key] end end
end
randomSeedFix = math.randomseed
local function q(s) return '"' .. tostring(s):gsub('\\', '\\\\'):gsub('"', '\\"') .. '"' end
local out = {}
for _, path in ipairs(INDUSTRY_FILES) do
	local env = setmetatable({}, { __index = _G })
	assert(loadfile(path, 't', env))()
	local con = env.data()
	local r = con.updateFn({ seed = 42, paramX = 0, paramY = 0, state = { groups = {} } })
	local stocks, inputs, outputs = {}, {}, {}
	for i, s in ipairs(r.stocks) do stocks[i] = q(s.cargoType) end
	for i, rec in ipairs(r.rule.input or {}) do
		local a = {}
		for j, n in ipairs(rec) do a[j] = tostring(n) end
		inputs[i] = '[' .. table.concat(a, ',') .. ']'
	end
	for k, v in pairs(r.rule.output or {}) do outputs[#outputs + 1] = q(k) .. ':' .. tostring(v) end
	local av = con.availability or {}
	out[#out + 1] = '{"file":' .. q(path:match('([^/]+)%.con$')) .. ',"name":' .. q(con.description and con.description.name or '') ..
		',"from":' .. tostring(av.yearFrom or 0) .. ',"to":' .. tostring(av.yearTo or 0) .. ',"cap":' .. tostring(r.rule.capacity or 0) ..
		',"stocks":[' .. table.concat(stocks, ',') .. '],"input":[' .. table.concat(inputs, ',') .. '],"output":{' .. table.concat(outputs, ',') .. '}}'
end
return '[' .. table.concat(out, ',') .. ']'
'''
files = sorted(p.relative_to(root).as_posix() for p in (root / 'res/construction/industry').glob('*.con'))
state = lua.luaL_newstate()
lua.luaL_openlibs(state)
os.chdir(root)
source = '\n'.join(['GAME_RES = ' + json.dumps(base.as_posix()), 'INDUSTRY_FILES = {' + ','.join(map(json.dumps, files)) + '}', DUMP]).encode()
try:
    code = lua.luaL_loadstring(state, source) or lua.lua_pcallk(state, 0, 1, 0, 0, None)
    result = lua.lua_tolstring(state, -1, None).decode()
    if code:
        raise SystemExit(result)
finally:
    lua.lua_close(state)
data = json.loads(result)

strings = (root / 'strings.lua').read_text(encoding='utf-8')
idlabels = dict(re.findall(r'\["([^"]+)"\]\s*=\s*"([^"]*)"', strings[strings.index('\tid = {'):]))
for d in data:
    d['name_id'] = idlabels.get(d['name'], d['name'])
cargo = {}
for f in (root / 'res/config/cargo_types').glob('*.lua'):
    text = f.read_text(encoding='utf-8')
    name = re.search(r'name = _\("([^"]+)"\)', text).group(1)
    cargo[re.search(r'id = "([^"]+)"', text).group(1)] = idlabels.get(name, name)
# Two cargos with one in-game name would be indistinguishable; show their IDs.
dup = {v for v, n in Counter(cargo.values()).items() if n > 1}
cargo = {k: f"{v} ({k})" if v in dup else v for k, v in cargo.items()}
ind = {d['file']: d for d in data}
TOWN = 'kota'
town_in = re.findall(r'cargo = "([A-Z_]+)"', (root / 'res/scripts/indonesia_fever_towns.lua').read_text(encoding='utf-8'))
# indonesia_fever_callbacks.lua adds MAIL demand and UNSORTED_MAIL/WASTE output to town buildings.
town_in.append('MAIL')
town_out = ['UNSORTED_MAIL', 'WASTE']
producers, consumers = {}, {}
for d in data:
    for c in d['output']: producers.setdefault(c, []).append(d['file'])
    for c in d['stocks']: consumers.setdefault(c, []).append(d['file'])
for c in town_out: producers.setdefault(c, []).append(TOWN)
for c in town_in: consumers.setdefault(c, []).append(TOWN)
def name(k):
    if k == TOWN: return 'Kota'
    d = ind[k]; return d['name_id']
def label(k):
    if k == TOWN: return 'Kota'
    d = ind[k]; yrs = str(d['from']) if d['from'] else '–'
    if d['to']: yrs += f"–{d['to']}"
    return f"{d['name_id']}<br/><small>{yrs}</small>"
groups = [
 ('Pertanian, pangan dan tekstil', 'Pangan dari padi, ternak, ikan dan sawit; serat untuk tekstil; barang komersial untuk kota.',
  ['farm', 'crop_farm', 'sheep_farm', 'fishery', 'slaugtherhouse', 'food_processing_plant', 'palm_plantation', 'cooking_oil_plant', 'biodiesel_refinery', 'flax_farm', 'textile_mill', 'modern_textile_mill', 'canning_factory', 'early_goods_factory', 'goods_factory']),
 ('Perkebunan ekspor dan kretek', 'Komoditas Tanam Paksa dan perkebunan swasta.',
  ['coffee_plantation', 'tea_plantation', 'sugarcane_plantation', 'tobacco_plantation', 'sugar_mill', 'kretek_factory', 'commodity_export']),
 ('Kayu, bahan bangunan dan konstruksi', 'Bahan bangunan tradisional sejak 1850 dan modern sejak 1910.',
  ['forest', 'saw_mill', 'paper_mill', 'quarry', 'clay_pit', 'brick_works', 'limestone_quarry', 'sand_pit', 'cement_plant', 'concrete_factory', 'glass_factory', 'construction_material', 'construction_material_ii', 'tools_factory', 'chemical_plant']),
 ('Tambang, logam dan mesin', 'Batubara, bijih dan logam untuk perkakas, mesin, mobil dan ekspor.',
  ['coal_mine', 'iron_ore_mine', 'steel_mill', 'tin_mine', 'tin_smelter', 'nickel_mine', 'nickel_smelter', 'copper_ore_mine', 'copper_mill', 'bauxite_mine', 'aluminium_smelter', 'machines_factory', 'modern_industry_park', 'tire_factory', 'car_factory', 'cotton_emperium', 'export_building']),
 ('Minyak, kimia dan elektronik', 'Minyak bumi, plastik dan rantai barang elektronik.',
  ['oil_well', 'oil_refinery', 'fuel_refinery', 'industry_park', 'nylon_factory', 'electronics_factory', 'appliances_factory', 'multimedia_factory', 'computer_assembler', 'devices_factory', 'modern_commercial_center', 'it_center']),
 ('Pos dan limbah', 'Surat dan sampah dari kota; daur ulang mengembalikan sebagian bahan.',
  ['printed_press', 'postal_sorting_center', 'incinerating_plant', 'recycling_center', 'landfill', 'bioremediation_center']),
]
listed = {k for g in groups for k in g[2]}
missing = set(ind) - listed - {'customs'}
unknown = listed - set(ind)
assert not unknown, f'groups name unknown industries: {sorted(unknown)}'
assert not missing, f'add these industries to a group: {sorted(missing)}'
def recipe(d):
    alts = []
    for rec in d['input']:
        parts = [f"{n} {cargo[d['stocks'][i]]}" for i, n in enumerate(rec) if n]
        if parts: alts.append(' + '.join(parts))
    left = ' ATAU '.join(alts) if alts else 'tanpa input'
    right = ', '.join(f"{n} {cargo[c]}" for c, n in sorted(d['output'].items())) or 'diserap (tujuan akhir)'
    return f"{left} → {right}"
lines = ['# Diagram industri Indonesia Fever', '',
 'Diagram ini dibuat dari resep `res/construction/industry/*.con` (stok, `rule.input`, `rule.output`) dan kebutuhan kota di `res/scripts/indonesia_fever_towns.lua`. Angka di bawah nama industri adalah tahun ketersediaan. Kotak bergaris putus-putus adalah industri dari kelompok lain. Takaran per siklus ada di tabel di bawah tiap diagram dan di [INDUSTRIES.md](INDUSTRIES.md). Setelah mengubah resep, buat ulang dengan `python3 tools/make_industry_diagram.py`.', '',
 '`customs` (Bea cukai) tidak punya resep dan tidak digambar.', '']
nid = lambda k: 'n_' + k
for title, desc, members in groups:
    m = set(members); ext = set(); edges = {}
    for k in members + ([TOWN] if False else []):
        d = ind[k]
        for c in d['stocks']:
            for p in producers.get(c, []):
                if p != k:
                    edges.setdefault((p, k), []).append(c)
                    if p not in m: ext.add(p)
        for c in d['output']:
            for q in consumers.get(c, []):
                if q not in m and q != k:
                    edges.setdefault((k, q), []).append(c); ext.add(q)
    lines += [f'## {title}', '', desc, '', '```mermaid', 'flowchart LR']
    for k in members: lines.append(f'  {nid(k)}["{label(k)}"]')
    for k in sorted(ext): lines.append(f'  {nid(k)}["{name(k)}"]:::ext')
    for (a, b), cs in sorted(edges.items()):
        lines.append(f'  {nid(a)} -- "{", ".join(cargo[c] for c in sorted(set(cs)))}" --> {nid(b)}')
    lines += ['  classDef ext stroke-dasharray: 4 3,fill:#f4f4f4,color:#555', '```', '',
              '| Industri | Tahun | Resep per siklus | Kapasitas |', '| --- | --- | --- | --- |']
    for k in members:
        d = ind[k]; yrs = f"{d['from']}" + (f"–{d['to']}" if d['to'] else '')
        lines.append(f"| {d['name_id']} (`{k}`) | {yrs} | {recipe(d)} | {d['cap']} |")
    lines.append('')
lines += ['## Kota', '', 'Kota meminta ' + ', '.join(cargo[c] for c in town_in) + ' (sesuai tahun dan populasi), serta menghasilkan ' + ' dan '.join(cargo[c] for c in town_out) + '.', '']
args.output.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
print(f'{args.output}: {len(data)} industries')
