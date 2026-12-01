"""Check ScummVM Crusader / Ultima VIII savegames for localized (CJK) text.

Savegames must remain 100% English in all engine state sections
(presentation-time localization invariant). This script decompresses ScummVM
Ultima8/Crusader `8UMV` savegames, parses each named engine section (`GAME`,
`INFO`, `KERNEL`, `OBJECTS`, `WORLD`, `MAPS`, `CURRENTMAP`, `UCSTRINGS`,
`UCGLOBALS`, `UCLISTS`, `APP`), and fails if any CJK UTF-8 text is found in
engine state. The trailing ScummVM `SVMCR` GUI footer (which holds the user's
save slot title such as "自動儲存" and thumbnail `THMB`) is parsed separately
and reported as metadata only.

Usage:
  python tools/validate/save_text_check.py <savefile-or-dir> [--show "text"]...
Exit code 1 if CJK text was found in any engine section of any savegame.
"""
import argparse
import re
import struct
import sys
import zlib
from pathlib import Path

CJK_RANGES = [
    (0x2E80, 0x9FFF),
    (0xF900, 0xFAFF),
    (0xFE30, 0xFE4F),
    (0xFF00, 0xFFEF),
    (0x20000, 0x2FFFF),
]


def is_cjk(cp: int) -> bool:
    return any(lo <= cp <= hi for lo, hi in CJK_RANGES)


def decompress_body(raw: bytes) -> bytes:
    """Decompress gzip stream if present; otherwise return raw bytes."""
    pos = raw.find(b"\x1f\x8b\x08")
    while pos >= 0:
        try:
            d = zlib.decompressobj(16 + zlib.MAX_WBITS)
            return d.decompress(raw[pos:])
        except zlib.error:
            pos = raw.find(b"\x1f\x8b\x08", pos + 1)
    return raw


def parse_8umv(body: bytes) -> tuple[list[tuple[str, bytes]], bytes]:
    """Parse an Ultima8/Crusader 8UMV savegame into (engine_sections, footer).

    Format (SavegameWriter):
      4B magic ("8UMV"), 4B version (LE), 2B section_count (LE),
      followed by section_count records of:
        12B null-padded ASCII name, 4B payload_size (LE), <payload_size bytes>.
      After the final section, ScummVM appends the optional `SVMCR` footer
      (save slot description + `THMB` thumbnail).
    """
    if len(body) < 10 or body[:4] != b"8UMV":
        return [("<raw>", body)], b""

    _ver, count = struct.unpack_from("<IH", body, 4)
    pos = 10
    sections: list[tuple[str, bytes]] = []
    for _ in range(count):
        if pos + 16 > len(body):
            return [("<raw>", body)], b""
        name = body[pos:pos + 12].split(b"\x00", 1)[0].decode("ascii", errors="replace")
        size = struct.unpack_from("<I", body, pos + 12)[0]
        pos += 16
        if pos + size > len(body):
            return [("<raw>", body)], b""
        sections.append((name, body[pos:pos + size]))
        pos += size
    return sections, body[pos:]


def cjk_runs(data: bytes) -> list[tuple[int, str]]:
    """Find runs of valid UTF-8 that contain >= 2 CJK characters."""
    runs: list[tuple[int, str]] = []
    for m in re.finditer(rb"(?:[\xC2-\xF4][\x80-\xBF]{1,3}|[\x20-\x7E])+", data):
        chunk = m.group(0)
        try:
            text = chunk.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if re.search(r"[^\x00-\x7F]{2}", text) and sum(is_cjk(ord(c)) for c in text) >= 2:
            runs.append((m.start(), text))
    return runs


def check_save(path: Path, show_terms: list[str]) -> bool:
    raw = path.read_bytes()
    body = decompress_body(raw)
    sections, footer = parse_8umv(body)

    sec_names = ", ".join(name for name, _ in sections)
    print(f"{path}: {len(raw)}B -> {len(body)}B ({len(sections)} engine sections: {sec_names})")

    gump_names = (b"CruPickupGump", b"TextWidget", b"BarkGump", b"AskGump")
    counts = {g: 0 for g in gump_names}
    show_counts = {s: 0 for s in show_terms}
    all_runs: list[tuple[str, int, str]] = []

    for name, buf in sections:
        for g in gump_names:
            counts[g] += buf.count(g)
        for s in show_terms:
            show_counts[s] += buf.count(s.encode("latin-1"))
        for off, text in cjk_runs(buf):
            all_runs.append((name, off, text))

    summary = ", ".join(f"{g.decode()}={counts[g]}" for g in gump_names if counts[g])
    if summary:
        print(f"  objects: {summary}")
    for s, c in show_counts.items():
        print(f"  \"{s}\": {c} occurrence(s)")

    if footer:
        tag = footer[:5].decode("ascii", errors="replace")
        footer_cjk = [t for _, t in cjk_runs(footer)]
        note = f", GUI metadata CJK={footer_cjk}" if footer_cjk else ""
        print(f"  footer: {tag} ({len(footer)}B{note})")

    if all_runs:
        print(f"  FAIL: {len(all_runs)} CJK run(s) found in engine state!")
        for member, off, text in all_runs[:20]:
            print(f"    [{member}] @{off:08X}: {ascii(text[:80])}")
        return False

    print("  PASS: 0 CJK text in engine save state")
    return True


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify ScummVM Crusader/U8 savegames contain no CJK text in engine state.")
    ap.add_argument("targets", nargs="+", help="Savegame file(s) or directory(ies) to check")
    ap.add_argument("--show", action="append", default=[], help="English substring to count")
    args = ap.parse_args()

    files: list[Path] = []
    for t in args.targets:
        p = Path(t)
        if p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_file() and re.search(r"\.\d{3}$", child.name):
                    files.append(child)
        elif p.is_file():
            files.append(p)
        else:
            print(f"ERROR: path not found: {p}", file=sys.stderr)
            sys.exit(2)

    if not files:
        print("ERROR: no savegame files found", file=sys.stderr)
        sys.exit(2)

    ok = True
    for f in files:
        if not check_save(f, args.show):
            ok = False

    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
