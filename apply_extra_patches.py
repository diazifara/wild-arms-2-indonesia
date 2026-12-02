#!/usr/bin/env python3
"""
Wild Arms 2 (USA) - Indonesian Extra Binary Patcher (DMCA-Safe Open Source)
Applies extra_translations.json to your OWN extracted STGEVT.BIN, WILDARM2.EXE, and UTIL.OVR.
"""
import json, os

def patch_stgevt(path, entries):
    with open(path, "rb") as f:
        blob = bytearray(f.read())
    orig_len = len(blob)
    count = 0
    for item in entries:
        en_b = item["en"].encode("latin1")
        id_b = item["id"].encode("latin1")
        if len(id_b) > len(en_b):
            print(f"[SKIP OVERFLOW] STGEVT: {len(id_b)}>{len(en_b)}")
            continue
        padded = id_b + b" " * (len(en_b) - len(id_b))
        start = 0
        while True:
            idx = blob.find(en_b, start)
            if idx == -1:
                break
            end = idx + len(en_b)
            if end < len(blob) and blob[end:end+1] in (b" ", b"\x00", b"\x10"):
                blob[idx:end] = padded
                count += 1
            start = end
    assert len(blob) == orig_len
    with open(path, "wb") as f:
        f.write(blob)
    print(f"STGEVT.BIN: {count} patched (size unchanged: {orig_len:,} B)")

def patch_exe(path, entries):
    with open(path, "rb") as f:
        blob = bytearray(f.read())
    orig_len = len(blob)
    count = 0
    for item in entries:
        en_b = item["en"].encode("latin1") + b"\x00"
        id_b = item["id"].encode("latin1")
        if len(id_b) > len(en_b) - 1:
            print(f"[SKIP OVERFLOW] EXE: {len(id_b)}>{len(en_b)-1}")
            continue
        padded = id_b + b"\x00" * (len(en_b) - len(id_b))
        start = 0x01900
        while True:
            idx = blob.find(en_b, start, 0x18000)
            if idx == -1:
                break
            blob[idx:idx+len(en_b)] = padded
            count += 1
            start = idx + len(en_b)
    assert len(blob) == orig_len
    with open(path, "wb") as f:
        f.write(blob)
    print(f"WILDARM2.EXE: {count} patched (size unchanged: {orig_len:,} B)")

def patch_util(path, entries):
    with open(path, "rb") as f:
        blob = bytearray(f.read())
    orig_len = len(blob)
    count = 0
    for item in entries:
        en_b = item["en"].encode("latin1")
        id_b = item["id"].encode("latin1")
        if len(id_b) > len(en_b):
            print(f"[SKIP OVERFLOW] UTIL: {len(id_b)}>{len(en_b)}")
            continue
        padded = id_b + b" " * (len(en_b) - len(id_b))
        start = 0x60800
        while True:
            idx = blob.find(en_b, start, 0x70000)
            if idx == -1:
                break
            blob[idx:idx+len(en_b)] = padded
            count += 1
            start = idx + len(en_b)
    assert len(blob) == orig_len
    with open(path, "wb") as f:
        f.write(blob)
    print(f"UTIL.OVR: {count} patched (size unchanged: {orig_len:,} B)")

if __name__ == "__main__":
    with open("extra_translations.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    if os.path.exists("STGEVT.BIN"):
        patch_stgevt("STGEVT.BIN", data["stgevt_locked"])
    if os.path.exists("WILDARM2.EXE"):
        patch_exe("WILDARM2.EXE", data["wildarm2_exe"])
    if os.path.exists("UTIL.OVR"):
        patch_util("UTIL.OVR", data["util_ovr"])
    print("Done! Re-import your patched files into Disc 1 & Disc 2 using CDmage (MODE2/2352).")
