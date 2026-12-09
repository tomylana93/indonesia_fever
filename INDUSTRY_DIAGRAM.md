# Diagram industri Indonesia Fever

Diagram ini dibuat dari resep `res/construction/industry/*.con` (stok, `rule.input`, `rule.output`) dan kebutuhan kota di `res/scripts/indonesia_fever_towns.lua`. Angka di bawah nama industri adalah tahun ketersediaan. Kotak bergaris putus-putus adalah industri dari kelompok lain. Takaran per siklus ada di tabel di bawah tiap diagram dan di [INDUSTRIES.md](INDUSTRIES.md).

`customs` (Bea cukai) tidak punya resep dan tidak digambar.

## Pertanian, pangan dan tekstil

Pangan dari padi, ternak, ikan dan sawit; serat untuk tekstil; barang komersial untuk kota.

```mermaid
flowchart LR
  n_farm["Perkebunan Rakyat<br/><small>1850–1901</small>"]
  n_crop_farm["Sawah dan Ladang<br/><small>1900</small>"]
  n_sheep_farm["Peternakan Domba<br/><small>1900</small>"]
  n_fishery["Tambak Ikan<br/><small>1850</small>"]
  n_slaugtherhouse["Rumah Potong Hewan<br/><small>1850</small>"]
  n_food_processing_plant["Pabrik Makanan<br/><small>1850</small>"]
  n_palm_plantation["Perkebunan Kelapa Sawit<br/><small>1911</small>"]
  n_cooking_oil_plant["Pabrik Minyak Goreng<br/><small>1911</small>"]
  n_biodiesel_refinery["Pabrik Biodiesel<br/><small>2006</small>"]
  n_flax_farm["Perkebunan Serat<br/><small>1850</small>"]
  n_textile_mill["Pabrik Tekstil<br/><small>1850</small>"]
  n_modern_textile_mill["Pabrik Tekstil Modern<br/><small>1950</small>"]
  n_canning_factory["Pabrik Makanan Kaleng<br/><small>1910</small>"]
  n_early_goods_factory["Distribusi Barang Konsumen<br/><small>1850–1900</small>"]
  n_goods_factory["Distribusi Barang Konsumen<br/><small>1900</small>"]
  n_aluminium_smelter["Peleburan Aluminium"]:::ext
  n_car_factory["Pabrik Mobil"]:::ext
  n_cotton_emperium["Gudang Impor"]:::ext
  n_glass_factory["Pabrik Kaca"]:::ext
  n_kota["Kota"]:::ext
  n_modern_industry_park["Kawasan Industri Mekanis"]:::ext
  n_nylon_factory["Pabrik Nilon"]:::ext
  n_recycling_center["Pusat Daur Ulang"]:::ext
  n_steel_mill["Pabrik Baja"]:::ext
  n_tin_smelter["Peleburan Timah"]:::ext
  n_tire_factory["Pabrik Ban"]:::ext
  n_aluminium_smelter -- "Aluminium" --> n_canning_factory
  n_biodiesel_refinery -- "Bahan Bakar" --> n_aluminium_smelter
  n_biodiesel_refinery -- "Bahan Bakar" --> n_glass_factory
  n_biodiesel_refinery -- "Bahan Bakar" --> n_modern_industry_park
  n_biodiesel_refinery -- "Bahan Bakar" --> n_tire_factory
  n_canning_factory -- "Makanan Kaleng" --> n_goods_factory
  n_cooking_oil_plant -- "Makanan" --> n_early_goods_factory
  n_cooking_oil_plant -- "Makanan" --> n_goods_factory
  n_cotton_emperium -- "Serat Alam" --> n_textile_mill
  n_crop_farm -- "Pakan Ternak, Hasil Pertanian" --> n_fishery
  n_crop_farm -- "Hasil Pertanian" --> n_food_processing_plant
  n_crop_farm -- "Pakan Ternak" --> n_sheep_farm
  n_early_goods_factory -- "Barang Konsumen" --> n_kota
  n_farm -- "Pakan Ternak, Hasil Pertanian" --> n_fishery
  n_farm -- "Hasil Pertanian, Susu" --> n_food_processing_plant
  n_farm -- "Wol" --> n_modern_textile_mill
  n_farm -- "Pakan Ternak" --> n_sheep_farm
  n_farm -- "Ternak" --> n_slaugtherhouse
  n_farm -- "Wol" --> n_textile_mill
  n_fishery -- "Ikan" --> n_canning_factory
  n_fishery -- "Ikan" --> n_food_processing_plant
  n_flax_farm -- "Serat Alam" --> n_textile_mill
  n_food_processing_plant -- "Makanan" --> n_early_goods_factory
  n_food_processing_plant -- "Makanan" --> n_goods_factory
  n_goods_factory -- "Barang Konsumen" --> n_kota
  n_modern_textile_mill -- "Kain" --> n_car_factory
  n_modern_textile_mill -- "Kain" --> n_early_goods_factory
  n_modern_textile_mill -- "Kain" --> n_goods_factory
  n_nylon_factory -- "Serat Sintetis" --> n_modern_textile_mill
  n_palm_plantation -- "Minyak Sawit Mentah (CPO)" --> n_biodiesel_refinery
  n_palm_plantation -- "Minyak Sawit Mentah (CPO)" --> n_cooking_oil_plant
  n_recycling_center -- "Baja" --> n_canning_factory
  n_sheep_farm -- "Susu" --> n_food_processing_plant
  n_sheep_farm -- "Wol" --> n_modern_textile_mill
  n_sheep_farm -- "Ternak" --> n_slaugtherhouse
  n_sheep_farm -- "Wol" --> n_textile_mill
  n_slaugtherhouse -- "Daging" --> n_canning_factory
  n_slaugtherhouse -- "Daging" --> n_food_processing_plant
  n_slaugtherhouse -- "Kulit" --> n_modern_textile_mill
  n_slaugtherhouse -- "Kulit" --> n_textile_mill
  n_steel_mill -- "Baja" --> n_canning_factory
  n_textile_mill -- "Kain" --> n_car_factory
  n_textile_mill -- "Kain" --> n_early_goods_factory
  n_textile_mill -- "Kain" --> n_goods_factory
  n_tin_smelter -- "Timah" --> n_canning_factory
  classDef ext stroke-dasharray: 4 3,fill:#f4f4f4,color:#555
```

