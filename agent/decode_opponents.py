"""Decode all six notebook agents into agent/opponents/ for head-to-head testing."""
import ast
import base64
import json
import pathlib
import re
import zlib

SRC = pathlib.Path("/var/folders/9p/xrnlxfm54tnd3h8zqg4pmknw0000gn/T/opencode/kaggriculture-notebooks")
OUT = pathlib.Path(__file__).parent / "opponents"
OUT.mkdir(exist_ok=True)


def notebook_code(name):
    nb = json.loads((SRC / name / f"{name}.ipynb").read_text())
    return "\n".join("".join(c["source"]) for c in nb["cells"] if c.get("cell_type") == "code")


def extract_b85(code, var="_AGENT_B85_PARTS"):
    start = code.index(f"{var} = [")
    end = code.index("]", start)
    tree = ast.parse(code[start:end + 1])
    parts = ast.literal_eval(tree.body[0].value)
    return base64.b85decode("".join(parts))


def decode_to(name, blob, suffix="main.py"):
    data = zlib.decompress(blob)
    path = OUT / f"{name}_{suffix}"
    path.write_bytes(data)
    print(f"  {name}: {len(data)} bytes -> {path}")
    return path


def main():
    # 1. boatlee — already decoded; copy for uniformity
    src = pathlib.Path(__file__).parent / "opponents" / "boatlee_agent_source.py"
    boat = SRC / "v13-r3-top-meta-order-safe-premium-control" / "agent_source.py"
    if boat.exists():
        (OUT / "boatlee_main.py").write_text(boat.read_text())
        print(f"  boatlee: {boat.stat().st_size} bytes (agent_source)")

    # 2. kaitofukami / romanrozen shared blob
    for name in ("44-46-strict-future-top-30-v22-price-impact", "strong-statr-barnyard-economist"):
        code = notebook_code(name)
        if "_AGENT_B85_PARTS" in code:
            blob = extract_b85(code)
            decode_to(name.split("-")[0] if name.startswith("44") else "romanrozen", blob)

    # 3. flexonafft — inline AGENT_SOURCE string
    code = notebook_code("kaggriculture-adaptive-replay-agent")
    m = re.search(r"AGENT_SOURCE = r'''\n(.*?)'''", code, re.S)
    if m:
        (OUT / "flexonafft_main.py").write_text(m.group(1))
        print(f"  flexonafft: {len(m.group(1))} chars (inline AGENT_SOURCE)")

    # 4. rahuljiwane blob
    code = notebook_code("kaggriculture-rahul-jiwane")
    if "_AGENT_B85_PARTS" in code:
        blob = extract_b85(code)
        decode_to("rahuljiwane", blob)

    # 5. raykkretzschmar — the v21.1 artifact it embeds
    code = notebook_code("kaggriculture-findings-from-zero-to-top-meta")
    for var in ("_AGENT_B85_PARTS", "_ARTIFACT_B85_PARTS", "AGENT_B85_PARTS"):
        if f"{var} = [" in code:
            try:
                blob = extract_b85(code, var)
                decode_to("raykkretzschmar", blob, f"suffix_{var}.py")
            except Exception as e:
                print(f"  raykkretzschmar {var}: {e}")
    # fallback: any other big b85 blob
    for m in re.finditer(r"(B85_PARTS|_B85)\s*=\s*\[", code):
        pass

    print("\nDone. Opponents:")
    for p in sorted(OUT.glob("*")):
        print(" ", p.name, p.stat().st_size)


if __name__ == "__main__":
    main()
