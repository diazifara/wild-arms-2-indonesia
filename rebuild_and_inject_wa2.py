#!/usr/bin/env python3
"""
Wild Arms 2 (USA) — All-in-One Rebuild & PS1 CD Image Injector (MODE2/2352)
===========================================================================
Otomatisasi penuh pengganti "Import File" manual di CDMage:
  1. Membaca struktur ISO9660 pada image PS1 (.bin MODE2/2352 atau .iso 2048).
  2. (Opsional) Mengekstrak STG/STGEVT.BIN, EXE/WILDARM2.EXE, SYS/UTIL.OVR
     dari Disc 1 asli, lalu melakukan rebuild terjemahan dari
     wa2_strings_all_id.json + extra_translations.json.
  3. Menyuntikkan (inject) ketiga file hasil patch ke Disc 1 & Disc 2 .bin
     sektor-demi-sektor lengkap dengan hitung ulang EDC + ECC (P & Q parity)
     standar PS1 MODE2/Form 1 (identik dengan CDMage Import File).
  4. Memverifikasi seluruh sektor yang di-inject (bebas korupsi EDC/ECC).

Tanpa dependensi eksternal — cukup Python 3.8+.
"""

import argparse
import collections
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import zipfile

# ==============================================================================
# 1. PS1 MODE2 / FORM 1 EDC & REED-SOLOMON ECC (P & Q PARITY)
#    Mengikuti standar ECMA-130 / Yellow Book (identik dengan CDMage & ECM)
# ==============================================================================
_ECC_F_LUT = [0] * 256
_ECC_B_LUT = [0] * 256
_EDC_LUT = [0] * 256

def _init_tables():
    for i in range(256):
        j = (i << 1) ^ (0x11D if (i & 0x80) else 0)
        _ECC_F_LUT[i] = j & 0xFF
        _ECC_B_LUT[i ^ j] = i
        edc = i
        for _ in range(8):
            edc = (edc >> 1) ^ (0xD8018001 if (edc & 1) else 0)
        _EDC_LUT[i] = edc & 0xFFFFFFFF

_init_tables()

def compute_edc(data: bytes) -> int:
    edc = 0
    lut = _EDC_LUT
    for b in data:
        edc = (edc >> 8) ^ lut[(edc ^ b) & 0xFF]
    return edc & 0xFFFFFFFF

def _ecc_compute_block(src: bytes, major_count: int, minor_count: int,
                       major_mult: int, minor_inc: int) -> bytes:
    size = major_count * minor_count
    f_lut = _ECC_F_LUT
    b_lut = _ECC_B_LUT
    out = bytearray(major_count * 2)
    for major in range(major_count):
        idx = (major >> 1) * major_mult + (major & 1)
        ecc_a = 0
        ecc_b = 0
        for _ in range(minor_count):
            temp = src[idx]
            idx += minor_inc
            if idx >= size:
                idx -= size
            ecc_a ^= temp
            ecc_b ^= temp
            ecc_a = f_lut[ecc_a]
        ecc_a = b_lut[f_lut[ecc_a] ^ ecc_b]
        out[major] = ecc_a
        out[major + major_count] = ecc_a ^ ecc_b
    return bytes(out)

def compute_mode2_form1_edc_ecc(sector_2352: bytearray) -> None:
    """Menghitung ulang EDC (4B), P-parity (172B), dan Q-parity (104B) secara in-place."""
    # EDC dihitung atas Subheader (0x10..0x17) + User Data (0x18..0x817) = 2056 byte
    edc = compute_edc(bytes(sector_2352[0x10:0x818]))
    struct.pack_into("<I", sector_2352, 0x818, edc)

    # Untuk MODE2 Form 1, 4 byte header (0x0C..0x0F) dianggap nol saat hitung P/Q ECC
    ecc_src = bytearray(b"\x00\x00\x00\x00")
    ecc_src.extend(sector_2352[0x10:0x81C])  # 4 + 2060 = 2064 byte

    # P-parity: 86 * 2 = 172 byte (offset 0x81C..0x8C7)
    p_ecc = _ecc_compute_block(bytes(ecc_src), 86, 24, 2, 86)
    sector_2352[0x81C:0x8C8] = p_ecc

    # Q-parity: 52 * 2 = 104 byte (offset 0x8C8..0x92F)
    ecc_src.extend(p_ecc)  # 2064 + 172 = 2236 byte
    q_ecc = _ecc_compute_block(bytes(ecc_src), 52, 43, 86, 88)
    sector_2352[0x8C8:0x930] = q_ecc