| Industri | Tahun | Resep per siklus | Kapasitas |
| --- | --- | --- | --- |
| Perkebunan Rakyat (`farm`) | 1850–1901 | tanpa input → 1 Pakan Ternak, 3 Hasil Pertanian, 1 Ternak, 1 Susu, 1 Wol | 25 |
| Sawah dan Ladang (`crop_farm`) | 1900 | tanpa input → 1 Pakan Ternak, 3 Hasil Pertanian | 100 |
| Peternakan Domba (`sheep_farm`) | 1900 | 1 Pakan Ternak → 2 Ternak, 2 Susu, 1 Wol | 100 |
| Tambak Ikan (`fishery`) | 1850 | 1 Hasil Pertanian ATAU 1 Pakan Ternak → 2 Ikan | 100 |
| Rumah Potong Hewan (`slaugtherhouse`) | 1850 | 1 Ternak → 1 Kulit, 1 Daging | 150 |
| Pabrik Makanan (`food_processing_plant`) | 1850 | 2 Hasil Pertanian ATAU 1 Hasil Pertanian + 1 Susu ATAU 2 Daging ATAU 2 Ikan → 2 Makanan | 100 |
| Perkebunan Kelapa Sawit (`palm_plantation`) | 1911 | tanpa input → 1 Minyak Sawit Mentah (CPO) | 100 |
| Pabrik Minyak Goreng (`cooking_oil_plant`) | 1911 | 1 Minyak Sawit Mentah (CPO) → 1 Makanan | 100 |
| Pabrik Biodiesel (`biodiesel_refinery`) | 2006 | 2 Minyak Sawit Mentah (CPO) → 1 Bahan Bakar | 100 |
| Perkebunan Serat (`flax_farm`) | 1850 | tanpa input → 1 Serat Alam | 100 |
| Pabrik Tekstil (`textile_mill`) | 1850 | 1 Wol ATAU 1 Serat Alam ATAU 1 Kulit → 1 Kain | 120 |
| Pabrik Tekstil Modern (`modern_textile_mill`) | 1950 | 1 Wol ATAU 1 Serat Sintetis ATAU 1 Kulit → 1 Kain | 180 |
| Pabrik Makanan Kaleng (`canning_factory`) | 1910 | 2 Ikan + 1 Baja + 1 Timah ATAU 2 Daging + 1 Baja + 1 Timah ATAU 2 Ikan + 1 Aluminium ATAU 2 Daging + 1 Aluminium → 2 Makanan Kaleng | 100 |
| Distribusi Barang Konsumen (`early_goods_factory`) | 1850–1900 | 1 Makanan + 1 Kain → 2 Barang Konsumen | 100 |
| Distribusi Barang Konsumen (`goods_factory`) | 1900 | 1 Makanan + 1 Kain ATAU 1 Makanan Kaleng + 1 Kain → 2 Barang Konsumen | 100 |

## Perkebunan ekspor dan kretek

Komoditas Tanam Paksa dan perkebunan swasta.

