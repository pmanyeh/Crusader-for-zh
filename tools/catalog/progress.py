"""Compact dual-game localization progress summary for Crusader Series."""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "catalog"))
import po_compile  # noqa: E402


def summarize_game(game: str, lang: str) -> tuple[int, int, dict[str, tuple[int, int]]]:
    base_dir = ROOT / "localization" / lang / game
    if not base_dir.is_dir():
        return 0, 0, {}
    cats: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for path in po_compile.collect_files([str(base_dir)]):
        rel = str(Path(path).relative_to(base_dir)).replace("\\", "/")
        cat = rel.split("/", 1)[0]
        for e in po_compile.parse_po(path):
            if e.obsolete or (e.msgid == "" and e.msgctxt is None):
                continue
            cats[cat][1] += 1
            if e.msgstr and "fuzzy" not in e.flags:
                cats[cat][0] += 1
    tr = sum(v[0] for v in cats.values())
    tot = sum(v[1] for v in cats.values())
    return tr, tot, {k: (v[0], v[1]) for k, v in sorted(cats.items())}


def main() -> None:
    ap = argparse.ArgumentParser(description="Show Crusader localization progress summary.")
    ap.add_argument("--lang", default="zh_TW")
    args = ap.parse_args()

    print(f"Crusader Series Localization Progress ({args.lang})")
    print("-" * 62)
    grand_tr = grand_tot = 0
    for game, title in (("remorse", "No Remorse"), ("regret", "No Regret")):
        tr, tot, cats = summarize_game(game, args.lang)
        grand_tr += tr
        grand_tot += tot
        pct = (100.0 * tr / tot) if tot else 0.0
        parts = "  ".join(f"{k}:{v[0]}/{v[1]}" for k, v in cats.items())
        print(f"  {title:12s} {tr:4d} / {tot:4d} ({pct:5.1f}%)   [{parts}]")
    print("-" * 62)
    gpct = (100.0 * grand_tr / grand_tot) if grand_tot else 0.0
    print(f"  {'COMBINED':12s} {grand_tr:4d} / {grand_tot:4d} ({gpct:5.1f}%)")


if __name__ == "__main__":
    main()
