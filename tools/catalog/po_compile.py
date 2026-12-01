"""Compile Crusader: No Remorse / No Regret PO files into a ScummVM gettext MO catalog.

Each MO key is "<msgctxt>\\x04<msgid>", where <msgctxt> follows ADR-001:
  - movie <FLIC_ID>:<FRAME>   (e.g. "movie 01A:105", "movie ANIM01:476")
  - computer                  (exact or {num} / {num1}..{num99} template)
  - datalink                  (Remorse DataLink header / '^)' bullet segment)
  - weapon                    (WeaponInfo::_name)
  - ui                        (engine & bitmap UI strings, may use {num})

Checks (any error aborts before writing):
  - PO syntax
  - Valid msgctxt matching ADR-001
  - msgid representable in Latin-1 / CP437 (engine byte matching)
  - Exact placeholder set match ({num}, {num1}..{num99}) when present
  - No plural entries, no NUL bytes, no duplicate (msgctxt, msgid) across files
  - PO header Language matches --lang

Usage:
  python tools/catalog/po_compile.py zh_TW localization/zh_TW/remorse -o private_test/extra/remorse_zh_TW.mo
  python tools/catalog/po_compile.py zh_TW localization/zh_TW/regret  -o private_test/extra/regret_zh_TW.mo
"""

from __future__ import annotations

import argparse
import os
import re
import struct
import sys

CONTEXT_RE = re.compile(r"^(?:movie ([A-Za-z0-9_-]+):(\d+)|(computer)|(datalink)|(weapon)|(ui))$")
GAME_ENCODING = "latin-1"
PLACEHOLDER_RE = re.compile(r"\{([^{}]*)\}")
VALID_PLACEHOLDER_RE = re.compile(r"^(?:num|num[1-9][0-9]?)$")
ESCAPES = {
    "n": "\n", "t": "\t", "r": "\r", "a": "\a", "b": "\b", "f": "\f", "v": "\v",
    "\\": "\\", '"': '"', "'": "'", "?": "?",
}


class POError(Exception):
    pass


class Entry:
    def __init__(self, path: str, line: int):
        self.path = path
        self.line = line
        self.msgctxt: str | None = None
        self.msgid: str | None = None
        self.msgid_plural: str | None = None
        self.msgstr: str | None = None
        self.msgstr_plural: dict[int, str] = {}
        self.flags: set[str] = set()
        self.comments: list[str] = []
        self.obsolete: bool = False

    def where(self) -> str:
        return f"{self.path}:{self.line}"


def unquote(s: str, where: str) -> str:
    s = s.strip()
    if len(s) < 2 or s[0] != '"' or s[-1] != '"':
        raise POError(f"{where}: expected a quoted string: {s}")
    out, i, body = [], 0, s[1:-1]
    while i < len(body):
        c = body[i]
        if c == "\\":
            i += 1
            if i >= len(body):
                raise POError(f"{where}: string ends with a backslash")
            e = body[i]
            if e in ESCAPES:
                out.append(ESCAPES[e])
            elif e in "01234567":
                j = i
                while j < len(body) and j < i + 3 and body[j] in "01234567":
                    j += 1
                out.append(chr(int(body[i:j], 8)))
                i = j - 1
            elif e == "x":
                j = i + 1
                while j < len(body) and body[j] in "0123456789abcdefABCDEF":
                    j += 1
                if j == i + 1:
                    raise POError(f"{where}: bad \\x escape")
                out.append(chr(int(body[i + 1 : j], 16)))
                i = j - 1
            else:
                raise POError(f"{where}: unknown escape \\{e}")
        elif c == '"':
            raise POError(f"{where}: unescaped quote inside string")
        else:
            out.append(c)
        i += 1
    return "".join(out)


def po_quote(s: str) -> str:
    escaped = (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\t", "\\t")
        .replace("\r", "\\r")
        .replace("\n", "\\n")
    )
    return f'"{escaped}"'