```mermaid
flowchart LR
  n_coffee_plantation["Perkebunan Kopi<br/><small>1850</small>"]
  n_tea_plantation["Perkebunan Teh<br/><small>1870</small>"]
  n_sugarcane_plantation["Perkebunan Tebu<br/><small>1850</small>"]
  n_tobacco_plantation["Perkebunan Tembakau<br/><small>1863</small>"]
  n_sugar_mill["Pabrik Gula<br/><small>1850</small>"]
  n_kretek_factory["Pabrik Rokok Kretek<br/><small>1906</small>"]
  n_commodity_export["Gudang Ekspor Hasil Bumi<br/><small>1850</small>"]
  n_kota["Kota"]:::ext
  n_paper_mill["Pabrik Kertas"]:::ext
  n_recycling_center["Pusat Daur Ulang"]:::ext
  n_coffee_plantation -- "Kopi" --> n_commodity_export
  n_kretek_factory -- "Barang Konsumen" --> n_kota
  n_paper_mill -- "Kertas" --> n_kretek_factory
  n_recycling_center -- "Kertas" --> n_kretek_factory
  n_sugar_mill -- "Gula" --> n_commodity_export
  n_sugarcane_plantation -- "Tebu" --> n_sugar_mill
  n_tea_plantation -- "Teh" --> n_commodity_export
  n_tobacco_plantation -- "Tembakau" --> n_commodity_export
  n_tobacco_plantation -- "Tembakau" --> n_kretek_factory
  classDef ext stroke-dasharray: 4 3,fill:#f4f4f4,color:#555
```

| Industri | Tahun | Resep per siklus | Kapasitas |
| --- | --- | --- | --- |
| Perkebunan Kopi (`coffee_plantation`) | 1850 | tanpa input → 1 Kopi | 100 |
| Perkebunan Teh (`tea_plantation`) | 1870 | tanpa input → 1 Teh | 100 |
| Perkebunan Tebu (`sugarcane_plantation`) | 1850 | tanpa input → 2 Tebu | 100 |
| Perkebunan Tembakau (`tobacco_plantation`) | 1863 | tanpa input → 1 Tembakau | 100 |
| Pabrik Gula (`sugar_mill`) | 1850 | 2 Tebu → 1 Gula | 100 |
| Pabrik Rokok Kretek (`kretek_factory`) | 1906 | 2 Tembakau ATAU 1 Tembakau + 1 Kertas → 2 Barang Konsumen | 100 |
| Gudang Ekspor Hasil Bumi (`commodity_export`) | 1850 | 1 Kopi ATAU 1 Teh ATAU 1 Gula ATAU 1 Tembakau → diserap (tujuan akhir) | 200 |

## Kayu, bahan bangunan dan konstruksi

Bahan bangunan tradisional sejak 1850 dan modern sejak 1910.

```mermaid
flowchart LR
  n_forest["Hutan Produksi<br/><small>1850</small>"]
  n_saw_mill["Penggergajian Kayu<br/><small>1850</small>"]
  n_paper_mill["Pabrik Kertas<br/><small>1850</small>"]
  n_quarry["Tambang Batu<br/><small>1850</small>"]
  n_clay_pit["Tambang Tanah Liat<br/><small>1850</small>"]
  n_brick_works["Pabrik Batu Bata<br/><small>1850</small>"]
  n_limestone_quarry["Tambang Batu Kapur<br/><small>1910</small>"]
  n_sand_pit["Tambang Pasir<br/><small>1910</small>"]
  n_cement_plant["Pabrik Semen<br/><small>1910</small>"]
  n_concrete_factory["Pabrik Beton<br/><small>1910</small>"]
  n_glass_factory["Pabrik Kaca<br/><small>1910</small>"]
  n_construction_material["Pabrik Bahan Bangunan<br/><small>1850</small>"]
  n_construction_material_ii["Pabrik Bahan Bangunan Modern<br/><small>1910</small>"]
  n_tools_factory["Pabrik Perkakas<br/><small>1850</small>"]
  n_chemical_plant["Pemasok Material<br/><small>1850</small>"]
  n_biodiesel_refinery["Pabrik Biodiesel"]:::ext
  n_car_factory["Pabrik Mobil"]:::ext
  n_coal_mine["Tambang Batubara"]:::ext
  n_electronics_factory["Pabrik Komponen Elektronik"]:::ext
  n_fuel_refinery["Kilang BBM"]:::ext
  n_kota["Kota"]:::ext
  n_kretek_factory["Pabrik Rokok Kretek"]:::ext
  n_printed_press["Percetakan"]:::ext
  n_recycling_center["Pusat Daur Ulang"]:::ext
  n_steel_mill["Pabrik Baja"]:::ext
  n_biodiesel_refinery -- "Bahan Bakar" --> n_glass_factory
  n_brick_works -- "Batu Bata" --> n_construction_material
  n_cement_plant -- "Semen" --> n_concrete_factory
  n_chemical_plant -- "Barang Industri" --> n_kota
  n_clay_pit -- "Tanah Liat" --> n_brick_works
  n_clay_pit -- "Tanah Liat" --> n_cement_plant
  n_coal_mine -- "Batubara" --> n_brick_works
  n_coal_mine -- "Batubara" --> n_cement_plant
  n_concrete_factory -- "Beton" --> n_construction_material_ii
  n_construction_material -- "Bahan Bangunan" --> n_chemical_plant
  n_construction_material_ii -- "Bahan Bangunan" --> n_chemical_plant
  n_forest -- "Kayu Gelondongan" --> n_paper_mill
  n_forest -- "Kayu Gelondongan" --> n_saw_mill
  n_fuel_refinery -- "Bahan Bakar" --> n_glass_factory
  n_glass_factory -- "Kaca" --> n_car_factory
  n_glass_factory -- "Kaca" --> n_construction_material_ii
  n_limestone_quarry -- "Batu Kapur" --> n_cement_plant
  n_paper_mill -- "Kertas" --> n_kretek_factory
  n_paper_mill -- "Kertas" --> n_printed_press
  n_quarry -- "Batu" --> n_concrete_factory
  n_quarry -- "Batu" --> n_construction_material
  n_recycling_center -- "Kaca, Baja" --> n_construction_material_ii
  n_recycling_center -- "Baja" --> n_tools_factory
  n_sand_pit -- "Pasir" --> n_concrete_factory
  n_sand_pit -- "Pasir" --> n_electronics_factory
  n_sand_pit -- "Pasir" --> n_glass_factory
  n_saw_mill -- "Papan Kayu" --> n_construction_material
  n_saw_mill -- "Papan Kayu" --> n_tools_factory
  n_steel_mill -- "Baja" --> n_construction_material_ii
  n_steel_mill -- "Baja" --> n_tools_factory
  n_tools_factory -- "Perkakas" --> n_chemical_plant
  classDef ext stroke-dasharray: 4 3,fill:#f4f4f4,color:#555
```

