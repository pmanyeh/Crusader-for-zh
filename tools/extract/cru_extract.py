"""Read-only deterministic text extractor for Crusader: No Remorse & No Regret.

Extracts all localizable text surfaces defined in ADR-001 and ADR-002:
  1. FMV subtitles:
     - Remorse: FLICS/*.TXT (@frame cues, matching MovieGump::loadTXTSubs)
     - Regret:  FLICS/*.IFF (ENGL chunk, matching MovieGump::loadIFFSubs)
  2. Usecode computer terminals, VMAIL kill board, DataLink objectives, and
     security/keypad screens via CFG disassembly + basic-block stack evaluation
     (reconstructing all static strings and I_numToStr + str_concat templates).
  3. Weapons & items from ScummVM's remorseweapons.ini / regretweapons.ini.
  4. Engine UI strings (ComputerGump, WeaselGump, and Phase 5 Bitmap UI overlays).

Usage:
  python tools/extract/cru_extract.py <remorse|regret|both> [--json out.json]
"""

from __future__ import annotations

import argparse
import configparser
import json
import re
import struct
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "diagnostics"))
import cru_dis  # noqa: E402

DEFAULT_GAME_DIRS = {
    "remorse": ROOT / "private_test" / "games" / "remorse",
    "regret": ROOT / "private_test" / "games" / "regret",
}

WEAPON_INIS = {
    "remorse": ROOT / "scummvm-src" / "devtools" / "create_ultima8" / "remorseweapons.ini",
    "regret": ROOT / "scummvm-src" / "devtools" / "create_ultima8" / "regretweapons.ini",
}

# Engine & Bitmap UI strings (ADR-001 D5 + Phase 5 Bitmap UI overlays)
COMMON_UI_ENTRIES: list[tuple[str, str]] = [
    ("<MORE>", "ComputerGump: bottom pagination prompt"),
    # CruMenuGump (Phase 5 bitmap UI overlays)
    ("NEW GAME", "CruMenuGump: main menu button"),
    ("LOAD GAME", "CruMenuGump: main menu button"),
    ("SAVE GAME", "CruMenuGump: main menu button"),
    ("OPTIONS", "CruMenuGump: main menu button"),
    ("CREDITS", "CruMenuGump: main menu button"),
    ("QUIT", "CruMenuGump: main menu button"),
    # DifficultyGump (Phase 5 bitmap UI overlays — verified from GUMPS.FLX shapes 73-77)
    ("DIFFICULTY LEVEL", "DifficultyGump: header banner (shape 73)"),
    ("MAMA'S BOY", "DifficultyGump: difficulty 1 (easiest, shape 74)"),
    ("WEEKEND WARRIOR", "DifficultyGump: difficulty 2 (normal, shape 75)"),
    ("LOOSE CANNON", "DifficultyGump: difficulty 3 (hard, shape 76)"),
    ("NO REMORSE", "DifficultyGump: difficulty 4 (Remorse hardest, shape 77)"),
    # QuitGump (Phase 5 bitmap UI overlays)
    ("QUIT TO DOS?", "QuitGump: quit confirmation prompt"),
    ("YES", "QuitGump / WeaselGump: confirm button"),
    ("NO", "QuitGump / WeaselGump: cancel button"),
]

REMORSE_EXTRA_UI: list[tuple[str, str]] = [
    ("Are you sure you want to buy this?", "WeaselGump: confirm purchase prompt"),
    ("Do you want anything else?", "WeaselGump: buy more prompt"),
    ("Credits:{num}", "WeaselGump: player credits readout"),
    ("Cost:{num}", "WeaselGump: item cost readout"),
    ("Purchased:{num}", "WeaselGump: purchased count readout"),
    ("Owned:{num}", "WeaselGump: owned count readout"),
    # WeaselGump bitmap buttons (Phase 5)
    ("BUY", "WeaselGump: purchase button"),
    ("AMMO", "WeaselGump: switch to ammo list button"),
    ("WEAPONS", "WeaselGump: switch to weapons list button"),
    ("EXIT", "WeaselGump: leave shop button"),
]

REGRET_EXTRA_UI: list[tuple[str, str]] = [
    ("NO REGRET", "DifficultyGump: difficulty 4 (Regret hardest)"),
]


@dataclass
class ExtractedItem:
    rel_po: str       # e.g. "flics/m01.po", "computer/TEXTFILE.po", "ui/weapons.po"
    msgctxt: str      # e.g. "movie 01A:105", "computer", "datalink", "weapon", "ui"
    msgid: str        # exact English string or {num} / {num1}.. template
    note: str         # translator context comment (#.)


