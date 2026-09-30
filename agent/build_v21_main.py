"""Build the standalone v21 agent with the original v20 attribution intact."""
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    source = (root / 'v20' / 'main.py').read_bytes()
    overlay = (root / 'v21' / 'overlay.py').read_bytes()
    (root / 'v21' / 'main.py').write_bytes(source + b'\n\n' + overlay)


if __name__ == '__main__':
    main()