| Industri | Tahun | Resep per siklus | Kapasitas |
| --- | --- | --- | --- |
| Hutan Produksi (`forest`) | 1850 | tanpa input → 1 Kayu Gelondongan | 200 |
| Penggergajian Kayu (`saw_mill`) | 1850 | 1 Kayu Gelondongan → 1 Papan Kayu | 200 |
| Pabrik Kertas (`paper_mill`) | 1850 | 1 Kayu Gelondongan → 1 Kertas | 100 |
| Tambang Batu (`quarry`) | 1850 | tanpa input → 1 Batu | 200 |
| Tambang Tanah Liat (`clay_pit`) | 1850 | tanpa input → 1 Tanah Liat | 200 |
| Pabrik Batu Bata (`brick_works`) | 1850 | 1 Tanah Liat + 1 Batubara → 1 Batu Bata | 50 |
| Tambang Batu Kapur (`limestone_quarry`) | 1910 | tanpa input → 1 Batu Kapur | 200 |
| Tambang Pasir (`sand_pit`) | 1910 | tanpa input → 1 Pasir | 200 |
| Pabrik Semen (`cement_plant`) | 1910 | 2 Batu Kapur + 1 Tanah Liat + 1 Batubara → 2 Semen | 100 |
| Pabrik Beton (`concrete_factory`) | 1910 | 1 Semen + 1 Pasir + 1 Batu → 2 Beton | 50 |
| Pabrik Kaca (`glass_factory`) | 1910 | 1 Pasir + 1 Bahan Bakar → 1 Kaca | 100 |
| Pabrik Bahan Bangunan (`construction_material`) | 1850 | 1 Batu + 1 Papan Kayu ATAU 1 Batu Bata + 1 Papan Kayu → 2 Bahan Bangunan | 100 |
| Pabrik Bahan Bangunan Modern (`construction_material_ii`) | 1910 | 1 Kaca + 1 Baja + 1 Beton → 3 Bahan Bangunan | 100 |
| Pabrik Perkakas (`tools_factory`) | 1850 | 1 Papan Kayu + 1 Baja → 2 Perkakas | 100 |
| Pemasok Material (`chemical_plant`) | 1850 | 1 Perkakas + 1 Bahan Bangunan → 2 Barang Industri | 100 |

## Tambang, logam dan mesin

Batubara, bijih dan logam untuk perkakas, mesin, mobil dan ekspor.

