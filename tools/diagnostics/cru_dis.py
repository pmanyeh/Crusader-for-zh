"""Read-only Crusader: No Remorse / No Regret Usecode CFG disassembler & auditor.

Derived from scummvm-src/engines/ultima/ultima8/usecode/{usecode_flex.cpp,usecode.cpp,uc_machine.cpp}.
Key differences from Ultima VIII:
  - Class header:
      uint32[1] (offset 0x04) = code size
      uint32[2] (offset 0x08) = code start offset (= base + 1)
      uint32[3] (offset 0x0C) = code end offset (bytes after this may be debug tables)
  - Event table: starts at offset 20 (0x14), 6 bytes per entry (uint16 unk, uint32 offset
    relative to `base = obj[8..11] - 1`); event count = (base + 19) // 6.
  - Remorse V1.21 retains inline debug tables after `ret` inside code blocks, so linear
    sweeps desync; CFG traversal from all event entries + branch targets yields bad_ops=0.
  - Opcode 0x79 is 2-byte operand (`push global addr`) in Crusader (1-byte marker in U8).

Usage:
  python tools/diagnostics/cru_dis.py stats <remorse|regret>
  python tools/diagnostics/cru_dis.py audit <remorse|regret>
  python tools/diagnostics/cru_dis.py dis <remorse|regret> <class_hex_or_name>
"""

import struct
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

GAME_USECODE = {
    "remorse": REPO_ROOT / "private_test" / "games" / "remorse" / "USECODE" / "EUSECODE.FLX",
    "regret": REPO_ROOT / "private_test" / "games" / "regret" / "USECODE" / "EUSECODE.FLX",
}

# Known text/movie/UI intrinsics from remorse_intrinsics.h (V1.21) & regret_intrinsics.h (V1.06)
INTRINSICS = {
    "remorse": {
        0x000F: "MovieGump::I_playMovieCutsceneAlt",
        0x005E: "MovieGump::I_playMovieOverlay",
        0x008F: "MovieGump::I_playMovieCutsceneAlt(fade)",
        0x00A6: "MovieGump::I_playMovieCutsceneAlt(fade2)",
        0x00C4: "KeypadGump::I_showKeypad",
        0x00D2: "MovieGump::I_playMovieCutscene",
        0x00FE: "ComputerGump::I_readComputer",
        0x00FF: "UCMachine::I_numToStr",
        0x0113: "UCMachine::I_numToStr",
        0x0126: "UCMachine::I_numToStr",
        0x0134: "WeaselGump::I_showWeaselGump",
    },
    "regret": {
        0x006D: "MovieGump::I_playMovieCutsceneRegret",
        0x00BE: "KeypadGump::I_showKeypad",
        0x00C0: "ComputerGump::I_readComputer",
        0x00C1: "UCMachine::I_numToStr",
        0x0115: "UCMachine::I_numToStr",
        0x0153: "UCMachine::I_numToStr",
        0x0155: "UCMachine::I_numToStr",
        0x015B: "UCMachine::I_numToStr",
    },
}

SIZES = {
    0x00: 1, 0x01: 1, 0x02: 1, 0x03: 2, 0x08: 0, 0x09: 3, 0x0A: 1, 0x0B: 2,
    0x0C: 4, 0x0E: 2, 0x0F: 3, 0x11: 4, 0x12: 0, 0x13: 0, 0x14: 0, 0x15: 0,
    0x16: 0, 0x17: 0, 0x19: 1, 0x1A: 1, 0x1B: 1,
}
for _o in range(0x1C, 0x38):
    SIZES[_o] = 0
SIZES.update({
    0x38: 2, 0x39: 0, 0x3A: 0, 0x3B: 0, 0x3C: 0, 0x3D: 0, 0x3E: 1, 0x3F: 1,
    0x40: 1, 0x41: 1, 0x42: 2, 0x43: 1, 0x44: 2, 0x45: 2, 0x4B: 1, 0x4C: 1,
    0x4D: 1, 0x4E: 3, 0x4F: 3, 0x50: 0, 0x51: 2, 0x52: 2, 0x53: 0, 0x54: 2,
    0x57: 6, 0x58: 8, 0x59: 0, 0x5A: 1, 0x5B: 2, 0x5C: 11, 0x5D: 0, 0x5E: 0,
    0x5F: 0, 0x60: 0, 0x61: 0, 0x62: 1, 0x63: 1, 0x64: 1, 0x65: 1, 0x66: 1,
    0x67: 1, 0x69: 1, 0x6B: 0, 0x6C: 2, 0x6D: 0, 0x6E: 1, 0x6F: 1, 0x70: 3,
    0x73: 0, 0x74: 1, 0x75: 4, 0x76: 4, 0x77: 0, 0x78: 0, 0x79: 2, 0x7A: 0,
})

