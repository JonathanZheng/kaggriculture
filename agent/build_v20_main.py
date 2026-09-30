"""Build the self-contained v20 policy; preserve v19 attribution verbatim."""
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    core = (root / 'v19' / 'main.py').read_bytes()
    overlay = (root / 'v20' / 'overlay.py').read_bytes()
    (root / 'v20' / 'main.py').write_bytes(core + b'\n\n' + overlay)


if __name__ == '__main__':
    main()