```mermaid
flowchart LR
  n_coal_mine["Tambang Batubara<br/><small>1850</small>"]
  n_iron_ore_mine["Tambang Bijih Besi<br/><small>1850</small>"]
  n_steel_mill["Pabrik Baja<br/><small>1850</small>"]
  n_tin_mine["Tambang Timah<br/><small>1850</small>"]
  n_tin_smelter["Peleburan Timah<br/><small>1850</small>"]
  n_nickel_mine["Tambang Nikel<br/><small>1978</small>"]
  n_nickel_smelter["Peleburan Nikel<br/><small>1978</small>"]
  n_copper_ore_mine["Tambang Bijih Tembaga<br/><small>1950</small>"]
  n_copper_mill["Peleburan Tembaga<br/><small>1950</small>"]
  n_bauxite_mine["Tambang Bauksit<br/><small>1935</small>"]
  n_aluminium_smelter["Peleburan Aluminium<br/><small>1982</small>"]
  n_machines_factory["Pabrik Mesin<br/><small>1900</small>"]
  n_modern_industry_park["Kawasan Industri Mekanis<br/><small>1900</small>"]
  n_tire_factory["Pabrik Ban<br/><small>1910</small>"]
  n_car_factory["Pabrik Mobil<br/><small>1910</small>"]
  n_cotton_emperium["Gudang Impor<br/><small>1910</small>"]
  n_export_building["Gudang Ekspor<br/><small>1850</small>"]
  n_appliances_factory["Pabrik Peralatan Rumah Tangga"]:::ext
  n_biodiesel_refinery["Pabrik Biodiesel"]:::ext
  n_brick_works["Pabrik Batu Bata"]:::ext
  n_canning_factory["Pabrik Makanan Kaleng"]:::ext
  n_cement_plant["Pabrik Semen"]:::ext
  n_computer_assembler["Pabrik Komputer"]:::ext
  n_construction_material_ii["Pabrik Bahan Bangunan Modern"]:::ext
  n_electronics_factory["Pabrik Komponen Elektronik"]:::ext
  n_fuel_refinery["Kilang BBM"]:::ext
  n_glass_factory["Pabrik Kaca"]:::ext
  n_kota["Kota"]:::ext
  n_modern_textile_mill["Pabrik Tekstil Modern"]:::ext
  n_multimedia_factory["Pabrik Multimedia"]:::ext
  n_oil_refinery["Kilang Minyak"]:::ext
  n_oil_well["Sumur Minyak"]:::ext
  n_recycling_center["Pusat Daur Ulang"]:::ext
  n_textile_mill["Pabrik Tekstil"]:::ext
  n_tools_factory["Pabrik Perkakas"]:::ext
  n_aluminium_smelter -- "Aluminium" --> n_canning_factory
  n_bauxite_mine -- "Bauksit" --> n_aluminium_smelter
  n_bauxite_mine -- "Bauksit" --> n_export_building
  n_biodiesel_refinery -- "Bahan Bakar" --> n_aluminium_smelter
  n_biodiesel_refinery -- "Bahan Bakar" --> n_modern_industry_park
  n_biodiesel_refinery -- "Bahan Bakar" --> n_tire_factory
  n_car_factory -- "Mobil" --> n_export_building
  n_car_factory -- "Mobil" --> n_kota
  n_coal_mine -- "Batubara" --> n_brick_works
  n_coal_mine -- "Batubara" --> n_cement_plant
  n_coal_mine -- "Batubara" --> n_copper_mill
  n_coal_mine -- "Batubara" --> n_nickel_smelter
  n_coal_mine -- "Batubara" --> n_steel_mill
  n_coal_mine -- "Batubara" --> n_tin_smelter
  n_copper_mill -- "Tembaga" --> n_appliances_factory
  n_copper_mill -- "Tembaga" --> n_electronics_factory
  n_copper_ore_mine -- "Bijih Tembaga" --> n_copper_mill
  n_cotton_emperium -- "Barang Transit" --> n_export_building
  n_cotton_emperium -- "Serat Alam" --> n_textile_mill
  n_cotton_emperium -- "Karet" --> n_tire_factory
  n_fuel_refinery -- "Bahan Bakar" --> n_aluminium_smelter
  n_fuel_refinery -- "Bahan Bakar" --> n_modern_industry_park
  n_fuel_refinery -- "Bahan Bakar" --> n_tire_factory
  n_glass_factory -- "Kaca" --> n_car_factory
  n_iron_ore_mine -- "Bijih Besi" --> n_steel_mill
  n_machines_factory -- "Mesin" --> n_car_factory
  n_machines_factory -- "Mesin" --> n_modern_industry_park
  n_modern_industry_park -- "Barang Mekanis" --> n_kota
  n_modern_textile_mill -- "Kain" --> n_car_factory
  n_nickel_mine -- "Bijih Nikel" --> n_nickel_smelter
  n_nickel_smelter -- "Nikel" --> n_machines_factory
  n_oil_refinery -- "Minyak Olahan" --> n_machines_factory
  n_oil_well -- "Minyak Mentah" --> n_export_building
  n_recycling_center -- "Kaca, Baja" --> n_car_factory
  n_recycling_center -- "Baja" --> n_machines_factory
  n_steel_mill -- "Baja" --> n_appliances_factory
  n_steel_mill -- "Baja" --> n_canning_factory
  n_steel_mill -- "Baja" --> n_car_factory
  n_steel_mill -- "Baja" --> n_computer_assembler
  n_steel_mill -- "Baja" --> n_construction_material_ii
  n_steel_mill -- "Baja" --> n_machines_factory
  n_steel_mill -- "Baja" --> n_multimedia_factory
  n_steel_mill -- "Baja" --> n_tools_factory
  n_textile_mill -- "Kain" --> n_car_factory
  n_tin_mine -- "Bijih Timah" --> n_tin_smelter
  n_tin_smelter -- "Timah" --> n_canning_factory
  n_tin_smelter -- "Timah" --> n_export_building
  n_tire_factory -- "Ban" --> n_car_factory
  classDef ext stroke-dasharray: 4 3,fill:#f4f4f4,color:#555
```

