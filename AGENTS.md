# AGENTS

## Scope

- This root contains the editable Transport Fever 2 mod.
- The former `indonesia_fever_1.code-workspace` has been removed. Do not assume a sibling `base_game` checkout exists.
- Use the installed game and Workshop reference paths below as read-only sources unless the user explicitly asks to modify them.

## IT Worklog Exclusion

- At the user's explicit request, do not record work on this project in the IT worklog. This repository-specific opt-out overrides automatic host-wide logging for this project and applies across sessions and agents.
- Do not create local worklog sessions, pending plans, queue entries, or Google Sheets rows for project work, including implementation, maintenance, validation, commits, and pushes.
- Preserve existing historical worklog records. Do not delete or change them unless the user explicitly requests it.
- Record a task only if the user explicitly requests logging for that task or revokes this project-wide exclusion.

## Paths on This Host

Verified on 31 October 2026. This host uses the Steam snap installation, not `~/.local/share/Steam`.

- Editable mod / Git root: `/home/tomylana93/snap/steam/common/.local/share/Steam/userdata/107500610/1066780/local/staging_area/indonesia_fever`
- Game installation: `/home/tomylana93/snap/steam/common/.local/share/Steam/steamapps/common/Transport Fever 2`
- Base-game resources: `/home/tomylana93/snap/steam/common/.local/share/Steam/steamapps/common/Transport Fever 2/res`
- Installed Yeol 2.21a reference: `/home/tomylana93/snap/steam/common/.local/share/Steam/steamapps/workshop/content/1066780/2799634962`
- Game log: `/home/tomylana93/snap/steam/common/.local/share/Steam/userdata/107500610/1066780/local/crash_dump/stdout.txt`

Verify paths before using them after a Steam move or reinstall. The similarly named sibling `indonesia_industries_fever_1` and `/home/tomylana93/projects/staging/indonesia-industries-fever` are separate directories, not this Git root. Confirm the working directory and origin `https://github.com/tomylana93/indonesia_fever.git` before edits.

Stock models, meshes, materials, and some construction/texture resources are packaged in ZIP archives under the game's `res` directory, including `models/model.zip`, `models/mesh.zip`, `models/material.zip`, and `construction/construction.zip`. A missing loose file does not mean an asset is missing. Inspect archives read-only with Python `zipfile` or `unzip -l`; do not extract over the installation.

## Project Map

- [mod.lua](mod.lua) defines mod metadata, settings UI, and runtime hooks.
- [strings.lua](strings.lua) stores the localization keys referenced through `_()`.
- [res/config/name2/indonesia/en](res/config/name2/indonesia/en/towns.lua) contains Indonesian town, street, and person name data.
- [res/scripts](res/scripts/indonesia_fever_vehicle_filter.lua) contains handwritten Lua helpers. Mod-owned modules use the `indonesia_fever_` prefix; `personnameutil.lua` retains its game-defined override name.
- [res/scripts/indonesia_fever_util.lua](res/scripts/indonesia_fever_util.lua) centralizes plain-table copying/equality and exact base-game filename filtering.
- [res/models](res/models/model/railroad/signal_path_c.mdl) contains signal assets and generated-looking model data.
- [res/construction/industry](res/construction/industry/palm_plantation.con) and [res/config/cargo_types](res/config/cargo_types/cpo.cargo.lua) define industry layouts, recipes, availability, and cargo.
- [res/scripts/indonesia_fever_callbacks.lua](res/scripts/indonesia_fever_callbacks.lua), [res/scripts/indonesia_fever_industries.lua](res/scripts/indonesia_fever_industries.lua), and [res/scripts/indonesia_fever_towns.lua](res/scripts/indonesia_fever_towns.lua) handle cargo compatibility, industry ownership, and town demand.
- [res/config/game_script/indonesia_fever_industry.lua](res/config/game_script/indonesia_fever_industry.lua) handles persistent runtime state.
- [res/config/game_script/indonesia_fever_naming.lua](res/config/game_script/indonesia_fever_naming.lua) names new stations and lines; its patterns live in [res/scripts/indonesia_fever_naming.lua](res/scripts/indonesia_fever_naming.lua).
- [make_industry_layouts.py](tools/industries/make_industry_layouts.py) generates the `--Begin Generated` layout block of the industries in its `LAYOUTS` (all 73 industries) from stock layouts in `construction.zip` and mod-owned customs/oil-refinery baselines in `tools/industries/layout_sources/`; edit the recipe and rerun, never the block. `check_industries.py` fails when a block is out of date.
- [INDUSTRIES.md](INDUSTRIES.md) records historical approximations, balance choices, compatibility limits, and open playtest gates.