def _movie_po_bucket(game: str, stem: str) -> str:
    """Group FLIC subtitle files into clean mission-based PO files per ADR-002."""
    u = stem.upper()
    if game == "remorse":
        m = re.match(r"^(\d{2})[A-Z]", u)
        if m:
            num = int(m.group(1))
            if 1 <= num <= 16:
                return f"flics/m{num:02d}.po"
            if 17 <= num <= 21:
                return "flics/weasel.po"
        return "flics/misc.po"
    else:
        if u.startswith("ANIM"):
            return "flics/anim.po"
        m = re.match(r"^(\d{2})[A-Z]", u)
        if m:
            num = int(m.group(1))
            if 1 <= num <= 10:
                return f"flics/m{num:02d}.po"
        return "flics/misc.po"


def _parse_txt_subs(path: Path) -> list[tuple[int, str]]:
    """Mirror MovieGump::loadTXTSubs (movie_gump.cpp:330-346) exactly."""
    raw = path.read_bytes().decode("latin-1")
    lines = raw.splitlines()
    subs: dict[int, str] = {}
    frameno = 0
    for line in lines:
        if line.startswith("@frame "):
            if frameno > 0:
                subs[frameno] = ""
            m = re.match(r"^\s*(-?\d+)", line[7:])
            frameno = int(m.group(1)) if m else 0
        elif frameno >= 0:
            subs[frameno] = line.rstrip("\r\n")
            frameno = -1
    return [(f, t) for f, t in sorted(subs.items()) if t]


def _parse_iff_subs(path: Path) -> list[tuple[int, str]]:
    """Mirror MovieGump::loadIFFSubs (movie_gump.cpp:348-388) for ENGL chunk."""
    data = path.read_bytes()
    if len(data) < 12 or data[:4] != b"FORM":
        return []
    if data[8:12] != b"LANG":
        return []
    pos = 12
    subs: dict[int, str] = {}
    while pos + 8 <= len(data):
        code = data[pos : pos + 4]
        ln = struct.unpack_from(">I", data, pos + 4)[0]
        pos += 8
        end = min(pos + ln, len(data))
        if code == b"ENGL":
            cur = pos
            while cur + 5 <= end:
                frameoff = struct.unpack_from("<H", data, cur)[0]
                slen = struct.unpack_from(">H", data, cur + 3)[0]
                cur += 5
                raw = data[cur : cur + slen]
                cur += slen
                text = raw.split(b"\x00", 1)[0].decode("latin-1")
                # Localization::translateMovie strips trailing CR/LF
                text = text.rstrip("\r\n")
                subs[frameoff] = text
        # Standard IFF chunks are 2-byte aligned (odd-length chunks have a 1-byte pad)
        pos = end + (ln & 1)
    return [(f, t) for f, t in sorted(subs.items()) if t]


def extract_flics(game: str, game_dir: Path) -> list[ExtractedItem]:
    flics_dir = game_dir / "FLICS"
    if not flics_dir.is_dir():
        raise FileNotFoundError(f"FLICS directory not found: {flics_dir}")

    ext = ".TXT" if game == "remorse" else ".IFF"
    files = sorted(
        (p for p in flics_dir.iterdir() if p.is_file() and p.suffix.upper() == ext),
        key=lambda p: p.name.upper(),
    )
    items: list[ExtractedItem] = []
    for p in files:
        stem = p.stem.upper()
        cues = _parse_txt_subs(p) if game == "remorse" else _parse_iff_subs(p)
        bucket = _movie_po_bucket(game, stem)
        for idx, (frame, text) in enumerate(cues):
            ctx = f"movie {stem}:{frame}"
            note = f"FLICS/{p.name} frame {frame} ({idx + 1}/{len(cues)})"
            items.append(ExtractedItem(bucket, ctx, text, note))
    return items


def _number_placeholders(text: str) -> str:
    """Replace sentinel N>=2 occurrences with {num1}..{numN}, or single with {num}."""
    sentinel = "\x01NUM\x01"
    cnt = text.count(sentinel)
    if cnt == 0:
        return text
    if cnt == 1:
        return text.replace(sentinel, "{num}")
    out = []
    idx = 0
    for part in text.split(sentinel):
        if idx > 0:
            out.append(f"{{num{idx}}}")
        out.append(part)
        idx += 1
    return "".join(out)


def _split_basic_blocks(events: dict[int, int], insns: dict[int, tuple]) -> list[list[tuple[int, tuple]]]:
    ips = sorted(insns.keys())
    targets = set(events.values())
    for ip, (op, a, _) in insns.items():
        if op in (0x51, 0x52):
            rel = int.from_bytes(a, "little", signed=True)
            targets.add(ip + 3 + rel)
    blocks: list[list[tuple[int, tuple]]] = []
    cur: list[tuple[int, tuple]] = []
    for ip in ips:
        if ip in targets and cur:
            blocks.append(cur)
            cur = []
        cur.append((ip, insns[ip]))
        if insns[ip][0] in (0x50, 0x51, 0x52, 0x7A):
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    return blocks


