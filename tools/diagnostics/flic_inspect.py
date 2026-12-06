"""Inspect Crusader FLICS (AVI audio streams + TXT/IFF subtitles) and FONTS.FLX metrics."""

import struct
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

GAMES = {
    "remorse": REPO_ROOT / "private_test" / "games" / "remorse",
    "regret": REPO_ROOT / "private_test" / "games" / "regret",
}


def inspect_avi_streams(path: Path) -> dict:
    """Parse RIFF AVI header to detect video dims, fps, frames, and audio stream presence."""
    data = path.read_bytes()
    info = {"size": len(data), "has_audio": False, "width": 0, "height": 0, "frames": 0, "audio_bytes": 0}
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"AVI ":
        info["error"] = "not RIFF AVI"
        return info
    # Quick chunk walk inside hdrl
    pos = 12
    end = min(len(data), 65536)
    while pos + 8 <= end:
        tag = data[pos : pos + 4]
        sz = struct.unpack_from("<I", data, pos + 4)[0]
        if tag == b"LIST" and pos + 12 <= end:
            ltype = data[pos + 8 : pos + 12]
            if ltype in (b"hdrl", b"strl"):
                pos += 12
                continue
        elif tag == b"avih" and pos + 8 + 40 <= len(data):
            us_per_frame, _, _, _, total_frames, _, _, _, w, h = struct.unpack_from("<10I", data, pos + 8)
            info["frames"] = total_frames
            info["width"] = w
            info["height"] = h
            info["fps"] = round(1_000_000 / us_per_frame, 2) if us_per_frame else 0
        elif tag == b"strh" and pos + 16 <= len(data):
            fcc_type = data[pos + 8 : pos + 12]
            if fcc_type == b"auds":
                info["has_audio"] = True
                info["audio_len"] = struct.unpack_from("<I", data, pos + 8 + 32)[0]
        pos += 8 + sz + (sz & 1)
    return info


def parse_txt_subs(path: Path):
    entries = []
    frameno = 0
    for line in path.read_bytes().decode("latin-1").splitlines():
        if line.startswith("@frame "):
            if frameno > 0:
                entries.append((frameno, ""))
            frameno = int(line[7:].strip())
        elif frameno >= 0:
            entries.append((frameno, line))
            frameno = -1
    return entries


def parse_iff_subs(path: Path):
    raw = path.read_bytes()
    entries = []
    langs = []
    if raw[:4] != b"FORM" or raw[8:12] != b"LANG":
        return langs, entries
    pos = 12
    while pos + 8 <= len(raw):
        tag = raw[pos : pos + 4].decode("ascii", errors="replace")
        llen = struct.unpack_from(">I", raw, pos + 4)[0]
        pos += 8
        end = pos + llen
        langs.append(tag)
        if tag == "ENGL":
            p = pos
            while p + 5 <= end:
                frame = struct.unpack_from("<I", raw, p)[0]
                slen = raw[p + 4]
                p += 5
                txt = raw[p : p + slen].rstrip(b"\x00").decode("latin-1")
                p += slen
                entries.append((frame, txt))
        pos = end + (llen & 1)
    return langs, entries


def inspect_fonts(font_flx: Path):
    data = font_flx.read_bytes()
    count = struct.unpack_from("<I", data, 0x54)[0]
    print(f"=== FONTS.FLX ({font_flx}) ===")
    for i in range(count):
        off, sz = struct.unpack_from("<II", data, 0x80 + i * 8)
        if not off or not sz:
            continue
        buf = data[off : off + sz]
        # U8/Crusader shape archive font header: 6 bytes (unk, unk, framecount uint16)
        nframes = struct.unpack_from("<H", buf, 4)[0] if len(buf) >= 6 else 0
        # Inspect glyph 'A' (65) and 'g' (103) frame dimensions (U8 shape frame format)
        dims = []
        for ch in (65, 77, 103):  # 'A', 'M', 'g'
            if ch < nframes and 6 + ch * 6 + 6 <= len(buf):
                foff = buf[6 + ch * 6] | (buf[6 + ch * 6 + 1] << 8) | (buf[6 + ch * 6 + 2] << 16)
                fsz = buf[6 + ch * 6 + 4] | (buf[6 + ch * 6 + 5] << 8)
                if foff and foff + 18 <= len(buf):
                    # ShapeFrame U8 header: 8 bytes unk, then comp(2), w(2), h(2), xoff(2), yoff(2)
                    w, h, xoff, yoff = struct.unpack_from("<HHhh", buf, foff + 10)
                    dims.append(f"{chr(ch)}={w}x{h}(y={yoff})")
        print(f"  Font {i:2d}: size={sz:6d}, glyphs={nframes:3d}  {', '.join(dims)}")


def inspect_game(game: str):
    root = GAMES[game]
    flics = root / "FLICS"
    avis = sorted(flics.glob("*.AVI"))
    subs = sorted(list(flics.glob("*.TXT")) + list(flics.glob("*.IFF")))
    sub_map = {p.stem.upper(): p for p in subs}
    avi_map = {p.stem.upper(): p for p in avis}

    print(f"\n================ {game.upper()} ================")
    non_empty_lines = 0
    clear_lines = 0
    max_len = 0
    max_sample = ""
    non_ascii = set()
    ctrl_chars = set()
    iff_langs = set()

    for stem, sp in sorted(sub_map.items()):
        if sp.suffix.upper() == ".TXT":
            rows = parse_txt_subs(sp)
        else:
            langs, rows = parse_iff_subs(sp)
            iff_langs.update(langs)
        for frame, txt in rows:
            if txt.strip():
                non_empty_lines += 1
                if len(txt) > max_len:
                    max_len = len(txt)
                    max_sample = f"{stem}:{frame} ({len(txt)}) {txt!r}"
                for ch in txt:
                    if ord(ch) >= 128:
                        non_ascii.add((ord(ch), ch))
                    elif ord(ch) < 32:
                        ctrl_chars.add(ord(ch))
            else:
                clear_lines += 1

    print(f"Subtitles: {len(subs)} files, {non_empty_lines} text lines, {clear_lines} clear cues")
    if iff_langs:
        print(f"  IFF language chunks present: {sorted(iff_langs)}")
    print(f"  Longest line: {max_sample}")
    print(f"  Non-ASCII bytes: {sorted(non_ascii)}, ctrl chars: {sorted(ctrl_chars)}")

    print("AVIs WITHOUT subtitle file:")
    with_audio = []
    silent = []
    for stem, ap in sorted(avi_map.items()):
        if stem not in sub_map:
            info = inspect_avi_streams(ap)
            entry = f"{stem} ({info['width']}x{info['height']}, {info['frames']}f, {info.get('fps',0)}fps, {info['size']//1024}KB)"
            if info["has_audio"]:
                with_audio.append(entry)
            else:
                silent.append(entry)
    print(f"  WITH audio track ({len(with_audio)}):")
    for x in with_audio:
        print(f"    - {x}")
    print(f"  SILENT / no audio track ({len(silent)}):")
    for x in silent:
        print(f"    - {x}")

    orphans = sorted(set(sub_map) - set(avi_map))
    if orphans:
        print(f"  Subtitle files without AVI: {orphans}")

    inspect_fonts(root / "STATIC" / "FONTS.FLX")


def main():
    for g in ("remorse", "regret"):
        inspect_game(g)


if __name__ == "__main__":
    main()
