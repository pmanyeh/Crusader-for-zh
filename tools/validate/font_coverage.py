"""Check that every character used by Crusader translations exists in a font.

Reads the font's TrueType/OpenType `cmap` table directly (formats 4 and 12),
requiring zero third-party packages.

Usage:
  python tools/validate/font_coverage.py <font.ttf|otf> <file-or-dir> [...]

For .po files only msgstr strings are checked (using po_compile's exact parser).
For .tsv files only the `translation` column (or column 3) is checked.
Crusader control characters (^ and *) and ASCII control chars are ignored.

Exit status: 0 if every character is covered, 1 otherwise.
"""

from __future__ import annotations

import os
import struct
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "catalog"))
import po_compile  # noqa: E402

IGNORED = set("\t\r\n")
CRU_CONTROLS = set("^*")


def read_cmap(path: str) -> set[int]:
    data = open(path, "rb").read()
    num_tables = struct.unpack_from(">H", data, 4)[0]
    cmap_off = None
    for i in range(num_tables):
        tag, _, off, _ = struct.unpack_from(">4sIII", data, 12 + 16 * i)
        if tag == b"cmap":
            cmap_off = off
            break
    if cmap_off is None:
        raise ValueError(f"no cmap table in {path}")

    n = struct.unpack_from(">H", data, cmap_off + 2)[0]
    subtables = []
    for i in range(n):
        pid, eid, off = struct.unpack_from(">HHI", data, cmap_off + 4 + 8 * i)
        subtables.append((pid, eid, cmap_off + off))

    chars: set[int] = set()
    for pid, eid, off in subtables:
        if not (pid == 3 and eid in (1, 10)) and pid != 0:
            continue
        fmt = struct.unpack_from(">H", data, off)[0]
        if fmt == 4:
            segx2 = struct.unpack_from(">H", data, off + 6)[0]
            ends = struct.unpack_from(">%dH" % (segx2 // 2), data, off + 14)
            starts = struct.unpack_from(">%dH" % (segx2 // 2), data, off + 16 + segx2)
            deltas = struct.unpack_from(">%dh" % (segx2 // 2), data, off + 16 + 2 * segx2)
            ro_off = off + 16 + 3 * segx2
            ranges = struct.unpack_from(">%dH" % (segx2 // 2), data, ro_off)
            for s, (start, end, delta, ro) in enumerate(zip(starts, ends, deltas, ranges)):
                for c in range(start, end + 1):
                    if c == 0xFFFF:
                        continue
                    if ro == 0:
                        gid = (c + delta) & 0xFFFF
                    else:
                        addr = ro_off + 2 * s + ro + 2 * (c - start)
                        gid = struct.unpack_from(">H", data, addr)[0]
                        if gid:
                            gid = (gid + delta) & 0xFFFF
                    if gid:
                        chars.add(c)
        elif fmt == 12:
            ngroups = struct.unpack_from(">I", data, off + 12)[0]
            for g in range(ngroups):
                start, end, gid = struct.unpack_from(">III", data, off + 16 + 12 * g)
                for c in range(start, end + 1):
                    if gid + (c - start):
                        chars.add(c)
    return chars


def text_of(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".po":
        out = []
        for e in po_compile.parse_po(path):
            if e.obsolete or (e.msgid == "" and e.msgctxt is None):
                continue
            if e.msgstr:
                out.append(e.msgstr)
        return "\n".join(out)
    text = open(path, encoding="utf-8-sig").read()
    if ext == ".tsv":
        lines = [l for l in text.splitlines() if l.strip() and not l.startswith("#")]
        if not lines:
            return ""
        header = [c.strip() for c in lines[0].split("\t")]
        idx = header.index("translation") if "translation" in header else min(2, len(header) - 1)
        out = []
        for l in lines[1:]:
            cols = l.split("\t")
            if idx < len(cols):
                out.append(cols[idx])
        return "\n".join(out)
    return text


def iter_files(paths: list[str]):
    for p in paths:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for f in sorted(files):
                    if f.endswith((".po", ".tsv", ".txt")):
                        yield os.path.join(root, f)
        else:
            yield p


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    font = sys.argv[1]
    covered = read_cmap(font)

    used: Counter[str] = Counter()
    where: dict[str, str] = {}
    for f in iter_files(sys.argv[2:]):
        for ch in text_of(f):
            if ch in IGNORED or ch in CRU_CONTROLS or ord(ch) < 0x20:
                continue
            used[ch] += 1
            where.setdefault(ch, f)

    missing = sorted((c for c in used if ord(c) not in covered), key=lambda c: -used[c])
    print(f"font: {os.path.basename(font)}  glyphs: {len(covered)}")
    print(f"distinct characters used: {len(used)}  missing: {len(missing)}")
    for c in missing:
        print(f"  U+{ord(c):04X} {c}  x{used[c]}  first in {where[c]}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
