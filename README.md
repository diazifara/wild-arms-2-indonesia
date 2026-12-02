# Wild Arms 2 (USA) — Indonesian Fan Translation (`v0.9.9-QA`)

[![Version](https://img.shields.io/badge/Version-v0.9.9--QA-blue.svg)](#)
[![Platform](https://img.shields.io/badge/Platform-PS1%20(Disc%201%20%26%202)-lightgrey.svg)](#)
[![Text Progress](https://img.shields.io/badge/Text%20Progress-~99%25-brightgreen.svg)](#1-persentase-progres-terjemahan)
[![Validation](https://img.shields.io/badge/Engine%20Errors-0%20Errors-success.svg)](#3-data-teknis--validasi-mesin-ps1)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Proyek terjemahan penggemar (*fan translation*) **Wild Arms 2 (USA)** untuk PlayStation (PS1) **Disc 1 & Disc 2** ke dalam Bahasa Indonesia dengan gaya bahasa kasual yang natural, konsisten glosarium, serta menjaga integritas biner asli PlayStation (`0` error teknis).

> **Status Versi `v0.9.9-QA` (~99% Teks):** Seluruh dialog cerita (`STGEVT.BIN`) dan komunikator (`UTIL.OVR`) telah selesai **100,0%**. Versi `v1.0.0` dicadangkan apabila aset grafis 2D, subtitle FMV, dan playthrough penuh Disc 1 & 2 telah rampung.  
> **DMCA Notice:** Repositori ini **tidak mengandung** file ROM, ISO, BIN, EXE, maupun aset berhak cipta milik Sony Computer Entertainment / Media.Vision. Pengguna wajib menyediakan salinan image CD **Wild Arms 2 (USA)** milik pribadi.

---

## 1. Persentase Progres Terjemahan

| Komponen / File | Cakupan | Sudah Diterjemahkan | Belum / Dibiarkan | Persentase |
| :--- | :--- | ---: | ---: | ---: |
| **STGEVT.BIN (Dialog Utama)** | Cerita utama, NPC, papan info, buku lore | 17.294 baris | 0 baris | **100,0%** |
| **STGEVT.BIN (Baris Terkunci)** | Prolog, menu/sistem, penamaan karakter, skrip khusus | 3.313 baris | 0 baris | **100,0%** |
| **UTIL.OVR (Komunikator)** | Seluruh dialog & briefing *Communicator* | 547 halaman | 0 halaman | **100,0%** |
| **WILDARM2.EXE (Menu & Sistem)** | Deskripsi item/aksesoris/ARM/sihir, Memory Card, pesan battle, menu | ~681 string | ~45 string *(proper/umum)* | **~93,8%** |
| **Grafis & Tekstur 2D** | Title Screen, Character Select, tombol gambar (`RESET`/`OK`), HUD | 0 aset | Semua aset grafis | **0,0%** |
| **Audio / Video FMV** | `BATLSND.BIN`, `OPENING.EXE`, video `.STR` (subtitle/dubbing FMV) | 0 aset | Semua aset audio/FMV | **0,0%** |
| **Total Teks Permainan** | **Gabungan seluruh teks utama (`STGEVT` + `UTIL` + `WILDARM2.EXE`)** | **—** | **—** | **~99%** |

> **Catatan Basis Data JSON:** `wa2_strings_all_id.json` mencatat total **20.652 entri** (`17.294` baris *editable* + `3.358` baris *non-editable*/kontrol), sedangkan `extra_translations.json` menampung **1.210** entri terkunci `STGEVT`, **338** entri `UTIL.OVR`, dan **583** entri `WILDARM2.EXE` (**576** diterjemahkan dan **7** sengaja dipertahankan dalam bahasa Inggris).

---

## 2. Daftar Bagian yang Belum Diterjemahkan / Belum Dilakukan

1. **Sisa String Proper & Label Pendek di `WILDARM2.EXE` (~45 string)**
   - **Label UI sangat pendek / serapan umum:** `Load`, `New Game`, `Save`, `Copy`, `Form`, `Call`, `Album`, `Slot 1`, `Slot 2`, `Movie1–Movie6`, `Type A–Type D`, `Gella`, `Gear`, `Body`, `Head`, `Hovercraft`, `Class`, `REST`, `Continue`.
   - **Nama Proper Item, Senjata, Armor, Sihir, & Jurus:** `Heal Berry`, `ReviveFruit`, `Gimel Coin`, `Flame`, `Spark`, `Freeze`, `Break`, `ShotWeapon`, `MultiBlast`, *Personal Skill* (`Cut FP Use`, `Restore HP`, `Counter`, `Critical`), serta nama monster dan jurus musuh (`0x09ca8–0x0b840`). Sengaja dipertahankan agar pemain tetap mudah mencocokkan dengan *walkthrough* atau *guide* berbahasa Inggris.
   - **Menu Config `Yes`/`No` (`0x08541`):** Opsi pengaturan layar Config (`Yes/No/Yes`, 11 byte) masih memakai `Yes`/`No` karena batas ruang memori lebih ketat dibanding dialog konfirmasi Memory Card (`Ya`/`Tidak`).
2. **Grafis & Tekstur 2D (`0,0%`)**
   - Aset gambar PS1 (`TIM` / piksel terkompresi) pada Title Screen, kartu Character Select, tombol grafis, serta banner/teks yang menyatu dengan gambar di dalam `OPENING.EXE`, `BATL.BIN` (`38.313.984` B), `BATLOVR.BIN` (`26.050.560` B), dan arsip `CH0`.
3. **Subtitle Video FMV & Audio (`0,0%`)**
   - Dialog suara (*voice acting*) maupun teks dalam video FMV pembuka/jeda/penutup belum dibuatkan *hardsub* maupun sulih suara.
4. **Pengujian Playthrough Penuh Disc 1 & Disc 2**
   - Pengujian di emulator baru mencakup bagian awal permainan, layar Memory Card, dan menu Item; seluruh alur cerita hingga tamat Disc 2 serta pertarungan bos akhir belum diuji langsung satu per satu di emulator.

---

## 3. Data Teknis & Validasi Mesin PS1

### Spesifikasi Biner & Integritas Ukuran (*Invariant*)
| File Biner | Ukuran Tetap (Byte) | Keterangan Teknis |
| :--- | ---: | :--- |
| `STG/STGEVT.BIN` | `10.813.440` | Identik dengan Disc 1 & Disc 2 asli (bebas pergeseran LBA) |
| `SYS/UTIL.OVR` | `505.856` | Identik dengan ukuran asli |
| `EXE/WILDARM2.EXE` | `940.032` | `t_addr = 0x80011124`, `t_size = 0xe5000` |

### Batasan Engine Teks PS1 & Hasil Validasi (`0` Error)
- **Dimensi Kotak Dialog:** Maksimal **35 karakter terlihat per baris** (dengan ekspansi placeholder nama `{0}`–`{9}` dihitung 7 karakter) dan maksimal **3 baris per kotak** (`vis_over = 0`, `lines_over = 0`).
- **Proteksi Opcode Kontrol PS1:** Mempertahankan seluruh byte kontrol (`\x05`, `\x06`, `\x0a`, `\x0b`, `\x11`, `\x12`, `\x13`, `\x14`, `\x17`, `\x18`, `\x1a`) serta seluruh variabel (`var_err = 0`, `ctrl_err = 0`).
- **Pemulihan Simbol Pembuka `「` (`@`) & Perataan:** Mengembalikan `@` dan indentasi 1 spasi baris ke-2/3 pada **8.325 kotak dialog lanjutan** di `STGEVT.BIN`.
- **Relokasi Pointer di `WILDARM2.EXE`:** Menyesuaikan byte panjang karakter (`\x02Ya` / `\x05Tidak` pada `0x0dc18`) serta memperbarui pointer tabel menu Item (`0x81f4–0x81fc` untuk tab `Pakai` / `Urut` / `Rapikan`) tanpa menggeser blok data lain.

### Standarisasi Bahasa & Glosarium
- **Audit Manual Penuh:** Pemeriksaan baris `0` hingga `20.651` (per `1.000` baris, audit ulang per `3.000` baris, dan audit perataan per `5.500` baris).
- **Konsistensi Istilah Tetap:** `Kastil`, `Desa Palace`, `Bangsawan Merah`, `Kota Meria`, `Laut Dalam`, `Observatorium Raline`, `Guardian Blade`, `Landing Pad`, `Withered Ruins`, `Mt.`, `kesatria`, `beranak-pinak`, `meluluhlantakkan` dengan gaya bahasa kasual alami.

### Otomatisasi Build & Inject CD Image (`MODE2/2352`)
- **`rebuild_and_inject_wa2.py` + `jalankan_inject_wa2.bat`:** Menggantikan langkah *Import File* manual di CDMage dengan membaca direktori ISO9660, mengekstrak/membangun ulang biner dari JSON secara opsional, menyuntikkan file secara *in-place* ke sektor LBA Disc 1 & Disc 2, menghitung ulang **EDC (4 B)** + **Reed-Solomon ECC P-parity (172 B) & Q-parity (104 B)** standar **ECMA-130**, membuat `.cue`, dan memverifikasi integritasnya (**0 sektor korup**).

---

## 4. Struktur Paket & Cara Pemasangan

### Paket Rilis & Sumber Terbuka
1. **`WA2_ID_PATCH_FILES_v0.9.9_QA.zip`** — File biner terjemahan siap pakai (`STG/STGEVT.BIN`, `EXE/WILDARM2.EXE`, `SYS/UTIL.OVR`, `README.txt`, `CHANGELOG.md`).
2. **`WA2_ID_Rebuild_Inject_Tools.zip`** — Alat injeksi otomatis CD Image PS1 (`rebuild_and_inject_wa2.py`, `jalankan_inject_wa2.bat`), cukup Python 3.8+ tanpa dependensi eksternal.
3. **`Wild_Arms_2_Indonesia_OpenSource_v0.9.9_QA.zip`** — Sumber data terbuka (`wa2_strings_all_id.json`, `extra_translations.json`, `apply_extra_patches.py`, `CHANGELOG.md`, `LICENSE`).

### Langkah Inject Cepat ke Disc 1 & Disc 2 (`.bin`)
1. Siapkan cadangan (*backup*) file `Wild Arms 2 (USA) (Disc 1).bin` dan `(Disc 2).bin` (format Redump `MODE2/2352`).
2. Letakkan file `.bin`, `WA2_ID_PATCH_FILES_v0.9.9_QA.zip`, `rebuild_and_inject_wa2.py`, dan `jalankan_inject_wa2.bat` dalam satu folder.
3. Jalankan `jalankan_inject_wa2.bat` lalu pilih **Mode `[1]`** (*Inject langsung file patch ZIP*), atau jalankan lewat terminal:
   ```bash
   python rebuild_and_inject_wa2.py \
     --disc1 "Wild Arms 2 (USA) (Disc 1).bin" \
     --disc2 "Wild Arms 2 (USA) (Disc 2).bin" \
     --patch-dir "WA2_ID_PATCH_FILES_v0.9.9_QA.zip"
   ```
4. Untuk membangun ulang biner dari file JSON (`wa2_strings_all_id.json` + `extra_translations.json`), gunakan **Mode `[2]`** atau flag `--rebuild-from-json`.
5. Mainkan file hasil di folder `output_id/` menggunakan **DuckStation** atau **RetroArch** (gunakan *New Game* / *Reset*; hindari memuat *Save State* lama dari versi Inggris).

---

## 5. Lisensi

Proyek perangkat lunak dan data terjemahan sumber terbuka ini dirilis di bawah lisensi **MIT License** — lihat file [`LICENSE`](LICENSE) untuk detail lengkap.
