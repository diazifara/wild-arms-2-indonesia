# Changelog — Wild Arms 2 (USA) Indonesian Fan Translation

Seluruh catatan perubahan proyek terjemahan penggemar (*fan translation*) **Wild Arms 2 (USA)** untuk PlayStation (PS1) Disc 1 & Disc 2 ke dalam Bahasa Indonesia.

---

## [v0.9.9-QA] — 2026-12-01

### Pemulihan Kotak Siku (`「`) & Perataan Baris Dialog
- **Pemulihan 8.325 Kotak Dialog Lanjutan (`STGEVT.BIN`)**: Mengembalikan simbol `@` (dirender in-game sebagai tanda kutip siku pembuka **`「`**) beserta indentasi 1 spasi pada baris ke-2 dan ke-3 di seluruh halaman lanjutan (`sub >= 1`) sehingga setiap kotak dialog pembicara tampil konsisten seperti versi Inggris aslinya.
- **Audit Perataan per 5.500 Baris**: Memeriksa konsistensi simbol pembuka (`@`, `>`, `*`) dan spasi indentasi di seluruh 20.652 baris (`0–20651`), serta memperbaiki 2 baris yang kurang spasi indentasi (`[1688]` dan `[11498]`).

### Perbaikan Antarmuka & Memory Card (`WILDARM2.EXE`)
- **Konsistensi Menu Memory Card**: Mengembalikan label tombol utama menjadi **`Load`** dan **`New Game`** (sedangkan `Kelola MEMORY CARD` dipertahankan).
- **Kotak Konfirmasi `Ya` / `Tidak`**: Menerjemahkan pilihan **`Yes`** / **`No`** pada dialog konfirmasi (termasuk *"Mulai permainan baru?"*) menjadi **`Ya`** / **`Tidak`** beserta penyesuaian byte panjang karakter (`\x02Ya` / `\x05Tidak`).
- **Prompt Memory Card Tambahan**: Menerjemahkan dialog konfirmasi salin dan format (*"Salin ke MEMORY CARD Slot ...?"* dan *"Format MEMORY CARD di Slot ...?"*).
- **Menu Item**: Menerjemahkan keterangan item yang terlewat (`Restores 500 HP/Single` -> **`Pulihkan 500 HP/1`**) serta tab **`Use`** -> **`Pakai`** (`Pakai` / `Urut` / `Rapikan`) lengkap dengan pembaruan pointer tabelnya.

### Otomatisasi Rebuild & Inject CD Image PS1
- **Skrip `rebuild_and_inject_wa2.py` & `jalankan_inject_wa2.bat`**: Menyediakan alat otomatis pengganti *Import File* manual CDMage yang membaca ISO9660 LBA, melakukan rebuild biner dari JSON (opsional), menyuntikkan `STGEVT.BIN`, `WILDARM2.EXE`, dan `UTIL.OVR` ke `.bin` (Disc 1 & Disc 2) sektor demi sektor, menghitung ulang **EDC & Reed-Solomon ECC (MODE2/2352)**, membuat `.cue`, dan memverifikasi 0 sektor korup.

---

## [v0.9.9] — 2026-11-30

### Audit QA Manual Menyeluruh (`wa2_strings_all_id.json` & `STGEVT.BIN`)
- **Audit Per 1.000 Baris (`0–20651`) & Audit Ulang Per 3.000 Baris**: Memeriksa dan memoles seluruh 17.294 baris *editable* beserta duplikatnya:
  - **Batch `0–6000`**: 160+ perbaikan gaya bahasa, pemenggalan baris, dan sinkronisasi biner awal (termasuk 55 baris batas ketat di `STGEVT.BIN`).
  - **Batch `6001–14000`**: 178+ perbaikan unik beserta duplikatnya untuk diksi alami, ejaan KBBI, dan tanda baca.
  - **Batch `14001–15000`**: 19 perbaikan (18 chunk disinkronkan).
  - **Batch `15001–16000`**: 24 perbaikan unik / 54 baris termasuk duplikat (37 chunk disinkronkan).
  - **Batch `16001–17000`**: 14 perbaikan (13 chunk disinkronkan).
  - **Batch `17001–18000`**: 19 perbaikan (16 chunk disinkronkan).
  - **Batch `18001–19000`**: 6 perbaikan (5 chunk disinkronkan).
  - **Batch `19001–20651`**: 26 perbaikan unik / 54 baris termasuk duplikat (47 chunk disinkronkan).
  - **Pembersihan Lanjutan**: Mengganti 94+ sisa kata kaku (`ialah`, `yakni`, `tersebut`, `bagai`, `bak`, `kini`, `amat`, `tuk`, serta kata ganti terpotong `ku`/`Ku` -> `aku`/`Aku`) menjadi bahasa Indonesia kasual yang natural.
