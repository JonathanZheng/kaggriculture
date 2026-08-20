"""Extract per-tape SELL fingerprints from decoded tier-2 agent files.

Execs each decoded agent module in a sandbox (they are stdlib-only), then walks
the namespace for 719-step tape structures and totals SELL quantities per item.
"""
import io
import json
import re
import sys
from pathlib import Path

GOODS = ("FERTILIZER", "WHEAT", "MILK", "STRAWBERRY", "WOOL", "MELON")


def is_tape(v):
    if not isinstance(v, (list, tuple, dict)):
        return False
    seq = v.values() if isinstance(v, dict) else v
    try:
        seq = list(seq)
    except Exception:
        return False
    if len(seq) != 719:
        return False
    return all(isinstance(e, dict) and ("market" in e or "farmer" in e) for e in seq[:3])


def fingerprint(tape):
    totals = {g: 0 for g in GOODS}
    seq = tape.values() if isinstance(tape, dict) else tape
    for entry in seq:
        for order in entry.get("market") or []:
            if (
                isinstance(order, (list, tuple))
                and len(order) >= 3
                and order[0] == "SELL"
                and order[1] in totals
            ):
                try:
                    totals[order[1]] += max(0, int(order[2]))
                except (TypeError, ValueError):
                    pass
    return totals


def collect_tapes(ns, label, out):
    for name, v in ns.items():
        if name.startswith("__"):
            continue
        if is_tape(v):
            fp = fingerprint(v)
            out.append((f"{label}:{name}", fp))
        elif name == "_MODULES" and isinstance(v, (tuple, list)):
            for i, mod in enumerate(v):
                if isinstance(mod, dict):
                    for mname, mv in mod.items():
                        if mname.startswith("__") or not is_tape(mv):
                            continue
                        fp = fingerprint(mv)
                        out.append((f"{label}:mod{i}:{mname}", fp))
        elif name == "TRACES" and isinstance(v, dict):
            for key, tv in v.items():
                if is_tape(tv):
                    out.append((f"{label}:TRACES[{key}]", fingerprint(tv)))


def main(paths):
    for p in paths:
        src = Path(p).read_text()
        ns = {}
        try:
            exec(compile(src, p, "exec"), ns)
        except Exception as e:  # noqa: BLE001
            print(f"### {Path(p).name}: EXEC FAILED {e}")
            continue
        out = []
        collect_tapes(ns, Path(p).name.replace("__main.py", ""), out)
        print(f"### {Path(p).name}  ({len(src)} B)")
        if not out:
            print("   no 719-step tape found in namespace")
        for label, fp in out:
            row = [str(fp[g]) for g in GOODS]
            print(f"   {label:44s} " + " ".join(f"{g[:4]}:{v}" for g, v in fp.items()))
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
