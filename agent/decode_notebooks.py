"""Decode kaggle-environments agent code embedded in public notebooks.

Pulls each notebook with `kaggle kernels pull`, then extracts the embedded
single-file agent (`main.py` / `teacher_agent.py` / tar.gz members / b85/b64
blobs / %%writefile cells) into an output dir. Used for the 2026-08-20 notebook
sweep; generic across the formats seen so far.

Usage:
    python3 agent/decode_notebooks.py <out_dir> <owner/slug> [<owner/slug> ...]
"""
import base64
import json
import pathlib
import re
import subprocess
import sys
import tarfile
import tempfile
import zlib

B85 = r"A-Za-z0-9!#$%&()*+\-;<=>?@\[\]^_`{|}~"


def pull(ref, workdir):
    subprocess.run(["kaggle", "kernels", "pull", ref, "-p", workdir],
                   capture_output=True, text=True, timeout=300, check=True)
    nbs = list(pathlib.Path(workdir).glob("*.ipynb"))
    if not nbs:
        raise RuntimeError(f"no ipynb pulled for {ref}")
    return json.loads(nbs[0].read_text())


def cell_sources(nb):
    return ["".join(c.get("source", [])) for c in nb["cells"]
            if c["cell_type"] == "code"]


def write(out, tag, name, data):
    p = out / f"{tag}__{name.replace('/', '_')}"
    p.write_bytes(data)
    print(f"  {p.name}: {len(data)} bytes")


def try_unpack(out, tag, data, name):
    if not data:
        return False
    if data[:2] == b"\x1f\x8b":
        try:
            tf = tarfile.open(fileobj=__import__("io").BytesIO(data), mode="r:gz")
            got = False
            for mem in tf.getmembers():
                if mem.isfile() and mem.name.endswith(".py"):
                    write(out, tag, mem.name, tf.extractfile(mem).read())
                    got = True
            if got:
                return True
        except Exception:
            pass
    if b"def agent" in data or b"def play" in data:
        write(out, tag, name, data)
        return True
    return False


def decode(out, tag, nb):
    srcs = cell_sources(nb)
    for src in srcs:
        m = re.match(r"%%(?:writefile|agentfile)\s+(\S+)", src)
        if m:
            body = src.split("\n", 1)[1] if "\n" in src else ""
            write(out, tag, m.group(1), body.encode())
    for src in srcs:
        if '"".join(' in src:
            m = re.search(r'"".join\(', src)
            if m:
                parts = re.findall(r"'([^']*)'", src[m.end():])
                if parts:
                    try:
                        data = zlib.decompress(base64.b85decode("".join(parts)))
                        if try_unpack(out, tag, data, "main.py"):
                            return
                    except Exception:
                        pass
    seen = set()
    for src in srcs:
        for m in re.finditer(r"['\"]([%s]{150,})['\"]" % B85, src):
            s = m.group(1)
            if s in seen:
                continue
            seen.add(s)
            for dec in (base64.b85decode, base64.b64decode):
                try:
                    data = dec(s)
                except Exception:
                    continue
                if try_unpack(out, tag, data, "main.py"):
                    return
                try:
                    if try_unpack(out, tag, zlib.decompress(data), "main.py"):
                        return
                except Exception:
                    pass
        for m in re.finditer(r"['\"]([A-Za-z0-9+/=]{200,})['\"]", src):
            s = m.group(1)
            if s in seen:
                continue
            seen.add(s)
            try:
                data = base64.b64decode(s)
            except Exception:
                continue
            if try_unpack(out, tag, data, "main.py"):
                return
            try:
                if try_unpack(out, tag, zlib.decompress(data), "main.py"):
                    return
            except Exception:
                pass


def main():
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for ref in sys.argv[2:]:
        tag = ref.replace("/", "_")
        print("=" * 80)
        print(ref)
        with tempfile.TemporaryDirectory() as td:
            try:
                nb = pull(ref, td)
                decode(out, tag, nb)
            except Exception as e:  # noqa: BLE001
                print(f"  FAIL: {e}")


if __name__ == "__main__":
    main()
