# Fitur Indonesia Fever

Mod Transport Fever 2 bertema Indonesia. Target build game 35924. Status uji tiap fitur ada di [INDUSTRIES.md](INDUSTRIES.md) dan [AGENTS.md](AGENTS.md); banyak fitur baru lulus pemeriksaan offline tetapi belum diuji bermain langsung.

## Sistem industri

- **73 industri dan 67 kargo** dari 1850 sampai sekarang, berbasis Yeol's Senseless Industries 2.21a. Dipakai sebagai pengganti sistem Yeol, bukan bersamaan.
- **Rantai khas Indonesia:**
  - padi, ternak dan ikan menjadi pangan;
  - perkebunan sawit (1911) menghasilkan CPO, yang diolah menjadi minyak goreng atau biodiesel (2006);
  - kopi, tebu → gula, tembakau (1863) dan teh (1870) dikirim ke gudang ekspor hasil bumi;
  - tembakau, dengan atau tanpa kertas, menjadi rokok kretek (1906);
  - timah (1850), bauksit (1935), nikel (1978), tembaga (1950) dan aluminium (1982);
  - minyak bumi sejak 1885, kilang sejak 1900.
- **Ketersediaan mengikuti era.** Industri baru hanya muncul setelah tahun mulainya; beberapa industri lama berhenti muncul (misalnya perkebunan rakyat sampai 1901).
- **Resep alternatif** supaya rantai tidak mudah putus, misalnya pangan dari padi saja, dan kaleng dari baja + timah atau dari aluminium.
- **Gudang ekspor** sebagai tujuan akhir bagi timah, bauksit, minyak mentah, mobil, barang transit dan hasil perkebunan.
- **Limbah dan daur ulang:** sampah kota ke TPA, insinerator, pusat daur ulang (mengembalikan baja, kertas, plastik dan kaca) dan pengolahan residu (2020).
- **Pos:** percetakan dan kantor sortir mengubah surat dari kota menjadi surat yang diantar kembali ke kota.
- **Kebutuhan kota bertahap** menurut tahun dan populasi: barang konsumen dan barang industri sejak 1850, lalu barang mekanis, mobil, barang modern, barang TI dan perangkat elektronik.
- **Kendaraan bawaan bisa mengangkut kargo baru** di kompartemen yang sesuai, tanpa menambah kapasitas.
- **Tombol industri** di toolbar diaktifkan.
- **Kategori menu industri:** bahan mentah, pengolahan, distribusi dan pemerintahan.
- Diagram alur kargo: [INDUSTRY_DIAGRAM.md](INDUSTRY_DIAGRAM.md). Takaran, keseimbangan dan alasan sejarah: [INDUSTRIES.md](INDUSTRIES.md).

## Kota industri (opsional)

- Opsi **Town spawning**, nonaktif secara bawaan.
- Jika aktif, maksimal 3 kota kecil baru muncul dekat pabrik yang sudah berkembang, minimal 2 km dari kota lain.
- Pengelolaan kebutuhan kota dimatikan otomatis jika mod Town Tuning terdeteksi.

## Nama Indonesia

- Generator nama Indonesia untuk kota, jalan dan orang (nama depan laki-laki dan perempuan serta nama belakang).
- Pilih set nama "indonesia" saat membuat peta.

## Kendaraan dan infrastruktur historis

- **Set kendaraan:** opsi *Historis* hanya menyisakan kendaraan bawaan yang cocok dengan konteks Indonesia (89 model dan 6 kereta rangkaian). Kendaraan dari mod lain tetap tersedia.
- **Tahun infrastruktur yang bisa diatur:**

  | Opsi | Bawaan game | Historis |
  | --- | --- | --- |
  | Trem listrik | 1875 | 1899 |
  | Elektrifikasi rel | 1910 | 1925 |
  | Jalur bus | 1925 | 2004 |