| Industri | Tahun | Resep per siklus | Kapasitas |
| --- | --- | --- | --- |
| Tambang Batubara (`coal_mine`) | 1850 | tanpa input → 1 Batubara | 200 |
| Tambang Bijih Besi (`iron_ore_mine`) | 1850 | tanpa input → 1 Bijih Besi | 200 |
| Pabrik Baja (`steel_mill`) | 1850 | 1 Bijih Besi + 1 Batubara → 1 Baja | 200 |
| Tambang Timah (`tin_mine`) | 1850 | tanpa input → 1 Bijih Timah | 200 |
| Peleburan Timah (`tin_smelter`) | 1850 | 1 Bijih Timah + 1 Batubara → 2 Timah | 200 |
| Tambang Nikel (`nickel_mine`) | 1978 | tanpa input → 1 Bijih Nikel | 200 |
| Peleburan Nikel (`nickel_smelter`) | 1978 | 2 Bijih Nikel + 1 Batubara → 1 Nikel | 100 |
| Tambang Bijih Tembaga (`copper_ore_mine`) | 1950 | tanpa input → 1 Bijih Tembaga | 200 |
| Peleburan Tembaga (`copper_mill`) | 1950 | 1 Bijih Tembaga + 1 Batubara → 2 Tembaga | 200 |
| Tambang Bauksit (`bauxite_mine`) | 1935 | tanpa input → 1 Bauksit | 200 |
| Peleburan Aluminium (`aluminium_smelter`) | 1982 | 1 Bauksit + 1 Bahan Bakar → 1 Aluminium | 200 |
| Pabrik Mesin (`machines_factory`) | 1900 | 1 Minyak Olahan + 1 Baja ATAU 1 Baja + 1 Nikel → 1 Mesin | 100 |
| Kawasan Industri Mekanis (`modern_industry_park`) | 1900 | 1 Mesin + 1 Bahan Bakar → 2 Barang Mekanis | 150 |
| Pabrik Ban (`tire_factory`) | 1910 | 1 Karet + 1 Bahan Bakar → 1 Ban | 100 |
| Pabrik Mobil (`car_factory`) | 1910 | 2 Baja + 1 Ban + 1 Kaca + 1 Mesin + 1 Kain → 1 Mobil | 50 |
| Gudang Impor (`cotton_emperium`) | 1910 | tanpa input → 1 Serat Alam, 1 Karet, 1 Barang Transit | 100 |
| Gudang Ekspor (`export_building`) | 1850 | 1 Barang Transit ATAU 1 Mobil ATAU 1 Timah ATAU 1 Bauksit ATAU 1 Minyak Mentah → diserap (tujuan akhir) | 100 |

## Minyak, kimia dan elektronik

Minyak bumi, plastik dan rantai barang elektronik.

