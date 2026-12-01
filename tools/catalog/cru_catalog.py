"""Crusader: No Remorse / No Regret PO catalog manager (update / check / stats).

Subcommands:
  update <remorse|regret|both> [--lang zh_TW]
      Deterministically extract all game text via cru_extract.py and create or
      update PO files under localization/<lang>/<game>/ without overwriting any
      existing msgstr translations, flags, or translator comments. Removed
      entries are preserved as gettext obsolete (#~) entries.

  check <remorse|regret|both> [--lang zh_TW] [--strict-terms]
      Validate PO syntax, contexts, duplicates, {num*} placeholders, control
      characters (^ and *), DataLink newline prefixes, authority.tsv term
      consistency, and subtitle length advisories.

  stats <remorse|regret|both> [--lang zh_TW]
      Print per-category and per-file translation coverage.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "extract"))
sys.path.insert(0, str(ROOT / "tools" / "catalog"))

import cru_extract  # noqa: E402
import po_compile   # noqa: E402

GAME_TITLES = {
    "remorse": "Crusader: No Remorse",
    "regret": "Crusader: No Regret",
}


def _make_header(game: str, lang: str, rel_po: str) -> str:
    return (
        f"# {GAME_TITLES[game]} — {lang} ({rel_po})\n"
        'msgid ""\n'
        'msgstr ""\n'
        f'"Project-Id-Version: {GAME_TITLES[game]} {lang}\\n"\n'
        '"MIME-Version: 1.0\\n"\n'
        '"Content-Type: text/plain; charset=UTF-8\\n"\n'
        '"Content-Transfer-Encoding: 8bit\\n"\n'
        f'"Language: {lang}\\n"\n'
        '"X-Generator: crusader cru_catalog.py\\n"\n'
    )


def _format_entry(
    msgctxt: str,
    msgid: str,
    msgstr: str,
    note: str,
    translator_comments: list[str] | None = None,
    flags: set[str] | None = None,
    obsolete: bool = False,
) -> str:
    lines: list[str] = []
    prefix = "#~ " if obsolete else ""
    if not obsolete:
        for c in (translator_comments or []):
            lines.append(c)
        if note:
            lines.append(f"#. {note}")
        if flags:
            lines.append("#, " + ", ".join(sorted(flags)))
    lines.append(f"{prefix}msgctxt {po_compile.po_quote(msgctxt)}")
    lines.append(f"{prefix}msgid {po_compile.po_quote(msgid)}")
    lines.append(f"{prefix}msgstr {po_compile.po_quote(msgstr)}")
    return "\n".join(lines)


def _load_existing_po(path: Path) -> tuple[dict[tuple[str, str], po_compile.Entry], list[po_compile.Entry]]:
    if not path.is_file():
        return {}, []
    entries = po_compile.parse_po(str(path))
    by_key: dict[tuple[str, str], po_compile.Entry] = {}
    obsolete: list[po_compile.Entry] = []
    for e in entries:
        if e.msgid == "" and e.msgctxt is None:
            continue
        if e.obsolete:
            obsolete.append(e)
            continue
        ctx = po_compile.canonical_context(e.msgctxt) or (e.msgctxt or "")
        by_key[(ctx, e.msgid or "")] = e
    return by_key, obsolete


def cmd_update(games: list[str], lang: str) -> None:
    for game in games:
        extracted = cru_extract.extract_game(game)
        grouped: dict[str, list[cru_extract.ExtractedItem]] = defaultdict(list)
        for it in extracted:
            grouped[it.rel_po].append(it)

        base_dir = ROOT / "localization" / lang / game
        created = updated = unchanged = kept_tr = obsoleted = 0

        for rel_po in sorted(grouped.keys()):
            po_path = base_dir / rel_po
            existed = po_path.is_file()
            existing, old_obs = _load_existing_po(po_path)
            used_keys: set[tuple[str, str]] = set()

            blocks = [_make_header(game, lang, rel_po)]
            for it in grouped[rel_po]:
                key = (it.msgctxt, it.msgid)
                used_keys.add(key)
                prev = existing.get(key)
                if prev is not None:
                    tr_comments = [c for c in prev.comments if not c.startswith("#.")]
                    msgstr = prev.msgstr or ""
                    if msgstr:
                        kept_tr += 1
                    blocks.append(
                        _format_entry(
                            it.msgctxt, it.msgid, msgstr, it.note,
                            translator_comments=tr_comments, flags=prev.flags,
                        )
                    )
                else:
                    blocks.append(_format_entry(it.msgctxt, it.msgid, "", it.note))

            # Preserve removed translated entries as obsolete (#~)
            for key, prev in existing.items():
                if key not in used_keys and (prev.msgstr or ""):
                    obsoleted += 1
                    blocks.append(
                        _format_entry(key[0], key[1], prev.msgstr or "", "", obsolete=True)
                    )
            for oe in old_obs:
                if (oe.msgctxt, oe.msgid) not in used_keys and (oe.msgstr or ""):
                    blocks.append(
                        _format_entry(oe.msgctxt or "", oe.msgid or "", oe.msgstr or "", "", obsolete=True)
                    )

            new_text = "\n\n".join(blocks) + "\n"
            po_path.parent.mkdir(parents=True, exist_ok=True)
            if existed:
                old_text = po_path.read_text(encoding="utf-8")
                if old_text == new_text:
                    unchanged += 1
                else:
                    po_path.write_text(new_text, encoding="utf-8", newline="\n")
                    updated += 1
            else:
                po_path.write_text(new_text, encoding="utf-8", newline="\n")
                created += 1

        print(
            f"[{game}] {base_dir}: {len(extracted)} entries across {len(grouped)} PO files "
            f"(created={created}, updated={updated}, unchanged={unchanged}, "
            f"preserved_translations={kept_tr}, newly_obsoleted={obsoleted})"
        )


def _load_authority(lang: str) -> list[dict[str, str]]:
    path = ROOT / "localization" / lang / "authority.tsv"
    if not path.is_file():
        return []
    rows: list[dict[str, str]] = []
    cols: list[str] | None = None
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = raw.split("\t")
        if cols is None:
            cols = [c.strip() for c in parts]
            continue
        row = dict(zip(cols, parts + [""] * max(0, len(cols) - len(parts))))
        rows.append(row)
    return rows


def cmd_check(games: list[str], lang: str, strict_terms: bool) -> int:
    auth_rows = _load_authority(lang)
    active_terms = [
        r for r in auth_rows
        if r.get("status") in ("approved", "keep") and r.get("english")
    ]
    # Sort longest English terms first so longer compound terms (e.g. "BA-41 CLIP",
    # "NO REMORSE") take precedence over shorter substrings ("BA-41", "NO").
    active_terms.sort(key=lambda r: -len(r["english"]))
    term_patterns = [
        (
            r,
            re.compile(r"(?<![A-Za-z0-9])" + re.escape(r["english"]) + r"(?![A-Za-z0-9])", re.IGNORECASE),
        )
        for r in active_terms
    ]

    total_errors = 0
    total_warnings = 0

    for game in games:
        base_dir = ROOT / "localization" / lang / game
        if not base_dir.is_dir():
            print(f"[{game}] ERROR: directory not found: {base_dir}", file=sys.stderr)
            total_errors += 1
            continue

        # 1. Structural compile validation (syntax, contexts, duplicates, placeholders)
        try:
            _, stats = po_compile.collect(lang, [str(base_dir)])
        except po_compile.POError as e:
            print(f"[{game}] COMPILE ERRORS:\n{e}", file=sys.stderr)
            total_errors += 1
            continue

        game_errors: list[str] = []
        game_warnings: list[str] = []

        # 2. Content & quality checks on translated entries
        for path in po_compile.collect_files([str(base_dir)]):
            for e in po_compile.parse_po(path):
                if e.obsolete or (e.msgid == "" and e.msgctxt is None):
                    continue
                if "fuzzy" in e.flags or not e.msgstr:
                    continue
                ctx = po_compile.canonical_context(e.msgctxt) or ""
                src = e.msgid or ""
                dst = e.msgstr

                # Control characters check for computer / datalink
                if ctx == "datalink":
                    if src.startswith("^") and not dst.startswith("^"):
                        game_errors.append(
                            f"{e.where()}: datalink msgid starts with '^' (newline) but msgstr does not"
                        )
                    if src.endswith("^*") and not dst.endswith("^*"):
                        game_warnings.append(
                            f"{e.where()}: datalink header ends with '^*' in msgid but not msgstr"
                        )

                if ctx in ("computer", "datalink"):
                    # Raw newlines should not appear in ComputerGump strings (uses '^')
                    if "\n" in dst or "\r" in dst:
                        game_errors.append(
                            f"{e.where()}: raw newline in {ctx} msgstr (use '^' for ComputerGump line break)"
                        )
                    # Check unexpected U8 control chars '~' or '%' added by mistake
                    if "~" in dst and "~" not in src:
                        game_warnings.append(f"{e.where()}: unexpected '~' in {ctx} msgstr")

                if ctx.startswith("movie "):
                    if "\n" in dst or "^" in dst:
                        game_errors.append(
                            f"{e.where()}: movie subtitle must be single-line without '^' or newline"
                        )
                    # Advisory: ~34 fullwidth CJK chars fit cleanly in 580px at 16pt
                    if len(dst) > 42:
                        game_warnings.append(
                            f"{e.where()}: long movie subtitle ({len(dst)} chars): {dst[:40]}..."
                        )

                # Terminology consistency against approved/keep entries in authority.tsv
                # Track matched spans so longer compound terms suppress shorter sub-matches.
                matched_spans: list[tuple[int, int]] = []
                for row, pat in term_patterns:
                    scope = (row.get("game") or "both").lower()
                    if scope not in ("both", game):
                        continue
                    cat = (row.get("category") or "").lower()
                    # UI button labels only apply to exact ui entries, never as substrings in prose
                    if cat == "ui":
                        if ctx != "ui" or src.lower() != row["english"].lower():
                            continue
                    elif ctx == "ui" and cat in ("item", "weapon", "ammo") and src.lower() == "credits":
                        # Main menu "CREDITS" = 製作人員, distinct from currency CREDITS = 信用點
                        continue

                    m = pat.search(src)
                    if not m:
                        continue
                    span = m.span()
                    if any(s <= span[0] and span[1] <= e for s, e in matched_spans):
                        continue
                    matched_spans.append(span)

                    expected = row["english"] if row["status"] == "keep" else row.get("translation", "")
                    if expected and expected.lower() not in dst.lower():
                        msg = (
                            f"{e.where()}: term '{row['english']}' ({row['status']}) "
                            f"expected '{expected}' in msgstr"
                        )
                        if strict_terms:
                            game_errors.append(msg)
                        else:
                            game_warnings.append(msg)

        print(
            f"[{game}] check: {stats['translated']} translated, {stats['untranslated']} untranslated, "
            f"{stats['fuzzy']} fuzzy | {len(game_errors)} error(s), {len(game_warnings)} warning(s)"
        )
        for m in game_errors[:30]:
            print(f"  ERROR: {m}", file=sys.stderr)
        for m in game_warnings[:30]:
            print(f"  WARN:  {m}")
        if len(game_warnings) > 30:
            print(f"  ... and {len(game_warnings) - 30} more warning(s)")

        total_errors += len(game_errors)
        total_warnings += len(game_warnings)

    return 1 if total_errors else 0


def cmd_stats(games: list[str], lang: str) -> None:
    for game in games:
        base_dir = ROOT / "localization" / lang / game
        if not base_dir.is_dir():
            print(f"[{game}] (not yet generated: {base_dir})")
            continue
        files = po_compile.collect_files([str(base_dir)])
        print(f"=== {GAME_TITLES[game]} ({lang}) ===")
        cat_tot: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])  # [tr, total, fuzzy]
        for path in files:
            rel = str(Path(path).relative_to(base_dir)).replace("\\", "/")
            cat = rel.split("/", 1)[0]
            tr = tot = fz = 0
            for e in po_compile.parse_po(path):
                if e.obsolete or (e.msgid == "" and e.msgctxt is None):
                    continue
                tot += 1
                if "fuzzy" in e.flags:
                    fz += 1
                elif e.msgstr:
                    tr += 1
            cat_tot[cat][0] += tr
            cat_tot[cat][1] += tot
            cat_tot[cat][2] += fz
            pct = (100.0 * tr / tot) if tot else 0.0
            print(f"  {rel:28s} {tr:4d} / {tot:4d} ({pct:5.1f}%)" + (f"  fuzzy={fz}" if fz else ""))
        grand_tr = sum(v[0] for v in cat_tot.values())
        grand_tot = sum(v[1] for v in cat_tot.values())
        grand_pct = (100.0 * grand_tr / grand_tot) if grand_tot else 0.0
        print(f"  {'TOTAL':28s} {grand_tr:4d} / {grand_tot:4d} ({grand_pct:5.1f}%)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Crusader PO catalog manager.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("update", "check", "stats"):
        p = sub.add_parser(name)
        p.add_argument("game", choices=["remorse", "regret", "both"])
        p.add_argument("--lang", default="zh_TW")
        if name == "check":
            p.add_argument("--strict-terms", action="store_true", help="Treat authority.tsv mismatches as errors")

    args = ap.parse_args()
    games = ["remorse", "regret"] if args.game == "both" else [args.game]

    if args.cmd == "update":
        cmd_update(games, args.lang)
    elif args.cmd == "check":
        sys.exit(cmd_check(games, args.lang, args.strict_terms))
    elif args.cmd == "stats":
        cmd_stats(games, args.lang)


if __name__ == "__main__":
    main()