def verify_mode2_form1_sector(sector_2352: bytes) -> bool:
    """Memeriksa kecocokan EDC + P-parity + Q-parity sektor MODE2/Form 1."""
    if len(sector_2352) != 2352:
        return False
    if sector_2352[0:12] != b"\x00\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\x00":
        return False
    if sector_2352[15] != 2:
        return False
    tmp = bytearray(sector_2352)
    compute_mode2_form1_edc_ecc(tmp)
    return tmp[0x818:0x930] == sector_2352[0x818:0x930]

# ==============================================================================
# 2. ISO9660 PARSER & INJECTOR (MODE2/2352 RAW BIN & 2048 ISO)
# ==============================================================================
class PS1CDImage:
    def __init__(self, path: str):
        self.path = path
        self.size = os.path.getsize(path)
        with open(path, "rb") as f:
            head = f.read(16)
        if head[:12] == b"\x00\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\x00":
            self.sector_size = 2352
            self.data_offset = 24 if head[15] == 2 else 16
            self.mode = head[15]
        else:
            self.sector_size = 2048
            self.data_offset = 0
            self.mode = 0

    def read_sector_data(self, f, lba: int) -> bytes:
        f.seek(lba * self.sector_size + self.data_offset)
        return f.read(2048)

    def _parse_dir(self, f, dir_lba: int, dir_size: int):
        entries = {}
        sectors = (dir_size + 2047) // 2048
        raw = bytearray()
        for s in range(sectors):
            raw.extend(self.read_sector_data(f, dir_lba + s))
        pos = 0
        while pos < dir_size:
            rec_len = raw[pos]
            if rec_len == 0:
                # Lompat ke awal sektor berikutnya
                pos = ((pos // 2048) + 1) * 2048
                continue
            lba = struct.unpack_from("<I", raw, pos + 2)[0]
            data_len = struct.unpack_from("<I", raw, pos + 10)[0]
            flags = raw[pos + 25]
            name_len = raw[pos + 32]
            name_raw = raw[pos + 33:pos + 33 + name_len].decode("latin1", errors="ignore")
            name = name_raw.split(";")[0].upper()
            is_dir = bool(flags & 0x02)
            if name not in ("\x00", "\x01", ""):
                entries[name] = (lba, data_len, is_dir)
            pos += rec_len
        return entries

    def find_file(self, iso_path: str):
        """Mencari file seperti 'STG/STGEVT.BIN' di dalam ISO9660. Mengembalikan (lba, size)."""
        parts = [p.upper() for p in iso_path.replace("\\", "/").strip("/").split("/") if p]
        with open(self.path, "rb") as f:
            pvd = self.read_sector_data(f, 16)
            if pvd[1:6] != b"CD001":
                raise ValueError(f"Primary Volume Descriptor CD001 tidak ditemukan di {self.path}")
            root_lba = struct.unpack_from("<I", pvd, 156 + 2)[0]
            root_size = struct.unpack_from("<I", pvd, 156 + 10)[0]
            cur_lba, cur_size = root_lba, root_size
            for idx, part in enumerate(parts):
                entries = self._parse_dir(f, cur_lba, cur_size)
                if part not in entries:
                    raise FileNotFoundError(f"Path '{iso_path}' tidak ditemukan di dalam {self.path}")
                lba, size, is_dir = entries[part]
                if idx < len(parts) - 1:
                    if not is_dir:
                        raise NotADirectoryError(f"'{part}' bukan folder di {self.path}")
                    cur_lba, cur_size = lba, size
                else:
                    return lba, size
        raise FileNotFoundError(iso_path)

    def extract_file(self, iso_path: str, dest_path: str):
        lba, size = self.find_file(iso_path)
        os.makedirs(os.path.dirname(os.path.abspath(dest_path)), exist_ok=True)
        sectors = (size + 2047) // 2048
        rem = size
        with open(self.path, "rb") as fin, open(dest_path, "wb") as fout:
            for s in range(sectors):
                chunk = self.read_sector_data(fin, lba + s)
                take = min(2048, rem)
                fout.write(chunk[:take])
                rem -= take
        return lba, size

    def inject_file(self, iso_path: str, src_path: str) -> tuple:
        """
        Menyuntikkan file ke dalam CD image secara in-place (sama seperti CDMage Import File).
        Ukuran file harus <= ukuran asli di image (atau tepat sama).
        """
        lba, orig_size = self.find_file(iso_path)
        with open(src_path, "rb") as f:
            new_data = f.read()
        if len(new_data) != orig_size:
            raise ValueError(
                f"Ukuran {iso_path} tidak cocok! Di image: {orig_size:,} B, "
                f"file patch: {len(new_data):,} B. Harus persis sama."
            )
        sectors = (orig_size + 2047) // 2048
        with open(self.path, "r+b") as f:
            for s in range(sectors):
                sec_pos = (lba + s) * self.sector_size
                f.seek(sec_pos)
                chunk = new_data[s * 2048:(s + 1) * 2048]
                if len(chunk) < 2048:
                    chunk = chunk + b"\x00" * (2048 - len(chunk))
                if self.sector_size == 2352:
                    sec = bytearray(f.read(2352))
                    if len(sec) != 2352:
                        raise IOError(f"Sektor {lba + s} terpotong di {self.path}")
                    sec[self.data_offset:self.data_offset + 2048] = chunk
                    if self.mode == 2:
                        compute_mode2_form1_edc_ecc(sec)
                    f.seek(sec_pos)
                    f.write(sec)
                else:
                    f.write(chunk)
        return lba, orig_size, sectors

    def verify_file_sectors(self, iso_path: str) -> tuple:
        if self.sector_size != 2352 or self.mode != 2:
            return (0, 0)
        lba, size = self.find_file(iso_path)
        sectors = (size + 2047) // 2048
        bad = 0
        with open(self.path, "rb") as f:
            for s in range(sectors):
                f.seek((lba + s) * 2352)
                sec = f.read(2352)
                if not verify_mode2_form1_sector(sec):
                    bad += 1
        return (sectors, bad)

# ==============================================================================
# 3. REBUILD BINARIES FROM JSON (OPSIONAL: wa2_strings_all_id.json + extra)
# ==============================================================================
def _encode_editable_row(text: str, orig_page: bytes) -> bytes:
    code_map = {}
    for m in re.finditer(rb"([\x05\x0a])([0-9A-F])", orig_page):
        code_map[m.group(2).decode("ascii")] = m.group(0)
    b = text.replace("\n", "\r").encode("latin1")
    def repl(m):
        d = m.group(1).decode("ascii")
        return code_map.get(d, b"\x05" + m.group(1))
    b = re.sub(rb"\{([0-9])\}", repl, b)
    if orig_page.startswith(b"\x06") and not b.startswith(b"\x06"):
        b = b"\x06" + b
    return b

def rebuild_binaries_from_json(clean_dir: str, out_dir: str, wa2_json: str, extra_json: str):
    os.makedirs(out_dir, exist_ok=True)
    stg_in = os.path.join(clean_dir, "STG", "STGEVT.BIN")
    exe_in = os.path.join(clean_dir, "EXE", "WILDARM2.EXE")
    util_in = os.path.join(clean_dir, "SYS", "UTIL.OVR")

    stg_out = os.path.join(out_dir, "STG", "STGEVT.BIN")
    exe_out = os.path.join(out_dir, "EXE", "WILDARM2.EXE")
    util_out = os.path.join(out_dir, "SYS", "UTIL.OVR")
    for p in (stg_out, exe_out, util_out):
        os.makedirs(os.path.dirname(p), exist_ok=True)

    with open(wa2_json, "r", encoding="utf-8") as f:
        wa2 = json.load(f)["rows"]
    with open(extra_json, "r", encoding="utf-8") as f:
        exj = json.load(f)

    # 1) Patch STGEVT.BIN (editable rows + locked rows)
    with open(stg_in, "rb") as f:
        stg = bytearray(f.read())
    orig_stg_len = len(stg)
    chunks = collections.defaultdict(list)
    for idx, r in enumerate(wa2):
        chunks[r["chunk"]].append((idx, r))

    ed_patched = 0
    for ch, cs in chunks.items():
        off = cs[0][1]["off"]
        end_idx = stg.find(b"\x00", off + 1)
        if end_idx == -1:
            continue
        orig_chunk = bytes(stg[off:end_idx])
        pages = orig_chunk.split(b"\x10\x0c")
        mod = False
        for idx, r in cs:
            if r.get("editable") and r["sub"] < len(pages) and len(pages[r["sub"]]) > 0:
                pg = pages[r["sub"]]
                enc = _encode_editable_row(r["re"], pg)
                if len(enc) <= len(pg):
                    pages[r["sub"]] = enc + b" " * (len(pg) - len(enc))
                    mod = True
                    ed_patched += 1
        if mod:
            new_chunk = b"\x10\x0c".join(pages)
            if len(new_chunk) == len(orig_chunk):
                stg[off:end_idx] = new_chunk

    lk_patched = 0
    for item in exj.get("stgevt_locked", []):
        en_b = item["en"].encode("latin1")
        id_b = item["id"].encode("latin1")
        if len(id_b) > len(en_b):
            continue
        padded = id_b + b" " * (len(en_b) - len(id_b))
        start = 0
        while True:
            pos = stg.find(en_b, start)
            if pos == -1:
                break
            end = pos + len(en_b)
            if end < len(stg) and stg[end:end + 1] in (b" ", b"\x00", b"\x10"):
                stg[pos:end] = padded
                lk_patched += 1
            start = end
    assert len(stg) == orig_stg_len
    with open(stg_out, "wb") as f:
        f.write(stg)
    print(f"  [REBUILD] STGEVT.BIN: {ed_patched} editable + {lk_patched} locked ({orig_stg_len:,} B)")

    # 2) Patch WILDARM2.EXE
    with open(exe_in, "rb") as f:
        exe = bytearray(f.read())
    orig_exe_len = len(exe)
    exe_cnt = 0
    for item in exj.get("wildarm2_exe", []):
        en_b = item["en"].encode("latin1") + b"\x00"
        id_b = item["id"].encode("latin1")
        if len(id_b) > len(en_b) - 1:
            continue
        padded = id_b + b"\x00" * (len(en_b) - len(id_b))
        start = 0x01900
        while True:
            pos = exe.find(en_b, start, 0x18000)
            if pos == -1:
                break
            exe[pos:pos + len(en_b)] = padded
            exe_cnt += 1
            start = pos + len(en_b)
    assert len(exe) == orig_exe_len
    with open(exe_out, "wb") as f:
        f.write(exe)
    print(f"  [REBUILD] WILDARM2.EXE: {exe_cnt} string ({orig_exe_len:,} B)")

    # 3) Patch UTIL.OVR
    with open(util_in, "rb") as f:
        util = bytearray(f.read())
    orig_util_len = len(util)
    util_cnt = 0
    for item in exj.get("util_ovr", []):
        en_b = item["en"].encode("latin1")
        id_b = item["id"].encode("latin1")
        if len(id_b) > len(en_b):
            continue
        padded = id_b + b" " * (len(en_b) - len(id_b))
        start = 0x60800
        while True:
            pos = util.find(en_b, start, 0x70000)
            if pos == -1:
                break
            util[pos:pos + len(en_b)] = padded
            util_cnt += 1
            start = pos + len(en_b)
    assert len(util) == orig_util_len
    with open(util_out, "wb") as f:
        f.write(util)
    print(f"  [REBUILD] UTIL.OVR: {util_cnt} halaman ({orig_util_len:,} B)")

# ==============================================================================
# 4. HELPER CUE & EKSTRAK PATCH ZIP
# ==============================================================================
def write_cue_for_bin(bin_path: str):
    cue_path = os.path.splitext(bin_path)[0] + ".cue"
    bin_name = os.path.basename(bin_path)
    cue_content = (
        f'FILE "{bin_name}" BINARY\n'
        f"  TRACK 01 MODE2/2352\n"
        f"    INDEX 01 00:00:00\n"
    )
    with open(cue_path, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(cue_content)
    return cue_path

def resolve_patch_files(patch_source: str, work_dir: str) -> dict:
    """Mengambil path STGEVT.BIN, WILDARM2.EXE, UTIL.OVR dari folder atau ZIP."""
    if os.path.isfile(patch_source) and patch_source.lower().endswith(".zip"):
        extract_dir = os.path.join(work_dir, "_patch_extracted")
        os.makedirs(extract_dir, exist_ok=True)
        with zipfile.ZipFile(patch_source, "r") as zf:
            zf.extractall(extract_dir)
        base = extract_dir
    else:
        base = patch_source

    targets = {
        "STG/STGEVT.BIN": None,
        "EXE/WILDARM2.EXE": None,
        "SYS/UTIL.OVR": None,
    }
    for root, _, files in os.walk(base):
        for fn in files:
            up = fn.upper()
            full = os.path.join(root, fn)
            if up == "STGEVT.BIN":
                targets["STG/STGEVT.BIN"] = full
            elif up == "WILDARM2.EXE":
                targets["EXE/WILDARM2.EXE"] = full
            elif up == "UTIL.OVR":
                targets["SYS/UTIL.OVR"] = full
    missing = [k for k, v in targets.items() if not v]
    if missing:
        raise FileNotFoundError(f"File patch tidak ditemukan di '{patch_source}': {missing}")
    return targets

# ==============================================================================
# 5. MAIN CLI
# ==============================================================================
def main():
    ap = argparse.ArgumentParser(
        description="Wild Arms 2 (USA) Indonesia — Rebuild & PS1 CD Image Injector (MODE2/2352 + EDC/ECC)"
    )
    ap.add_argument("--disc1", help="Path ke Wild Arms 2 (USA) (Disc 1).bin")
    ap.add_argument("--disc2", help="Path ke Wild Arms 2 (USA) (Disc 2).bin")
    ap.add_argument(
        "--patch-dir",
        default="WA2_ID_PATCH_FILES_v0.9.9_QA.zip",
        help="Folder hasil ekstrak atau file ZIP patch biner (default: WA2_ID_PATCH_FILES_v0.9.9_QA.zip)",
    )
    ap.add_argument(
        "--rebuild-from-json",
        action="store_true",
        help="Ekstrak biner asli dari Disc 1, rebuild dari wa2_strings_all_id.json + extra_translations.json, lalu inject",
    )
    ap.add_argument("--wa2-json", default="wa2_strings_all_id.json", help="Path wa2_strings_all_id.json")
    ap.add_argument("--extra-json", default="extra_translations.json", help="Path extra_translations.json")
    ap.add_argument("--out-dir", default="output_id", help="Folder output BIN/CUE hasil patch (default: output_id)")
    ap.add_argument("--in-place", action="store_true", help="Timpa langsung file .bin asli (tanpa salin ke out-dir)")
    ap.add_argument("--verify-only", action="store_true", help="Hanya verifikasi sektor EDC/ECC tanpa menulis")
    ap.add_argument("--cdmage", help="Opsional: path ke CDmage.exe untuk membuka hasil setelah selesai")
    args = ap.parse_args()

    discs = []
    if args.disc1:
        discs.append(("Disc 1", args.disc1))
    if args.disc2:
        discs.append(("Disc 2", args.disc2))
    if not discs:
        print("Error: Berikan minimal --disc1 atau --disc2.")
        sys.exit(1)

    if args.verify_only:
        for label, dpath in discs:
            img = PS1CDImage(dpath)
            print(f"\n[VERIFY] {label}: {dpath} (sector={img.sector_size}B, mode={img.mode})")
            for iso_p in ("STG/STGEVT.BIN", "EXE/WILDARM2.EXE", "SYS/UTIL.OVR"):
                total, bad = img.verify_file_sectors(iso_p)
                status = "OK (0 corrupt)" if bad == 0 else f"CORRUPT ({bad} sektor!)"
                print(f"  {iso_p:<18}: {total:>5} sektor -> {status}")
        return

    os.makedirs(args.out_dir, exist_ok=True)
    work_dir = os.path.join(args.out_dir, "_work")

    # Tentukan sumber file patch (langsung dari ZIP/folder atau rebuild dari JSON)
    if args.rebuild_from_json:
        src_disc = args.disc1 or args.disc2
        print(f"[1/3] Mengekstrak biner bersih dari {src_disc}...")
        clean_dir = os.path.join(work_dir, "clean_orig")
        rebuilt_dir = os.path.join(work_dir, "rebuilt_id")
        img_src = PS1CDImage(src_disc)
        for iso_p in ("STG/STGEVT.BIN", "EXE/WILDARM2.EXE", "SYS/UTIL.OVR"):
            dest = os.path.join(clean_dir, *iso_p.split("/"))
            lba, sz = img_src.extract_file(iso_p, dest)
            print(f"  Ekstrak {iso_p:<18} (LBA {lba:>6}, {sz:>10,} B)")
        print("[2/3] Rebuild STGEVT.BIN, WILDARM2.EXE, UTIL.OVR dari JSON...")
        rebuild_binaries_from_json(clean_dir, rebuilt_dir, args.wa2_json, args.extra_json)
        patch_files = resolve_patch_files(rebuilt_dir, work_dir)
    else:
        print(f"[1/2] Menyiapkan file patch dari: {args.patch_dir}")
        patch_files = resolve_patch_files(args.patch_dir, work_dir)

    # Inject ke tiap Disc
    step_label = "[3/3]" if args.rebuild_from_json else "[2/2]"
    out_bins = []
    for label, dpath in discs:
        if args.in_place:
            target_bin = dpath
        else:
            base_name = os.path.splitext(os.path.basename(dpath))[0]
            target_bin = os.path.join(args.out_dir, f"{base_name}_ID.bin")
            print(f"\n{step_label} Menyalin {label} ke {target_bin}...")
            shutil.copy2(dpath, target_bin)

        img = PS1CDImage(target_bin)
        print(f"  Inject ke {target_bin} (format: {img.sector_size}B/sektor, Mode {img.mode})...")
        for iso_p, local_p in patch_files.items():
            lba, sz, secs = img.inject_file(iso_p, local_p)
            total, bad = img.verify_file_sectors(iso_p)
            vtxt = f"EDC/ECC OK ({total} sektor)" if img.sector_size == 2352 else "ISO 2048 OK"
            if bad > 0:
                raise RuntimeError(f"Verifikasi EDC/ECC gagal pada {iso_p}: {bad} sektor rusak!")
            print(f"    -> {iso_p:<18} | LBA {lba:>6} | {sz:>10,} B | {vtxt}")

        if img.sector_size == 2352:
            cue = write_cue_for_bin(target_bin)
            print(f"  File CUE dibuat: {cue}")
        out_bins.append(target_bin)

    # Bersihkan folder kerja sementara
    if os.path.exists(work_dir):
        shutil.rmtree(work_dir, ignore_errors=True)

    print("\nSELESAI! Image PS1 Wild Arms 2 Bahasa Indonesia siap dimainkan.")
    if args.cdmage and os.path.isfile(args.cdmage) and out_bins:
        cue_first = os.path.splitext(out_bins[0])[0] + ".cue"
        open_target = cue_first if os.path.isfile(cue_first) else out_bins[0]
        print(f"Membuka hasil di CDMage: {open_target}")
        subprocess.Popen([args.cdmage, open_target])

if __name__ == "__main__":
    main()