## Working Rules

- Keep changes focused on this Git root. Do not edit the installed game, official mods, or Workshop reference to implement mod features.
- Preserve the existing style in each Lua file. Handwritten files here typically use `function data()` entrypoints, table returns, and tabs for indentation.
- When adding or renaming a mod parameter or UI label, update [mod.lua](mod.lua) and [strings.lua](strings.lua) together.
- Keep localization keys stable. Missing `_()` entries will break the mod UI at runtime.
- In [res/scripts/personnameutil.lua](res/scripts/personnameutil.lua), keep the fallback metatable behavior unless the task is explicitly about changing lookup behavior.
- In [res/scripts/indonesia_fever_vehicle_filter.lua](res/scripts/indonesia_fever_vehicle_filter.lua), keep path and filename matches exact. The filter should restrict base-game assets while allowing other mods through.
- Treat `.mdl`, `.msh`, `.ani`, and `.mtl` files as asset data. Only edit them for tasks that are explicitly about models or materials.

## Validation

- Tools and tests are grouped by feature: `tools/industries/`, `tools/roads/`, `tools/truck_station/`, `tools/road_depot/`, `tools/naming/` (each with its checker and generators; `tools/icons/` holds the shared glyphs), and `tests/industries.lua`, `tests/roads.lua`, `tests/truck_station.lua`, `tests/road_depot.lua`, `tests/naming.lua` on the shared harness `tests/lib.lua`.
- Run `python3 tools/industries/check_industries.py` for industry, cargo, asset, recipe, localization, vehicle, and script-state checks, `python3 tools/roads/check_roads.py` for streets and road resources, and `python3 tools/truck_station/check_truck_station.py` for the truck station hook, `python3 tools/road_depot/check_road_depot.py` for the road depot hook, and `python3 tools/naming/check_naming.py` for automatic station and line names. They use the verified Steam snap game-resource path by default.
- For another installation, pass `--game-res '/absolute/path/Transport Fever 2/res'`. The runner needs Python 3 and a Lua 5.3/5.4 shared library.
- These are offline checks against installed game resources, not native-engine acceptance. No separate build, lint, or formatter is configured.
- Validate changes by loading the mod in Transport Fever 2 and smoke-testing the affected feature.
- For settings and localization work, verify that labels and tooltips load in the mod options UI.
- For name data, verify the Indonesian name set appears in map setup and person generation.
- For vehicle filters and wildlife spawning, verify behavior in-game after a reload.
- Use `rg` for loose mod/game scripts and inspect the stock ZIP archives for packaged assets. Search the installed Yeol reference only when comparing inherited behavior.
- Check the actual build in the game log or main menu. The last verified local build is 35924; do not infer future compatibility from this note.
- Native playtest and long-run economic balance remain open until evidence is recorded; preserve the checklist in [INDUSTRIES.md](INDUSTRIES.md).

## Wildlife Setting

- `spawn_animals` keeps its saved option indices: 0 = On (default), 1 = Off.
- Off adds a `loadModel` modifier (`callbacks.animalCallback`) that sets each animal model's `metadata.animal.config.density = 0`, the approach of the No Animals workshop mod (2130744464). Never change the global `game.config.animal.populationDensityMultiplier`: the engine asserts it is above zero and crashed on map load with both 0 and 1e-6 (game log, December 2026). It does not filter animal models or explicitly delete existing animals.
- On leaves the configured density unchanged so other mods can supply it. Apply option changes by reloading the game.
- Offline checks cover option values, exact vehicle filtering, shared utilities, and localization. In-game check (December 2026): with Off, a new map loads without crashing and no animals appear. Native-engine validation is still required for the option UI and existing-save state after the game-script filename change to `indonesia_fever_industry.lua`.

## Early Transport Timeline

