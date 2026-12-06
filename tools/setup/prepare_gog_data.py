"""Prepare read-only Crusader: No Remorse / No Regret game directories for ScummVM.

GOG installs place patched STATIC/, USECODE/, SOUND/ on disk while leaving the
CD-ROM assets (FLICS/ videos & subtitles, SOUND/*.AMF music, STATIC/CREDITS.DAT,
CRED.DAT, CRED.PAL, HELP*.BMP) inside GAME.GOG (ISO9660 image).

Order of extraction is critical:
  1. Extract FLICS/, SOUND/, STATIC/ from GAME.GOG (base CD image).
  2. Overlay installed STATIC/, USECODE/, SOUND/ from the GOG folder on top, so
     patched V1.21 (Remorse) / V1.06 (Regret) files always win over the older
     unpatched CD image files (e.g., Remorse V1.01 inside GAME.GOG).
  3. Verify USECODE/EUSECODE.FLX MD5 and size against ScummVM detection_tables.h.

Source GOG folders are opened strictly read-only and are never modified.

Usage:
  python tools/setup/prepare_gog_data.py
  python tools/setup/prepare_gog_data.py --game remorse --src <gog_dir> --dst <out_dir>
"""

import argparse
import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

EXPECTED = {
    "remorse": {
        "default_src": Path(r"D:\MyGames\Gog Galaxy\games\Crusader No Remorse"),
        "default_dst": REPO_ROOT / "private_test" / "games" / "remorse",
        "eusecode_size": 556613,
        "eusecode_md5": "0a0f64507adc4f280129c735ee9cad42",
        "iso_dirs": ("FLICS", "SOUND", "STATIC"),
    },
    "regret": {
        "default_src": Path(r"D:\MyGames\Gog Galaxy\games\Crusader No Regret"),
        "default_dst": REPO_ROOT / "private_test" / "games" / "regret",
        "eusecode_size": 481652,
        "eusecode_md5": "1bb360156b7240a1f05eb9bda01c54db",
        "iso_dirs": ("FLICS", "SOUND", "STATIC"),
    },
}


def md5_file(path: Path, max_bytes: int | None = None) -> str:
    h = hashlib.md5()
    rem = max_bytes
    with path.open("rb") as f:
        while True:
            to_read = (1 << 20) if rem is None else min(1 << 20, rem)
            if to_read <= 0:
                break
            chunk = f.read(to_read)
            if not chunk:
                break
            h.update(chunk)
            if rem is not None:
                rem -= len(chunk)
    return h.hexdigest()