NAMES = {
    0x0D: "push_str", 0x0E: "mklist", 0x0F: "calli", 0x11: "call",
    0x16: "str_concat", 0x17: "list_add", 0x26: "strcmp", 0x50: "ret",
    0x51: "jne", 0x52: "jmp", 0x53: "suspend", 0x54: "implies", 0x57: "spawn",
    0x5A: "init", 0x5B: "line", 0x5C: "symbol", 0x5D: "push_ret8",
    0x5E: "push_ret16", 0x5F: "push_ret32", 0x6D: "push_proc_res",
    0x79: "push_global", 0x7A: "end", 0x0A: "push8", 0x0B: "push16",
    0x0C: "push32", 0x3E: "push_l8", 0x3F: "push_l16", 0x40: "push_l32",
    0x01: "pop16", 0x02: "pop32", 0x12: "pop_tmp", 0x4B: "push_addr",
}


def load_usecode(path: Path):
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 0x54)[0]
    ents = [struct.unpack_from("<II", data, 0x80 + 8 * i) for i in range(count)]
    name_off, name_sz = ents[1]
    name_buf = data[name_off : name_off + name_sz]
    names = {}
    for c in range((len(name_buf) - 4) // 13):
        raw = name_buf[4 + 13 * c : 4 + 13 * c + 13].split(b"\0")[0]
        if raw:
            names[c] = raw.decode("latin-1")
    return data, ents, names


def walk_class_cfg(obj: bytes):
    """Return (events_dict, instructions_dict, bad_ops_list)."""
    base = struct.unpack_from("<I", obj, 8)[0] - 1
    code_end = struct.unpack_from("<I", obj, 12)[0]
    code = obj[base:code_end]
    ev_count = (base + 19) // 6
    events = {}
    work = []
    for e in range(ev_count):
        pos = 20 + e * 6 + 2
        if pos + 4 <= base + 1:
            eo = struct.unpack_from("<I", obj, pos)[0]
            if 0 < eo < len(code):
                events[e] = eo
                work.append(eo)

    insns = {}
    bad = []
    while work:
        pc = work.pop()
        while pc < len(code) and pc not in insns:
            op = code[pc]
            if op == 0x0D:
                ln = struct.unpack_from("<H", code, pc + 1)[0]
                s = code[pc + 3 : pc + 3 + ln]
                insns[pc] = (op, code[pc + 1 : pc + 3], s)
                pc += 3 + ln + 1
                continue
            if op not in SIZES:
                bad.append((pc, op))
                break
            n = SIZES[op]
            args = code[pc + 1 : pc + 1 + n]
            insns[pc] = (op, args, None)
            if op == 0x51:  # jne
                rel = struct.unpack_from("<h", args, 0)[0]
                work.append(pc + 3 + rel)
                pc += 3
            elif op == 0x52:  # jmp
                rel = struct.unpack_from("<h", args, 0)[0]
                pc = pc + 3 + rel
            elif op in (0x50, 0x7A):  # ret / end
                break
            else:
                pc += 1 + n
    return events, insns, bad


def cmd_audit(game: str):
    data, ents, names = load_usecode(GAME_USECODE[game])
    intr_map = INTRINSICS[game]
    read_comp_id = 0x00FE if game == "remorse" else 0x00C0

    total_classes = 0
    bad_ops = 0
    read_comp_sites = []  # (cname, cid, ip)
    str_concat_classes = {}
    push_str_by_class = {}
    num_to_str_classes = {}
    movie_calls = []

    for cid, cname in sorted(names.items()):
        if cid + 2 >= len(ents):
            continue
        off, sz = ents[cid + 2]
        if sz == 0:
            continue
        total_classes += 1
        events, insns, bad = walk_class_cfg(data[off : off + sz])
        bad_ops += len(bad)
        for pc, (op, args, s) in sorted(insns.items()):
            if op == 0x0D:
                push_str_by_class.setdefault(cname, []).append((cid, pc, s.decode("latin-1")))
            elif op == 0x16:
                str_concat_classes[cname] = str_concat_classes.get(cname, 0) + 1
            elif op == 0x0F:
                fn = struct.unpack_from("<H", args, 1)[0]
                if fn == read_comp_id:
                    read_comp_sites.append((cname, cid, pc))
                if "numToStr" in intr_map.get(fn, ""):
                    num_to_str_classes[cname] = num_to_str_classes.get(cname, 0) + 1
                if "Movie" in intr_map.get(fn, ""):
                    movie_calls.append((cname, cid, pc, intr_map[fn]))

    print(f"=== AUDIT: {game} ({GAME_USECODE[game].name}) ===")
    print(f"  classes={total_classes}, bad_ops={bad_ops}")
    print(f"  I_readComputer ({read_comp_id:#06x}) call sites: {len(read_comp_sites)}")
    rc_by_cls = {}
    for cname, cid, pc in read_comp_sites:
        rc_by_cls.setdefault((cid, cname), []).append(pc)
    for (cid, cname), pcs in sorted(rc_by_cls.items()):
        pstrs = push_str_by_class.get(cname, [])
        print(f"    {cid:04X} {cname:<10}: {len(pcs):3d} I_readComputer call(s), {len(pstrs):3d} push_str, str_concat={str_concat_classes.get(cname, 0)}, numToStr={num_to_str_classes.get(cname, 0)}")
        if len(pcs) <= 6:
            print(f"      IPs: {[f'{p:04X}' for p in pcs]}")
    print(f"  Classes with str_concat: {str_concat_classes}")
    print(f"  Classes with push_str NOT calling I_readComputer:")
    rc_names = {cname for _, cname in rc_by_cls}
    for cname, items in sorted(push_str_by_class.items()):
        if cname not in rc_names:
            sample = [x[2][:40] for x in items[:5]]
            print(f"    {items[0][0]:04X} {cname:<10}: {len(items):3d} push_str  sample={sample}")


def cmd_dis(game: str, target: str):
    data, ents, names = load_usecode(GAME_USECODE[game])
    intr_map = INTRINSICS[game]
    cid = None
    try:
        cid = int(target, 16)
    except ValueError:
        for k, v in names.items():
            if v.upper() == target.upper():
                cid = k
                break
    if cid is None or cid + 2 >= len(ents):
        print(f"Class not found: {target}")
        return
    off, sz = ents[cid + 2]
    events, insns, bad = walk_class_cfg(data[off : off + sz])
    ev_by_pc = {}
    for e, eo in events.items():
        ev_by_pc.setdefault(eo, []).append(e)
    print(f"=== {game} class {cid:04X} ({names.get(cid, '?')}) size={sz} events={len(events)} bad={len(bad)} ===")
    for pc, (op, args, s) in sorted(insns.items()):
        if pc in ev_by_pc:
            print(f"  -- event {ev_by_pc[pc]} --")
        nm = NAMES.get(op, f"op{op:02X}")
        if op == 0x0D:
            print(f"  {pc:04X}: {nm:<14} {s.decode('latin-1')!r}")
        elif op == 0x0F:
            nb, fn = args[0], struct.unpack_from("<H", args, 1)[0]
            print(f"  {pc:04X}: {nm:<14} {fn:04X} {intr_map.get(fn, '')} ({nb}B)")
        elif op == 0x11:
            tc, te = struct.unpack_from("<HH", args, 0)
            print(f"  {pc:04X}: {nm:<14} {tc:04X}({names.get(tc,'?')}) ev {te:04X}")
        elif op in (0x51, 0x52):
            rel = struct.unpack_from("<h", args, 0)[0]
            print(f"  {pc:04X}: {nm:<14} -> {pc + 3 + rel:04X}")
        else:
            print(f"  {pc:04X}: {nm:<14} {args.hex(' ')}")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd, game = sys.argv[1], sys.argv[2]
    if cmd == "audit":
        cmd_audit(game)
    elif cmd == "dis":
        cmd_dis(game, sys.argv[3])
    elif cmd == "stats":
        cmd_audit(game)
    else:
        print(f"Unknown cmd: {cmd}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