def _eval_block_strings(block: list[tuple[int, tuple]], num_ids: set[int]) -> list[tuple[int, str]]:
    """Symbolically fold push_str + I_numToStr + str_concat within one basic block."""
    sentinel = "\x01NUM\x01"
    # Stack holds tuples of (first_ip, value_str, is_literal_or_expr)
    stack: list[tuple[int, str]] = []
    emitted: list[tuple[int, str]] = []

    def flush():
        for ip, val in stack:
            if val != sentinel:
                emitted.append((ip, _number_placeholders(val)))
        stack.clear()

    for ip, (op, a, s) in block:
        if op == 0x0D:  # push_str
            stack.append((ip, s.decode("latin-1")))
        elif op == 0x0F:  # calli
            iid = int.from_bytes(a[1:3], "little")
            if iid in num_ids:
                stack.append((ip, sentinel))
            else:
                # Non-numToStr intrinsic consumes arguments (e.g. I_readComputer)
                flush()
        elif op == 0x16:  # str_concat
            if len(stack) >= 2:
                ip1, v1 = stack[-2]
                _, v2 = stack[-1]
                stack[-2:] = [(ip1, v1 + v2)]
            elif len(stack) == 1:
                # Concatenating onto a local variable (like DATALINK accumulator):
                # keep the current expression on stack for further consecutive concats
                pass
        elif op in (0x11, 0x57):  # call / spawn
            flush()
    flush()
    return emitted


def _is_display_text(s: str) -> bool:
    """Filter out movie filenames / short internal tags (e.g. 'mva1', '01a', 'wec')."""
    if not s or not s.strip():
        return False
    # Remove placeholders for length/space check
    plain = re.sub(r"\{num\d*\}", "", s)
    if len(plain) > 12 or " " in plain or "^" in plain or "*" in plain:
        return True
    return False


def _extract_remorse_datalink(events: dict[int, int], insns: dict[int, tuple], num_ids: set[int]) -> list[ExtractedItem]:
    """Extract Remorse DATALINK header + each '^)' bullet segment (ADR-001 D3)."""
    blocks = _split_basic_blocks(events, insns)
    items: list[ExtractedItem] = []
    seen: set[str] = set()
    for blk in blocks:
        for ip, val in _eval_block_strings(blk, num_ids):
            if not _is_display_text(val):
                continue
            if val == "MISSION OBJECTIVES:^*":
                segments = [val]
            elif "^)" in val:
                # Split literals containing multiple '^)' bullets (e.g. ip 1110)
                parts = val.split("^)")
                segments = []
                if parts[0]:
                    segments.append(parts[0])
                for p in parts[1:]:
                    segments.append("^)" + p)
            else:
                segments = [val]
            for seg in segments:
                if seg in seen:
                    continue
                seen.add(seg)
                items.append(
                    ExtractedItem(
                        rel_po="computer/DATALINK.po",
                        msgctxt="datalink",
                        msgid=seg,
                        note=f"DATALINK (04D4:{ip:04X})",
                    )
                )
    return items


def _extract_regret_datalink(events: dict[int, int], insns: dict[int, tuple], num_ids: set[int]) -> list[ExtractedItem]:
    """Extract Regret DATALINK's 22 static assembled mission screens as 'computer' entries."""
    header = "MISSION OBJECTIVE:^------------------^^"
    blocks = _split_basic_blocks(events, insns)
    items: list[ExtractedItem] = []
    seen: set[str] = set()
    for blk in blocks:
        has_read = any(
            op == 0x0F and int.from_bytes(a[1:3], "little") == 0x00C0
            for _, (op, a, _) in blk
        )
        if not has_read:
            continue
        strs = [
            (ip, val)
            for ip, val in _eval_block_strings(blk, num_ids)
            if _is_display_text(val)
        ]
        if not strs:
            continue
        ip0, body = strs[-1]
        # REBEL CAMP screen does not prepend the MISSION OBJECTIVE header
        if body.startswith("^REBEL CAMP"):
            full = body
        else:
            full = header + body
        if full in seen:
            continue
        seen.add(full)
        items.append(
            ExtractedItem(
                rel_po="computer/DATALINK.po",
                msgctxt="computer",
                msgid=full,
                note=f"DATALINK (04D4:{ip0:04X}) complete mission screen",
            )
        )
    return items