def parse_po(path: str) -> list[Entry]:
    with open(path, encoding="utf-8-sig") as f:
        lines = f.read().split("\n")

    entries: list[Entry] = []
    cur: Entry | None = None
    field: tuple[str, int | None] | None = None

    def finish():
        nonlocal cur
        if cur is not None and cur.msgid is not None:
            entries.append(cur)
        elif cur is not None and (cur.msgctxt is not None or cur.msgstr is not None):
            raise POError(f"{cur.where()}: entry without msgid")
        cur = None

    def set_field(name: str, index: int | None, value: str):
        assert cur is not None
        if name == "msgstr_plural":
            assert index is not None
            cur.msgstr_plural[index] = cur.msgstr_plural.get(index, "") + value
        else:
            setattr(cur, name, (getattr(cur, name) or "") + value)

    for n, raw in enumerate(lines, 1):
        line = raw.rstrip("\r")
        where = f"{path}:{n}"
        stripped = line.strip()
        if not stripped:
            finish()
            field = None
            continue

        obsolete = stripped.startswith("#~")
        if obsolete:
            stripped = stripped[2:].strip()
            if not stripped:
                continue
        elif stripped.startswith("#"):
            if cur is not None and cur.msgid is not None and field is not None:
                finish()
            if cur is None:
                cur = Entry(path, n)
            if stripped.startswith("#,"):
                cur.flags.update(fl.strip() for fl in stripped[2:].split(",") if fl.strip())
            else:
                cur.comments.append(stripped)
            field = None
            continue

        if stripped.startswith('"'):
            if field is None:
                raise POError(f"{where}: string continuation without keyword")
            set_field(field[0], field[1], unquote(stripped, where))
            continue

        m = re.match(r"^(msgctxt|msgid_plural|msgid|msgstr)(?:\[(\d+)\])?\s+(.*)$", stripped)
        if not m:
            raise POError(f"{where}: cannot parse: {line}")
        key, index, rest = m.group(1), m.group(2), m.group(3)

        if key in ("msgctxt", "msgid") and cur is not None and cur.msgstr is not None:
            finish()
        if key == "msgid" and cur is not None and cur.msgid is not None:
            finish()
        if cur is None:
            cur = Entry(path, n)
        cur.obsolete = cur.obsolete or obsolete

        if key == "msgstr" and index is not None:
            name = "msgstr_plural"
            cur.msgstr = cur.msgstr or ""
        else:
            name = key
            if index is not None:
                raise POError(f"{where}: {key} cannot have an index")
            if getattr(cur, name) is not None:
                raise POError(f"{where}: duplicate {key}")
        field = (name, int(index) if index is not None else None)
        if name == "msgstr_plural":
            assert field[1] is not None
            cur.msgstr_plural[field[1]] = ""
        else:
            setattr(cur, name, "")
        set_field(name, field[1], unquote(rest, where))
    finish()

    for e in entries:
        if e.msgstr is None:
            raise POError(f"{e.where()}: entry without msgstr")
    return entries


def header_fields(entry: Entry) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in (entry.msgstr or "").split("\n"):
        if ":" in line:
            k, v = line.split(":", 1)
            fields[k.strip().lower()] = v.strip()
    return fields


def canonical_context(ctx: str | None) -> str | None:
    m = CONTEXT_RE.match(ctx or "")
    if not m:
        return None
    if m.group(1) is not None:
        return f"movie {m.group(1).upper()}:{int(m.group(2))}"
    return ctx


def placeholder_error(msgid: str, msgstr: str) -> str | None:
    for text in (msgid, msgstr):
        if text.count("{") != text.count("}"):
            return "unbalanced braces"
        bad = [n for n in PLACEHOLDER_RE.findall(text) if not VALID_PLACEHOLDER_RE.match(n)]
        if bad:
            return f"unknown placeholder {{{bad[0]}}}"
    src = PLACEHOLDER_RE.findall(msgid)
    dst = PLACEHOLDER_RE.findall(msgstr)
    if set(src) != set(dst) or len(src) != len(dst):
        return f"placeholders differ: msgid {src}, msgstr {dst}"
    return None


def norm_lang(s: str) -> str:
    return s.strip().lower().replace("-", "_")


def collect_files(inputs: list[str]) -> list[str]:
    files: list[str] = []
    for p in inputs:
        if os.path.isdir(p):
            for root, _, names in os.walk(p):
                for n in names:
                    if n.endswith(".po"):
                        files.append(os.path.join(root, n))
        else:
            files.append(p)
    files.sort()
    return files