- **Jalan per era:** jalan kota versi lama (sampai 1945), menengah (1945–1990) dan baru (sejak 1990), termasuk jalan satu arah. Jalan antarkota tanah (versi lama, termasuk satu arah kecil/sedang/besar) tetap tersedia sepanjang permainan; versi menengah (1945–1990) dan baru (sejak 1990). Jalan tol tersedia sejak 1990.
- **Batas kecepatan mengikuti Permenhub 111/2015:** jalan kota maks. 50 km/jam (jalan kecil 30), antarkota 40–80 km/jam sesuai ukuran dan era, tol 60–100 km/jam. Batas ini dipilih terhadap kendaraan yang tersedia: kendaraan sebelum 1945 ≤ 60 km/jam, truk/bus 1965–1970 80 km/jam, dan truk 40 ton (sejak 1990, 100 km/jam) hanya mencapai kecepatan penuh di jalan tol.
- **Kuda penarik lebih bagus:** model, tali kekang dan animasi kuda baru untuk semua kendaraan tarik kuda bawaan (bus, truk, trem dan kereta kuda pribadi), dari mod *Better draft horses* karya Flaconia (CC BY-NC 4.0). Statistik kendaraan tidak berubah; kendaraan hanya tampil di set kendaraan wilayahnya. Nonaktifkan mod aslinya jika masih terpasang.
- **Tiga depo jalan sesuai era** berdasarkan model depo bawaan.
- **Sinyal kereta** bergaya Indonesia (ATP Standart signal Daop 2, karya DFN), termasuk versi satu arah.

## Lingkungan

- Material tanah tropis (tanah, kerikil, scree) dan tekstur tanah kawasan industri.
- Konektor bangunan (jalur pejalan kaki dari bangunan dan stasiun ke jalan) dibuat transparan (tanpa aspal), sehingga tanah di bawahnya terlihat.
- Opsi **hewan liar**: *Nonaktif* mengatur kepadatan hewan menjadi nol, termasuk hewan dari mod yang memakai sistem spawn game. Hewan yang sudah ada tidak dihapus.

## Lain-lain

- Waktu game otomatis dijeda (kecepatan 0) setiap kali peta baru atau savegame selesai dimuat.
- Pencapaian (achievement) tetap bisa diraih saat mod aktif.
- Teks antarmuka dalam bahasa Inggris dan Indonesia.
- Ikon kargo seragam dari game-icons.net (CC BY 3.0).
- Gambar menu industri seragam untuk ke-73 industri: glyph bangunan di atas warna kategori menu, dengan ikon kargo input → output dari resepnya.
- Gambar menu jalan seragam untuk ke-32 jalan dan 3 pintu masuk depo, dengan gaya kartu yang sama: jalan dalam perspektif sesuai lebar, jumlah lajur, marka dan permukaan eranya (batu/tanah, garis tengah, marka lengkap), panah untuk jalan satu arah, serta tahun ketersediaan dan rambu batas kecepatan.

## Opsi mod

| Opsi | Pilihan | Bawaan |
| --- | --- | --- |
| Elektrifikasi trem | Bawaan (1875) / Historis (1899) | Historis |
| Elektrifikasi rel | Bawaan (1910) / Historis (1925) | Historis |
| Jalur bus | Bawaan (1925) / Historis (2004) | Historis |
| Set kendaraan | Bawaan / Historis | Historis |
| Hewan liar | Aktif / Nonaktif | Aktif |
| Town spawning | Tidak / Ya | Tidak |

Perubahan opsi berlaku setelah game dimuat ulang.

## Alat pengembang

- `tools/industries/check_industries.py`: pemeriksaan offline industri, kargo, aset, resep, lokalisasi, kendaraan dan state skrip.
- `tools/industries/make_cargo_icons.py`: membuat ulang ikon kargo.
- `tools/industries/make_industry_icons.py`: membuat ulang gambar menu industri dari resep dan ikon kargo.
- `tools/roads/make_street_icons.py`: membuat ulang gambar menu jalan dari konfigurasi jalan.
- `tools/industries/make_industry_diagram.py`: membuat ulang diagram industri dari resep.
- `tools/industries/industry_data.py`: pembaca resep industri dan penjalan Lua bersama untuk generator di atas.
- `tools/roads/check_roads.py`: pemeriksaan offline jalan, tekstur jalan dan inventaris kendaraan jalan.
- `tools/truck_station/check_truck_station.py`: pemeriksaan offline hook truck station terhadap stasiun modular bawaan.
- `tools/truck_station/make_station_roads.py`, `make_truck_station_models.py`, `make_station_icons.py`: membuat ulang jalan akses, model ground bay/walkway, dan ikon stasiun.
- Test Lua per fitur ada di `tests/` (`industries.lua`, `roads.lua`, `truck_station.lua`) dengan harness bersama `tests/lib.lua`.
