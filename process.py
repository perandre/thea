#!/usr/bin/env python3
"""Cut doll PNGs in assets/ onto transparency -> assets/cut/.
Run after adding new look-XX.png files:  python3 process.py"""
import pathlib
from rembg import remove

assets = pathlib.Path(__file__).parent / 'assets'
out = assets / 'cut'
out.mkdir(exist_ok=True)

for src in sorted(assets.glob('*.png')):
    if src.name == 'backdrop.png' or src.name.startswith(('env-', 'town-')):
        continue
    dst = out / src.name
    if dst.exists() and dst.stat().st_mtime > src.stat().st_mtime:
        print(f'skip {src.name} (up to date)')
        continue
    print(f'cutting {src.name} ...')
    dst.write_bytes(remove(src.read_bytes()))
print('done')
