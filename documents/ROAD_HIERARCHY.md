# Indonesia Fever Historical Road Overhaul

The five urban classes and five country classes cover 15–80 km/h. The four highway classes cover 40–100 km/h and are one-way per carriageway. Speed and building cost follow the approved gameplay tables. The inventory lists exact values, lane widths, materials and resource paths.

| First year | Roads added |
| --- | --- |
| 1850 | Stone town roads and dirt country roads, including neighborhood and plantation roads |
| 1925 | Early asphalt for local roads, collectors and arterials |
| 1945 | Conventional asphalt for classes XS through L |
| 1965 | Six-lane boulevard and main country arterial |
| 1978 | First-generation highway ramps and two- and three-lane carriageways |
| 1990 | Modern urban, country and highway roads |
| 2010 | Four-lane modern highway carriageway |

1925 anchors the early-asphalt unlock to colonial-era [Asbuton management](https://binamarga.pu.go.id/index.php/berita/pengenalan-jenis-dan-penggunaan-aspal-buton-untuk-perkerasan-jalan). The 1978 highway unlock follows [Jagorawi's opening](https://bpjt.pu.go.id/sejarah-jalan-tol/). The reconstruction, capacity and modernization cutovers are gameplay decisions. The existing optional BRT setting keeps its 2004 unlock.

## Construction and visuals

Country and urban two-way roads use persistent availability after their opening year. Existing non-highway one-way paths remain buildable. The newer XS roads, early asphalt and highways are excluded from automatic creation via `aiLock`. Existing road paths, lane counts and widths are kept for saves. Existing saved roads can receive the updated speed and visual material when reloaded. Dedicated depot entrances retain their three era ranges.

Costs are expressed per meter of a single segment. A two-carriageway highway needs both segments. Regular road prices use conventional asphalt as the baseline. Early-asphalt prices and the urban XS stone price follow the approved table, including the urban S early ratio of 0.90 and urban XS stone ratio of 0.75. Highway costs use their own series.

The earliest roads use authored compacted dirt and stone. The dirt retains stock wheel-rut overlays and uses a muted earth tone close to the gravel shoulders. The stone uses staggered blocks with a three-meter paving repeat. The four asphalt surfaces use fine aggregate and low-contrast tile wear, with stock world-space overlays providing broader variation. Early and mid-era urban sidewalks use concrete slabs, while modern urban sidewalks use staggered gray concrete pavers edged with alternating black and white curb paint. Raised kerbs have a painted face and both raised and flush sidewalks have a feathered painted top edge. Bina Marga lists [concrete paving blocks, stone and tiles as sidewalk materials](https://binamarga.pu.go.id/index.php/nspk/detail/skh-6936-perlengkapan-bangunan-pelengkap-dan-perlengkapan-jalan-serta-lingkungan).

The mod uses authored white zebra crossings, dashed lane lines and solid double centerlines in the stock paint slots. White edge lines run along paved collectors, arterials, boulevards and all highways, including single-lane ramps. Local and neighborhood streets, narrow rural roads, dirt and stone roads, and depot entrances retain unpainted edges. The road inventory lists the edge materials used on segments and at junctions. The old stone crossing overlay, stop lines, arrows, tram and bus overlays, shoulders and road furniture continue to use audited stock resources. The icons show the cross-section, markings and speed without dates. The mod uses the engine's traffic-side behavior.

The texture audit covers direct street materials, roadside model materials, terrain masks and their dirt and gravel maps, plus both sizes of every road icon. On build 35924 these resolve to 62 materials, 144 distinct textures and 102 menu icons. The 33 authored DDS maps total 2,495,720 bytes, down from 3,323,176 bytes for the previous 19-map set. Paving uses 512px BC1 albedo, 256px ATI2 normals and 128px BC1 metal/gloss/AO. Transparent paint uses BC3 and all authored DDS maps include a full mip chain. Icons use the stock dimensions with lossless RLE compression.

## Regeneration and validation

The Lua street resources are the source for the road inventory and icons. The vehicle inventory evaluates the actual Indonesia Fever filter and reads stock bus and truck model metadata. It describes stock purchase windows, speeds and weights, before mod-specific model overrides. In-game performance depends on loading, acceleration, grades, junctions and congestion.

Run from the project root with Python, Pillow, resvg-py and Lua 5.3 or 5.4. Pass the actual installation's resource directory when it differs from the Steam snap default.

```sh
python tools/roads/make_road_textures.py --game-res "<TF2>/res"
python tools/roads/make_street_icons.py
python tools/roads/make_road_report.py --game-res "<TF2>/res"
python tools/roads/check_roads.py --game-res "<TF2>/res"
python tools/industries/check_industries.py --game-res "<TF2>/res"
python tools/truck_station/check_truck_station.py --game-res "<TF2>/res"
```

Native checks on build 35924 are open. Start maps at the transition years to inspect AI road selection and industry connections. Check straight roads, slopes, intersections, depot joins and transitions between materials. Load a representative save with the previous road paths to verify routing and segment upgrades.