- With `vehicle_set = 1` (Historical), `res/scripts/indonesia_fever_timeline.lua` sets roads and the road depot/shipyard to at least 1850, tracks/train depot/station/modules and rail signal/waypoint models (`models/model/railroad/` with `metadata.signal`) to at least 1867, and the tram depot to at least 1869. Street waypoints, bridges, tunnels and the stock `ASSET_TRACK` constructions (`yearFrom = -1`) are left unchanged. Later infrastructure dates stay intact.
- Vehicle dates must never be rewritten. The existing `indonesia_fever_vehicle_filter.lua` script owns both the whitelist and the timeline exclusion filter for stock and this mod's bundled powered rail vehicles introduced before 1867, trams before 1869, steam trams before 1881, and electric rail/tram vehicles introduced before the selected catenary dates. Other mods pass through. Wagons retain their stock dates and rely on the depot/locomotive gate.
- Rejected vehicles are hidden entirely, not delayed until the threshold. With the current whitelist and All regions, Baldwin (1871) and Horse Trolley Car (1871) are the first surviving locomotive and horse tram; individual regions can have longer gaps. Do not retime them to fill the gaps without user instructions.
- Ordinary roads stay available from 1850. The native road toolbar's tram-track toggle has no verified separate start-year setting and is not gated by this hook. Construction `tramTrack`/catenary parameters are gated; native UI acceptance remains open. Before 1869 no `tramTrack` param is offered, and the stock street station reads a missing `tramTrack` as electric (`cat = ""`), so the hook wraps `updateFn` of every gated construction to default a missing `tramTrack` to 0 (no tram track).
- `res/scripts/indonesia_fever_tram_depot.lua` gives the stock tram depot a matching purple menu card and the mod's era entrance streets, preserving stock lanes/catenary behavior. Generate both depot cards with `python tools/road_depot/make_depot_icons.py`; `tools/icons/street/tram-front.svg` is an original CC0 glyph.
- Validate with `python tools/road_depot/check_timeline.py --game-res <game-res>` as well as the existing feature checks. Native purchase menus, date transitions and existing saves still need testing. File-filter exclusions can affect existing vehicles in saves.
- Sources: [first railway service, KAI](https://www.kai.id/publikasi/artikel-berita/naik-kereta-menyusuri-sejarah-kai-heritage-week-ajak-jelajah-jejak-awal-rel-indonesia), [horse trams, Jakarta](https://smartcity.jakarta.go.id/blog/transportasi-jakarta-dari-masa-ke-masa/), [steam trams, ANRI](https://anri.go.id/download/naskah-sumber-arsip-seri-perkeretaapian-di-indonesia-1586394952). ANRI uses 1881 for steam trams; other histories use 1883 for the conversion/opening. Both exclude the stock 1877 Dampftram under this policy.

## Town Street Layout Setting

- `town_street_layout` keeps its saved option indices: 0 = Grid (default, stock 0 degrees), 1 = Slightly irregular (10 degrees), 2 = Organic (25 degrees).
- Non-grid options set both `game.config.townMajorStreetAngleRange` and `townInitialMajorStreetAngleRange` in `runFn`. The engine still builds blocks; this only randomizes main-street directions. The initial value applies when a town is first created (new maps); existing saves change only newly grown streets after a reload.
- Offline checks cover the option values and localization. In-game still required: town layout, intersections, and building growth on a new map with each option.

## Truck Station Hook

- [indonesia_fever_truck_station.lua](res/scripts/indonesia_fever_truck_station.lua) wraps the stock `station/street/modular_terminal.con` instead of copying it. It swaps the Era A ground fill and the access-road street types, removes the stock cargo lamps in Era A (lowered onto ground bays in later eras), and makes ground bays the Era A template default; stock platforms stay untouched so outer slots remain free for cargo-building modules. Fences and shelters were removed after an in-game review (December 2026).
- Access road option: Country or Town for each era of the mod's streets (old < 1925, early < 1945, mid < 1990, new), using `res/config/street/street_station/indonesia_fever_{country,town}[_one_way]_{old,early,mid,new}.lua`, generated by `tools/truck_station/make_station_roads.py` from `country_small_<era>` and `town_medium_<era>` so they blend with the game's roads; do not hand-edit them. Two-way roads keep the stock entrance cross-section (10 m + 2 x 4 m), one-way roads the stock one-way one (3 m + 2 x 3 m); Country roads are kerbless (`sidewalkHeight = 0`); Town roads keep a raised 0.3 m sidewalk like the stock walkway.
- Access road length option (20-100 m, default the stock 20 m) moves the outer, snapping end of each stock entrance street out along the street, leaving room for large cargo buildings by the road. Truck station templates also offer 0-6 platform columns a side and 10-100 m (stock 0-3 and 10-30 m).
- With Country access roads the stock raised walkway around the truck lanes (`pedestrian_era_*`) is swapped in place for flat copies in `res/models/model/station/road/indonesia_fever_walkway/` (same person lanes at ground level, no mesh), also generated by `tools/truck_station/make_truck_station_models.py`. Town access roads, passenger and mixed stations, and stations without the option keep it.
- [indonesia_fever_ground_bay.module](res/construction/station/street/indonesia_fever_ground_bay.module) is a `street_terminal_cargo` module for every era: stock lanes at ground level, no raised platform. Its models come from `tools/truck_station/make_truck_station_models.py` (stock models read from `model.zip`); do not hand-edit them. In a column mixing ground bays and stock platforms, ground bays close next to raised platforms and the hook adds the stock end cap (wall and cargo ramp) to the raised side; the two lane levels still do not join directly at that boundary.
- Stock street-station modules get the mod's card icons through `callbacks.moduleCallback` (`loadModule`), and the station templates through the construction hook: `tools/roads/make_street_icons.py` draws the entrance/exit cards, `tools/truck_station/make_station_icons.py` the platform, ground bay, building and template cards.
- `tools/truck_station/check_truck_station.py` runs `tests/truck_station.lua` on the stock terminal and modules from `construction.zip`, including cargo-lane continuity of ground bays. In-game still required: trucks use every access option in each era, cargo reaches ground bays, and the new icons show in the build and module menus.

## Bus and Tram Stops

- [indonesia_fever_bus_station.lua](res/scripts/indonesia_fever_bus_station.lua) owns passenger template and module icons, passenger availability, and shelter removal. The shared callbacks apply the passenger hook first and the truck hook second to the stock modular terminal.
- The modular passenger terminal, passenger platform module, and Era A passenger buildings unlock in 1912. Template indices stay in stock order because the stock builder uses them to select passenger or cargo platforms.
- The passenger module hook clears `yearTo` on Era A/B passenger buildings so they stay available into the modern era.
- The terminal finish hook removes Era A passenger shelter models from the appended platform decorations. The roadside Era A stop (`station/bus/small_old.mdl`) keeps its stock unlock and loses its shelter meshes through `callbacks.busStopCallback` (`loadModel`). Both retain the other stock platform or stop details.
- The truck station checker also covers availability, shelter models, terminal indices, and roadside stop meshes from `model.zip`. Verify menu availability and placement of both stops in-game.
- `tools/truck_station/make_station_icons.py` draws the Era A passenger template card with a raised platform and the roadside stop card with a bus stop sign. The roadside card uses the stock model's icon path under `res/textures/ui/models/station/bus/`.

## Road Depot Hook

- [indonesia_fever_road_depot.lua](res/scripts/indonesia_fever_road_depot.lua) wraps the stock `depot/road_depot_era_a.con` instead of copying it, so the build menu has one road depot. It replaced the former era A/B/C copies in `res/construction/depot/` (December 2026). Saves that contain the removed `road_depot_era_b.con` or `road_depot_era_c.con` depots need those depots rebuilt.
- The build year (`params.year`) picks the era: A before 1945, B before 1990, C after that. The era picks the entrance street (`street_depot/entrance_{old,mid,new}.lua`) and swaps the stock yard models in place: A has wooden barrels and no pallets or pallet jack; B has Era B scaffolding and `wooden_box_02`; C has no scaffolding, waste containers and cardboard boxes. The depot model, its lanes and the vehicle depot stay stock. A depot keeps the era it was built in.
- The stock depot model has one door per lane, and both play the same `open`/`close` animation. `vehicleDepot` has no per-door field, so a vehicle leaving also opens the entry door. Do not try to fix this in the hook.
- The menu card `res/textures/ui/construction/depot/indonesia_fever_road_depot*.tga` comes from `tools/road_depot/make_depot_icons.py` (depot street colour, station card layout); do not hand-edit it.
- In-game still required: one depot entry in the build menu with the new icon, the entrance street and yard clutter in each era, and buses and trucks entering and leaving.

## Truck Unload Stop Removed

- [indonesia_fever_station_filter.lua](res/scripts/indonesia_fever_station_filter.lua) is installed on every `runFn`. It adds a `model/other` file filter that rejects only the exact path `res/models/model/station/road/small_cargo.mdl`, the stock "Truck unload stop" roadside cargo stop (`streetTerminal.cargo = true`). The game therefore never loads that stop (December 2026). Station models fall under `model/other` in the stock `res/scripts/filefilterutil.lua`. Bus/tram stops, waypoints and other mods' files pass.
- Saves that already contain a truck unload stop can fail to load or lose those stops: remove the stops before enabling this version.
- Offline checks cover the exact path and its install from `mod.lua`. In-game still required: the stop is gone from the street station menu, and a new map loads without errors in the game log.

## Automatic Station, Line and Vehicle Names

- `auto_station_name`, `auto_line_name` and `auto_vehicle_name` keep their saved option indices: 0 = On (default), 1 = Off. `auto_name_existing`: 0 = No (default), 1 = Yes. `runFn` passes them to the game script as `game.config._IndonesiaFever_AutoStationName`, `_AutoLineName`, `_AutoVehicleName` and `_AutoNameExisting`.
- Name structure follows the game language: every pattern is an `autoname_*` key in [strings.lua](strings.lua) (`en` and `id`), resolved with `_()` in the GUI thread (`guiInit`) and sent to the engine thread. A language without an entry falls back to the English default in `DEFAULT_PATTERNS`, which must match the `en` strings.
- Stations: the kind comes from the construction `fileName` (`station/rail|street|water|air/`), the cargo flag and roadside (edge) stops without a construction; other station files keep their engine name. The place is the nearest town (within 5 km), the nearest industry for cargo rail/truck/harbour stations within 400 m, or the street for roadside stops. A taken name adds the compass direction from the town centre (centre within 250 m), then a number. The name goes to the station group, its stations and a single-station construction, once.
- Lines: mode label, per-mode number (saved counters), the first stop and the stop farthest from it. Mode comes from line vehicles' carrier, else from stop station kinds (trams count as buses until a vehicle runs). Auto-named lines follow stop changes; a mode change takes a new number. Lines are listed with `api.engine.system.lineSystem.getLines()`: with only the `getEntities` `LINE` search new lines kept `Line 1` in a native test, and with the line system they were named (December 2026). The game log prints the line count once per change.
- Vehicles: `autoname_vehicle` (`%1 %2-%3`) gives mode label, line number and a two-digit number on the line, e.g. `Truck 1-03`. Only vehicles on lines with an automatic number are named; vehicles without a line keep their name. Numbers count up per line and are not reused; a vehicle moved to another line takes the next number there. Vehicle entries are dropped only once the entity is gone. Vehicles have their own first run (`vehiclesInitialized`), so in saves from before this setting existing line vehicles are only recorded unless `auto_name_existing` is Yes.
- A name the player changed is never overwritten (entry locked once the name differs from the confirmed automatic name). On the first run in a save, existing stations and lines are only recorded unless `auto_name_existing` is Yes; entities created while a setting is Off stay unnamed. Station entries store their position, so a reused entity id far away counts as new.
- API: the stock-verified `game.interface` calls (`getEntities`, `getEntity`, `getTowns`, `setName`, `sendScriptEvent`, `builder.apply` events) carry the logic. `api.engine` calls (station-to-construction map, line component stops, line vehicles' carrier, street NAME component) are tried under `pcall` with `game.interface` fallbacks, and a failure is printed once to the game log as `Indonesia Fever naming: ... failed`.
- `tests/naming.lua` covers patterns, localization, settings and the game script on a stand-in map. In-game still required: names appear for each station kind, line mode and line vehicle in both languages, roadside stops pick up street names, player renames stick, existing saves keep their names, and the game log has no naming failures.