def extract_iso_dirs(iso_path: Path, dst_dir: Path, wanted_dirs: tuple[str, ...]) -> tuple[int, int]:
    """Extract selected top-level directories from a standard ISO9660 image."""
    wanted_upper = {d.upper() for d in wanted_dirs}
    extracted = 0
    skipped = 0

    with iso_path.open("rb") as f:
        f.seek(16 * 2048)
        pvd = f.read(2048)
        if pvd[1:6] != b"CD001":
            raise RuntimeError(f"{iso_path} is not a standard 2048-byte ISO9660 image")

        root_rec = pvd[156 : 156 + 34]
        root_lba = struct.unpack("<I", root_rec[2:6])[0]
        root_len = struct.unpack("<I", root_rec[10:14])[0]

        def walk(lba: int, length: int, rel_parts: list[str]) -> None:
            nonlocal extracted, skipped
            f.seek(lba * 2048)
            sectors = (length + 2047) // 2048
            data = f.read(sectors * 2048)
            pos = 0
            while pos < length:
                rec_len = data[pos]
                if rec_len == 0:
                    pos = ((pos // 2048) + 1) * 2048
                    continue
                elba = struct.unpack("<I", data[pos + 2 : pos + 6])[0]
                elen = struct.unpack("<I", data[pos + 10 : pos + 14])[0]
                flags = data[pos + 25]
                nlen = data[pos + 32]
                raw_name = data[pos + 33 : pos + 33 + nlen].decode("ascii", errors="replace")
                pos += rec_len

                if raw_name in ("\x00", "\x01"):
                    continue
                clean = raw_name.split(";")[0]
                if not rel_parts:
                    if not (flags & 2) or clean.upper() not in wanted_upper:
                        continue
                    walk(elba, elen, [clean.upper()])
                else:
                    parts = rel_parts + [clean.upper()]
                    if flags & 2:
                        walk(elba, elen, parts)
                    else:
                        out_path = dst_dir.joinpath(*parts)
                        out_path.parent.mkdir(parents=True, exist_ok=True)
                        if out_path.exists() and out_path.stat().st_size == elen:
                            skipped += 1
                            continue
                        f.seek(elba * 2048)
                        rem = elen
                        with out_path.open("wb") as out_f:
                            while rem > 0:
                                chunk = f.read(min(1 << 20, rem))
                                if not chunk:
                                    raise RuntimeError(f"Unexpected EOF extracting {'/'.join(parts)}")
                                out_f.write(chunk)
                                rem -= len(chunk)
                        extracted += 1

        walk(root_lba, root_len, [])

    return extracted, skipped


def overlay_disk_dirs(src_dir: Path, dst_dir: Path, dirs: tuple[str, ...]) -> tuple[int, int]:
    """Copy installed GOG directories over ISO files so patched files win."""
    copied = 0
    skipped = 0
    for d in dirs:
        sroot = src_dir / d
        if not sroot.is_dir():
            raise RuntimeError(f"Missing required directory: {sroot}")
        for item in sroot.rglob("*"):
            if item.is_dir():
                continue
            rel = item.relative_to(src_dir)
            out_path = dst_dir.joinpath(*[p.upper() for p in rel.parts])
            out_path.parent.mkdir(parents=True, exist_ok=True)
            if (
                out_path.exists()
                and out_path.stat().st_size == item.stat().st_size
                and md5_file(out_path) == md5_file(item)
            ):
                skipped += 1
                continue
            shutil.copy2(item, out_path)
            copied += 1
    return copied, skipped


def prepare_one(game: str, src_dir: Path, dst_dir: Path) -> bool:
    spec = EXPECTED[game]
    iso_path = src_dir / "GAME.GOG"
    if not src_dir.is_dir() or not iso_path.is_file():
        print(f"[ERROR] {game}: source directory or GAME.GOG not found at {src_dir}")
        return False

    print(f"=== Preparing {game} ===")
    print(f"  Source (read-only): {src_dir}")
    print(f"  Target:             {dst_dir}")
    dst_dir.mkdir(parents=True, exist_ok=True)

    ext_n, ext_skip = extract_iso_dirs(iso_path, dst_dir, spec["iso_dirs"])
    print(f"  ISO extract ({', '.join(spec['iso_dirs'])}): {ext_n} extracted, {ext_skip} unchanged")

    ov_n, ov_skip = overlay_disk_dirs(src_dir, dst_dir, ("STATIC", "USECODE", "SOUND"))
    print(f"  Disk overlay (STATIC, USECODE, SOUND): {ov_n} copied, {ov_skip} unchanged")

    uc_path = dst_dir / "USECODE" / "EUSECODE.FLX"
    if not uc_path.is_file():
        print(f"  [FAIL] Missing {uc_path}")
        return False
    actual_size = uc_path.stat().st_size
    # ScummVM AD_ENTRY1s hashes the first 5000 bytes of the file.
    actual_md5_5k = md5_file(uc_path, 5000)
    ok = (actual_size == spec["eusecode_size"] and actual_md5_5k == spec["eusecode_md5"])
    status = "PASS" if ok else "WARN (hash mismatch)"
    print(f"  USECODE/EUSECODE.FLX: size={actual_size}, md5(first 5000B)={actual_md5_5k} -> {status}")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare Crusader GOG game files for ScummVM.")
    parser.add_argument("--game", choices=("all", "remorse", "regret"), default="all")
    parser.add_argument("--src", type=Path, help="Override GOG source folder (single game only)")
    parser.add_argument("--dst", type=Path, help="Override destination folder (single game only)")
    args = parser.parse_args()

    games = ("remorse", "regret") if args.game == "all" else (args.game,)
    if len(games) > 1 and (args.src or args.dst):
        print("--src/--dst can only be used with a single --game", file=sys.stderr)
        return 2

    all_ok = True
    for g in games:
        src = args.src or EXPECTED[g]["default_src"]
        dst = args.dst or EXPECTED[g]["default_dst"]
        all_ok = prepare_one(g, src, dst) and all_ok

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