def collect(lang: str, inputs: list[str]) -> tuple[dict[str, str], dict[str, int]]:
    files = collect_files(inputs)
    if not files:
        raise POError("no PO files found")

    errors: list[str] = []
    seen: dict[tuple[str, str], str] = {}
    out: dict[str, str] = {}
    stats = {
        "files": len(files),
        "translated": 0,
        "untranslated": 0,
        "fuzzy": 0,
        "obsolete": 0,
        "templates": 0,
    }
    for path in files:
        try:
            entries = parse_po(path)
        except POError as e:
            errors.append(str(e))
            continue
        for e in entries:
            if e.obsolete:
                stats["obsolete"] += 1
                continue
            if e.msgid == "" and e.msgctxt is None:
                file_lang = header_fields(e).get("language", "")
                if file_lang and norm_lang(file_lang) != norm_lang(lang):
                    errors.append(f"{e.where()}: header Language {file_lang} is not {lang}")
                continue
            ctx = canonical_context(e.msgctxt)
            if ctx is None:
                errors.append(f"{e.where()}: missing or unknown msgctxt {e.msgctxt!r}")
                continue
            if e.msgid_plural is not None or e.msgstr_plural:
                errors.append(f"{e.where()}: plural entries are not supported")
                continue
            if not e.msgid:
                errors.append(f"{e.where()}: empty msgid")
                continue
            key = (ctx, e.msgid)
            if key in seen:
                errors.append(f"{e.where()}: duplicate of {seen[key]} ({ctx} {e.msgid!r})")
                continue
            seen[key] = e.where()
            assert e.msgstr is not None
            if "\0" in e.msgstr or "\0" in e.msgid:
                errors.append(f"{e.where()}: NUL character in text")
                continue
            try:
                e.msgid.encode(GAME_ENCODING)
            except UnicodeEncodeError:
                errors.append(f"{e.where()}: msgid has non-latin-1 characters")
                continue
            if "fuzzy" in e.flags:
                stats["fuzzy"] += 1
                continue
            if e.msgstr == "":
                stats["untranslated"] += 1
                continue
            if "{" in e.msgid or "{" in e.msgstr or "}" in e.msgid or "}" in e.msgstr:
                err = placeholder_error(e.msgid, e.msgstr)
                if err:
                    errors.append(f"{e.where()}: {err}")
                    continue
                if "{" in e.msgid:
                    stats["templates"] += 1
            out[ctx + "\x04" + e.msgid] = e.msgstr
            stats["translated"] += 1

    if errors:
        raise POError("\n".join(errors))
    return out, stats


def write_mo(path: str, lang: str, entries: dict[str, str]) -> int:
    header = (
        "Content-Type: text/plain; charset=UTF-8\n"
        "Content-Transfer-Encoding: 8bit\n"
        f"Language: {lang}\n"
        "X-Generator: crusader po_compile.py\n"
    )
    items: list[tuple[bytes, bytes]] = [(b"", header.encode("utf-8"))]
    keys = [(k.encode(GAME_ENCODING), v.encode("utf-8")) for k, v in entries.items()]
    items.extend(sorted(keys, key=lambda kv: kv[0]))

    n = len(items)
    orig_table = 28
    trans_table = orig_table + 8 * n
    data_start = trans_table + 8 * n

    blob = bytearray()
    orig: list[tuple[int, int]] = []
    trans: list[tuple[int, int]] = []
    for k, _ in items:
        orig.append((len(k), data_start + len(blob)))
        blob += k + b"\0"
    for _, v in items:
        trans.append((len(v), data_start + len(blob)))
        blob += v + b"\0"

    out = bytearray(struct.pack("<7I", 0x950412DE, 0, n, orig_table, trans_table, 0, data_start))
    for length, off in orig + trans:
        out += struct.pack("<2I", length, off)
    out += blob

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(out)
    return len(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="Compile Crusader PO files into a ScummVM gettext MO catalog.")
    ap.add_argument("lang", help="Language code, e.g. zh_TW")
    ap.add_argument("inputs", nargs="+", help="PO files or directories (searched recursively)")
    ap.add_argument("-o", "--output", required=True, help="Output .mo file path")
    args = ap.parse_args()

    try:
        entries, stats = collect(args.lang, args.inputs)
    except POError as e:
        print(f"ERROR:\n{e}", file=sys.stderr)
        sys.exit(1)

    size = write_mo(args.output, args.lang, entries)
    print(
        f"{args.output}: {stats['translated']} entries ({stats['templates']} templates) "
        f"from {stats['files']} files, {size} bytes "
        f"(skipped: {stats['untranslated']} untranslated, {stats['fuzzy']} fuzzy, "
        f"{stats['obsolete']} obsolete)"
    )


if __name__ == "__main__":
    main()