def extract_usecode(game: str, game_dir: Path) -> list[ExtractedItem]:
    flx = game_dir / "USECODE" / "EUSECODE.FLX"
    if not flx.is_file():
        raise FileNotFoundError(f"EUSECODE.FLX not found: {flx}")

    data, ents, names = cru_dis.load_usecode(flx)
    num_ids = {k for k, v in cru_dis.INTRINSICS[game].items() if "numToStr" in v}

    # Classes whose strings go to dedicated PO files; others go to computer/misc.po
    dedicated = {"TEXTFILE", "TEXTFIL1", "TEXTFIL2", "TEXTFIL3", "VMAIL", "DATALINK"}

    items: list[ExtractedItem] = []
    seen_computer: set[str] = set()

    for idx, (off, sz) in enumerate(ents):
        if idx < 2 or sz < 20:
            continue
        cid = idx - 2
        cname = names.get(cid, f"CLS_{cid:04X}")
        obj = data[off : off + sz]
        events, insns, bad = cru_dis.walk_class_cfg(obj)
        if bad:
            raise RuntimeError(f"{game} class {cid:04X} ({cname}) had {len(bad)} bad ops")

        if cname == "DATALINK":
            if game == "remorse":
                items.extend(_extract_remorse_datalink(events, insns, num_ids))
            else:
                items.extend(_extract_regret_datalink(events, insns, num_ids))
            continue

        blocks = _split_basic_blocks(events, insns)
        rel_po = f"computer/{cname}.po" if cname in dedicated else "computer/misc.po"

        for blk in blocks:
            for ip, val in _eval_block_strings(blk, num_ids):
                if not _is_display_text(val):
                    continue
                if val in seen_computer:
                    continue
                seen_computer.add(val)
                items.append(
                    ExtractedItem(
                        rel_po=rel_po,
                        msgctxt="computer",
                        msgid=val,
                        note=f"{cname} ({cid:04X}:{ip:04X})",
                    )
                )

    return items


def extract_weapons(game: str) -> list[ExtractedItem]:
    ini_path = WEAPON_INIS[game]
    if not ini_path.is_file():
        raise FileNotFoundError(f"Weapons ini not found: {ini_path}")

    cp = configparser.ConfigParser(interpolation=None)
    cp.read(ini_path, encoding="utf-8")

    items: list[ExtractedItem] = []
    seen: set[str] = set()
    for section in cp.sections():
        name = cp.get(section, "name", fallback=section).strip()
        if not name or name in seen:
            continue
        seen.add(name)
        items.append(
            ExtractedItem(
                rel_po="ui/weapons.po",
                msgctxt="weapon",
                msgid=name,
                note=f"{ini_path.name} [{section}]",
            )
        )
    return items


def extract_ui(game: str) -> list[ExtractedItem]:
    entries = list(COMMON_UI_ENTRIES)
    if game == "remorse":
        entries.extend(REMORSE_EXTRA_UI)
    else:
        entries = [(k, n) for k, n in entries if k != "NO REMORSE"]
        entries.extend(REGRET_EXTRA_UI)
    return [
        ExtractedItem(rel_po="ui/ui.po", msgctxt="ui", msgid=k, note=n)
        for k, n in entries
    ]


def extract_game(game: str, game_dir: Path | None = None) -> list[ExtractedItem]:
    gdir = game_dir or DEFAULT_GAME_DIRS[game]
    items: list[ExtractedItem] = []
    items.extend(extract_flics(game, gdir))
    items.extend(extract_usecode(game, gdir))
    items.extend(extract_weapons(game))
    items.extend(extract_ui(game))
    return items


def summarize(game: str, items: list[ExtractedItem]) -> None:
    by_ctx: dict[str, int] = {}
    by_po: dict[str, int] = {}
    templates = 0
    for it in items:
        kind = it.msgctxt.split(" ", 1)[0]
        by_ctx[kind] = by_ctx.get(kind, 0) + 1
        by_po[it.rel_po] = by_po.get(it.rel_po, 0) + 1
        if "{num" in it.msgid:
            templates += 1
    print(f"=== {game.upper()} extraction summary ===")
    print(f"  Total entries : {len(items)} (templates with {{num*}}: {templates})")
    for k in ("movie", "computer", "datalink", "weapon", "ui"):
        if k in by_ctx:
            print(f"  {k:10s}    : {by_ctx[k]}")
    print(f"  PO files      : {len(by_po)}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract all localizable text from Crusader: No Remorse / No Regret.")
    ap.add_argument("game", choices=["remorse", "regret", "both"])
    ap.add_argument("--game-dir", type=Path, default=None, help="Override unpacked game data directory (single game only)")
    ap.add_argument("--json", type=Path, default=None, help="Optional JSON dump path")
    args = ap.parse_args()

    games = ["remorse", "regret"] if args.game == "both" else [args.game]
    if args.game_dir and len(games) > 1:
        ap.error("--game-dir cannot be used with 'both'")

    result = {}
    for g in games:
        items = extract_game(g, args.game_dir)
        summarize(g, items)
        result[g] = [asdict(i) for i in items]

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Wrote {args.json}")


if __name__ == "__main__":
    main()