```mermaid
flowchart LR
  n_oil_well["Sumur Minyak<br/><small>1885</small>"]
  n_oil_refinery["Kilang Minyak<br/><small>1900</small>"]
  n_fuel_refinery["Kilang BBM<br/><small>1900</small>"]
  n_industry_park["Pabrik Kimia<br/><small>1950</small>"]
  n_nylon_factory["Pabrik Nilon<br/><small>1950</small>"]
  n_electronics_factory["Pabrik Komponen Elektronik<br/><small>1950</small>"]
  n_appliances_factory["Pabrik Peralatan Rumah Tangga<br/><small>1950</small>"]
  n_multimedia_factory["Pabrik Multimedia<br/><small>1950</small>"]
  n_computer_assembler["Pabrik Komputer<br/><small>1980</small>"]
  n_devices_factory["Pabrik Perangkat Elektronik<br/><small>2000</small>"]
  n_modern_commercial_center["Pusat Perbelanjaan Modern<br/><small>1950</small>"]
  n_it_center["Pusat TI<br/><small>1980</small>"]
  n_aluminium_smelter["Peleburan Aluminium"]:::ext
  n_copper_mill["Peleburan Tembaga"]:::ext
  n_export_building["Gudang Ekspor"]:::ext
  n_glass_factory["Pabrik Kaca"]:::ext
  n_kota["Kota"]:::ext
  n_machines_factory["Pabrik Mesin"]:::ext
  n_modern_industry_park["Kawasan Industri Mekanis"]:::ext
  n_modern_textile_mill["Pabrik Tekstil Modern"]:::ext
  n_recycling_center["Pusat Daur Ulang"]:::ext
  n_sand_pit["Tambang Pasir"]:::ext
  n_steel_mill["Pabrik Baja"]:::ext
  n_tire_factory["Pabrik Ban"]:::ext
  n_appliances_factory -- "Peralatan Rumah Tangga (APPLIANCES)" --> n_modern_commercial_center
  n_computer_assembler -- "Komputer" --> n_it_center
  n_computer_assembler -- "Peralatan Rumah Tangga (APPLIANCES)" --> n_modern_commercial_center
  n_copper_mill -- "Tembaga" --> n_appliances_factory
  n_copper_mill -- "Tembaga" --> n_electronics_factory
  n_devices_factory -- "Perangkat Elektronik" --> n_kota
  n_electronics_factory -- "Komponen Elektronik" --> n_computer_assembler
  n_electronics_factory -- "Komponen Elektronik" --> n_devices_factory
  n_electronics_factory -- "Komponen Elektronik" --> n_multimedia_factory
  n_fuel_refinery -- "Bahan Bakar" --> n_aluminium_smelter
  n_fuel_refinery -- "Bahan Bakar" --> n_glass_factory
  n_fuel_refinery -- "Bahan Bakar" --> n_modern_industry_park
  n_fuel_refinery -- "Bahan Bakar" --> n_tire_factory
  n_industry_park -- "Plastik" --> n_appliances_factory
  n_industry_park -- "Plastik" --> n_computer_assembler
  n_industry_park -- "Plastik" --> n_devices_factory
  n_industry_park -- "Plastik" --> n_electronics_factory
  n_industry_park -- "Plastik" --> n_multimedia_factory
  n_it_center -- "Barang TI" --> n_kota
  n_modern_commercial_center -- "Peralatan Rumah Tangga (GOODS)" --> n_kota
  n_multimedia_factory -- "Multimedia" --> n_it_center
  n_multimedia_factory -- "Multimedia" --> n_modern_commercial_center
  n_nylon_factory -- "Serat Sintetis" --> n_modern_textile_mill
  n_oil_refinery -- "Minyak Olahan" --> n_fuel_refinery
  n_oil_refinery -- "Minyak Olahan" --> n_industry_park
  n_oil_refinery -- "Minyak Olahan" --> n_machines_factory
  n_oil_refinery -- "Minyak Olahan" --> n_nylon_factory
  n_oil_well -- "Minyak Mentah" --> n_export_building
  n_oil_well -- "Minyak Mentah" --> n_oil_refinery
  n_recycling_center -- "Plastik, Baja" --> n_appliances_factory
  n_recycling_center -- "Plastik, Baja" --> n_computer_assembler
  n_recycling_center -- "Plastik" --> n_devices_factory
  n_recycling_center -- "Plastik" --> n_electronics_factory
  n_recycling_center -- "Plastik, Baja" --> n_multimedia_factory
  n_sand_pit -- "Pasir" --> n_electronics_factory
  n_steel_mill -- "Baja" --> n_appliances_factory
  n_steel_mill -- "Baja" --> n_computer_assembler
  n_steel_mill -- "Baja" --> n_multimedia_factory
  classDef ext stroke-dasharray: 4 3,fill:#f4f4f4,color:#555
```

| Industri | Tahun | Resep per siklus | Kapasitas |
| --- | --- | --- | --- |
| Sumur Minyak (`oil_well`) | 1885 | tanpa input → 1 Minyak Mentah | 200 |
| Kilang Minyak (`oil_refinery`) | 1900 | 1 Minyak Mentah → 1 Minyak Olahan | 200 |
| Kilang BBM (`fuel_refinery`) | 1900 | 1 Minyak Olahan → 1 Bahan Bakar | 100 |
| Pabrik Kimia (`industry_park`) | 1950 | 1 Minyak Olahan → 1 Plastik | 100 |
| Pabrik Nilon (`nylon_factory`) | 1950 | 1 Minyak Olahan → 1 Serat Sintetis | 100 |
| Pabrik Komponen Elektronik (`electronics_factory`) | 1950 | 1 Plastik + 1 Pasir + 1 Tembaga → 1 Komponen Elektronik | 100 |
| Pabrik Peralatan Rumah Tangga (`appliances_factory`) | 1950 | 1 Baja + 1 Plastik + 1 Tembaga → 1 Peralatan Rumah Tangga (APPLIANCES) | 100 |
| Pabrik Multimedia (`multimedia_factory`) | 1950 | 1 Komponen Elektronik + 1 Plastik + 1 Baja → 1 Multimedia | 100 |
| Pabrik Komputer (`computer_assembler`) | 1980 | 1 Plastik + 1 Komponen Elektronik + 1 Baja → 1 Peralatan Rumah Tangga (APPLIANCES), 1 Komputer | 100 |
| Pabrik Perangkat Elektronik (`devices_factory`) | 2000 | 1 Plastik + 1 Komponen Elektronik → 1 Perangkat Elektronik | 100 |
| Pusat Perbelanjaan Modern (`modern_commercial_center`) | 1950 | 1 Peralatan Rumah Tangga (APPLIANCES) ATAU 1 Multimedia → 1 Peralatan Rumah Tangga (GOODS) | 100 |
| Pusat TI (`it_center`) | 1980 | 1 Komputer + 1 Multimedia → 2 Barang TI | 100 |