- **Verifikasi Teknis Global (`0` Error)**:
  - `vis_over = 0` (maksimal `<= 35` karakter terlihat per baris, dengan ekspansi `{n}` sepanjang 7 karakter).
  - `lines_over = 0` (maksimal `<= 3` baris per kotak dialog).
  - `var_err = 0` dan `ctrl_err = 0` (kode kontrol PS1 dan variabel `{0}`–`{9}` utuh 100%).
  - `bin_over = 0` (seluruh ukuran halaman biner dan ukuran total file terjaga persis: `STGEVT.BIN` `10.813.440` B, `UTIL.OVR` `505.856` B, `WILDARM2.EXE` `940.032` B).

### Penyempurnaan `WILDARM2.EXE` (~677 / 726 string)
- Menerjemahkan **74 string tambahan** pada antarmuka menu, status elemen/atribut, pengaturan kontroler, deskripsi jurus ARM/sihir/skill (`0x0bb30..0x0d000`), dan pesan pertarungan/sistem (sisanya berupa nama proper item/skill dan label pendek umum).

---

## [v0.9.4 – v0.9.8] — Gelombang Terjemahan Lengkap `STGEVT.BIN` & `UTIL.OVR`
- **`STGEVT.BIN` (100,0% — 20.607 / 20.607 baris)**: Menyelesaikan seluruh 7 gelombang terjemahan (*wave 1–7*) untuk dialog cerita utama, NPC, papan petunjuk, buku lore, dan 3.313 baris sistem/prolog/penamaan terkunci.
- **`UTIL.OVR` (100,0% — 547 / 547 halaman)**: Menyelesaikan seluruh dialog komunikator (*Communicator Briefings*) dan *greedy byte-safe reflow* agar tidak ada kalimat terpotong di luar kotak.

---

## [v0.8.4 – v0.8.6] — Ekspansi `WILDARM2.EXE` & Standarisasi Glosarium
- Menerjemahkan **603+ baris** deskripsi item, aksesoris, Medium, pesan Memory Card, dan antarmuka sistem di `WILDARM2.EXE`.
- Menetapkan standar glosarium tetap:
  - `Castle` -> `Kastil` (`Kastil Sylvaland`, `Kastil Slayheim`, `Kastil Meria Boule`); `Palace` sebagai nama desa/komoditas -> `Desa Palace` / `Gandum Palace`.
  - `Crimson Noble` -> `Bangsawan Merah`; `Town of Meria` -> `Kota Meria`; `Inland Sea` -> `Laut Dalam`; `Raline Observatory` -> `Observatorium Raline`.
  - Istilah khas tetap dipertahankan: `Guardian Blade`, `Landing Pad`, `Withered Ruins`, `Mt.`, serta ejaan baku KBBI (`kesatria`, `beranak-pinak`, `meluluhlantakkan`).

---

## [v0.1.0 – v0.8.0 / v1.0–v13] — Fondasi Proyek & Paket Open-Source
- Ekstraksi awal string dialog `STGEVT.BIN` ke `wa2_strings_all_id.json` (20.652 entri) dan string biner tambahan ke `extra_translations.json`.
- Pembuatan skrip `apply_extra_patches.py` dan paket sumber terbuka bebas aset berhak cipta (DMCA-safe).
- Penerapan pipeline validasi panjang baris 35 karakter, proteksi kode kontrol PS1 (`\x05`, `\x06`, `\x0a`, `\x0b`, `\x11`, `\x12`, `\x18`), dan pengemasan rilis patch `v0.9.9`.
