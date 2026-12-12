# Industri Indonesia: catatan implementasi dan validasi

Status 12 Desember 2026: implementasi lokal dengan uji penempatan native dan pemeriksaan visual per kategori. Playtest transport dan ekonomi jangka panjang masih terbuka. Target adalah Transport Fever 2 **35924**, sesuai log game terpasang dan build stabil teratas pada [release notes resmi](https://wiki.transportfever2.com/doku.php?id=releasenotes). Tidak ditujukan untuk Transport Fever 3.

## Cara memakai

Gunakan Indonesia Fever sebagai **pengganti** sistem industri Yeol, bukan memuat keduanya bersamaan. Aset industri yang dibutuhkan telah disertakan atau mengacu ke game utama. Workshop Yeol dan Legacy Vehicle Pack tidak diperlukan untuk referensi aset industri yang diperiksa.

Mulai map baru dengan industri yang dihasilkan setelah mod aktif. Jangan menambahkan overhaul ini ke save vanilla atau Yeol lalu menganggap rantai/kebutuhan kotanya otomatis dapat dikonversi. Untuk melanjutkan save pengembangan Indonesia Fever sebelumnya, simpan salinan save terlebih dahulu; layout tidak dibangun ulang otomatis, dan penerapan resep pada bangunan lama perlu diuji di game. Perubahan tahun ketersediaan mengatur penempatan industri baru, bukan menghapus bangunan lama.

Kemunculan kota industri **nonaktif secara bawaan**. Jika diaktifkan, maksimal tiga kota kecil baru, minimal 2 km dari kota yang ada, di dekat pabrik yang telah berkembang. Kebutuhan kota diperbarui bertahap, maksimal 20 kota per tick, dengan histeresis populasi 25 agar tidak berganti terus di ambang batas. Kota kecil tetap menerima barang komersial dan industri.

## Era dan rantai utama

Diagram alur kargo antarindustri ada di [INDUSTRY_DIAGRAM.md](INDUSTRY_DIAGRAM.md).

| Mulai | Rantai / perubahan | Pertimbangan |
| --- | --- | --- |
| 1850 | Padi, peternakan rakyat, perikanan, serat, tekstil, kayu, bata, perkakas, pos | Produksi pangan bisa memakai padi saja, padi dengan susu, daging, atau ikan; susu tidak diwajibkan untuk semua wilayah. |
| 1850 | Timah → ekspor | Pengalengan belum muncul; ekspor memberi tujuan bagi timah awal. |
| 1850 | Kopi → ekspor; tebu → gula → ekspor | Tanaman ekspor era Tanam Paksa memakai gudang ekspor hasil bumi tersendiri karena gudang ekspor lama sudah memakai lima stok. |
| 1863 | Tembakau → ekspor | Mengikuti pembukaan perkebunan tembakau Deli. |
| 1870 | Teh → ekspor | Mengikuti perluasan perkebunan swasta setelah Undang-Undang Agraria 1870. |
| 1885 | Minyak mentah → ekspor; kilang dari 1900 | Sumur awal tidak menunggu kilang untuk memiliki pembeli. |
| 1900 | Pertanian khusus, mesin, distribusi industri mekanis | Peternakan dan tanaman pakan menggantikan pertanian campuran dalam penempatan baru dari 1901. |
| 1906 | Tembakau (± kertas) → rokok kretek → barang komersial | Cengkeh tidak menjadi kargo tersendiri; tahun mengikuti awal industri kretek Kudus. |
| 1910 | Semen, beton, kaca, bahan bangunan modern, mobil, pengalengan | Semen memakai batu kapur + tanah liat + batubara. Pengalengan memakai ikan/daging + baja + timah. |
| 1911 | Perkebunan/pengolahan awal sawit → CPO → minyak pangan | Bukan perkebunan komersial pada 1850. |
| 1935 | Bauksit → ekspor | Industri aluminium domestik belum tersedia. |
| 1950 | Tembaga, plastik, serat sintetis, elektronik, peralatan rumah tangga, daur ulang | Tahun kelompok teknologi merupakan abstraksi gameplay, bukan klaim tanggal pendirian semua pabrik Indonesia. |
| 1978 | Bijih nikel → produk antara nikel → permesinan | Resep mesin baja + nikel menjadi alternatif baja + minyak pelumas. |
| 1980 | Komputer, barang TI | Rantai elektronik sudah tersedia sebelumnya. |
| 1982 | Aluminium → kaleng aluminium | Alternatif kaleng baja berlapis timah; tidak memutus rantai pengalengan lama. |
| 2000 | Perangkat elektronik modern | Kebutuhan muncul pada kota yang cukup besar. |
| 2006 | CPO → biodiesel | Mengikuti awal pemasaran biodiesel di Indonesia. |
| 2020 | Pengolahan akhir residu | Tujuan pembuangan, bukan mengubah abu/residu menjadi bahan bakar cair. |

Serat alami, bata tradisional, dan TPA tetap bisa ditempatkan setelah era modern agar tidak memutus suplai/pembuangan. Pasir dan batu kapur baru muncul pada 1910 bersama konsumennya. Sistem ini tidak mencakup semua komoditas sejarah Indonesia; kopi, gula, teh dan tembakau kini memiliki rantai ekspor sederhana, tetapi cengkeh, karet perkebunan, kina, nila dan rempah belum menjadi rantai tersendiri. Gula, kopi dan teh belum memiliki konsumen domestik.

Rujukan sejarah: [sawit komersial 1911, Ditjenbun](https://ditjenbun.pertanian.go.id/minyak-kelapa-sawit-dalam-persaingan-minyak-nabati-global/), [Semen Padang 1910](https://www.semenpadang.co.id/id/sejarah), [perminyakan Indonesia, repositori DPR](https://repositori.dpr.go.id/id/eprint/677/1/120.SEJARAH%20PERMINYAKAN%20DI%20INDONESIA.pdf), [produksi komersial nikel 1978, laporan Vale 2013](https://www.vale.com/documents/44618/1371772/Annual-Report-2013.pdf/43819966-3c10-0f0f-846e-8a833a23e60a?download=false&t=1771907131614&version=1.1), [operasi INALUM 1982, ANTARA](https://sumut.antaranews.com/berita/367335/45-tahun-hadir-untuk-sumut-inalum-resmikan-gedung-perkantoran-8-lantai-pertama), [spesifikasi biodiesel 2006, ESDM](https://jdih.esdm.go.id/dokumen/view?id=438).

## Keseimbangan

Takaran di bawah adalah **unit gameplay**, bukan neraca massa pabrik dalam ton. Kapasitas aturan berarti jumlah siklus produksi tahunan pada tingkat tersebut; hasil aktual juga bergantung pada suplai, permintaan dan layanan angkutan.

| Industri | Resep per siklus | Kapasitas dasar |
| --- | --- | --- |
| Pengolahan pangan | 2 padi ATAU 1 padi + 1 susu ATAU 2 daging ATAU 2 ikan → 2 pangan | 100 |
| Sawit terpadu | tanpa input angkutan → 1 CPO | 100 |
| Minyak pangan | 1 CPO → 1 pangan | 100 |
| Biodiesel | 2 CPO → 1 bahan bakar | 100 |
| Perkebunan kopi / teh / tembakau | tanpa input angkutan → 1 kopi / teh / tembakau | 100 |
| Perkebunan tebu | tanpa input angkutan → 2 tebu | 100 |
| Pabrik gula | 2 tebu → 1 gula | 100 |
| Rokok kretek | 2 tembakau ATAU 1 tembakau + 1 kertas → 1 barang komersial | 100 |
| Gudang impor | tanpa input angkutan → 4 karet + 1 serat + 4 barang transit | 25 |
| Gudang ekspor hasil bumi | 1 kopi ATAU 1 teh ATAU 1 gula ATAU 1 tembakau → ekspor | 200 |
| Timah | 1 bijih timah + 1 batubara → 2 timah | 200 |
| Nikel | 2 bijih nikel + 1 batubara → 1 nikel | 100 |
| Semen | 2 kapur + 1 tanah liat + 1 batubara → 2 semen | 100 |
| Mobil | 2 baja + ban + kaca + mesin + tekstil → 1 mobil | 50 |
| Daur ulang | 8 sampah → baja + kertas + plastik + kaca + 2 residu | 100 |
| Insinerator | 4 sampah → 1 residu | 100 |
| Pengolahan residu | 4 residu → pembuangan akhir | 50 |

Penyeimbangan 12 Desember 2026: hasil kretek diturunkan menjadi satu barang komersial per siklus, sehingga maksimum 400 per tahun pada tingkat 4, separuh pabrik barang komersial biasa. Gudang impor memakai kapasitas 25 dengan hasil 4 karet + 1 serat + 4 barang transit: pasokan karet dan transit tetap 100–400 per tahun, sedangkan serat menjadi 25–100. Serat impor maksimum setara satu perkebunan serat. Karena biaya dan kapasitas pekerja mengikuti kapasitas siklus, keduanya ikut turun pada gudang impor. Angka ini masih memerlukan playtest ekonomi.

Kapasitas mobil diturunkan dari 400 agar satu perakit tidak menuntut rantai komponen beberapa kali lebih besar dari pemasok dasarnya. Minyak pangan tidak menggandakan CPO; biodiesel membutuhkan lebih banyak input daripada bahan bakar konvensional. Daur ulang mempunyai kehilangan material dan residu, sehingga bukan sumber bahan baku gratis tanpa batas. Limbah akhir selalu memiliki tujuan yang tersedia.

Biaya penempatan untuk industri mod: `750000 + 7500 × kapasitas`, dikalikan 1,5 untuk sumber tanpa input. Biaya bongkar 10%, pemeliharaan 0,01% dari biaya tersebut; biaya bukan pendapatan pemain. Ini nilai awal untuk playtest, bukan hasil pengukuran profitabilitas permainan. Input yang tidak mempunyai tumpukan visual pada layout warisan diberi kapasitas gudang internal dua kali kebutuhan produksi tahunan. Kapasitas kendaraan tidak ditambah: komoditas baru adalah pilihan muatan dalam kompartemen yang sama.

Penyederhanaan penting: perkebunan sawit digabung dengan pengolahan awal CPO; FOOD mencakup beras olahan dan minyak pangan; energi aluminium memakai FUEL sebagai proksi untuk pemurnian/kelistrikan; NICKEL mencakup produk antara metalurgi. Model bangunan dan sebagian visual kargo memakai aset Yeol/game utama, belum arsitektur pabrik Indonesia yang dibuat khusus; layout perkebunan sudah dibuat ulang (lihat Layout industri sendiri). Jangan membaca jadwal dan resep ini sebagai simulasi teknis lengkap.

## Layout industri sendiri

Layout di blok `--Begin Generated` berasal dari `tools/industries/make_industry_layouts.py`. Generator membaca layout stock dari `construction/construction.zip`, lalu menerapkan resep per industri: buang atau tukar model, kosongkan area, tambah baris tanaman dan model tunggal, lalu cerminkan dekorasi bila perlu. Bagian `static` (lane, stock lane, jalan akses, collider, ground face, mesh terrain) tetap stock, jadi truk, kargo dan penempatan sama seperti industri dasarnya. Untuk industri yang terdaftar di `LAYOUTS`, ubah resepnya lalu jalankan ulang generator; jangan edit blok itu langsung. `check_industries.py` gagal kalau blok tidak sama dengan resep. `--plan DIR` menggambar denah PNG per layout.

Perkebunan (Desember 2026): enam perkebunan di atas lot farm stock (160 × 120 m). Kandang sapi, pagar, cesspit, pohon apel, kotak surat AS dan hewan dibuang; separuh timur lot menjadi kebun.

| Industri | Isi kebun | Kompleks | Cermin |
| --- | --- | --- | --- |
| Sawit | `date_palm` berselang-seling 9 m, juga di paddock barat daya | tangki CPO menggantikan silo | tidak |
| Kopi | perdu `elderberry` di bawah pohon naungan `korean_stewartia` | gudang `forest_storage_02`, karung kopi | ya |
| Teh | barisan pagar `hedge` rapat dan beberapa pohon naungan | barak pekerja menggantikan silo | tidak |
| Tebu | rumpun tinggi `broom_snakeweed` yang diskalakan | tumpukan ampas tetap, muatan tebu | ya |
| Tembakau | `banana_plant` kecil di selatan, deretan lumbung pengering di utara | muatan tembakau | tidak |
| Pertanian padi | rumpun rendah `azalea` dengan kelapa di pematang | jerami, lumbung dan silo tetap | ya |

Tanaman memakai model pohon game (tropis dan `usa`) sebagai proksi, bukan model tanaman khusus.

Kelompok goods_factory (Desember 2026): 19 industri di atas lot goods_factory stock (126 × 154 m, empat tingkat). Hall stock di tiga slot (selatan halaman, timur halaman memanjang, dan sudut) ditukar dengan bangunan stock industri lain yang tapaknya mirip; pusat tapak disejajarkan otomatis, bangunan panjang bisa disusun dari beberapa bangunan. Stock lane, pagar, marka dan lane tetap stock, jadi jumlah dan posisi tumpukan kargo tidak berubah. Peti di halaman diganti sesuai produk, dan beberapa industri mendapat aksen mulai tingkat 2 (silo, tangki, cerobong atau kontainer). Layout tidak dicerminkan karena marka dan dok bangunan tidak bisa dicerminkan dengan benar.

| Tema | Bangunan | Industri |
| --- | --- | --- |
| Pangan/konsumsi | hall pabrik pengolahan pangan | barang awal, barang komersial, pengalengan, kretek |
| Pabrik tenun | kantor pabrik mesin dan gudang bata panjang | tekstil, tekstil modern, barang industri |
| Perakitan berat | hall pabrik baja | taman industri modern, mobil, peralatan rumah tangga |
| Modern | blok beton pabrik kimia tanpa cerobong | elektronik, komputer, perangkat, multimedia, pusat TI, pusat komersial modern |
| Gudang ekspor | gudang rendah memanjang dan kantor | ekspor hasil bumi, gedung ekspor, cotton emporium |

Industri dalam satu tema memakai bangunan yang sama dan hanya berbeda di peti dan aksen. Kelompok construction_material (Desember 2026): tujuh industri di atas lot construction_material stock (147 × 102 m, empat tingkat). Bangunan stock tumbuh per tingkat di sampai empat titik (`building_1` di tingkat 1, lalu `building_2_base` dengan bagian `lvl1`–`lvl4` bertumpuk di origin yang sama). Setiap bagian stock dipetakan ke bagian tema yang diletakkan dari origin itu, jadi pabrik tetap tumbuh per tingkat. Pipa dan cerobong stock hanya dipertahankan untuk tema yang memakainya. Stock lane, marka, border, ramp, pagar dan lane tetap stock.

| Industri | Tema |
| --- | --- |
| Pabrik bata | gudang pengering di sekitar cerobong tungku tinggi, tumpukan tanah liat |
| Pabrik semen | rumah penghancur, kelompok silo tinggi, tungku horizontal, cerobong lebar |
| Pabrik beton | silo semen bertiang di atas gudang pengaduk, tumpukan pasir dan kerikil |
| Bahan bangunan | gudang kayu dan gudang biasa |
| Bahan bangunan II | kantor, hall polos, kontainer baja dan menara |
| Pabrik kaca | hall tungku dengan cerobong tinggi dan tangki bahan bakar |
| Daur ulang | gudang pemilahan, tumpukan sampah dan bak sampah |

Seluruh 73 industri tercakup dalam `LAYOUTS`. Perlu dicek di game untuk construction_material: tumpukan bahan dan bangunan baru tidak bertabrakan dengan ramp konveyor, dan pertumbuhan bangunan terlihat wajar saat naik tingkat. Perlu dicek di game untuk goods_factory: dok dan pintu bangunan pengganti menghadap ke halaman atau tidak, bangunan tidak menutupi tumpukan kargo atau lane, serta tampilan tiap tingkat saat naik level. Perlu dicek di game: tinggi dan skala tanaman, jarak tanaman dengan bangunan, truk masuk/keluar, performa dengan 300–400 model per lot, dan apakah perkebunan di save lama ikut berganti layout setelah dimuat ulang.

Kelompok food_processing_plant (Desember 2026) mencakup enam industri dengan empat tingkat. Generator menyusun hall dan gudang dalam tapak bangunan asal, lalu mengganti silo sesuai fungsi industri. Dekorasi atap mengikuti penggantian hall dengan menghapus perlengkapan atap asal. Fishery mendapat resep generator tersendiri untuk gudang penanganan ikan dan tangki pengolahan.

| Industri | Susunan bangunan |
| --- | --- |
| Pengolahan pangan | hall penggilingan paralel, gudang bata, deretan silo biji-bijian |
| Minyak goreng | blok pengolahan, gudang layanan, deretan tangki |
| Gula | hall pabrik baja sebagai ruang boiler, gudang, silo dan cerobong |
| Rumah potong | gudang penerimaan rendah, hall pengemasan, shelter penyimpanan |
| Percetakan | kantor, hall mesin cetak dan gudang kertas |
| Sortir pos | hall sortir dan shelter pengiriman |

Pemeriksaan offline mencakup keenam layout dan semua tingkat. Playtest perlu memeriksa arah pintu hall, perjalanan truk, tampilan peralatan penyimpanan, dan transisi tingkat.

Kelompok iron_ore_mine (Desember 2026) mencakup enam industri dengan satu tingkat. Fasilitas permukaan mengikuti titik bangunan stock di sekitar lubang tambang. Generator memilih bangunan servis, gudang dan peralatan yang membedakan tiap industri.

| Industri | Fasilitas permukaan |
| --- | --- |
| Besi | lumbung servis, barak gudang dan silo tinggi |
| Bauksit | rumah pengering dan silo, bangunan transfer dan silo bertiang |
| Tembaga | barak memanjang, gudang terbuka dan tangki bulat |
| Nikel | rumah pengering dan penyimpanan kecil, bangunan transfer dan silo |
| Timah | gudang rendah dan barak, tangki bulat dan silo bertiang di titik crusher kecil |
| Landfill | barak layanan, gudang terbuka dan tumpukan sampah pada titik crusher |

Landfill menghapus ramp konveyor dan peti kayu. Bentuk terrain lubang tambang masih berasal dari layout stock. Playtest perlu memeriksa pertemuan gudang dengan jalur konveyor, ketinggian fasilitas terhadap terrain, akses kendaraan, dan tampilan landfill di dalam lubang.

Kelompok steel_mill (Desember 2026) mencakup lima smelter dengan dua tingkat. Fasilitas tumbuh dari satu lini produksi ke dua lini mengikuti titik bangunan stock. Susunan hall, tungku dan bangunan servis dibuat dari model game dengan pusat tapak yang disejajarkan. Rel lori dekoratif di sekitar hall dihapus agar susunan fasilitas mengikuti tema baru.

| Industri | Fasilitas |
| --- | --- |
| Baja | hall gudang bata dan rumah pengering, bangunan servis dengan cerobong |
| Aluminium | dua blok pengolahan berdampingan, tangki, silo dan gudang |
| Tembaga | hall gudang bata, ruang pengolahan dengan cerobong dan silo bertiang |
| Nikel | blok pengolahan, bangunan transfer, kelompok silo dan cerobong |
| Timah | gudang kecil, rumah pengering, cerobong tungku dan tangki bulat |

Tanah, marka dan stok visual mengikuti layout steel_mill. Model bangunan menjadi pendekatan visual tiap smelter. Playtest perlu memeriksa jarak bangunan terhadap stok kargo, arah pintu, efek asap model pengganti, akses truk dan penambahan lini produksi pada tingkat 2.

Kelompok fuel_refinery (Desember 2026) mencakup kilang bahan bakar, biodiesel, pengolahan biologis dan insinerator pada empat tingkat. Hall gudang, blok proses, bangunan layanan rendah dan hall tungku membedakan setiap fasilitas. Tangki, silo dan cerobong mengikuti fungsi industrinya. Pengganti tangki mengikuti elevasi cekungan stock. Playtest perlu memeriksa kedalaman tangki dan silo serta pertumbuhan fasilitas pada semua tingkat.

Kelompok quarry memakai barak layanan dan gudang rendah. Batu kapur mendapat silo, tanah liat mendapat tumpukan bahan, dan pasir mendapat silo bertiang. Keempat fasilitas mempunyai satu tingkat. Playtest memeriksa pertemuan fasilitas dengan ramp dan permukaan galian.

Tambang batu bara memakai blok penanganan bahan dan barak servis di titik fasilitas stock. Pintu tambang dan peralatan muatan membentuk hubungan ke area produksi. Playtest memeriksa pintu tambang dan sambungan fasilitas.

Kelompok farm mencakup pertanian campuran, tanaman serat dan peternakan domba. Gudang layanan dan silo dibedakan, kebun serat memakai rumpun rendah, dan domba ditempatkan pada area kandang. Model tanaman serat memakai proksi semak. Playtest memeriksa tanaman, posisi hewan dan bangunan layanan.

Kelompok forest memakai shelter rendah, gudang terbuka dan rumah pengering di sekitar halaman kayu. Playtest memeriksa bangunan di antara tumpukan kayu dan pepohonan.

Kelompok chemical_plant memakai hall gudang untuk taman industri kimia dan hall tungku untuk pabrik ban. Gudang servis, silo dan cerobong membedakan susunannya pada empat tingkat. Playtest memeriksa pipa dan peralatan atap di sekitar hall pengganti.

Kelompok machines_factory memakai kantor layanan kecil, gudang terbuka dan hall pengering sebagai pendekatan bangunan perakitan. Baris gudang modular mengikuti perkembangan empat tingkat. Playtest memeriksa sambungan gudang modular dan akses halaman.

Kelompok oil_refinery memakai dua baris blok proses untuk pengolahan minyak dan hall polimer rendah untuk nilon. Keduanya tumbuh pada dua tingkat. Playtest memeriksa sambungan pipa dan pulau proses setelah penggantian unit.

Kelompok oil_well memakai derrick baja dan pasangan pompa pada pad produksi. Playtest memeriksa arah gerak pompa dan posisi derrick terhadap pipa serta elevasi terrain.

Kelompok saw_mill mencakup penggergajian dengan gudang kayu rendah serta pabrik kertas dengan silo proses dan hall pengolahan. Keduanya memakai dua tingkat. Playtest memeriksa gudang dan tumpukan kayu pada kedua tingkat.

Kelompok tools_factory memakai kantor rendah, bengkel kecil dan silo layanan di antara gudang modular. Fasilitas berkembang pada empat tingkat. Playtest memeriksa bengkel, pipa dan sambungan bagian gudang.

Fishery memakai gudang penerimaan, hall pengemasan dan deretan tangki bulat sebagai pendekatan fasilitas budidaya serta penanganan ikan. Empat tingkat mengikuti ekspansi fasilitas. Playtest memeriksa posisi tangki dan arah dok pengemasan.

Customs memakai baseline milik mod di tools/industries/layout_sources/customs.lua agar generator dapat membangun ulang layout secara konsisten. Shelter pemeriksaan memakai atap gudang kayu dan perlengkapan pembangunan dibuang. Playtest memeriksa shelter, pintu masuk dan gudang pemeriksaan.

Layout oil_refinery memakai baseline mod di tools/industries/layout_sources/oil_refinery.lua untuk mempertahankan empat tingkat produksinya. Nilon memakai dua tingkat dari layout stock. Total seluruh industri tetap 73 industri dan 207 tingkat.

## Kompatibilitas dan perlindungan save

- Mendukung format kendaraan lama `compartments` dan format modern `compartmentsList`, termasuk `cargoBay`, `toHide` dan kapasitas asli. Muatan campuran tetap dipertahankan. Modifikasi bersifat idempoten.
- Callback harga/penyimpanan industri dibatasi pada nama sumber daya industri Indonesia Fever. Mod lain yang menggunakan **nama sumber daya sama** tetap berbenturan; daftar nama tidak bisa membedakan sumber daya yang saling menimpa.
- Jalan akses awal industri Indonesia Fever mengikuti era tahun pembangunan: `industryutil` stock selalu memakai `standard/country_small_new.lua`, callback menggantinya dengan `country_small_old` (< 1925), `_early` (< 1945), `_mid` (< 1990) atau `_new`. Jalan hanya dibuat saat industri pertama kali dibangun (tidak saat naik tingkat), jadi industri di save lama tetap memakai jalannya. Jalan bertipe lain dan industri mod lain tidak diubah.
- Tidak mengubah RNG global atau parameter bangunan milik engine. Pos/sampah stabil untuk seed bangunan yang sama.
- Tidak ada pembaruan massal industri, penghapusan seed, penghapusan save, atau auto-convert save vanilla.
- Deteksi Town Tuning yang diwarisi dipertahankan: pengelolaan kebutuhan kota dimatikan saat parameter `fasterTownDevelopInterval` ditemukan. Kombinasi ini belum diuji dan dapat memerlukan penyesuaian kebutuhan kargo. Mod overhaul kargo/industri lain bukan kombinasi yang dijamin kompatibel.
- Tiga model dekorasi/kargo yang memakai mesh kendaraan lama dipindahkan ke referensi model `_v2` game utama. Material `Pallet.mtl` memakai kapitalisasi tepat untuk Linux.
- Tekstur tanah kilang tingkat 3–4 memakai permukaan tingkat 2 game utama sebagai proksi; periksa kesesuaian visualnya saat playtest.

Dokumentasi teknis acuan: [construction types](https://wiki.transportfever2.com/doku.php?id=modding:constructiontypes), [vehicle basics](https://wiki.transportfever2.com/doku.php?id=modding:vehiclebasics), [API town cargo needs](https://wiki.transportfever2.com/api/modules/api.type.html). Basis asal: [Yeol's Senseless Industries 2.21a](https://steamcommunity.com/sharedfiles/filedetails/?id=2799634962). Kredit asal dipertahankan; belum dipublikasikan ke Workshop.

## Pemeriksaan yang dapat diulang

```sh
python3 tools/industries/check_industries.py
# Instalasi Steam lain:
python3 tools/industries/check_industries.py --game-res '/path/Transport Fever 2/res'
# Windows (contoh host ini):
python tools/industries/check_industries.py --game-res 'F:/SteamLibrary/steamapps/common/Transport Fever 2/res'
```

Memerlukan Python 3 dan shared library Lua 5.3/5.4 (`liblua5.x` di Linux, `lua54.dll`/`lua53.dll` di PATH Windows). Pemeriksaan membaca arsip/aset game tanpa mengekstrak atau mengubahnya. Implementasi `industryutil` dan `constructionutil` dari game dipakai langsung; iterator/seed bawaan engine disediakan oleh fixture. Native engine, GPU, pathfinding dan ekonomi berjalan tidak disimulasikan.

Hasil lokal 9 Desember 2026 (Windows, Python 3.15.2, Lua 5.4.6): 21 kelompok pemeriksaan lulus; 73 industri, 207 tingkat, 67 kargo; 6.815 referensi aset ditemukan, tidak ada yang hilang. Pemeriksaan mencakup sintaks, resep, kapasitas penyimpanan, tekstur tanah, lokalisasi en/id, jalur pasokan dan tujuan setiap tahun 1850–2030, kompartemen kendaraan, kebutuhan kota, kegagalan command, save/load skrip, serta batas kota industri.

Hasil offline 12 Desember 2026 mencakup 26 kelompok pemeriksaan industri ditambah sinkronisasi generator, 73 industri, 207 tingkat, 67 kargo, dan 8.382 referensi aset dengan 0 aset hilang. Checker roads, truck_station dan road_depot juga lulus.

## Uji layout native pada 12 Desember 2026

Transport Fever 2 build 35924 Windows memuat peta editor datar berukuran Medium, format 1:1, dengan Indonesia Fever, Deluxe content, Sandbox mode dan No costs. Skrip uji sementara menempatkan semua 73 industri pada seluruh 207 tingkat menggunakan proposal konstruksi engine. Seluruh 207 callback penempatan mengembalikan `success = true`.

Pemeriksaan kamera dilakukan pada 23 tampilan perwakilan. Sawit, teh dan tebu memperlihatkan variasi tanaman. Barang komersial, semen, pangan, ban, mesin, kilang minyak, perkakas, fishery dan pengolahan limbah diperiksa pada tingkat tertinggi. Aluminium diperiksa pada tingkat 2, kertas pada tingkat 2, serta tambang besi, landfill, pasir, batu bara, farm, kehutanan, sumur minyak dan customs pada tingkat 1. Pada tampilan yang diperiksa, model dan material dimuat serta susunan fasilitas dapat dilihat dengan jelas. Pemeriksaan ini berupa sampling visual per kategori.

Percobaan pertama pada helper uji melewatkan parameter `seed` sehingga engine mencatat assertion dan penempatan gagal. Helper diperbaiki dengan `seed = 42`, lalu seluruh 207 penempatan berhasil. Assertion itu berasal dari proposal helper uji. Skrip runtime mod dipulihkan setelah pengujian dan debug mode dikembalikan ke pengaturan awal.

Peta hasil uji disimpan sebagai `New Game` pada folder userdata `local/scenarios`. Bukti callback dan daftar kasus tersedia pada artefak sesi `native_build_results.json` dan `native_test_log.txt`. Pemeriksaan offline akhir memverifikasi 73 industri, 207 tingkat, resep, tahun ketersediaan, terrain, akses dan stock lane terhadap versi sebelum refactor. Uji jalan truk, aliran kargo aktif, peningkatan bangunan selama simulasi, save permainan lama dan keseimbangan ekonomi tetap mengikuti checklist di bawah.

## Gerbang playtest yang masih terbuka

- [ ] Map baru pada 1850, 1900, 1910, 1950, 1978, 1982, 2000 dan 2026, hanya Indonesia Fever plus mod resmi yang diperlukan oleh konfigurasi game.
- [ ] Muat kota/industri, naikkan setiap tingkat, cek jalan akses (jenis jalan sesuai era peta dan tersambung ke kota), material, visual kargo, suara dan error di stdout.
- [ ] Jalankan jalur pangan–tekstil–komersial dan perkakas–bangunan–industri; pastikan shipment/transport menggiring pertumbuhan industri.
- [ ] Hubungkan kopi, teh, gula dan tembakau ke gudang ekspor hasil bumi; tembakau dan kertas ke pabrik kretek; cek model kargo kopi/tebu/tembakau dan pilihan muatan kendaraan.
- [ ] Hubungkan timah ke ekspor dan kaleng; nikel ke mesin; sawit ke pangan dan biodiesel; kelola sampah hingga pembuangan akhir.
- [ ] Bandingkan kapasitas, utilisasi, biaya angkutan dan keuntungan di difficulty Medium selama setidaknya lima tahun permainan per era. Ukur apakah jalur sawit/ekspor mendominasi atau justru tidak layak.
- [ ] Simpan/muat ulang dan uji kota kecil/besar, ambang kebutuhan, kendaraan lama/modern, serta opsi kota industri.
- [ ] Uji salinan save pengembangan lama secara terpisah; jangan menganggap migrasi aman hanya dari fixture Lua.

Belum ada bukti playtest native. Kompatibilitas final dan keseimbangan ekonomi di permainan baru dapat dinyatakan setelah gerbang di atas lulus.