## Pos dan limbah

Surat dan sampah dari kota; daur ulang mengembalikan sebagian bahan.

```mermaid
flowchart LR
  n_printed_press["Percetakan<br/><small>1850</small>"]
  n_postal_sorting_center["Kantor Sortir Pos<br/><small>1850</small>"]
  n_incinerating_plant["Pembangkit Listrik Sampah<br/><small>1900</small>"]
  n_recycling_center["Pusat Daur Ulang<br/><small>1950</small>"]
  n_landfill["Tempat Pembuangan Akhir<br/><small>1850</small>"]
  n_bioremediation_center["Pengolahan Residu Limbah<br/><small>2020</small>"]
  n_appliances_factory["Pabrik Peralatan Rumah Tangga"]:::ext
  n_canning_factory["Pabrik Makanan Kaleng"]:::ext
  n_car_factory["Pabrik Mobil"]:::ext
  n_computer_assembler["Pabrik Komputer"]:::ext
  n_construction_material_ii["Pabrik Bahan Bangunan Modern"]:::ext
  n_devices_factory["Pabrik Perangkat Elektronik"]:::ext
  n_electronics_factory["Pabrik Komponen Elektronik"]:::ext
  n_kota["Kota"]:::ext
  n_kretek_factory["Pabrik Rokok Kretek"]:::ext
  n_machines_factory["Pabrik Mesin"]:::ext
  n_multimedia_factory["Pabrik Multimedia"]:::ext
  n_paper_mill["Pabrik Kertas"]:::ext
  n_tools_factory["Pabrik Perkakas"]:::ext
  n_incinerating_plant -- "Residu Sampah" --> n_bioremediation_center
  n_incinerating_plant -- "Residu Sampah" --> n_landfill
  n_kota -- "Sampah" --> n_incinerating_plant
  n_kota -- "Sampah" --> n_landfill
  n_kota -- "Surat Belum Tersortir" --> n_postal_sorting_center
  n_kota -- "Sampah" --> n_recycling_center
  n_paper_mill -- "Kertas" --> n_printed_press
  n_postal_sorting_center -- "Surat" --> n_kota
  n_printed_press -- "Surat Belum Tersortir" --> n_postal_sorting_center
  n_recycling_center -- "Plastik, Baja" --> n_appliances_factory
  n_recycling_center -- "Residu Sampah" --> n_bioremediation_center
  n_recycling_center -- "Baja" --> n_canning_factory
  n_recycling_center -- "Kaca, Baja" --> n_car_factory
  n_recycling_center -- "Plastik, Baja" --> n_computer_assembler
  n_recycling_center -- "Kaca, Baja" --> n_construction_material_ii
  n_recycling_center -- "Plastik" --> n_devices_factory
  n_recycling_center -- "Plastik" --> n_electronics_factory
  n_recycling_center -- "Kertas" --> n_kretek_factory
  n_recycling_center -- "Residu Sampah" --> n_landfill
  n_recycling_center -- "Baja" --> n_machines_factory
  n_recycling_center -- "Plastik, Baja" --> n_multimedia_factory
  n_recycling_center -- "Kertas" --> n_printed_press
  n_recycling_center -- "Baja" --> n_tools_factory
  classDef ext stroke-dasharray: 4 3,fill:#f4f4f4,color:#555
```

| Industri | Tahun | Resep per siklus | Kapasitas |
| --- | --- | --- | --- |
| Percetakan (`printed_press`) | 1850 | 1 Kertas → 1 Surat Belum Tersortir | 100 |
| Kantor Sortir Pos (`postal_sorting_center`) | 1850 | 1 Surat Belum Tersortir → 1 Surat | 200 |
| Pembangkit Listrik Sampah (`incinerating_plant`) | 1900 | 4 Sampah → 1 Residu Sampah | 100 |
| Pusat Daur Ulang (`recycling_center`) | 1950 | 8 Sampah → 1 Kaca, 1 Kertas, 1 Plastik, 1 Baja, 2 Residu Sampah | 100 |
| Tempat Pembuangan Akhir (`landfill`) | 1850 | 1 Sampah ATAU 1 Residu Sampah → diserap (tujuan akhir) | 200 |
| Pengolahan Residu Limbah (`bioremediation_center`) | 2020 | 4 Residu Sampah → diserap (tujuan akhir) | 50 |

## Kota

Kota meminta Barang Konsumen, Barang Industri, Barang Mekanis, Mobil, Peralatan Rumah Tangga (GOODS), Barang TI, Perangkat Elektronik, Surat (sesuai tahun dan populasi), serta menghasilkan Surat Belum Tersortir dan Sampah.
